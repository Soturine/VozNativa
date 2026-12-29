"""v0.106: comments over the words of a Word file, for a doubt that is not a correction.

``{"p12": [["the words as they are", "the comment"]], "p20": "a comment on the whole paragraph"}``. A comment changes nothing of the text, so it may go on a
paragraph that takes no correction (with a tab, an image, an equation). The run is cut where the words begin and end; a piece that may not be cut, a link, a
citation field, a tracked change, is taken whole. Word has comments in the main text only, not in notes, headers or footers.

The proof: without the new marks, every paragraph says and shows what it did (``docx_inplace.normal``), and the parts of the package that changed only gained lines.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from xml.sax.saxutils import escape, quoteattr, unescape

from .docx_inplace import _QUOTES, _RPR, _SPACE, _TAG

PART, TYPES, RELS = "word/comments.xml", "[Content_Types].xml", "word/_rels/document.xml.rels"
_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"
_RELATION = {"transitional": "http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments", "strict": "http://purl.oclc.org/ooxml/officeDocument/relationships/comments"}
_UNSEEN = frozenset(("w:txbxContent", "mc:AlternateContent", "w:moveFrom", "w:del"))
_ONE = re.compile(r"&[^;\s]+;|.", re.S)
_ID = re.compile(r'<w:commentReference\b[^>]*?\sw:id="(\d+)"')


class CommentError(ValueError):
    """The comment cannot be put where it was asked for."""


def _read(xml_p: str) -> tuple[list[dict], list[list[int]]]:
    """(texts, units). A unit is what stands between two places where a mark may go: a child of the paragraph, or a field with all its runs."""
    texts, units, stack, field = [], [], [], 0
    for m in _TAG.finditer(xml_p):
        closing, tag, alone = m[1], m[2], m[4]
        if not closing and len(stack) == 1 and field <= 0:
            units.append([m.start(), m.end()])
        if tag == "w:fldChar" and not closing:
            kind = re.search(r'w:fldCharType="(\w+)"', m[3])
            field += {"begin": 1, "end": -1}.get(kind[1] if kind else "", 0)
            if field < 0:                                       # the field began in another paragraph: all until here is one piece
                units, field = [[units[0][0], m.end()]], 0
                for t in texts:
                    t.update(run=None, unit=units[0])
        if closing:
            while stack and stack[-1][0] != tag:
                stack.pop()
            if not stack:
                break
            _, opened = stack.pop()
            if tag == "w:t" and not any(t in _UNSEEN for t, _ in stack):
                run = stack[-1][1] if [t for t, _ in stack] == ["w:p", "w:r"] and field == 0 else None
                texts.append({"tag": (opened.start(), opened.end()), "to": m.end(), "raw": xml_p[opened.end():m.start()], "run": run, "unit": units[-1]})
            if len(stack) == 1 and units:
                units[-1][1] = m.end()
        elif not alone:
            stack.append((tag, m))
        elif len(stack) == 1 and units:
            units[-1][1] = m.end()
    at = 0
    for t in texts:
        t["text"], t["at"] = unescape(t["raw"], _QUOTES), at
        at += len(t["text"])
    return texts, units


def _places(xml_p: str, texts: list[dict], start: int, end: int) -> tuple[tuple, tuple, list[tuple]]:
    """Where the marks of the letters ``start`` to ``end`` go: (position, what closes the run, what opens it again), and the tags that have to keep their spaces."""
    first = next(t for t in texts if t["at"] <= start < t["at"] + len(t["text"]))
    last = next(t for t in texts if t["at"] < end <= t["at"] + len(t["text"]))
    keep = []

    def cut(t: dict, k: int, ending: bool) -> tuple:
        if t["run"] is None:
            return (t["unit"][1] if ending else t["unit"][0]), "", ""
        opened = t["run"]
        own = _RPR.match(xml_p, opened.end())
        again, body = opened[0] + (own[0] if own else ""), own.end() if own else opened.end()
        if ending and k == len(t["text"]):
            return (t["unit"][1], "", "") if xml_p.startswith("</w:r>", t["to"]) else (t["to"], "</w:r>", again)
        if not ending and k == 0:
            return (t["unit"][0], "", "") if t["tag"][0] == body else (t["tag"][0], "</w:r>", again)
        if "xml:space" not in xml_p[t["tag"][0]:t["tag"][1]]:
            keep.append((t["tag"][1] - 1, _SPACE, ""))
        done = raw = 0
        for one in _ONE.finditer(t["raw"]):
            if done >= k:
                break
            done, raw = done + len(unescape(one[0], _QUOTES)), one.end()
        return t["tag"][1] + raw, "</w:t></w:r>", again + f"<w:t{_SPACE}>"

    return cut(first, start - first["at"], False), cut(last, end - last["at"], True), keep


def mark(pid: str, xml_p: str, asked, number) -> tuple[str, list[tuple[int, str]]]:
    """The paragraph with its comments, and (number, text) of each one. ``number()`` gives the next free number."""
    texts, _ = _read(xml_p)
    said, spans = "".join(t["text"] for t in texts), []
    if not said.strip():
        raise CommentError(f"{pid} has no text to comment on")
    for pair in [[None, asked]] if isinstance(asked, str) else asked if isinstance(asked, list) else [None]:
        if not (isinstance(pair, list) and len(pair) == 2 and isinstance(pair[1], str) and pair[1].strip() and (pair[0] is None or isinstance(pair[0], str) and pair[0].strip())):
            raise CommentError(f'{pid}: each comment is a pair, ["the words as they are", "the comment"]')
        quote = pair[0]
        if quote is None:
            spans.append((len(said) - len(said.lstrip()), len(said.rstrip()), pair[1]))
            continue
        found = [i for i in range(len(said)) if said.startswith(quote, i)]
        if len(found) != 1:
            raise CommentError(f"{pid}: '{quote[:60]}' is there {len(found)} times" + (": give a few more words around it" if found else "; copy the words as they are in the text"))
        spans.append((found[0], found[0] + len(quote), pair[1]))
    puts: dict[int, dict] = {}
    comments, spaces = [], {}
    for start, end, text in sorted(spans, key=lambda s: (s[0], -s[1])):
        n = number()
        comments.append((n, text))
        (a, close_a, open_a), (b, close_b, open_b), keep = _places(xml_p, texts, start, end)
        puts.setdefault(a, {"close": close_a, "open": open_a, "ends": [], "starts": []})["starts"].append(f'<w:commentRangeStart w:id="{n}"/>')
        puts.setdefault(b, {"close": close_b, "open": open_b, "ends": [], "starts": []})["ends"].append(f'<w:commentRangeEnd w:id="{n}"/><w:r><w:commentReference w:id="{n}"/></w:r>')
        spaces.update({at: put for at, put, _ in keep})
    edits = {at: p["close"] + "".join(p["ends"]) + "".join(p["starts"]) + p["open"] for at, p in puts.items()} | spaces
    for at in sorted(edits, reverse=True):
        xml_p = xml_p[:at] + edits[at] + xml_p[at:]
    return xml_p, comments


def write(parts: dict[str, bytes], comments: list[tuple[int, str]], author: str, conformance: str) -> dict[str, bytes]:
    """The parts of the package that say what the comments are: the list itself and, when the file had none, its type and its relation to the document."""
    who, when = author.strip(), datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    initials = "".join(w[0] for w in re.findall(r"\w+", who))[:4].upper() or "V"
    new = "".join(f'<w:comment w:id="{n}" w:author={quoteattr(who)} w:date="{when}" w:initials={quoteattr(initials)}>'
                  + "".join(f"<w:p><w:r>{'' if i else '<w:annotationRef/>'}<w:t{_SPACE}>{escape(line)}</w:t></w:r></w:p>" for i, line in enumerate(text.strip().splitlines()))
                  + "</w:comment>" for n, text in comments)
    if PART in parts:
        xml = parts[PART].decode("utf-8")
        if re.search(r"<w:comments\b[^>]*/>\s*$", xml):
            xml = re.sub(r"/>\s*$", "></w:comments>", xml)
        return {PART: _before(xml, "</w:comments>", new, PART)}
    space = {"strict": "http://purl.oclc.org/ooxml/wordprocessingml/main"}.get(conformance, "http://schemas.openxmlformats.org/wordprocessingml/2006/main")
    rels = parts.get(RELS, b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"></Relationships>').decode("utf-8")
    number = 1 + max((int(n) for n in re.findall(r'\sId="rId(\d{1,9})"', rels)), default=0)
    return {PART: f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:comments xmlns:w="{space}">{new}</w:comments>'.encode("utf-8"),
            TYPES: _before(parts[TYPES].decode("utf-8"), "</Types>", f'<Override PartName="/{PART}" ContentType="{_TYPE}"/>', TYPES),
            RELS: _before(rels, "</Relationships>", f'<Relationship Id="rId{number}" Type="{_RELATION[conformance]}" Target="comments.xml"/>', RELS)}


def _before(xml: str, end: str, new: str, part: str) -> bytes:
    at = xml.rfind(end)
    if at < 0:
        raise CommentError(f"{part} is written in a way this program does not change: open and save the file in Word, then try again")
    return (xml[:at] + new + xml[at:]).encode("utf-8")


def numbers(xml: str) -> set[str]:
    return set(_ID.findall(xml))


def without(xml: str, new: set[str]) -> str:
    """The document without the marks of the comments ``new``."""
    return re.sub(r'<w:commentRange(?:Start|End) w:id="(\d+)"/>|<w:r><w:commentReference w:id="(\d+)"/></w:r>', lambda m: "" if (m[1] or m[2]) in new else m[0], xml)


def problems(a: dict[str, bytes], b: dict[str, bytes], xml_b: str, new: set[str]) -> tuple[list[str], set[str]]:
    """What is wrong with the comments of the copy, and the parts whose change is only the new comments."""
    out, fine = [], set()
    for n in sorted(new, key=int):
        at = [[m.start() for m in re.finditer(rf'<w:{tag} w:id="{n}"/>', xml_b)] for tag in ("commentRangeStart", "commentRangeEnd", "commentReference")]
        if [len(x) for x in at] != [1, 1, 1] or not at[0] < at[1] < at[2]:
            out.append(f"comment {n} has no beginning or no end")
    listed = b.get(PART, b"").decode("utf-8", "replace")
    missing = sorted(new - set(re.findall(r'<w:comment w:id="(\d+)"', listed)))
    if missing:
        out.append(f"comments with no text: {', '.join(missing)}")
    ours = rf'<w:comment w:id="(?:{"|".join(sorted(new)) or "-"})" .*?</w:comment>'
    if PART in a and re.sub(ours, "", listed, flags=re.S) in (was := a[PART].decode("utf-8", "replace"), re.sub(r"/>\s*$", "></w:comments>", was)):
        fine.add(PART)
    if PART not in a and not re.sub(ours, "", re.sub(r"^.*?<w:comments [^>]*>|</w:comments>$", "", listed, flags=re.S), flags=re.S):
        fine.add(PART)
        for name, line in ((TYPES, rf'<Override PartName="/{PART}" ContentType="[^"]*"/>'), (RELS, r'<Relationship Id="rId\d+" Type="[^"]*/comments" Target="comments.xml"/>')):
            plain = re.sub(line, "", b.get(name, b"").decode("utf-8", "replace"), count=1)
            if name in a and plain == a[name].decode("utf-8", "replace") or name not in a and plain.rstrip().endswith("relationships\"></Relationships>"):
                fine.add(name)
    return out, fine
