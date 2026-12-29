"""PDF with an honest scope: traceable extraction and annotated copies (v0.9 CP5, V09-GAP-13).

What this module does:

* **extract**: the text in paragraphs, each with its page. With the optional
  ``pypdfium2`` the place of the letters says what is a paragraph, and what is
  a table, a repeated header or footer, a page number or the line number of a
  manuscript (``pdf_layout``). With ``pypdf`` alone there are no places, and
  only repeated lines at the edge of the page are recognised. Words cut at the
  end of a line are joined, and guesses are reported; typographic ligatures
  (ﬁ, ﬂ, ﬀ) are normalised. Display equations, code and tables are
  **protected**: they are replaced in the text by a placeholder
  (``[[EQ-3-1]]``, ``[[CODE-5-2]]``, ``[[TAB-4-1]]``) and listed with their
  original text, so nothing downstream can edit them silently.
* **annotate**: a *new* PDF with one sticky note per page that has
  suggestions; the original is never written.

What it does not do (reported in docs/releases/v0.9/DOCUMENTS.md): map
suggestions to word boxes, highlight words, rewrite or re-typeset the PDF,
read scanned pages (no OCR), recover reading order of multi-column layouts
reliably, or recognise inline math inside a sentence.
"""
from __future__ import annotations

import hashlib
import logging
import os
import re
import tempfile
import unicodedata
from collections import Counter
from pathlib import Path

from . import files, hidden, oldspelling, pdf_layout

SCHEMA_VERSION = 1
LIGATURES = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"}
_MATH = re.compile(r"[=+−∑∫√∂∆∇≤≥≈≠±×÷∞∈∉⊂⊆∀∃λμσπθαβγΣΠΩ^_]")
_CLAUSE = re.compile(r"[a-zà-ú]{3,}\s+(?:d[eoa]s?|e|em|n[oa]s?|com|por|para|que)\s+[a-zà-ú]{3,}")
# Code: a line ending in a brace, a short line with "=" or a call that ends in a semicolon, a keyword at the start followed by code
# punctuation, or operators prose does not use. "(SILVA, 2020)" is not code, nor is the item of a list that ends in a semicolon (v0.55).
_CODE = re.compile(r"(?:[{}]\s*$|^(?=\s*(?:\S+\s+){0,7}\S+$)(?=.*(?:[\w\])]\s*=\s*\S|\w\([^\s()]*\)\s*;)).*;\s*$|^\s*(?:def|class|return|import|#include|//|/\*|void|int|float|double|"
                   r"public|private|static)\b.*[(){};=]|==|!=|->|::|\+\+|\w\[\w*\]\s*=)")


_TAGS = {"equation": "EQ", "code": "CODE", "table": "TAB"}
_ENCLITICS = frozenset("se me te nos vos lhe lhes o a os as lo la los las no na nas".split())
_HYPHEN_PREFIXES = frozenset("pós pré pró ex vice recém além aquém não sem bem mal".split())


class PdfUnavailable(RuntimeError):
    """No PDF reader is installed."""


class PdfLocked(ValueError):
    """The file asks for a password."""


def _pypdf():
    try:
        import pypdf
    except ImportError as error:
        raise PdfUnavailable("PDF support needs the optional dependencies: python -m pip install pypdfium2 pypdf") \
            from error
    logging.getLogger("pypdf").addHandler(logging.NullHandler())        # its remarks on a damaged file, in English, went to the screen before ours
    return pypdf


def _line_kind(line: str) -> str:
    stripped = line.strip()
    if not stripped:
        return "blank"
    letters = sum(c.isalpha() for c in stripped)
    symbols = len(_MATH.findall(stripped))
    prose = len(re.findall(r"(?<![^\W_])[a-zà-ú]{3,}(?![^\W_])", stripped))    # v0.55: "p=0,02) e de torção (2,4±0,4 vs. 2,8±0,8" is a sentence
    if symbols >= 2 and (symbols >= 4 or letters <= 2 * symbols) and len(stripped.split()) <= 14 and prose < 3 and not _CLAUSE.search(stripped):
        return "equation"
    if _CODE.search(stripped) and not re.search(r"[.!?]\s*$", stripped):
        return "code"
    return "text"


def normalise(text: str) -> str:
    for lig, plain in LIGATURES.items():
        text = text.replace(lig, plain)
    return unicodedata.normalize("NFC", text)


def extract(path: str | Path) -> dict:
    """Intermediate representation of a PDF (no file is written)."""
    reader = "pypdfium2" if pdf_layout.available() else _pypdf().__name__
    path = Path(path)
    raw = path.read_bytes()
    try:
        if reader == "pypdfium2":
            lines, sizes, images = pdf_layout.read(path)
            pages = ["\n".join(normalise(line.text) for line in page) for page in lines]
            blocks, set_aside = pdf_layout.blocks(lines, sizes, _line_kind)
            blocks = [{"page": b["page"], "last_page": b["lines"][-1].page, "kind": b["kind"],
                       "lines": [normalise((" | " if b["kind"] == "table" else " ").join(line.cells)) for line in b["lines"]]}
                      for b in blocks]
        else:
            document = _pypdf().PdfReader(str(path))
            if document.is_encrypted:
                raise PdfLocked
            pages = [normalise(page.extract_text() or "") for page in document.pages]
            images = [_image_count(page) for page in document.pages]
            blocks, set_aside = _blocks_of_text(pages)
    except PdfUnavailable:
        raise
    except Exception as error:  # noqa: BLE001 - the readers raise many types on a malformed file
        if isinstance(error, PdfLocked) or "password" in str(error).lower():
            raise ValueError(f"{path.name}: encrypted PDF (decrypt it first; no password is tried)") from None
        other = None if raw.startswith(b"%PDF") else files.told(path)
        raise ValueError(other or f"{path.name}: o PDF está danificado ou incompleto; peça outra cópia. Nada foi lido") from None
    unseen = hidden.in_pdf(path, normalise) if reader == "pypdfium2" else []
    vocabulary = Counter(w.lower() for page in pages for w in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*(?!-?\w*-\n)", page))
    elements, protected, kept, joined = [], [], [], []
    counts = Counter()
    for block in blocks:
        page, kind = block["page"], block["kind"]
        counts[page, kind] += 1
        if kind == "text":
            text = _join(block["lines"], vocabulary, page, kept, joined)
            elements.append({"id": f"pg{page}-p{counts[page, kind] - 1}", "page": page, "type": "paragraph", "text": text, "editable": True}
                            | ({"last_page": block["last_page"]} if block["last_page"] != page else {}))
        else:
            tag = f"[[{_TAGS[kind]}-{page}-{counts[page, kind]}]]"
            protected.append({"placeholder": tag, "page": page, "kind": kind, "text": "\n".join(block["lines"])})
            elements.append({"id": tag.strip("[]"), "page": page, "type": kind, "text": tag, "editable": False})
    empty_pages = [number for number, text in enumerate(pages, 1) if not text.strip()]
    return {"kind": "voznativa.document_ir", "schema_version": SCHEMA_VERSION,
            "source": {"format": "pdf", "file": path.name, "sha256": hashlib.sha256(raw).hexdigest(),
                       "pages": len(pages), "reader": reader},
            "elements": elements, "protected": protected, "set_aside": set_aside,
            **({"hidden": unseen, "hidden_warning": hidden.told(unseen)} if unseen else {}),
            "hyphenation_kept": kept, "hyphenation_joined": joined, "pages_without_text": empty_pages,
            "summary": {"pages": len(pages), "paragraphs": sum(e["type"] == "paragraph" for e in elements),
                        "protected": len(protected), "set_aside": len(set_aside), "pages_without_text": len(empty_pages)},
            "coverage": _coverage(pages, images, empty_pages, reader),
            "limits": ["no word boxes: suggestions become page notes", "no OCR: scanned pages have no text",
                       "multi-column reading order follows the PDF's text order",
                       "inline math inside a sentence is not recognised",
                       "what is a paragraph, a table, a header or a line number is inferred from the page, and may be wrong"
                       if reader == "pypdfium2" else
                       "read without positions (pypdfium2 is not installed): tables, notes and columns may enter the paragraphs"]}


def _blocks_of_text(pages: list[str]) -> tuple[list[dict], list[dict]]:
    """Without positions: a blank line or a short line that ends a sentence ends a paragraph; repeated edge lines are set aside."""
    lines = [page.splitlines() for page in pages]
    shapes = Counter()
    for page in lines:
        shapes.update({_shape(line) for line in page[:3] + page[-3:] if line.strip()})
    enough = 3 if len(pages) > 4 else 2
    blocks, set_aside = [], []
    for number, page in enumerate(lines, 1):
        current = None
        for at, line in enumerate(page):
            if (at < 3 or at >= len(page) - 3) and line.strip() and len(pages) > 1 and shapes[_shape(line)] >= enough:
                set_aside.append({"page": number, "kind": "header_or_footer", "text": line.strip()})
                continue
            kind = _line_kind(line)
            if kind != "text":
                current = None
                if kind != "blank":
                    blocks.append({"page": number, "last_page": number, "kind": kind, "lines": [line.strip()]})
                continue
            if current is None:
                current = {"page": number, "last_page": number, "kind": "text", "lines": []}
                blocks.append(current)
            current["lines"].append(line.strip())
            if re.search(r"[.!?:]\s*$", line) and len(line) < 60:
                current = None
    return blocks, set_aside


def _shape(line: str) -> str:
    return re.sub(r"\d+", "#", " ".join(line.lower().split()))


def _join(lines: list[str], vocabulary: Counter, page: int, kept: list, joined: list) -> str:
    """The lines of a paragraph as one text. A hyphen at the end of a line is a cut word or the hyphen of the word itself:
    what the document or the word counts already have decides; a guess is reported."""
    text = ""
    for line in lines:
        cut = re.search(r"([^\W\d_]+)-$", text)
        tail = re.match(r"[^\W\d_]+", line)
        if not (cut and tail and tail[0][0].islower()):
            text = f"{text} {line}" if text and not (cut and tail) else text + line
            continue
        head, rest = cut[1].lower(), tail[0].lower()
        whole = head + rest
        known = oldspelling.is_current
        if vocabulary[whole] or known(whole):
            text = text[:-1] + line
        elif vocabulary[f"{head}-{rest}"] or rest in _ENCLITICS or head in _HYPHEN_PREFIXES or known(head) and known(rest) and len(rest) > 2:
            text += line
            kept.append({"page": page, "word": f"{head}-{rest}"})
        else:
            text = text[:-1] + line
            joined.append({"page": page, "word": whole})
    return re.sub(r"\s+", " ", text).strip()


def _image_count(page) -> int:
    """Image XObjects the page draws (read from its resources, never decoded)."""
    try:
        xobjects = page.get("/Resources", {}).get_object().get("/XObject") or {}
        xobjects = xobjects.get_object()
        return sum(1 for ref in xobjects.values() if ref.get_object().get("/Subtype") == "/Image")
    except Exception:  # noqa: BLE001 - malformed resources: unknown, counted as none, never fatal
        return 0


def _coverage(pages: list[str], images: list[int], empty_pages: list[int], reader: str) -> dict:
    """What the text layer covers (v0.12 D4): pages with and without text and pages that draw images.
    A page without text may be scanned (no OCR here) or only graphic; an image's content is never read."""
    with_images = [n for n, count in enumerate(images, 1) if count]
    not_read = []
    if empty_pages:
        not_read.append(f"{len(empty_pages)} page(s) without a text layer (scanned or graphic): not read, no OCR")
    if with_images:
        not_read.append(f"{len(with_images)} page(s) with images: figures, charts and text inside images are "
                        "not interpreted")
    if reader == "pypdfium2":
        not_read.append("tables and text drawn in figures are listed in 'protected', headers, footers and line numbers in 'set_aside': "
                        "they are not reviewed")
    else:
        not_read.append("layout is not verified: columns, tables, captions, headers and footers follow the PDF's "
                        "text order")
    return {"pages_with_text": [n for n in range(1, len(pages) + 1) if n not in empty_pages],
            "pages_without_text": list(empty_pages), "pages_with_images": with_images,
            "text_complete": not empty_pages, "visual_complete": False, "not_read": not_read}


def to_text(ir: dict) -> str:
    """Paragraphs as blocks; protected lines stay as their placeholders."""
    return "\n\n".join(e["text"] for e in ir["elements"]) + "\n"


def annotate(source: str | Path, notes: list[dict], output: str | Path, overwrite: bool = False, author: str = "VozNativa") -> dict:
    """``_annotate``, with the notes looked at first and one kind of error (v0.109): pypdf raises many types on a damaged file, some of them only while it writes."""
    if not isinstance(notes, list) or not notes or not all(isinstance(n, dict) and str(n.get("text") or "").strip() and (n.get("quote") or str(n.get("page", "")).isdigit()) for n in notes):
        raise ValueError('the notes are a list, [{"quote": "words of the page", "text": "the comment"}, {"page": 3, "text": "a comment on the whole page"}], and each has a text')
    try:
        return _annotate(source, notes, output, overwrite, author)
    except (ValueError, OSError, PdfUnavailable):
        raise
    except Exception:  # noqa: BLE001 - told below in one line
        raise ValueError(f"{Path(source).name}: o PDF está danificado ou incompleto; peça outra cópia. Nada foi gravado") from None


def _annotate(source: str | Path, notes: list[dict], output: str | Path, overwrite: bool, author: str) -> dict:
    """A new PDF with one sticky note per page listed in ``notes``
    (``[{"page": 3, "text": "..."}]``, pages from 1). v0.105: a note with ``quote``, a few words of the page, is a highlight over them, with the text in it."""
    pypdf = _pypdf()
    from pypdf.annotations import Text
    source, output = Path(source).resolve(), Path(output).resolve()
    if source == output:
        raise ValueError("the output must be a new file; the original is never written")
    files.place_for(output, ".pdf")
    if output.exists() and not overwrite:
        raise ValueError(f"{output.name} already exists")
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    reader = pypdf.PdfReader(str(source))
    if reader.is_encrypted:                                     # v0.105: the copy would come out without what the owner locked
        raise ValueError(f"{source.name} is protected by its owner (password or restrictions), and a copy would lose the protection: nothing was written. "
                         "Give the comments in a report, or ask the owner for a file without protection")
    writer = pypdf.PdfWriter(clone_from=reader)
    by_page: dict[int, list[str]] = {}
    quoted = [note for note in notes if note.get("quote")]
    marks = _marks(source, quoted, len(reader.pages)) if quoted else []
    for note in notes:
        if note.get("quote"):
            continue
        page = int(note["page"])
        if not 1 <= page <= len(reader.pages):
            raise ValueError(f"page {page} does not exist (1-{len(reader.pages)})")
        by_page.setdefault(page, []).append(str(note["text"]))
    for page, texts in sorted(by_page.items()):
        box = reader.pages[page - 1].mediabox
        rect = (float(box.left) + 10, float(box.top) - 40, float(box.left) + 30, float(box.top) - 20)
        writer.add_annotation(page - 1, Text(rect=rect, text="\n\n".join(texts), open=False))
    for page, boxes, text in marks:
        writer.add_annotation(page - 1, _highlight(pypdf, boxes, text, author))
    # v0.12 (D1/D3): partial file next to the output, atomic rename, removed on any failure.
    fd, tmp_name = tempfile.mkstemp(prefix=f".{output.stem}-", suffix=".partial", dir=output.parent)
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with open(tmp, "wb") as fh:
            writer.write(fh)
        if marks and _said(tmp) != _said(source):
            raise ValueError("the text of the copy is not that of the original; nothing was delivered")
        if hashlib.sha256(source.read_bytes()).hexdigest() != source_sha:
            raise ValueError(f"{source.name} changed while the copy was written; nothing was delivered")
        os.replace(tmp, output)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    return {"output": output.name, "pages_annotated": sorted({*by_page, *(m[0] for m in marks)}), "notes": len(notes), "highlights": len(quoted),
            "source_sha256": source_sha} | ({"signature": "the original is signed; in the copy with comments the signature is no longer valid"} if _signed(reader) else {})


def _signed(reader) -> bool:
    form = reader.trailer["/Root"].get("/AcroForm")
    return bool(form is not None and int(form.get_object().get("/SigFlags", 0)) & 1)


def _marks(source: Path, notes: list[dict], count: int) -> list[tuple[int, list[tuple], str]]:
    """Where each quotation is. All that cannot be marked are said at once, so that they can be put right in one go."""
    if not pdf_layout.available():
        raise PdfUnavailable("marking words in a PDF needs the optional dependency: python -m pip install pypdfium2")
    from . import pdf_marks
    found, out, wrong = pdf_marks.read(source, normalise, _line_kind), [], []
    for note in notes:
        page = int(note["page"]) if note.get("page") else None
        try:
            if page is not None and not 1 <= page <= count:
                raise ValueError(f"page {page} does not exist (1-{count})")
            out += [(n, boxes, str(note["text"])) for n, boxes in pdf_marks.locate(found, str(note["quote"]), page, normalise)]
        except ValueError as error:
            wrong.append(str(error))
    if wrong:
        raise ValueError(f"{len(wrong)} of {len(notes)} notes cannot be placed, and nothing was written: " + "; ".join(wrong))
    return out


def _highlight(pypdf, boxes: list[tuple], text: str, author: str):
    from pypdf.annotations import Highlight
    from pypdf.generic import ArrayObject, FloatObject, NameObject, TextStringObject
    quads = ArrayObject(FloatObject(v) for x0, y0, x1, y1 in boxes for v in (x0, y1, x1, y1, x0, y0, x1, y0))
    rect = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
    mark = Highlight(rect=rect, quad_points=quads, highlight_color="ffe066", printing=True)
    mark[NameObject("/Contents")] = TextStringObject(text)
    mark[NameObject("/T")] = TextStringObject(author)
    return mark


def _said(path: Path) -> list[str]:
    from . import pdf_marks
    return [page.text for page in pdf_marks.pages(path, normalise)]
