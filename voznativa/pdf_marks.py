"""v0.105: where a few quoted words are on a page of a PDF, so that a comment can be a highlight over them and not a loose note in the corner.

The words are looked for letter by letter, without spaces and hyphens: the text a person quotes has whole words and one space, and the page has words cut at the
end of a line and spaces of any width. They have to be there once; if not, the answer says how many times they are.
"""
from __future__ import annotations

import ctypes
import re
import unicodedata

_LEFT_OUT = re.compile(r"[\s\-\u00ad\u2010\u2011\u0002\ufffe]")


def _key(text: str, normalise) -> str:
    return _LEFT_OUT.sub("", normalise(text))


class Page:
    """The letters of one page with their boxes."""

    def __init__(self, handle, raw, normalise):
        self.text, self.boxes, self.apart = "", [], []          # ``apart``: there is a space, a hyphen or a new line before this letter
        box, apart, pending = raw.FS_RECTF(), True, 0
        for i in range(raw.FPDFText_CountChars(handle)):
            code = raw.FPDFText_GetUnicode(handle, i)
            if 0xD800 <= code < 0xDC00:
                pending = code
                continue
            if 0xDC00 <= code < 0xE000 and pending:
                code, pending = 0x10000 + ((pending - 0xD800) << 10) + (code - 0xDC00), 0
            if 0x6100 <= code <= 0x7A00 and not code & 0xFF:    # as in pdf_layout: the two bytes of a letter swapped
                code >>= 8
            char = chr(code) if code else " "
            if _LEFT_OUT.match(char) or not char.isprintable():
                apart = True
                continue
            if not raw.FPDFText_GetLooseCharBox(handle, i, ctypes.byref(box)):
                continue
            place = (min(box.left, box.right), min(box.top, box.bottom), max(box.left, box.right), max(box.top, box.bottom))
            if self.text and unicodedata.combining(char) and len(whole := unicodedata.normalize("NFC", self.text[-1] + char)) == 1:
                self.text = self.text[:-1] + whole
                continue
            for letter in normalise(char):                      # "ﬁ" is two letters in one box
                self.text += letter
                self.boxes.append(place)
                self.apart.append(apart)
                apart = False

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

    def lines(self, at: int, size: int) -> list[tuple[float, float, float, float]]:
        """The boxes of ``size`` letters, one for each line they are on."""
        out: list[list[float]] = []
        for x0, y0, x1, y1 in self.boxes[at:at + size]:
            last = out[-1] if out else None
            if last and min(y1, last[3]) - max(y0, last[1]) > .4 * min(y1 - y0, last[3] - last[1]) and x0 >= last[2] - (last[3] - last[1]):
                last[0], last[1], last[2], last[3] = min(last[0], x0), min(last[1], y0), max(last[2], x1), max(last[3], y1)
            else:
                out.append([x0, y0, x1, y1])
        return [tuple(line) for line in out]


def pages(path, normalise) -> list[Page]:
    import pypdfium2
    import pypdfium2.raw as raw
    document = pypdfium2.PdfDocument(str(path))
    try:
        out = []
        for page in document:
            text = page.get_textpage()
            out.append(Page(text.raw, raw, normalise))
            text.close()
            page.close()
        return out
    finally:
        document.close()


def locate(found: list[Page], quote: str, page: int | None, normalise) -> tuple[int, list[tuple[float, float, float, float]]]:
    """(page, boxes) of the quoted words. ``ValueError`` says why they cannot be marked."""
    key = _key(quote, normalise)
    if not key:
        raise ValueError("a quotation with no letters")
    numbers = [page] if page else range(1, len(found) + 1)
    places = [(n, at) for n in numbers for at in found[n - 1].find(key)]
    if page and not places and page < len(found):               # a paragraph is named after the page it begins on, and the words may be on the next
        places = [(page + 1, at) for at in found[page].find(key)]
    if len(places) != 1:
        where = f"on page {page}" if page else "in the document"
        raise ValueError(f"'{quote[:60]}' is {len(places)} times {where}" + (": quote more words around it" + ("" if page else ", or give the page") if places
                                                                           else ": copy the words as they are, from one page only"))
    n, at = places[0]
    return n, found[n - 1].lines(at, len(key))
