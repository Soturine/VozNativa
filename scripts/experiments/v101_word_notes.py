#!/usr/bin/env python3
"""v0.101 conference: one letter changed in each note of public Word files, and ten words in a row traded in each formatted paragraph (docs/releases/v0.101/PLAN.md).
Prints counts only.

    python scripts/experiments/v101_word_notes.py [--root <checkout of another version>] [--only sentences] [--second] [--out report.json]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = Path("~/.voznativa/docx-v101").expanduser()
MANIFEST = "WORD_NOTES_MANIFEST.json"
TEXT = re.compile(r"(<w:t(?:\s[^>]*)?>)[^<]*(</w:t>)")
NEW = "o grupo voltou à margem depois que a água baixou e contou tudo"


def free(text: str, fixed: list) -> list:
    """The words outside the pieces that may not change."""
    closed, at = [], 0
    for piece in fixed:
        found = text.find(piece, at)
        if found >= 0:
            closed.append((found, found + len(piece)))
            at = found + len(piece)
    return [m.span() for m in re.finditer(r"\S+", text) if all(m.end() <= a or m.start() >= b for a, b in closed)]


def letter(e: dict, rnd: random.Random) -> str | None:
    text = e["text"]
    words = [(a, b) for a, b in free(text, e.get("fixed", [])) if re.fullmatch(r"[^\W\d_]{5,}", text[a:b])]
    if not words:
        return None
    at = rnd.choice(words)[0] + 2
    return text[:at] + ("x" if text[at] != "x" else "y") + text[at + 1:]


def sentence(e: dict, rnd: random.Random) -> str | None:
    text, words = e["text"], free(e["text"], e.get("fixed", []))
    rows = [i for i in range(1, len(words) - 10) if text[words[i][0]:words[i + 9][1]].split() == [text[a:b] for a, b in words[i:i + 10]]]
    if not rows:
        return None
    i = rnd.choice(rows)
    return text[:words[i][0]] + NEW + text[words[i + 9][1]:]


def deliver(docx, path: Path, edits: dict, touched: str) -> tuple[int, int]:
    """(refused, wrong) of these edits; ``touched`` says which parts of the file may change."""
    fit, kept = docx.fitting(path, edits)
    for item in kept:
        WHY[re.sub(r"'.*?'", "…", item["reason"])[:70]] += 1
    if not fit:
        return len(kept), 0
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "copy.docx"
        docx.apply(path, fit, copy)
        was, now = (texts(docx, p) for p in (path, copy))
        wrong = sum(now.get(i) != fit.get(i, text) for i, text in was.items()) + (was.keys() != now.keys())
        with zipfile.ZipFile(path) as a, zipfile.ZipFile(copy) as b:
            wrong += a.namelist() != b.namelist()
            for name in a.namelist():
                x, y = a.read(name), b.read(name)
                if x != y:
                    frame = [TEXT.sub(r"\1\2", z.decode("utf-8")).replace(' xml:space="preserve"', "") for z in (x, y)]
                    wrong += not re.search(touched, name) or frame[0] != frame[1]
    return len(kept), wrong


def texts(docx, path: Path) -> dict:
    ir = docx.extract(path, other_parts=True)
    return {e["id"]: e["text"] for e in [*ir["elements"], *ir.get("other_parts", [])]}


WHY: Counter = Counter()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--only", choices=["notes", "sentences"])
    ap.add_argument("--second", action="store_true", help="the ten files of the confirmation")
    ap.add_argument("--out")
    args = ap.parse_args()
    files, manifest = (FILES.with_name("docx-v101-second"), "WORD_NOTES_SECOND_MANIFEST.json") if args.second else (FILES, MANIFEST)
    sys.path.insert(0, str(Path(args.root).resolve()))
    from voznativa import docx
    rnds = {"notes": random.Random(101), "sentences": random.Random(101)}
    total, words, errors = {k: Counter() for k in rnds if args.only in (None, k)}, Counter(), {}
    for item in json.loads((ROOT / "evals" / "v101" / manifest).read_text(encoding="utf-8"))["items"]:
        path = files / f"{item['record']}.docx"
        try:
            ir = docx.extract(path, other_parts=True)
            notes = [e for e in ir["other_parts"] if e["kind"] in ("footnote", "endnote")]
            for e in notes:
                words["open" if e.get("editable") or e.get("in_place") else "closed"] += len(e["text"].split())
            plans = {"notes": ([e for e in notes if e.get("editable") or e.get("in_place")], letter, r"notes\.xml$"),
                     "sentences": ([e for e in ir["elements"] if e.get("in_place")], sentence, r"document\.xml$")}
            for kind in total:
                elements, change, touched = plans[kind]
                edits = {e["id"]: new for e in elements if (new := change(e, rnds[kind]))}
                if edits:
                    refused, wrong = deliver(docx, path, edits, touched)
                    total[kind].update(files=1, tried=len(edits), refused=refused, wrong=wrong)
        except Exception as error:  # noqa: BLE001 - the conference counts what was not handled
            errors[str(item["record"])] = f"{type(error).__name__}: {error}"[:200]
    report = {"note_words": dict(words), **{k: dict(v) for k, v in total.items()}, "errors": errors, "why": dict(WHY)}
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
