"""v0.99: a correction inside a paragraph that carries formatting, a citation field, a link or a note.

``docx.apply`` replaces the whole text of a plain paragraph. A paragraph of a thesis is seldom plain: it has a word in italics, a note, a citation of a
reference manager. Here only the letters that changed are written, inside the run where they already were; every other byte of the paragraph stays.

* A piece of text is **open** when its run is a direct child of the paragraph and outside a field. The text of a link and the result of a field (the citation
  that Zotero, Mendeley or Word put there) are **fixed**: a change that touches one is refused, with the piece named.
* A change that would join two formats ("*habitus* social" for one new word) is refused too: which format the new word takes is not for the program to say.
  v0.101: unless the word with a format of its own is gone whole; then the new words look like the rest of the paragraph, and the report says what was lost.
* The proof is the **skeleton**: the paragraph with its open text taken out has to be the same before and after, byte by byte.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher
from xml.sax.saxutils import escape, unescape

_TAG = re.compile(r"<(/?)([\w:]+)([^>]*?)(/?)>", re.S)
_TOKENS = re.compile(r"\w+|\s+|[^\w\s]")
_RPR = re.compile(r"<w:rPr>.*?</w:rPr>|<w:rPr/>", re.S)
# v0.101: "bCs", "iCs" and "szCs" are for Arabic and Hebrew letters: on Portuguese text nobody sees them
_NOT_A_LOOK = re.compile(r"<w:(?:lang|noProof|bCs|iCs|szCs|rFonts\s+w:hint)(?![A-Za-z])[^>]*/>|\s+")
_SPACE = ' xml:space="preserve"'
# What a paragraph may hold besides its own text. Anything else, a tab, an image, an equation, a tracked change, keeps it closed: the text read would not be all of it.
_KNOWN = frozenset("w:p w:r w:t w:proofErr w:lastRenderedPageBreak w:hyperlink w:fldSimple w:fldChar w:fldData w:instrText w:footnoteReference w:endnoteReference w:footnoteRef w:endnoteRef "
                   "w:bookmarkStart w:bookmarkEnd w:commentRangeStart w:commentRangeEnd w:commentReference w:annotationRef".split())


class InPlaceError(ValueError):
    """The change does not fit in the open text of the paragraph."""


def pieces(xml_p: str) -> list[dict] | None:
    """The text of the paragraph, piece by piece, with where it is, its look and whether it is open. ``None`` when the paragraph holds something else."""
    if "<!" in xml_p or "<?" in xml_p:
        return None
    out, stack, field, skip = [], [], 0, None                   # ``skip``: inside w:pPr or w:rPr, whose tags are of no concern
    look, at, notes = "", 0, 0                                    # ``notes``: how many calls of a note came before
    for m in _TAG.finditer(xml_p):
        closing, tag, attributes, alone = m[1], m[2], m[3], m[4]
        if skip:
            if closing and tag == skip:
                skip = None
            continue
        if tag in ("w:pPr", "w:rPr"):
            if not closing and not alone:
                skip = tag
            continue
        if tag not in _KNOWN and not (tag == "w:tab" and alone and at == 0):      # v0.101: a paragraph set in with the Tab key; nothing is written before it
            return None
        if closing:
            if not stack or stack.pop()[0] != tag:
                return None
            if tag == "w:t":
                text = unescape(xml_p[opened.end():m.start()], {"&quot;": '"', "&apos;": "'"})
                out.append({"from": opened.start(), "to": m.end(), "open_tag": opened[0], "text": text, "at": at, "look": look, "notes": notes,
                            "open": field == 0 and [t for t, _ in stack] == ["w:p", "w:r"]})
                at += len(text)
            continue
        if tag in ("w:footnoteReference", "w:endnoteReference"):
            notes += 1
        if tag == "w:fldChar":
            field += {"begin": 1, "end": -1}.get((re.search(r'w:fldCharType="(\w+)"', attributes) or [""] * 2)[1], 0)
            if field < 0:
                return None                                     # the field began in another paragraph
        if tag == "w:r":
            own = _RPR.match(xml_p, m.end())
            look = _NOT_A_LOOK.sub("", own[0]) if own else ""
            look = "" if look in ("<w:rPr></w:rPr>", "<w:rPr/>") else look
        if not alone:
            stack.append((tag, m.start()))
            if tag == "w:t":
                opened = m
    return out if not stack and field == 0 else None


def fixed_text(found: list[dict]) -> list[str]:
    """The pieces that no change may touch, joined when they are side by side."""
    out: list[str] = []
    last = None
    for n, p in enumerate(found):
        if not p["open"] and p["text"].strip():
            if last == n - 1 and out:
                out[-1] += p["text"]
            else:
                out.append(p["text"])
            last = n
    return out


def skeleton(xml_p: str) -> str | None:
    """The paragraph without its open text."""
    found = pieces(xml_p)
    if found is None:
        return None
    for p in reversed(found):
        if p["open"]:
            xml_p = xml_p[:p["from"]] + "<w:t/>" + xml_p[p["to"]:]
    return xml_p


def _changes(old: str, new: str) -> list[tuple[int, int, str]]:
    """(from, to, new text) of each change, as short as it can be."""
    a, b = _TOKENS.findall(old), _TOKENS.findall(new)
    where = [0]
    for t in a:
        where.append(where[-1] + len(t))
    out = []
    for tag, i, j, k, n in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        start, end, text = where[i], where[j], "".join(b[k:n])
        while start < end and text and old[start] == text[0]:
            start, text = start + 1, text[1:]
        while start < end and text and old[end - 1] == text[-1]:
            end, text = end - 1, text[:-1]
        out.append((start, end, text))
    return out


def _home(found: list[dict], old: str, at: int, text: str) -> dict:
    """The piece that takes what is put in at ``at``: the one of the word it completes, or the one that looks like most of the paragraph."""
    inside = [p for p in found if p["at"] < at < p["at"] + len(p["text"])]
    if inside:
        return inside[0]
    before = next((p for p in reversed(found) if p["text"] and p["at"] + len(p["text"]) == at), None)
    after = next((p for p in found if p["text"] and p["at"] == at), None)
    if before and old[at - 1:at].isalnum() and text[0].isalnum():
        return before
    if after and old[at:at + 1].isalnum() and text[-1].isalnum():
        return after
    sides = [p for p in (before, after) if p and p["open"]]
    if not sides:
        return before or after
    letters: dict[str, int] = {}
    for p in found:
        if p["open"]:
            letters[p["look"]] = letters.get(p["look"], 0) + len(p["text"])
    return max(sides, key=lambda p: letters[p["look"]])


def _survivor(found: list[dict], touched: list[dict], start: int, end: int) -> dict | None:
    """v0.101: a sentence is written again, and its word in italics is gone. The new words take the look that most of the paragraph has, when every piece of
    another look goes away whole; a piece that would keep half of its words says that the change is not that, and there is no answer."""
    letters: dict[str, int] = {}
    for p in found:
        if p["open"]:
            letters[p["look"]] = letters.get(p["look"], 0) + len(p["text"])
    most = max(letters, key=lambda look: letters[look])
    for p in touched:
        left = p["text"][:max(0, start - p["at"])] + p["text"][max(0, end - p["at"]):]
        if p["look"] != most and left.strip():
            return None
    return next((p for p in touched if p["look"] == most), None)


def edit(xml_p: str, new: str, dropped: list[str] | None = None) -> str:
    """``xml_p`` with ``new`` as its text. ``dropped`` receives the words that had a format of their own and are not in the new text (v0.101)."""
    found = pieces(xml_p)
    if found is None or not any(p["open"] and p["text"].strip() for p in found):
        raise InPlaceError("the paragraph has nothing open to a change")
    old = "".join(p["text"] for p in found)
    texts = [p["text"] for p in found]
    for start, end, text in reversed(_changes(old, new)):
        if start == end:
            touched = [_home(found, old, start, text)]
        else:
            touched = [p for p in found if p["at"] < end and p["at"] + len(p["text"]) > start]
        closed = next((p for p in touched if not p["open"]), None)
        if closed:
            raise InPlaceError(f"the change touches a protected piece, a citation field or a link ('{closed['text'].strip()[:60]}'): leave that piece as it is")
        home = touched[0]
        if text and len({p["notes"] for p in touched}) > 1:
            raise InPlaceError(f"the change '{old[start:end][:40]}' -> '{text[:40]}' goes over the call of a note: change each side on its own")
        if text and len({p["look"] for p in touched}) > 1:
            home = _survivor(found, touched, start, end)
            if home is None:
                raise InPlaceError(f"the change '{old[start:end][:40]}' -> '{text[:40]}' goes over two formats: change each piece on its own")
            if dropped is not None:
                dropped += [p["text"].strip() for p in touched if p["look"] != home["look"] and p["text"].strip()]
        for p in touched:
            i = found.index(p)
            a, b = max(0, start - p["at"]), min(len(p["text"]), end - p["at"])
            texts[i] = texts[i][:a] + (text if p is home else "") + texts[i][max(a, b):]
    for p, text in reversed(list(zip(found, texts))):
        if text == p["text"]:
            continue
        tag = p["open_tag"]
        if text != text.strip() and "xml:space" not in tag:
            tag = tag[:-1] + _SPACE + ">"
        xml_p = xml_p[:p["from"]] + tag + escape(text) + "</w:t>" + xml_p[p["to"]:]
    return xml_p
