"""Paragraphs of a PDF read from where the letters are on the page (v0.55).

A PDF has no paragraphs, only letters with a place. ``read`` takes the letters with the optional ``pypdfium2`` and gives lines
with their box; ``blocks`` turns the lines of the whole document into paragraphs. It sets aside, with their text, what is not a
sentence of the document: repeated headers and footers, page numbers, the line numbers of a manuscript, tables and the text drawn
inside a figure. No text is dropped in silence: ``blocks`` returns what it set aside.
"""
from __future__ import annotations

import ctypes
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from statistics import median

_CAPTION = re.compile(r"(?i)^(?:tabela|quadro|table)\s+(?:\d+|[IVX]+)\s*(?:[-–—.:|]|$|(?-i:[A-ZÀ-Ú]))")
_FIGURE = re.compile(r"(?i)^(?:figura|gráfico|mapa|imagem|foto|figure|esquema|fluxograma)\s+\d+\s*(?:[-–—.:|]|$|(?-i:[A-ZÀ-Ú]))")
_ITEM = re.compile(r"^(?:[•●▪■◦‣∙·➢✓–—-]\s|\(?(?:\d{1,2}|[a-z]|[ivx]{1,4})[).]\s|[IVX]{1,4}\s*[-–—.)]\s)")
_SOURCE = re.compile(r"(?i)^(?:fontes?|notas?|legenda|elabora(?:ção|do)|obs(?:ervaç[ãõ][oe]s?)?)\b\.?\s*:")
_PAGE_NUMBER = re.compile(r"(?i)^(?:p(?:á|a)g(?:ina|\.)?\s*)?[-–—|\s]*(?:\d{1,5}|[ivxlc]{1,6})[-–—|\s]*(?:(?:de|/)\s*\d{1,5})?$|^[\W\d]+$")
_END = re.compile(r"[.!?:;…][\"”’')\]\d,\s]*$")


@dataclass
class Word:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    turned: bool = False
    glued: bool = False                                                 # nothing between it and the word before

    @property
    def size(self) -> float:
        return self.y1 - self.y0


@dataclass
class Line:
    page: int
    words: list[Word]
    kind: str = "text"
    x0: float = 0
    x1: float = 0
    y0: float = 0
    y1: float = 0
    size: float = 0
    cells: list[str] = field(default_factory=list)

    def __post_init__(self):
        self.measure()

    def measure(self):
        sizes = Counter()
        for w in self.words:
            sizes[round(w.size * 2) / 2] += sum(9 if c.isalpha() else 1 for c in w.text)      # "to13,14": the raised numbers do not rule
        self.size = max(sizes, key=lambda s: (sizes[s], s))
        main = [w for w in self.words if abs(w.size - self.size) <= .75] or self.words
        self.x0, self.x1 = min(w.x0 for w in self.words), max(w.x1 for w in self.words)
        self.y0, self.y1 = min(w.y0 for w in main), max(w.y1 for w in main)
        self.cells = [self.words[0].text]
        for a, b in zip(self.words, self.words[1:]):
            gap = b.x0 - a.x1
            if gap > 1.6 * self.size:
                self.cells.append(b.text)
            else:
                self.cells[-1] += ("" if b.glued else " ") + b.text

    @property
    def text(self) -> str:
        return " ".join(self.cells)


def available() -> bool:
    try:
        import pypdfium2  # noqa: F401
    except ImportError:
        return False
    return True


def read(path) -> tuple[list[list[Line]], list[tuple[float, float]], list[int]]:
    """Lines, size and number of images of each page. The order is the one the PDF was written in, which in a text of two
    columns is the order of reading."""
    import pypdfium2
    import pypdfium2.raw as raw
    document = pypdfium2.PdfDocument(str(path))
    pages, sizes, images = [], [], []
    try:
        for number in range(1, len(document) + 1):
            page = document[number - 1]
            text = page.get_textpage()
            sizes.append(page.get_size())
            images.append(sum(1 for _ in page.get_objects(filter=[raw.FPDF_PAGEOBJ_IMAGE], max_depth=2)))
            pages.append(_lines(raw, text.raw, number))
            text.close()
            page.close()
    finally:
        document.close()
    return pages, sizes, images


def _heights(raw, handle) -> dict[int, tuple[float, float]]:
    """v0.56: where the box of a letter begins and ends, for the letters whose font draws it taller or shorter than the page does at that size.
    Two fonts of 11 points may have boxes of 11 and 14, and a line with a word of each looked like two sizes of letter."""
    matrix, x, y, box = raw.FS_MATRIX(), ctypes.c_double(), ctypes.c_double(), raw.FS_RECTF()
    pieces, usual, of = {}, defaultdict(Counter), []
    text_object, address = raw.FPDFText_GetTextObject, ctypes.addressof
    for i in range(raw.FPDFText_CountChars(handle)):
        piece = text_object(handle, i)                                  # the letters drawn together have one font, one size and one line
        piece = address(piece.contents) if piece else None
        of.append(piece)
        if piece and piece not in pieces:
            pieces[piece] = None
            if abs(raw.FPDFText_GetCharAngle(handle, i)) <= .1 and raw.FPDFText_GetMatrix(handle, i, ctypes.byref(matrix)) \
                    and raw.FPDFText_GetCharOrigin(handle, i, x, y) and raw.FPDFText_GetLooseCharBox(handle, i, ctypes.byref(box)):
                size = round(raw.FPDFText_GetFontSize(handle, i) * math.hypot(matrix.c, matrix.d), 1)
                low, high = round(min(box.top, box.bottom) - y.value, 1), round(max(box.top, box.bottom) - y.value, 1)
                if size > 0 and high > low:
                    pieces[piece] = (size, (low, high), y.value)
        if piece and pieces[piece]:
            usual[pieces[piece][0]][pieces[piece][1]] += 1
    common = {size: boxes.most_common(1)[0][0] for size, boxes in usual.items()}
    moved = {k: (p[2] + common[p[0]][0], p[2] + common[p[0]][1]) for k, p in pieces.items() if p and p[1] != common[p[0]]}
    return {i: moved[k] for i, k in enumerate(of) if k in moved} if moved else {}


def _lines(raw, handle, number: int) -> list[Line]:
    words, current, box = [], None, raw.FS_RECTF()
    heights = _heights(raw, handle) if hasattr(raw, "FPDFText_GetTextObject") else {}
    spaced = False
    pending = 0                                                         # a high surrogate waiting for its pair
    for i in range(raw.FPDFText_CountChars(handle)):
        code = raw.FPDFText_GetUnicode(handle, i)
        if 0xD800 <= code < 0xDC00:
            pending = code
            continue
        if 0xDC00 <= code < 0xE000 and pending:
            code, pending = 0x10000 + ((pending - 0xD800) << 10) + (code - 0xDC00), 0
        if 0x6100 <= code <= 0x7A00 and not code & 0xFF:                # "fi" as U+6600 U+6900: the two bytes of each letter swapped
            code >>= 8
        if code in (0x02, 0xFFFE, 0xAD):                                # how pdfium says "hyphen at the end of a line"
            code = 0x2D
        char = chr(code) if code else " "
        if char.isspace() or not char.isprintable():
            current, spaced = None, True
            continue
        if not raw.FPDFText_GetLooseCharBox(handle, i, ctypes.byref(box)):
            continue
        x0, x1, y0, y1 = min(box.left, box.right), max(box.left, box.right), min(box.top, box.bottom), max(box.top, box.bottom)
        y0, y1 = heights.get(i, (y0, y1))
        turned = abs(raw.FPDFText_GetCharAngle(handle, i)) > .1
        if spaced and words and char.isalpha() and words[-1].text[-1].isalpha() and not turned and not words[-1].turned:
            last = words[-1]                                            # "T abela": a space that takes no room is not a space
            if abs(y0 - last.y0) < .75 and abs((y1 - y0) - last.size) < .75 and -.5 * last.size < x0 - last.x1 < .06 * last.size:
                current = last
        spaced = False
        if current and turned == current.turned and (turned or -.6 * (y1 - y0) < x0 - current.x1 < .8 * (y1 - y0)
                                                     and abs((y1 - y0) - current.size) < .75 and abs(y0 - current.y0) < .75):
            current.text += char
            current.x0, current.x1 = min(current.x0, x0), max(current.x1, x1)
            current.y0, current.y1 = min(current.y0, y0), max(current.y1, y1)
        else:
            glued = current is not None and not turned
            current = Word(char, x0, y0, x1, y1, turned, glued)
            if glued:
                current.x0 = max(current.x0, words[-1].x1)              # a raised number right after a word
            words.append(current)
    lines: list[list[Word]] = []
    for word in words:
        last = lines[-1][-1] if lines else None
        if last and last.turned and word.turned:
            lines[-1].append(word)
        elif (last and not last.turned and not word.turned and word.x0 >= last.x1 - .5 * last.size
              and min(word.y1, last.y1) - max(word.y0, last.y0) >= .4 * min(word.size, last.size)):
            lines[-1].append(word)
        else:
            lines.append([word])
    return [Line(number, group, "turned" if group[0].turned else "text") for group in lines]


def _shape(text: str) -> str:
    return re.sub(r"\d+", "#", " ".join(text.lower().split()))


def _furniture(pages: list[list[Line]], sizes) -> None:
    """Headers and footers: the same line, its numbers aside, at the same height of three pages (or of both pages of a short
    document). A page number alone at the edge is one too."""
    places = defaultdict(set)
    edge = []
    for lines, (_, height) in zip(pages, sizes):
        for line in lines:
            if line.kind == "text" and (line.y0 > .88 * height or line.y1 < .12 * height):
                key = (_shape(line.text), round(line.y0 / 12))
                edge.append((line, key))
                for near in (-1, 0, 1):
                    places[key[0], key[1] + near].add(line.page)
    enough = 3 if len(pages) > 4 else 2
    for line, key in edge:
        if len(places[key]) >= enough or _PAGE_NUMBER.match(line.text):
            line.kind = "furniture"


def _line_numbers(pages: list[list[Line]]) -> list[tuple[int, str]]:
    """The numbers at the left of a manuscript: five or more on the page, one under the other, each a fixed step after the last,
    all to the left of the text."""
    removed = []
    for lines in pages:
        found = []
        for line in lines:
            first = line.words[0]
            if line.kind in ("text", "furniture") and re.fullmatch(r"\d{1,4}", first.text) and (
                    len(line.words) == 1 or line.words[1].x0 - first.x1 > .4 * first.size):
                found.append(line)
        body = sorted(l.words[1].x0 if l in found and len(l.words) > 1 else l.x0
                      for l in lines if l.kind == "text" and len(l.words) > 3)
        if len(found) < 5 or not body:
            continue
        left = body[len(body) // 10]
        found = sorted((l for l in found if l.words[0].x1 < left), key=lambda l: -l.y0)
        steps = Counter(int(b.words[0].text) - int(a.words[0].text) for a, b in zip(found, found[1:]))
        if len(found) < 5 or not steps:
            continue
        step, times = steps.most_common(1)[0]
        if step not in (1, 5) or times < .8 * (len(found) - 1):
            continue
        for line in found:
            removed.append((line.page, line.words[0].text))
            if len(line.words) == 1:
                line.kind = "line_number"
            else:
                del line.words[0]
                line.measure()
    return removed


class _Columns:
    """Left and right edge of the columns of one page, from its long lines."""

    def __init__(self, lines: list[Line], width: float):
        groups: list[list[Line]] = []
        for line in sorted((l for l in lines if l.kind == "text" and l.x1 - l.x0 > .2 * width), key=lambda l: l.x0):
            for group in groups:
                a, b = median(l.x0 for l in group), median(l.x1 for l in group)
                if min(b, line.x1) - max(a, line.x0) > .6 * max(b - a, line.x1 - line.x0):
                    group.append(line)
                    break
            else:
                groups.append([line])
        self.edges = []
        for group in groups:
            rights = sorted(l.x1 for l in group)
            lefts = Counter(round(l.x0) for l in group)
            self.edges.append((min(l.x0 for l in group if lefts[round(l.x0)] >= min(max(lefts.values()), .1 * len(group))),
                               rights[int(.9 * (len(rights) - 1))], len(group)))
        # headings and last lines are short lines of a column, not a column
        self.edges = [e for e in self.edges if not any(o[0] <= e[0] + 2 and o[1] > e[1] and o[2] > 3 * e[2] for o in self.edges)]

    def few(self, line: Line) -> bool:
        return sum(e[2] for e in self.edges if e[0] - 2 <= line.x0 and line.x1 <= e[1] + 40) < 6

    def of(self, line: Line) -> tuple[float, float]:
        inside = [e for e in self.edges if e[0] - 2 <= line.x0 and line.x1 <= e[1] + 4]
        if inside:
            return min(inside, key=lambda e: e[1] - e[0])[:2]
        best = max(self.edges, default=None, key=lambda e: (min(e[1], line.x1) - max(e[0], line.x0)
                                                            - .2 * abs((e[1] - e[0]) - (line.x1 - line.x0)), e[2]))
        return best[:2] if best else (line.x0, line.x1)


def _tables(lines: list[Line], columns: _Columns, body: float) -> None:
    """Marks the lines that are cells: rows with wide gaps, what follows the caption of a table, and runs of short lines with
    numbers or in a small letter (a table written column by column, the labels of a figure)."""
    text = [l for l in lines if l.kind == "text"]
    if not text:
        return

    at = {id(l): k for k, l in enumerate(text)}

    def narrow(line):
        left, right = columns.of(line)
        return line.x1 - line.x0 < .55 * (right - left)

    def goes_on(k):
        """Whether line ``k`` is the next one of a sentence left open."""
        a, b = text[k - 1], text[k]
        return (k > 0 and not marked[k - 1] and not rows[k - 1] and abs(a.size - b.size) < .75 and _open(a.text) and abs(a.x0 - b.x0) < 1.5 * a.size
                and not narrow(a) and (0 < a.y0 - b.y0 < 1.7 * a.size) and not _CAPTION.match(a.text) and len(a.cells) < 3)

    def justified(line):
        """A line stretched to both edges of its column: its gaps are all alike. With numbers in it, it could be a row, unless the
        line before was left open and starts at the same place: "(ALMEIDA, 2020;"."""
        left, right = columns.of(line)
        k = at[id(line)]
        gaps = [b.x0 - a.x1 for a, b in zip(line.words, line.words[1:]) if abs(a.size - b.size) < .75]
        return (line.x0 - left < line.size and right - line.x1 < line.size and len(gaps) >= 2 and max(gaps) < 1.7 * min(gaps)
                and (not any(c.isdigit() for c in line.text)
                     or k > 0 and _open(text[k - 1].text) and abs(text[k - 1].x0 - line.x0) < 1.5 * line.size and not narrow(text[k - 1])
                     and len(text[k - 1].cells) < 3 and sum(any(c.isalpha() for c in w.text) for w in line.words) >= .5 * len(line.words)))

    def row(line):
        if justified(line):
            return False
        return len(line.cells) >= 3 or len(line.cells) == 2 and (narrow(line) or any(c.isdigit() for c in line.cells[-1]))

    marked = [False] * len(text)
    rows = [False] * len(text)
    rows = [row(l) for l in text]
    for i, is_row in enumerate(rows):
        if is_row and (i and rows[i - 1] or i + 1 < len(rows) and rows[i + 1] or len(text[i].cells) >= 4):
            marked[i] = True
    i = 0
    while i < len(text):                                                # after a caption, until the text comes back
        if not _CAPTION.match(text[i].text):
            i += 1
            continue
        caption, k = text[i], i + 1
        while k < len(text) and k <= i + 5 and not marked[k] and abs(text[k].size - caption.size) < .75 and not _END.search(text[k - 1].text) \
                and 0 < text[k - 1].y0 - text[k].y0 < 1.7 * caption.size and not narrow(text[k - 1]):
            k += 1
        start = k
        while k < len(text) and not _SOURCE.match(text[k].text) and not _FIGURE.match(text[k].text) and not _CAPTION.match(text[k].text):
            if not marked[k] and not narrow(text[k]) and abs(text[k].size - body) < .75 and len(text[k].words) >= 5:
                break
            k += 1
        if k - start >= 2:
            marked[start:k] = [True] * (k - start)
        i = max(k, i + 1)
    i = 0
    while i < len(text):                                                # short lines in a row
        while i < len(text) and not marked[i] and goes_on(i):
            i += 1
        k = i
        while k < len(text) and (marked[k] or narrow(text[k]) and len(text[k].words) <= 8 and not goes_on(k)) and not _CAPTION.match(text[k].text):
            k += 1
        run = [n for n in range(i, k) if not marked[n]]
        if k - i >= 4 and run:
            digits = sum(any(c.isdigit() for c in text[n].text) for n in run)
            small = sum(text[n].size < body - .75 for n in run)
            sentence = sum(bool(_END.search(text[n].text)) for n in run)
            if (digits >= .4 * len(run) or small >= .8 * len(run)) and sentence <= .3 * len(run):
                for n in run:
                    marked[n] = True
        i = max(k, i + 1)
    for line, cell in zip(text, marked):
        if cell:
            line.kind = "table"


def blocks(pages: list[list[Line]], sizes, special=lambda text: "text") -> tuple[list[dict], list[dict]]:
    """``(elements, set_aside)``. An element is ``{"page", "kind", "lines"}``; ``special`` says "equation" or "code" of a line."""
    numbers = _line_numbers(pages)
    _furniture(pages, sizes)
    letters = Counter()
    for lines in pages:
        for line in lines:
            if line.kind == "text":
                letters[line.size] += len(line.text)
    body = max(letters, key=letters.get) if letters else 10
    columns = [_Columns(lines, width) for lines, (width, _) in zip(pages, sizes)]
    for lines, cols in zip(pages, columns):
        _tables(lines, cols, body)
    leading = defaultdict(list)
    for lines in pages:
        for a, b in zip(lines, lines[1:]):
            if a.kind == b.kind == "text" and a.size == b.size and 0 < a.y0 - b.y0 < 3 * a.size and min(a.x1, b.x1) > max(a.x0, b.x0):
                leading[a.size].append(a.y0 - b.y0)
    leading = {size: median(gaps) for size, gaps in leading.items()}
    indented = _indents(pages, columns, leading, body)

    elements: list[dict] = []
    aside = [{"page": page, "kind": "line_number", "text": text} for page, text in numbers]
    before: Line | None = None
    for lines, cols in zip(pages, columns):
        for line in lines:
            if line.kind in ("furniture", "line_number"):
                if line.kind == "furniture":
                    aside.append({"page": line.page, "kind": "header_or_footer", "text": line.text})
                continue
            kind = "table" if line.kind in ("table", "turned") else special(line.text)
            last = elements[-1] if elements else None
            if kind != "text":
                if kind == "table" and last and last["kind"] == "table" and last["page"] == line.page:
                    last["lines"].append(line)
                else:
                    elements.append({"page": line.page, "kind": kind, "lines": [line]})
                before = None
                continue
            if before and last and last["kind"] == "text" and not _breaks(before, line, cols, columns[before.page - 1], leading):
                last["lines"].append(line)
            elif waiting := _interrupted(elements, line, cols, columns, indented):
                waiting["lines"].append(line)
                elements.remove(waiting)
                elements.append(waiting)                                # the text goes on after what was in its way
            else:
                elements.append({"page": line.page, "kind": "text", "lines": [line]})
            before = line
    return elements, aside


def _indents(pages, columns, leading, body) -> bool:
    """Whether the paragraphs of the document start with an indent."""
    inside = flush = 0
    for lines, cols in zip(pages, columns):
        for a, b in zip(lines, lines[1:]):
            if a.kind == b.kind == "text" and a.size == b.size == body and not _open(a.text) and 0 < a.y0 - b.y0 < 1.3 * leading.get(body, 0):
                left, right = cols.of(b)
                if a.x1 < right - 4 * body and b.x1 - b.x0 > .7 * (right - left):
                    inside += b.x0 > left + .8 * body
                    flush += b.x0 <= left + .8 * body
    return inside > 2 * flush


def _interrupted(elements: list[dict], line: Line, cols, columns, indented: bool) -> dict | None:
    """The paragraph that a table, a figure or a note cut and ``line`` goes on with: the last one of the same letter that reaches the
    end of its column. A capital letter goes on only where paragraphs start with an indent and this line has none."""
    if _CAPTION.match(line.text) or _FIGURE.match(line.text) or _SOURCE.match(line.text) or _ITEM.match(line.text):
        return None
    small = not re.match(r"[A-ZÀ-Ú]", line.text)
    left, _ = cols.of(line)
    if not small and line.x0 > left + .5 * line.size:
        return None
    for element in reversed(elements[-14:]):
        if element["kind"] != "text":
            continue
        end = element["lines"][-1]
        if line.page - end.page > 1 or abs(end.size - line.size) >= .75 or len(end.words) < 4:
            continue
        if _CAPTION.match(element["lines"][0].text) or _FIGURE.match(element["lines"][0].text):
            continue
        _, right = columns[end.page - 1].of(end)
        full = end.x1 > right - 2 * end.size
        if _open(end.text):
            if full:
                return element
        elif not small:
            return element if full and indented and element is not elements[-1] else None
    return None


def _open(text: str) -> bool:
    return not _END.search(text)


def _breaks(before: Line, line: Line, cols: _Columns, cols_before: _Columns, leading: dict) -> bool:
    """Whether ``line`` starts another paragraph."""
    if abs(before.size - line.size) >= .75:
        return True
    if _SOURCE.match(line.text):
        return True
    if line.text[0] in "•●▪■◦‣∙·➢✓":
        return True
    if cols_before.few(before) and not _open(before.text):
        return True                                                     # too few lines to know where the column ends
    left_before, right_before = cols_before.of(before)
    left, _ = cols.of(line)
    size = line.size
    first = line.words[0]
    fits = before.x1 + .3 * size + (first.x1 - first.x0) < right_before - .3 * size   # the word had room and yet went down
    below = line.page == before.page and before.y0 > line.y0 and min(before.x1, line.x1) > max(before.x0, line.x0)
    if below:
        if before.y0 - line.y0 > 1.45 * leading.get(size, 1.2 * size):
            return True
        if line.x0 > before.x0 + .8 * size and not _open(before.text):
            return True
    elif line.x0 > left + .8 * size and not _open(before.text) or _CAPTION.match(line.text) or _FIGURE.match(line.text):
        return True
    if fits:
        return not _open(before.text) or bool(re.match(r"[A-ZÀ-Ú]", line.text)) or before.x1 < left_before + .5 * (right_before - left_before)
    return False
