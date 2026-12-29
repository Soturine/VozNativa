"""v0.105: where a few quoted words are on a page of a PDF, so that a comment can be a highlight over them and not a loose note in the corner.

The words are looked for letter by letter, without spaces and hyphens: the text a person quotes has whole words and one space, and the page has words cut at the
end of a line and spaces of any width. They have to be there once; if not, the answer says how many times they are.

They are looked for in two readings: the page as it is, which has everything, and the paragraphs as ``pdf extract`` gives them, without the line numbers of a
manuscript and going on after a figure or on the next page.
"""
from __future__ import annotations

import ctypes
import re
import unicodedata

from . import pdf_layout

_LEFT_OUT = re.compile(r"[\s\-\u00ad\u2010\u2011\u0002\ufffe]")


def _key(text: str, normalise) -> str:
    return _LEFT_OUT.sub("", normalise(text))


class Letters:
    """Letters with the page and the box of each one."""

    def __init__(self):
        self.text, self.boxes, self.apart, self.pages = "", [], [], []      # ``apart``: there is a space, a hyphen or a new line before this letter

    def add(self, letter: str, place: tuple, page: int, apart: bool):
        self.text += letter
        self.boxes.append(place)
        self.pages.append(page)
        self.apart.append(apart)

    def find(self, key: str) -> list[int]:
        """Where ``key`` begins, as whole words."""
        out, at = [], self.text.find(key)
        while at >= 0:
            end = at + len(key)
            before = at == 0 or self.apart[at] or not (self.text[at - 1].isalnum() and key[0].isalnum())
            after = end == len(self.text) or self.apart[end] or not (self.text[end].isalnum() and key[-1].isalnum())
            if before and after:
                out.append(at)
            at = self.text.find(key, at + 1)
        return out

    def lines(self, at: int, size: int) -> list[tuple[int, list[tuple[float, float, float, float]]]]:
        """The boxes of ``size`` letters, one for each line they are on, page by page."""
        out: list[tuple[int, list]] = []
        for page, (x0, y0, x1, y1) in zip(self.pages[at:at + size], self.boxes[at:at + size]):
            if not out or out[-1][0] != page:
                out.append((page, []))
            rows = out[-1][1]
            last = rows[-1] if rows else None
            if last and min(y1, last[3]) - max(y0, last[1]) > .4 * min(y1 - y0, last[3] - last[1]) and x0 >= last[2] - (last[3] - last[1]):
                rows[-1] = (min(last[0], x0), min(last[1], y0), max(last[2], x1), max(last[3], y1))
            else:
                rows.append((x0, y0, x1, y1))
        return out


def _page(handle, raw, normalise, number: int) -> Letters:
    out, box, apart, pending = Letters(), raw.FS_RECTF(), True, 0
    for i in range(raw.FPDFText_CountChars(handle)):
        code = raw.FPDFText_GetUnicode(handle, i)
        if 0xD800 <= code < 0xDC00:
            pending = code
            continue
        if 0xDC00 <= code < 0xE000 and pending:
            code, pending = 0x10000 + ((pending - 0xD800) << 10) + (code - 0xDC00), 0
        if 0x6100 <= code <= 0x7A00 and not code & 0xFF:        # as in pdf_layout: the two bytes of a letter swapped
            code >>= 8
        char = chr(code) if code else " "
        if _LEFT_OUT.match(char) or not char.isprintable():
            apart = True
            continue
        if not raw.FPDFText_GetLooseCharBox(handle, i, ctypes.byref(box)):
            continue
        if out.text and unicodedata.combining(char) and len(whole := unicodedata.normalize("NFC", out.text[-1] + char)) == 1:
            out.text = out.text[:-1] + whole
            continue
        place = (min(box.left, box.right), min(box.top, box.bottom), max(box.left, box.right), max(box.top, box.bottom))
        for letter in normalise(char):                          # "ﬁ" is two letters in one box
            out.add(letter, place, number, apart)
            apart = False
    return out


def _paragraph(lines, normalise) -> Letters:
    """A paragraph of ``pdf_layout``: it has the box of each word, and a letter takes its share of it."""
    out = Letters()
    for line in lines:
        for word in line.words:
            apart, step = not word.glued, (word.x1 - word.x0) / len(word.text)
            for n, char in enumerate(word.text):
                if _LEFT_OUT.match(char):
                    apart = True
                    continue
                for letter in normalise(char):
                    out.add(letter, (word.x0 + n * step, word.y0, word.x0 + (n + 1) * step, word.y1), line.page, apart)
                    apart = False
    return out


def pages(path, normalise) -> list[Letters]:
    import pypdfium2
    import pypdfium2.raw as raw
    document = pypdfium2.PdfDocument(str(path))
    try:
        out = []
        for number in range(1, len(document) + 1):
            page = document[number - 1]
            text = page.get_textpage()
            out.append(_page(text.raw, raw, normalise, number))
            text.close()
            page.close()
        return out
    finally:
        document.close()


def read(path, normalise, special) -> tuple[list[Letters], list[Letters]]:
    """The two readings: the pages, and the paragraphs."""
    lines, sizes, _ = pdf_layout.read(path)
    elements, _ = pdf_layout.blocks(lines, sizes, special)
    return pages(path, normalise), [_paragraph(e["lines"], normalise) for e in elements if e["kind"] == "text"]


def locate(found: tuple[list[Letters], list[Letters]], quote: str, page: int | None, normalise) -> list[tuple[int, list[tuple[float, float, float, float]]]]:
    """The boxes of the quoted words, page by page. ``ValueError`` says why they cannot be marked."""
    key = _key(quote, normalise)
    if not key:
        raise ValueError("a quotation with no letters")
    places = _places(found, key)
    wanted = [p for p in places if page is None or any(n == page for n, _ in p)]
    if page and not wanted:                                     # a paragraph is named after the page it begins on, and the words may be on the next
        wanted = [p for p in places if p[0][0] == page + 1]
    if len(wanted) != 1:
        where = f"on page {page}" if page else "in the document"
        raise ValueError(f"'{quote[:60]}' is {len(wanted)} times {where}" + (": quote more words around it" + ("" if page else ", or give the page") if wanted
                                                                             else ": copy the words as they are in the text"))
    return wanted[0]


def _places(found, key: str) -> list:
    pages_read, paragraphs = found
    out = [letters.lines(at, len(key)) for letters in pages_read for at in letters.find(key)]
    for letters in paragraphs:
        for at in letters.find(key):
            new = letters.lines(at, len(key))
            if not any(_same(new[0], old[0]) for old in out):
                out.append(new)
    return out


def _same(one: tuple, other: tuple) -> bool:
    """The two readings found the same words: they begin at the same place."""
    (n, (a, *_)), (m, (b, *_)) = one, other
    return n == m and abs(a[0] - b[0]) < a[3] - a[1] and min(a[3], b[3]) - max(a[1], b[1]) > .4 * min(a[3] - a[1], b[3] - b[1])
