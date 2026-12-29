"""Safe DOCX workflow: extract, rewrite a copy, check (v0.9 CP5, V09-GAP-13).

Scope, stated before the code (docs/releases/v0.9/DOCUMENTS.md):

* **Read** ``word/document.xml`` into an intermediate representation
  (``voznativa.document_ir``): one element per paragraph of the body,
  including table cells, with an id, its type (heading, paragraph, list
  item, table cell), its text, whether it is editable, and the sha256 of its
  XML. Headers, footers, footnotes, comments and every other part are listed
  and left untouched.
* **Editable** means: the paragraph's children are only properties,
  runs and spell-check marks, and every run holds only text with the same
  formatting. A paragraph with a hyperlink, field, tab, line break, image,
  footnote reference, equation, text box, bookmark, tracked change or mixed
  formatting is **protected**, with the reason. Nothing unknown is edited.
* **Apply** writes a *new* file and never opens the original for writing.
  Only the XML text of the edited paragraphs changes (their properties and
  the first run's formatting are kept; the text becomes one run). Every other
  byte of ``document.xml`` and every other part of the package is copied as
  is. No XML library re-serialises the document: the standard library's
  ElementTree renames namespace prefixes, which breaks ``mc:Ignorable`` and
  makes Word report a corrupt file.
* **Check** compares the original and the new package: same parts, same
  bytes outside ``document.xml``, same paragraphs, protected paragraphs
  byte-identical, well-formed XML. Byte identity of the ZIP container itself
  is not claimed (compression and timestamps are rewritten); each part is
  compared by content.

Not supported (reported, never silently changed): tracked changes,
comments, text in headers/footers/footnotes/text boxes, equations, fields,
rich formatting inside a paragraph.

v0.12 (VN12-03/04, docs/releases/v0.12/PLAN.md D1-D6):

* **Coverage**: ``extract`` says which parts it read (``word/document.xml``)
  and which hold text it did not read (headers, footers, notes, comments),
  with counts only, and counts tables, images, equations, text boxes, tracked
  changes, comment anchors, fields and links in the body. ``text_complete``
  is false whenever any text is out of reach; visual content is never
  claimed as read.
* **Unsafe packages**: an OLE container (password-protected or legacy .doc),
  too many or too large parts, and absolute or '..' part names are refused
  before anything is read; macros, embedded objects, ActiveX, external
  relationships and digital signatures are reported. Nothing is executed,
  fetched or updated; a signed document is not edited.
* **Delivered copy**: written to a partial file, re-read from disk and
  checked (parts, protected paragraphs, formatting, the text of each edit)
  before it gets its final name with an atomic rename; any failure removes
  the partial file. The report carries the sha256 of the source and of the
  delivered file.

Integral round (CP3): ``extract(other_parts=True)`` also reads, never edits,
the text of headers, footers, notes, comments and building blocks into
``other_parts`` (no comment author), and counts those parts as read only. An
edited extract that changes them is refused by the CLI.

v0.99 (``docx_inplace``): a protected paragraph with ``in_place: true`` takes a
correction too. Its formatting, notes, links and citation fields stay as they
are, byte by byte; ``fixed`` lists the text that no change may touch, and a
change that would mix two formats is refused.
"""
from __future__ import annotations

import hashlib
import os
import re
import tempfile
import zipfile
import zlib
from datetime import datetime, timezone
from itertools import count
from pathlib import Path
from xml.etree import ElementTree
from xml.parsers import expat
from xml.sax.saxutils import escape, quoteattr, unescape

from . import docx_comments, docx_inplace, files, hidden

SCHEMA_VERSION = 1
DOCUMENT = "word/document.xml"
_TAG = re.compile(r"<(/?)([\w:]+)([^>]*?)(/?)>", re.S)
_HEADING = re.compile(r"(?i)^(?:heading|ttulo|titulo|título|title)\s*\d*$")
_RUN = re.compile(r"<w:r(?:\s[^>]*)?>(.*?)</w:r>", re.S)
_RPR = re.compile(r"<w:rPr>.*?</w:rPr>|<w:rPr/>", re.S)
_TEXT = re.compile(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>|<w:t\s*/>", re.S)
_PARAGRAPH_OPEN = re.compile(r"<w:p(?:\s[^>]*)?>")
# Children of a run that only carry text (anything else protects the paragraph).
_RUN_TEXT_ONLY = re.compile(r"^(?:\s*(?:<w:rPr>.*?</w:rPr>|<w:rPr/>|<w:t(?:\s[^>]*)?>.*?</w:t>|<w:t\s*/>|"
                            r"<w:lastRenderedPageBreak/>))*\s*$", re.S)
_PROTECTING = (("w:hyperlink", "hyperlink"), ("w:fldSimple", "field"), ("w:fldChar", "field"),
               ("w:instrText", "field"), ("w:tab", "tab"), ("w:br", "line break"), ("w:drawing", "image"),
               ("w:pict", "image"), ("w:object", "object"), ("w:footnoteReference", "footnote reference"),
               ("w:endnoteReference", "endnote reference"), ("m:oMath", "equation"), ("w:txbxContent", "text box"),
               ("mc:AlternateContent", "alternate content"), ("w:bookmarkStart", "bookmark"),
               ("w:ins", "tracked change"), ("w:del", "tracked change"), ("w:moveFrom", "tracked change"),
               ("w:moveTo", "tracked change"), ("w:commentRangeStart", "comment"), ("w:sym", "symbol"),
               ("w:smartTag", "smart tag"), ("w:sdt", "content control"))


class DocxError(ValueError):
    """The file is not a DOCX this module can handle, or an edit is unsafe."""


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


MAX_DOCUMENT_BYTES = 50 * 1024 * 1024     # uncompressed document.xml; a larger one is refused (decompression bomb)
# v0.12 (D5): the whole package is bounded too. A Word package is copied part by part into the new file, so
# a part that expands without limit would be read into memory; these bounds are far above real documents.
MAX_PACKAGE_BYTES = 500 * 1024 * 1024    # sum of the declared uncompressed sizes
MAX_MEMBERS = 10_000
_CFB_MAGIC = bytes.fromhex("d0cf11e0a1b11ae1")   # OLE container: legacy .doc or a password-protected .docx
# Parts whose text the extraction does not read (listed with counts, never with their text).
_TEXT_PARTS = re.compile(r"^word/(?:header\d*|footer\d*|footnotes|endnotes|comments|glossary/document)\.xml$")
_BODY_ELEMENTS = (("tables", r"<w:tbl[\s>]"), ("images", r"<w:drawing[\s>]|<w:pict[\s>]"),
                  ("equations", r"<m:oMath[\s>]"), ("text_boxes", r"<w:txbxContent[\s>]"),
                  ("tracked_insertions", r"<w:ins[\s>]"), ("tracked_deletions", r"<w:del[\s>]"),
                  ("tracked_moves", r"<w:moveFrom[\s>]|<w:moveTo[\s>]"),
                  ("comment_anchors", r"<w:commentReference[\s/>]"),
                  ("fields", r"<w:fldSimple[\s>]|w:fldCharType=\"begin\""),
                  ("note_references", r"<w:footnoteReference[\s/>]|<w:endnoteReference[\s/>]"),
                  ("hyperlinks", r"<w:hyperlink[\s>]"), ("content_controls", r"<w:sdt[\s>]"),
                  ("sections", r"<w:sectPr[\s>]"))


# Integral round, DOCX audit (second pass): what a part *is* comes from its declared content type, not its
# name (OOXML part names are free); the name is used only when no type is declared for the part.
_TEXT_KINDS = (("wordprocessingml.header+xml", "header"), ("wordprocessingml.footer+xml", "footer"),
               ("wordprocessingml.footnotes+xml", "footnote"), ("wordprocessingml.endnotes+xml", "endnote"),
               ("wordprocessingml.comments+xml", "comment"), ("wordprocessingml.document.glossary+xml", "glossary"))
_NAMESPACES = {"http://schemas.openxmlformats.org/wordprocessingml/2006/main": "transitional",
               "http://purl.oclc.org/ooxml/wordprocessingml/main": "strict"}
# a text node under any prefix (w:t, a:t, m:t, or none); w:delText and w:instrText are other names
_ANY_TEXT = re.compile(r"<(?:([\w.-]+):)?t(?:\s[^>]*)?>([^<]*)</(?:[\w.-]+:)?t>")
_METADATA = ("docProps/", "customXml/")


def _decode(data: bytes) -> str | None:
    """An XML part's text by its byte-order mark or its declared encoding (UTF-8 or UTF-16); ``None`` when it
    cannot be decoded, so the part is reported unread instead of read as replacement characters."""
    for bom, codec in ((b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16")):
        if data.startswith(bom):
            break
    else:
        declared = re.match(rb"<\?xml[^>]*encoding=[\"']([\w-]+)", data[:200])
        codec = declared.group(1).decode().lower() if declared else "utf-8"
        if codec not in ("utf-8", "utf8", "utf-16", "utf16"):
            return None
    try:
        return data.decode(codec)
    except UnicodeDecodeError:
        return None


def _content_types(z: zipfile.ZipFile) -> dict[str, str]:
    """Part name -> declared content type (the package's ``Override`` entries)."""
    if "[Content_Types].xml" not in z.namelist():
        return {}
    xml = _decode(z.read("[Content_Types].xml")) or ""
    return {m.group(1).lstrip("/"): m.group(2)
            for m in re.finditer(r'<Override\s+PartName="([^"]+)"\s+ContentType="([^"]+)"', xml)}


def _text_kind(name: str, types: dict[str, str]) -> str | None:
    """header, footer, footnote, endnote, comment or glossary, or ``None`` for any other part."""
    declared = types.get(name)
    if declared:
        return next((kind for suffix, kind in _TEXT_KINDS if declared.endswith(suffix)), None)
    if _TEXT_PARTS.match(name):
        stem = name.removeprefix("word/").removesuffix(".xml")
        return next(k for prefix, k in _PART_KIND if stem.startswith(prefix))
    return None


def _conformance(xml: str, name: str) -> str:
    """The body's WordprocessingML namespace must be bound to the ``w`` prefix (every reader here matches
    ``w:`` names); another prefix or the default namespace would read as an empty document, so it is refused."""
    root = re.search(r"<(?!\?|!)([\w.-]+:)?document[\s>]", xml)
    declared = {m.group(2): m.group(1) or "" for m in re.finditer(r'xmlns(?::([\w.-]+))?="([^"]+)"', xml[:8192])}
    found = {uri: declared[uri] for uri in _NAMESPACES if uri in declared}
    prefix = (root.group(1) or "").rstrip(":") if root else None
    if not found or prefix != "w" or "w" not in found.values():
        bound = next(iter(found.values()), None) if found else None
        raise DocxError(f"{name}: WordprocessingML is bound to the prefix {bound!r} (only 'w' is read); nothing "
                        "was read. Open and save the file in Word or LibreOffice, which write the 'w' prefix")
    return next(_NAMESPACES[uri] for uri, pre in found.items() if pre == "w")


def _damaged(name: str, detail: object) -> DocxError:
    return DocxError(f"{name}: o arquivo está danificado ou incompleto ({detail}); peça outra cópia, ou abra no Word e salve de novo. Nada foi lido")


class _Package(zipfile.ZipFile):
    """v0.109: a part that cannot be taken out of the package is a damaged file, and not one more kind of technical error."""

    def read(self, name, pwd=None):
        try:
            return super().read(name, pwd)
        except (zipfile.BadZipFile, zlib.error, EOFError, NotImplementedError) as error:
            raise _damaged(Path(str(self.filename)).name, f"{getattr(name, 'filename', name)}: {type(error).__name__}") from None


def _broken(xml: str) -> str | None:
    """Where the XML of a part breaks. Word does not open such a file, and what is read of it would be a part with no notice."""
    try:
        expat.ParserCreate().Parse(xml.encode("utf-8", "surrogatepass"), True)
    except expat.ExpatError as error:
        return str(error)
    return None


def _open_package(path: Path) -> zipfile.ZipFile:
    """The package, opened only after the container and its member list are known to be safe (v0.12 D5)."""
    with open(path, "rb") as fh:
        head = fh.read(8)
    if head == _CFB_MAGIC:
        raise DocxError(files.told(path))
    try:
        z = _Package(path)
    except (zipfile.BadZipFile, NotImplementedError, ValueError) as error:
        other = files.told(path)
        raise (DocxError(other) if other else _damaged(path.name, error)) from None
    infos = z.infolist()
    problem = None
    if len(infos) > MAX_MEMBERS:
        problem = f"{len(infos)} parts (limit {MAX_MEMBERS})"
    elif sum(i.file_size for i in infos) > MAX_PACKAGE_BYTES:
        problem = f"more than {MAX_PACKAGE_BYTES} bytes uncompressed (decompression bomb?)"
    else:
        bad = [i.filename for i in infos
               if i.filename.startswith(("/", "\\")) or ".." in re.split(r"[/\\]", i.filename)
               or re.match(r"^[A-Za-z]:", i.filename)]
        if bad:
            problem = f"{len(bad)} unsafe part name(s) (absolute or '..')"
    if problem:
        z.close()
        raise DocxError(f"{path.name}: {problem}; refused, nothing was read")
    return z


def _read_document(path: Path) -> tuple[str, list[str]]:
    with _open_package(path) as z:
        names = z.namelist()
        if DOCUMENT not in names:
            raise _damaged(path.name, f"no {DOCUMENT}") if any(n.startswith("word/") for n in names) else DocxError(files.told(path) or f"{path.name}: no {DOCUMENT} (not a Word document)")
        if "[Content_Types].xml" not in names:
            raise _damaged(path.name, "no [Content_Types].xml")
        if z.getinfo(DOCUMENT).file_size > MAX_DOCUMENT_BYTES:
            raise DocxError(f"{path.name}: {DOCUMENT} larger than {MAX_DOCUMENT_BYTES} bytes uncompressed")
        try:
            xml = z.read(DOCUMENT).decode("utf-8")
        except UnicodeDecodeError:
            raise _damaged(path.name, f"{DOCUMENT} is not UTF-8") from None
    # A Word document never declares a DTD; one here is the entity-expansion vector, refused before any parse.
    if re.search(r"<!DOCTYPE|<!ENTITY", xml[:4096] + xml[-4096:], re.I) or "<!ENTITY" in xml:
        raise DocxError(f"{path.name}: {DOCUMENT} declares a DTD or entities (refused)")
    broken = _broken(xml)
    if broken:
        raise _damaged(path.name, f"{DOCUMENT}: {broken}")
    _conformance(xml, path.name)
    return xml, names


def _paragraphs_with_text(xml: str) -> int:
    return sum(1 for p in re.findall(r"<w:p[\s>].*?</w:p>", xml, re.S)
               if any((t.group(1) or "").strip() for t in _TEXT.finditer(p)))


def _package_report(path: Path, xml: str) -> tuple[dict, dict]:
    """Coverage (what the extraction read and did not) and risks of the package. Counts only: the text of
    the parts that are not read is never copied into the report (v0.12 D4/D5)."""
    parts, rels_external, content_types, not_read, metadata = [], 0, "", [], []
    with _open_package(path) as z:
        names = z.namelist()
        types = _content_types(z)
        for name in sorted(names):
            if name.endswith(".rels"):
                rels_external += len(re.findall(r'TargetMode="External"', z.read(name).decode("utf-8", "replace")))
                continue
            if not name.endswith(".xml") or name in (DOCUMENT, "[Content_Types].xml"):
                continue
            kind = _text_kind(name, types)
            text = _decode(z.read(name)) if z.getinfo(name).file_size <= MAX_DOCUMENT_BYTES else None
            if text is None:
                if kind or not name.startswith(_METADATA):
                    parts.append({"part": name, "read": False, "kind": kind or "other", "paragraphs_with_text": None})
                    not_read.append(f"{name}: not decoded (not UTF-8/UTF-16, or too large); its text was not read")
                continue
            if kind:
                parts.append({"part": name, "read": False, "kind": kind,
                              "paragraphs_with_text": _paragraphs_with_text(text)})
                continue
            nodes = sum(1 for m in _ANY_TEXT.finditer(text) if m.group(2).strip())
            if nodes and name.startswith(_METADATA):
                metadata.append(name)
            elif nodes:
                # charts, SmartArt diagrams and any part this module does not know: text it does not read
                parts.append({"part": name, "read": False, "kind": "other", "text_nodes": nodes})
                not_read.append(f"{name}: {nodes} text node(s) in a part the extraction does not read "
                                "(chart, diagram or other)")
        if "[Content_Types].xml" in names:
            content_types = z.read("[Content_Types].xml").decode("utf-8", "replace")
    body = {label: len(re.findall(pattern, xml)) for label, pattern in _BODY_ELEMENTS}
    parts.insert(0, {"part": DOCUMENT, "read": True, "paragraphs_with_text": _paragraphs_with_text(xml)})
    not_read = [f"{p['part']}: {p['paragraphs_with_text']} paragraph(s) with text not read (listed, not extracted)"
                for p in parts if not p["read"] and p.get("paragraphs_with_text")] + not_read
    drawn = sum(1 for m in _ANY_TEXT.finditer(xml) if m.group(1) not in ("w", "m") and m.group(2).strip())
    drawn += len(re.findall(r'<v:textpath\b[^>]*\bstring="[^"]*\S', xml))
    if drawn:
        not_read.append(f"{DOCUMENT}: {drawn} text node(s) in drawing elements (shapes, WordArt) not extracted")
    if body["text_boxes"]:
        not_read.append("text boxes: their text only appears inside a protected paragraph")
    if body["tracked_deletions"] or body["tracked_moves"]:
        not_read.append("tracked changes: deleted text is not in the extracted text; inserted text reads as if "
                        "accepted (nothing is accepted or rejected)")
    if body["images"] or body["equations"]:
        not_read.append("images and equations: visual content, alt text and math are not interpreted")
    coverage = {"parts": parts, "body": body,
                "text_complete": not any(p for p in not_read if not p.startswith("images")),
                "visual_complete": not (body["images"] or body["equations"]),
                "conformance": _conformance(xml, path.name),
                "not_read": not_read, **({"metadata_parts_with_text": metadata} if metadata else {})}
    risks = {"macros": any(n.lower().endswith("vbaproject.bin") for n in names) or "macroEnabled" in content_types,
             "digital_signature": any(n.startswith("_xmlsignatures/") for n in names),
             "external_relationships": rels_external,
             "embedded_objects": sum(n.startswith("word/embeddings/") for n in names),
             "activex": any(n.startswith("word/activeX/") for n in names),
             "policy": "nothing in the package is executed, fetched or updated; macros and embedded objects are "
                       "copied byte for byte; a signed document is not edited (the edit would invalidate it)"}
    return coverage, risks


def _paragraph_spans(xml: str) -> list[dict]:
    """Outermost ``w:p`` elements with their offsets, nesting context and inner XML."""
    spans, stack = [], []          # stack of (tag, start)
    for m in _TAG.finditer(xml):
        closing, tag, _, selfclosing = m.group(1), m.group(2), m.group(3), m.group(4)
        if tag not in ("w:p", "w:tbl", "w:tc", "w:txbxContent", "w:sdt"):
            continue
        if selfclosing:
            if tag == "w:p" and not any(t == "w:p" for t, _ in stack):
                spans.append({"start": m.start(), "end": m.end(), "in_table": any(t == "w:tbl" for t, _ in stack),
                              "nested": False, "restored": _data_bound(xml, stack)})
            continue
        if not closing:
            stack.append((tag, m.start()))
            continue
        while stack and stack[-1][0] != tag:
            stack.pop()
        if not stack:
            continue
        _, start = stack.pop()
        if tag == "w:p" and not any(t == "w:p" for t, _ in stack):
            inner = xml[start:m.end()]
            spans.append({"start": start, "end": m.end(), "in_table": any(t == "w:tbl" for t, _ in stack),
                          "nested": inner.count("<w:p ") + inner.count("<w:p>") > 1,
                          "restored": _data_bound(xml, stack)})
    inside = _long_fields(xml)
    for s in spans:
        if any(a < s["start"] < b for a, b in inside):
            s["restored"] = "text made by a field"
    return sorted(spans, key=lambda s: s["start"])


def _long_fields(xml: str) -> list[tuple[int, int]]:
    """Where each outermost field begins and ends. A table of contents or the reference list of Zotero is one field over many paragraphs, and those in the
    middle carry no mark of it: Word or the reference manager writes them again, and a correction there would be lost (v0.99)."""
    out, open_at = [], []
    for m in re.finditer(r'<w:fldChar\b[^>]*?w:fldCharType="(begin|end)"', xml):
        if m[1] == "begin":
            open_at.append(m.start())
        elif open_at:
            out.append((open_at.pop(), m.start()))
    return out


def _data_bound(xml: str, stack: list) -> str:
    """Why, when inside a content control whose properties bind it to custom XML (``w:dataBinding``): Word can restore
    the bound value when the file opens, so an edit there could be silently undone (integral round, DOCX audit)."""
    for tag, start in stack:
        if tag == "w:sdt":
            props = re.match(r"<w:sdt(?:\s[^>]*)?>\s*<w:sdtPr>(.*?)</w:sdtPr>", xml[start:start + 20000], re.S)
            if props and "<w:dataBinding" in props.group(1):
                return "data-bound content control"
    return ""


def _analyse(xml_p: str) -> dict:
    body = "" if re.fullmatch(r"<w:p(?:\s[^>]*)?/>", xml_p.strip()) else \
        re.sub(r"^<w:p(?:\s[^>]*)?>|</w:p>$", "", xml_p, flags=re.S)
    p_pr = re.match(r"\s*(<w:pPr>.*?</w:pPr>|<w:pPr/>)", body, re.S)
    p_pr_xml = p_pr.group(1) if p_pr else ""
    style = re.search(r'<w:pStyle w:val="([^"]*)"', p_pr_xml)
    numbered = "<w:numPr>" in p_pr_xml
    # the tag name must end there: "<w:ins" is not "<w:instrText"
    reasons = sorted({label for tag, label in _PROTECTING if re.search(rf"<{tag}[\s/>]", body)})
    specific = bool(reasons)
    rest = body[p_pr.end():] if p_pr else body
    runs = list(_RUN.finditer(rest))
    leftover = _RUN.sub("", rest)
    leftover = re.sub(r"<w:proofErr[^>]*/>", "", leftover).strip()
    if leftover:
        reasons.append("unknown content")
    text_parts, formats = [], set()
    for r in runs:
        inner = r.group(1)
        if not _RUN_TEXT_ONLY.match(inner):
            reasons.append("non-text run")
        rpr = _RPR.search(inner)
        formats.add(rpr.group(0) if rpr else "")
        for t in _TEXT.finditer(inner):
            text_parts.append(unescape(t.group(1) or "", {"&quot;": '"', "&apos;": "'"}))
    if len(formats) > 1:
        reasons.append("mixed formatting")
    if specific:      # a named reason already explains the generic ones
        reasons = [r for r in reasons if r not in ("unknown content", "non-text run")]
    text = "".join(text_parts)
    if not text.strip():
        reasons.append("no text")
    return {"text": text, "style": style.group(1) if style else None, "numbered": numbered,
            "reasons": sorted(set(reasons)), "p_pr": p_pr_xml,
            "first_rpr": next(iter(sorted(formats))) if len(formats) == 1 else ""}


_PART_KIND = (("header", "header"), ("footer", "footer"), ("footnotes", "footnote"), ("endnotes", "endnote"),
              ("comments", "comment"), ("glossary/document", "glossary"))


def _other_parts(path: Path) -> tuple[list[dict], dict[str, str]]:
    """Integral round (CP3): the text of headers, footers, notes, comments and building blocks, one read-only
    element per paragraph with text. Only ``w:t`` text is taken (no author, date or id of a comment); a part
    that declares a DTD or is too large is not parsed and is returned with the reason."""
    elements, refused = [], {}
    with _open_package(path) as z:
        types, notes = _content_types(z), _notes(z)
        for name in sorted(n for n in z.namelist() if n.endswith(".xml") and _text_kind(n, types)):
            if z.getinfo(name).file_size > MAX_DOCUMENT_BYTES:
                refused[name] = f"larger than {MAX_DOCUMENT_BYTES} bytes uncompressed (not parsed)"
                continue
            xml = _decode(z.read(name))
            if xml is None:
                refused[name] = "not decoded (not UTF-8/UTF-16); its text was not read"
                continue
            if re.search(r"<!DOCTYPE|<!ENTITY", xml, re.I):
                refused[name] = "declares a DTD or entities (refused, not parsed)"
                continue
            if _broken(xml.lstrip("\ufeff").split("?>", 1)[-1]):
                refused[name] = "damaged: its text was not read"
                continue
            stem = name.removeprefix("word/").removesuffix(".xml")
            kind = _text_kind(name, types)
            if name in notes:
                for pid, span in _note_spans(name, xml).items():
                    xml_p = xml[span["start"]:span["end"]]
                    info = _analyse(xml_p)
                    elements.append({"id": pid, "part": name, "kind": kind, "text": info["text"], **_what_may_change(xml_p, info, span)})
                continue
            texts = [unescape("".join(t.group(1) or "" for t in _TEXT.finditer(xml_p)), {"&quot;": '"', "&apos;": "'"})
                     for xml_p in re.findall(r"<w:p[\s>].*?</w:p>", xml, re.S)]
            for n, text in enumerate(t for t in texts if t.strip()):
                elements.append({"id": f"{stem}:p{n}", "part": name, "kind": kind, "text": text, "editable": False,
                                 "protected_reasons": ["outside the body: read only"]})
    return elements, refused


def _hidden_elsewhere(z: zipfile.ZipFile, styles: str) -> list[dict]:
    """v0.108: the hidden text of notes, headers and footers. White letters in a header that also has a drawing may be over it, and are not said."""
    out, notes, types = [], _notes(z), _content_types(z)
    for part, xml in notes.items():
        out += hidden.in_word(xml, _note_spans(part, xml), styles)
    for part in sorted(n for n in z.namelist() if n.endswith(".xml") and _text_kind(n, types) in ("header", "footer") and z.getinfo(n).file_size <= MAX_DOCUMENT_BYTES):
        xml = _decode(z.read(part)) or ""
        if not re.search(r"<!DOCTYPE|<!ENTITY", xml, re.I):
            with_text = [s for s in _paragraph_spans(xml) if "<w:t" in xml[s["start"]:s["end"]]]
            drawn = re.search(r"<w:(?:drawing|pict)\b", xml)
            out += [h for h in hidden.in_word(xml, {f"{_stem(part)}:p{n}": s for n, s in enumerate(with_text)}, styles) if not (drawn and h["why"] == "branca")]
    return out


def _read_other_parts(coverage: dict, refused: dict[str, str]) -> dict:
    """Coverage after ``_other_parts``: the parts it read are read (read only); a refused part stays unread,
    with its reason. The other limits (tracked deletions, text boxes, visual content) are unchanged."""
    readable = {p["part"] for p in coverage["parts"]
                if p["part"] != DOCUMENT and p.get("kind") not in (None, "other") and p["part"] not in refused}
    parts = [dict(p, read=True, read_only=p.get("kind") not in _NOTES) if p["part"] in readable else p for p in coverage["parts"]]
    kept = [n for n in coverage["not_read"] if n.split(": ", 1)[0] not in readable | set(refused)]
    not_read = [f"{name}: {why}" for name, why in sorted(refused.items())] + kept
    return dict(coverage, parts=parts, not_read=not_read,
                text_complete=not any(n for n in not_read if not n.startswith("images")))


def extract(path: str | Path, other_parts: bool = False) -> dict:
    """The intermediate representation of a DOCX (no file is written). ``other_parts`` adds the read-only text
    of headers, footers, notes and comments (``other_parts``) and counts those parts as read."""
    path = Path(path)
    raw = path.read_bytes()
    xml, names = _read_document(path)
    elements, spans = [], _paragraph_spans(xml)
    with _open_package(path) as z:
        styles = _decode(z.read("word/styles.xml")) or "" if "word/styles.xml" in names and z.getinfo("word/styles.xml").file_size <= MAX_DOCUMENT_BYTES else ""
        unseen = hidden.in_word(xml, {f"p{n}": s for n, s in enumerate(spans)}, styles)
        unseen += _hidden_elsewhere(z, styles) if other_parts else []
    for n, span in enumerate(spans):
        xml_p = xml[span["start"]:span["end"]]
        info = _analyse(xml_p)
        kind = ("table_cell" if span["in_table"] else
                "heading" if info["style"] and _HEADING.match(info["style"]) else
                "list_item" if info["numbered"] else "paragraph")
        elements.append({"id": f"p{n}", "type": kind, "style": info["style"], "text": info["text"], **_what_may_change(xml_p, info, span),
                         "sha256": _sha(xml_p)})
    coverage, risks = _package_report(path, xml)
    extra = {}
    if other_parts:
        read_only, refused = _other_parts(path)
        coverage = _read_other_parts(coverage, refused)
        extra = {"other_parts": read_only}
    return {"kind": "voznativa.document_ir", "schema_version": SCHEMA_VERSION,
            "coverage": coverage, "risks": risks, **extra, **({"hidden": unseen, "hidden_warning": hidden.told(unseen)} if unseen else {}),
            "source": {"format": "docx", "file": path.name, "sha256": hashlib.sha256(raw).hexdigest()},
            "parts": sorted(names), "edited_part": DOCUMENT,
            "untouched_parts": sorted(n for n in names if n != DOCUMENT),
            "elements": elements,
            "summary": {"paragraphs": len(elements), "editable": sum(e["editable"] for e in elements),
                        "in_place": sum(e.get("in_place", False) for e in elements),
                        "protected": sum(not e["editable"] for e in elements)}}


def _what_may_change(xml_p: str, info: dict, span: dict) -> dict:
    reasons = list(info["reasons"])
    if span["nested"]:
        reasons.append("nested paragraphs")
    if span["restored"]:
        reasons.append(span["restored"])
    found = _open_pieces(xml_p, info, span) if reasons else None
    return {"editable": not reasons, "protected_reasons": sorted(set(reasons)),
            **({"in_place": True, "fixed": docx_inplace.fixed_text(found)} if found else {})}


# v0.101: the text of a note is corrected as the text of the body is, with the same proof. Headers, footers, comments and building blocks stay read only.
_NOTES = ("footnote", "endnote")


def _notes(z: zipfile.ZipFile) -> dict[str, str]:
    """The parts that hold notes and can be written: UTF-8, of a fair size, with no DTD."""
    types, out = _content_types(z), {}
    for name in sorted(n for n in z.namelist() if n.endswith(".xml") and _text_kind(n, types) in _NOTES):
        if z.getinfo(name).file_size <= MAX_DOCUMENT_BYTES:
            try:
                xml = z.read(name).decode("utf-8")
            except UnicodeDecodeError:
                continue
            if not re.search(r"<!DOCTYPE|<!ENTITY", xml, re.I) and not _broken(xml):
                out[name] = xml
    return out


def _stem(part: str) -> str:
    return part.removeprefix("word/").removesuffix(".xml")


def _note_spans(part: str, xml: str) -> dict[str, dict]:
    """id -> place of each paragraph with text of a part of notes; the ids are those of ``extract(other_parts=True)``."""
    with_text = [s for s in _paragraph_spans(xml) if "".join(t.group(1) or "" for t in _TEXT.finditer(xml[s["start"]:s["end"]])).strip()]
    return {f"{_stem(part)}:p{n}": s for n, s in enumerate(with_text)}


def _open_pieces(xml_p: str, info: dict, span: dict) -> list[dict] | None:
    """The pieces of a protected paragraph that takes a correction in place, or ``None``."""
    if span["nested"] or span["restored"] or not info["text"].strip():
        return None
    found = docx_inplace.pieces(xml_p)
    ok = found and "".join(p["text"] for p in found) == info["text"] and any(p["open"] and p["text"].strip() for p in found)
    return found if ok else None


def _new_paragraph(xml_p: str, info: dict, text: str) -> str:
    try:                                   # v0.101: only the letters that changed, as in a paragraph with formatting; runs side by side stay as they were
        return docx_inplace.edit(xml_p, text)
    except docx_inplace.InPlaceError:
        pass
    open_tag = _PARAGRAPH_OPEN.match(xml_p).group(0)
    attr = ' xml:space="preserve"' if text != text.strip() or "  " in text else ""
    run = f"<w:r>{info['first_rpr']}<w:t{attr}>{escape(text)}</w:t></w:r>"
    return f"{open_tag}{info['p_pr']}{run}</w:p>"


def _whole(pid: str, asked, text: str) -> str:
    """v0.104: an edit is the whole new text of the paragraph, or a list of ``[old, new]``: a few words as they are, and what goes in their place."""
    if not isinstance(asked, list):
        return asked
    spans = []
    for pair in asked:
        if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) for x in pair) and pair[0]):
            raise DocxError(f"{pid}: each change is a pair, [\"as it is\", \"as it should be\"]")
        old, new = pair
        found = [i for i in range(len(text)) if text.startswith(old, i)]
        if len(found) != 1:
            raise DocxError(f"{pid}: '{old[:60]}' is there {len(found)} times" + (": give a few more words around it" if found else "; copy the words as they are in the text"))
        spans.append((found[0], found[0] + len(old), new))
    spans.sort()
    for (_, end, _), (start, _, _) in zip(spans, spans[1:]):
        if start < end:
            raise DocxError(f"{pid}: two changes take the same words ('{text[start:end][:60]}'): make them one")
    for start, end, new in reversed(spans):
        text = text[:start] + new + text[end:]
    return text


def apply(source: str | Path, edits: dict, output: str | Path, overwrite: bool = False, track: str | None = None,
          comments: dict | None = None, author: str = "VozNativa") -> dict:
    """Write ``output``: ``source`` with the text of the listed editable
    paragraphs replaced. ``edits`` maps element id -> new text, or a list of ``[old, new]`` (v0.104). Refuses to
    write over the source, over an existing file (unless ``overwrite``), to
    edit a protected paragraph, or to put a line break inside a paragraph.
    ``track`` (v0.102) is the name of who makes the changes: they are written as tracked changes, to accept or refuse in Word.
    ``comments`` (v0.106) are put over words of the corrected text, in the name of ``author`` (``docx_comments``)."""
    for what, example in ((edits, '{"p3": [["as it is", "as it should be"]]}'), (comments or {}, '{"p3": [["the words as they are", "the comment"]]}')):
        if not isinstance(what, dict):
            raise DocxError(f"the list goes by paragraph, {example}, and not as {type(what).__name__}")
    comments = {pid: asked for pid, asked in (comments or {}).items() if asked != []}
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output:
        raise DocxError("the output must be a new file; the original is never written")
    files.place_for(output, ".docx")
    if output.exists() and not overwrite:
        raise DocxError(f"{output.name} already exists")
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    xml, names = _read_document(source)
    if any(n.startswith("_xmlsignatures/") for n in names):
        raise DocxError(f"{source.name} carries a digital signature: any edit invalidates it, so no copy is "
                        "written. Ask for a review report instead, or remove the signature in Word first")
    texts = {DOCUMENT: xml}
    if any(isinstance(pid, str) and ":" in pid for pid in edits):
        with _open_package(source) as z:
            texts.update(_notes(z))
    by_id = _places(texts)
    stamp = _stamp(track, texts) if track else None
    replaced: list[tuple[str, int, int, str, str]] = []
    dropped: dict[str, list[str]] = {}
    planned: dict[str, str] = {}
    for pid, asked in edits.items():
        if pid not in by_id:
            raise DocxError(f"unknown element {pid}" + (": headers, footers and comments are read only" if ":" in str(pid) else ""))
        part, span = by_id[pid]
        xml_p = texts[part][span["start"]:span["end"]]
        info = _analyse(xml_p)
        text = planned[pid] = _whole(pid, asked, info["text"])
        if not isinstance(text, str) or not text.strip() or "\n" in text or "\r" in text:
            raise DocxError(f"{pid}: the new text must be one non-empty line (a paragraph)")
        if info["reasons"] and _open_pieces(xml_p, info, span):
            if text != info["text"]:
                try:
                    lost: list[str] = []
                    new = docx_inplace.track(xml_p, text, stamp, lost) if stamp else docx_inplace.edit(xml_p, text, lost)
                    replaced.append((part, span["start"], span["end"], new, pid))
                    if lost:
                        dropped[pid] = lost
                except docx_inplace.InPlaceError as error:
                    raise DocxError(f"{pid}: {error}") from None
            continue
        if info["reasons"] or span["nested"] or span["restored"]:
            why = info["reasons"] or (["nested paragraphs"] if span["nested"] else [span["restored"]])
            raise DocxError(f"{pid} is protected ({', '.join(why)})")
        if text != info["text"]:
            try:
                new = docx_inplace.track(xml_p, text, stamp) if stamp else _new_paragraph(xml_p, info, text)
            except docx_inplace.InPlaceError as error:
                raise DocxError(f"{pid}: {error}") from None
            replaced.append((part, span["start"], span["end"], new, pid))
    written = {DOCUMENT: xml}
    for part, start, end, new, _ in sorted(replaced, reverse=True):
        before = written.get(part, texts[part])
        written[part] = before[:start] + new + before[end:]
    for part, new_xml in written.items():
        try:
            ElementTree.fromstring(new_xml.encode("utf-8"))
        except ElementTree.ParseError as error:      # a control character in the new text
            raise DocxError(f"the edited {part.removeprefix('word/')} is not well-formed: {error}") from None
    edited = sorted(pid for *_, pid in replaced)
    # v0.12 (D2/D3): the copy is written to a partial file next to the output, re-read from disk and checked
    # (parts, protected paragraphs, formatting, and the text of each edit) before it gets its final name. Any
    # failure removes the partial file: an unverified or half-written copy is never delivered.
    fd, tmp_name = tempfile.mkstemp(prefix=f".{output.stem}-", suffix=".partial", dir=output.parent)
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with _open_package(source) as zin, zipfile.ZipFile(tmp, "w") as zout:
            for item in zin.infolist():
                data = written[item.filename].encode("utf-8") if item.filename in written else zin.read(item.filename)
                zout.writestr(item, data, compress_type=item.compress_type)
        commented = _comment(tmp, comments, author) if comments else 0
        verified = check(source, tmp, allowed=edited)
        fresh = extract(tmp, other_parts=len(texts) > 1)
        read_back = {e["id"]: e["text"] for e in (*fresh["elements"], *fresh.get("other_parts", []))}
        mismatched = [pid for pid in edited if read_back.get(pid) != planned[pid]]
        if verified["status"] != "PASS" or mismatched:
            raise DocxError("the written copy does not read back as planned "
                            f"({'; '.join(verified['problems'] + [f'{p} text differs' for p in mismatched])}); "
                            "nothing was delivered")
        if hashlib.sha256(source.read_bytes()).hexdigest() != source_sha:
            raise DocxError(f"{source.name} changed while the copy was written; nothing was delivered")
        os.replace(tmp, output)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return {"output": output.name, "edited": edited,
            "unchanged_edits": sorted(set(edits) - set(edited)),
            **({"format_dropped": dropped} if dropped else {}), **({"comments": commented} if comments else {}),
            "source_sha256": source_sha, "output_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "verified": verified}


def _comment(path: Path, asked: dict, author: str) -> int:
    """Puts the comments in the copy that is being written. How many they are."""
    if not author.strip() or re.search(r"[\x00-\x1f]", author):
        raise DocxError("comments need the name of who makes them, in one line")
    xml, _ = _read_document(path)
    with _open_package(path) as z:
        items = [(i, z.read(i.filename)) for i in z.infolist()]
    parts = {i.filename: data for i, data in items}
    listed = parts.get(docx_comments.PART, b"").decode("utf-8", "replace")
    number = count(1 + max((int(n) for text in (xml, listed) for n in re.findall(r'\sw:id="(\d{1,9})"', text)), default=0))
    places, written, notes = _places({DOCUMENT: xml}), [], []
    try:
        for pid, wanted in asked.items():
            if pid not in places:
                raise DocxError(f"unknown element {pid}" + (": Word has no comments in notes, headers and footers; comment on the paragraph of the text that calls the note" if ":" in str(pid) else ""))
            span = places[pid][1]
            new, found = docx_comments.mark(pid, xml[span["start"]:span["end"]], wanted, lambda: next(number))
            written.append((span["start"], span["end"], new))
            notes += found
        for start, end, new in sorted(written, reverse=True):
            xml = xml[:start] + new + xml[end:]
        parts |= docx_comments.write(parts, sorted(notes), author, _conformance(xml, path.name)) | {DOCUMENT: xml.encode("utf-8")}
    except (docx_comments.CommentError, UnicodeDecodeError) as error:
        raise DocxError(str(error)) from None
    with zipfile.ZipFile(path, "w") as z:
        for item, _ in items:
            z.writestr(item, parts.pop(item.filename), compress_type=item.compress_type)
        for name, data in parts.items():
            z.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)
    return len(notes)


def _stamp(author: str, texts: dict[str, str]):
    """The attributes of each tracked change: a number no other mark of the file has, who and when."""
    if not author.strip() or re.search(r"[\x00-\x1f]", author):
        raise DocxError("tracked changes need the name of who makes them, in one line")
    numbers = count(1 + max((int(n) for xml in texts.values() for n in re.findall(r'\sw:id="(\d{1,9})"', xml)), default=0))
    who, when = quoteattr(author.strip()), datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return lambda: f'w:id="{next(numbers)}" w:author={who} w:date="{when}"'


def check(original: str | Path, candidate: str | Path, allowed: list[str] | None = None) -> dict:
    """Integrity of a rewritten copy against its original. ``allowed`` lists
    the element ids that were meant to change (default: any editable one)."""
    original, candidate = Path(original), Path(candidate)
    problems: list[str] = []
    changed: list[str] = []
    tracked: list[str] = []
    with _open_package(original) as a, _open_package(candidate) as b:
        names_a, names_b = sorted(a.namelist()), sorted(b.namelist())
        xml_a, xml_b = a.read(DOCUMENT).decode("utf-8"), b.read(DOCUMENT).decode("utf-8")
        new = docx_comments.numbers(xml_b) - docx_comments.numbers(xml_a)                    # v0.106: comments change nothing of the text
        gained: set[str] = set()
        if new:
            wrong, gained = docx_comments.problems(*({n: z.read(n) for n in (docx_comments.PART, docx_comments.TYPES, docx_comments.RELS) if n in z.namelist()} for z in (a, b)), xml_b, new)
            problems += wrong
            names_b = [n for n in names_b if n in names_a or n not in gained]
        if names_a != names_b:
            problems.append(f"parts differ: {sorted(set(names_a) ^ set(names_b))}")
        notes_a, notes_b = _notes(a), _notes(b)
        notes = []
        for name in sorted(set(names_a) & set(names_b)):
            if name != DOCUMENT and name not in gained and a.read(name) != b.read(name):
                if name in notes_a and name in notes_b:
                    notes.append(name)
                else:
                    problems.append(f"part changed: {name}")
    commented: list[str] = []
    gaps_equal = _compare_part(DOCUMENT, xml_a, xml_b, allowed, problems, changed, tracked, new, commented)
    for name in notes:
        gaps_equal = _compare_part(name, notes_a[name], notes_b[name], allowed, problems, changed, tracked) and gaps_equal
    return {"kind": "voznativa.docx_check", "schema_version": SCHEMA_VERSION, "status": "PASS" if not problems else "FAIL",
            "changed_paragraphs": changed, **({"tracked": tracked} if tracked else {}), **({"commented": commented, "comments": len(new)} if new else {}), "parts": len(names_a), "outside_paragraphs_identical": gaps_equal,
            "problems": problems,
            "note": "content compared part by part; the ZIP container itself is rewritten (timestamps, compression)"}


def _places(texts: dict[str, str]) -> dict[str, tuple[str, dict]]:
    """id -> the part and the place of each paragraph that may be asked for."""
    out = {f"p{n}": (DOCUMENT, s) for n, s in enumerate(_paragraph_spans(texts[DOCUMENT]))}
    for part, xml in texts.items():
        if part != DOCUMENT:
            out.update({pid: (part, s) for pid, s in _note_spans(part, xml).items()})
    return out


def _compare_part(part: str, xml_a: str, xml_b: str, allowed: list[str] | None, problems: list[str], changed: list[str], tracked: list[str],
                  new: set[str] | frozenset = frozenset(), commented: list[str] | None = None) -> bool:
    """Adds to ``problems`` what changed in one part and should not have, and to ``changed`` the paragraphs that did. Whether all outside the paragraphs is the same."""
    file = part.removeprefix("word/")
    for label, xml in (("original", xml_a), ("candidate", xml_b)):
        try:
            ElementTree.fromstring(xml.encode("utf-8"))
        except ElementTree.ParseError as error:
            problems.append(f"{label} {file} is not well-formed: {error}")
    spans_a, spans_b = _paragraph_spans(xml_a), _paragraph_spans(xml_b)
    if len(spans_a) != len(spans_b):
        problems.append(f"paragraph count {len(spans_a)} -> {len(spans_b)}" + ("" if part == DOCUMENT else f" in {file}"))
    ids = {} if part == DOCUMENT else {s["start"]: pid for pid, s in _note_spans(part, xml_a).items()}
    gaps_equal = True
    for n, (sa, sb) in enumerate(zip(spans_a, spans_b)):
        pa, pb = xml_a[sa["start"]:sa["end"]], xml_b[sb["start"]:sb["end"]]
        if pa == pb:
            continue
        pid = f"p{n}" if part == DOCUMENT else ids.get(sa["start"], f"{_stem(part)}, paragraph {n}")
        plain = docx_comments.without(pb, new) if new else pb
        cut = plain != pb                                       # the runs may be cut where a comment begins or ends
        if cut:
            commented.append(pid)
            pb = plain
            if docx_inplace.normal(pa) == docx_inplace.normal(pb):
                continue
        changed.append(pid)
        source_info = _analyse(pa)
        marked = docx_inplace.is_tracked(pb) and not docx_inplace.is_tracked(pa)
        if marked:                                              # v0.102: what the person gets by refusing all, and then by accepting all
            tracked.append(pid)
            if docx_inplace.normal(docx_inplace.refused(pb)) != docx_inplace.normal(pa):
                problems.append(f"{pid} refusing the tracked changes does not give the original back")
            pb = docx_inplace.accepted(pb)
        candidate_info = _analyse(pb)
        in_place = bool(source_info["reasons"] and _open_pieces(pa, source_info, sa))
        if (source_info["reasons"] or sa["nested"] or sa["restored"]) and not in_place:
            problems.append(f"{pid} was protected and changed")
        elif allowed is not None and pid not in allowed:
            problems.append(f"{pid} changed without being listed")
        elif in_place:
            if not _same_frame(pa, pb) if marked or cut else docx_inplace.skeleton(pa) != docx_inplace.skeleton(pb):
                problems.append(f"{pid} formatting, field, link or note changed")
        elif (candidate_info["reasons"] or sb["nested"]
              or _PARAGRAPH_OPEN.match(pa).group(0) != _PARAGRAPH_OPEN.match(pb).group(0)
              or any(source_info[key] != candidate_info[key] for key in ("p_pr", "first_rpr"))):
            problems.append(f"{pid} formatting or structure changed")
    # Everything between paragraphs (section properties, tables' grid and cell properties...) is identical.
    def gaps(xml, spans):
        out, cursor = [], 0
        for s in spans:
            out.append(xml[cursor:s["start"]])
            cursor = s["end"]
        return out + [xml[cursor:]]
    if len(spans_a) == len(spans_b) and gaps(xml_a, spans_a) != gaps(xml_b, spans_b):
        gaps_equal = False
        problems.append("XML outside the paragraphs changed" + ("" if part == DOCUMENT else f" in {file}"))
    return gaps_equal


def _same_frame(pa: str, pb: str) -> bool:
    """A paragraph whose runs were cut by tracked changes: the same tags in the same order, and no format that was not there."""
    a, b = docx_inplace.normal(pa), docx_inplace.normal(pb)
    return [x for x in a if x[0] == "tag"] == [x for x in b if x[0] == "tag"] and {x[1] for x in b if x[0] == "text"} <= {x[1] for x in a if x[0] == "text"}


def fitting(source: str | Path, edits: dict, track: bool = False) -> tuple[dict[str, str], list[dict]]:
    """The edits that can be written, and those that cannot, with the reason (v0.99). ``apply`` refuses the whole set for one
    that does not fit; a rewrite of a whole document keeps those paragraphs as they were and says which."""
    texts, fit, kept = {DOCUMENT: _read_document(Path(source))[0]}, {}, []
    with _open_package(Path(source)) as z:
        texts.update(_notes(z))
    places = _places(texts)
    for pid, asked in edits.items():
        part, span = places[pid]
        xml_p = texts[part][span["start"]:span["end"]]
        info = _analyse(xml_p)
        text = _whole(pid, asked, info["text"])
        try:
            if track and text != info["text"]:
                docx_inplace.track(xml_p, text, lambda: 'w:id="1"')
            elif info["reasons"] and _open_pieces(xml_p, info, span):
                docx_inplace.edit(xml_p, text)
            fit[pid] = text
        except docx_inplace.InPlaceError as error:
            kept.append({"id": pid, "reason": str(error)})
    return fit, kept


def to_text(ir: dict) -> tuple[str, list[str]]:
    """Text for the long-form engine: editable paragraphs and list items as blocks (v0.99: also those that take a correction in place),
    headings as '## ' lines for context (their changes are never applied). Returns
    the text and the element id of each block, in order."""
    blocks, ids = [], []
    for e in ir["elements"]:
        if e["type"] == "heading" and e["text"].strip():
            blocks.append("## " + " ".join(e["text"].split()))
            ids.append("#" + e["id"])
        elif (e["editable"] or e.get("in_place")) and e["type"] in ("paragraph", "list_item"):
            blocks.append(" ".join(e["text"].split()))
            ids.append(e["id"])
    return "\n\n".join(blocks) + "\n", ids


def from_text(ir: dict, ids: list[str], text: str) -> dict[str, str]:
    """Map a rewritten text back to element edits. The block count must match;
    headings are skipped. Raises ``DocxError`` when the structure changed."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    if len(blocks) != len(ids):
        raise DocxError(f"the rewrite has {len(blocks)} blocks, the document {len(ids)}: nothing is applied")
    original = {e["id"]: e["text"] for e in ir["elements"]}
    edits = {}
    for pid, block in zip(ids, blocks):
        if pid.startswith("#"):
            continue
        new = " ".join(block.split())
        if new != " ".join(original[pid].split()):
            edits[pid] = new
    return edits
