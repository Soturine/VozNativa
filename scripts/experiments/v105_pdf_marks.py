#!/usr/bin/env python3
"""Conference of v0.105 (docs/releases/v0.105/PLAN.md): the short list of a PDF and the comments over quoted words. Prints counts only.

    python scripts/experiments/v105_pdf_marks.py FOLDER OUT.json

The place of a mark is judged by a reader that is not ours: pdfium is asked which letters are in the middle third of each box written in the copy (the top and the foot of
a box touch the letters of the lines beside it). The page is also drawn before
and after, and outside the boxes no point may change.
"""
from __future__ import annotations

import difflib
import json
import random
import re
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

import numpy
import pypdf
import pypdfium2

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voznativa import documents, pdf, pdf_marks  # noqa: E402
from voznativa.diagnose import diagnose  # noqa: E402

SEED, EACH, SIZES, SCALE = 105, 30, (3, 6, 12), 1.0


def bare(text: str) -> str:
    return "".join(c for c in pdf.normalise(text).lower() if c.isalnum())


def whole_list(path: Path) -> list[str]:
    rows, start = [], None
    while True:
        said = documents.listing(path, start)
        more = re.search(r"^Faltam \d+ parágrafos: repita com --from (\S+)$", said, re.M)
        rows += said[:more.start() if more else None].rstrip("\n").split("\n")
        if not more:
            return rows
        start = more[1]


def notes_of(page) -> list:
    found = page.get("/Annots")
    return [a.get_object() for a in (found.get_object() if found is not None else None) or []]


def drawn(document, number: int):
    return numpy.asarray(document[number].render(scale=SCALE, may_draw_forms=True).to_pil().convert("RGB")).astype(int)


def one(path: Path, rnd: random.Random, folder: Path) -> tuple[Counter, list]:
    count, wrong = Counter(files=1), []
    ir = pdf.extract(path)
    rows = whole_list(path)
    expected = [e for e in ir["elements"] if e["text"].strip()]
    named = Counter(r.split(" ")[0] for r in rows)
    lost = [e["id"] for e in expected if e["type"] == "paragraph" and (named[e["id"]] != 1 or not any(
        r.startswith(e["id"] + " ") and r.endswith(e["text"].strip()) for r in rows))]
    count.update(paragraphs=len(expected), lost=len(lost))
    text, _ = documents.read(path)
    warned = documents.listing(path, warnings=True, limit=10**9).split("\n")
    count.update(warnings=len(diagnose(text)["diagnostics"]), warnings_listed=sum(r.startswith("    ! ") for r in warned))
    long = [e for e in ir["elements"] if e["type"] == "paragraph" and len(e["text"].split()) >= 15]
    notes, letters = [], pdf_marks.read(path, pdf.normalise, pdf._line_kind)
    for e in rnd.sample(long, min(EACH, len(long))):
        words, size = e["text"].split(), rnd.choice(SIZES)
        at = rnd.randrange(len(words) - size + 1)
        note = {"page": e["page"], "quote": " ".join(words[at:at + size]), "text": f"Comentário nº {len(notes) + 1}: “ação”"}
        count["asked"] += 1
        try:
            pdf_marks.locate(letters, note["quote"], note["page"], pdf.normalise)
        except ValueError as error:
            kind = "not_found" if " is 0 times" in str(error) else "repeated"
            count[kind + ("_two_pages" if e.get("last_page") and kind == "not_found" else "")] += 1
            wrong += [["not_found", path.name, note["page"], note["quote"]]] if kind == "not_found" else []
            continue
        notes.append(note)
    if not notes:
        return count, wrong
    copy = folder / path.name
    began = time.perf_counter()
    try:
        pdf.annotate(path, notes, copy)
    except ValueError as error:
        count["refused_whole"] += 1
        return count, [*wrong, ["refused", path.name, str(error)[:200]]]
    count["seconds"] += time.perf_counter() - began
    old, new = pypdf.PdfReader(str(path)), pypdf.PdfReader(str(copy))
    before, after = pypdfium2.PdfDocument(str(path)), pypdfium2.PdfDocument(str(copy))
    found = {}
    for number, page in enumerate(new.pages):
        kept, had = notes_of(page), notes_of(old.pages[number])
        ours = kept[len(had):]
        count["annotations_lost"] += [str(a.get("/Subtype")) for a in kept[:len(had)]] != [str(a.get("/Subtype")) for a in had]
        if not ours:
            continue
        reader, boxes = after[number].get_textpage(), []
        for mark in ours:
            quads = [float(v) for v in mark["/QuadPoints"]]
            these = [(quads[i], quads[i + 5], quads[i + 2], quads[i + 1]) for i in range(0, len(quads), 8)]
            boxes += these
            found[mark["/Contents"]] = found.get(mark["/Contents"], "") + "".join(reader.get_text_bounded(a, b + (d - b) / 3, c, d - (d - b) / 3) for a, b, c, d in these)
        same = drawn(before, number), drawn(after, number)
        height, spare = same[0].shape[0], 2
        apart = (same[0] != same[1]).any(axis=2)
        count["pages_marked"] += 1
        x, y = before[number].get_mediabox()[0], before[number].get_mediabox()[1]
        if before[number].get_rotation() or before[number].get_cropbox() != before[number].get_mediabox():
            count["pages_not_compared"] += 1
            continue
        for a, b, c, d in boxes:
            apart[max(0, int(height - (d - y) * SCALE) - spare):int(height - (b - y) * SCALE) + spare, max(0, int((a - x) * SCALE) - spare):int((c - x) * SCALE) + spare] = False
        if apart.any():
            count["pages_changed_outside"] += 1
            wrong.append(["outside", path.name, number + 1, int(apart.sum())])
    for note in notes:
        there, asked = bare(found.get(note["text"], "")), bare(note["quote"])
        alike = difflib.SequenceMatcher(None, there, asked, autojunk=False).ratio()
        count.update(marked=1, exact=there == asked, wrong_place=alike < .8)
        if there != asked:
            wrong.append(["place" if alike < .8 else "edge", path.name, note["page"], note["quote"], found.get(note["text"], "")])
    before.close()
    after.close()
    return count, wrong


def main() -> int:
    rnd, total, wrong = random.Random(SEED), Counter(), []
    with tempfile.TemporaryDirectory() as folder:
        for path in sorted(Path(sys.argv[1]).expanduser().rglob("*.pdf")):
            try:
                count, bad = one(path, rnd, Path(folder))
            except Exception as error:  # noqa: BLE001 - counted, and read afterwards
                count, bad = Counter(errors=1), [["error", path.name, type(error).__name__, str(error)[:200]]]
            total += count
            wrong += bad
    Path(sys.argv[2]).write_text(json.dumps({"total": dict(total), "wrong": wrong}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dict(total)), Counter(w[0] for w in wrong))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
