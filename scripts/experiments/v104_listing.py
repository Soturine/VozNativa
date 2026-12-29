#!/usr/bin/env python3
"""v0.104 conference: the pages of ``docx extract --list`` hold every paragraph once, and a word exchanged gives the copy that the whole text gives
(docs/releases/v0.104/PLAN.md). Prints counts only.

    python scripts/experiments/v104_listing.py [--out report.json]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts" / "experiments")]
from v101_word_notes import free  # noqa: E402
from voznativa import documents, docx  # noqa: E402

FOLDERS = {"docx-v099": "v099/WORD_FILES_MANIFEST.json", "docx-v101": "v101/WORD_NOTES_MANIFEST.json", "docx-v101-second": "v101/WORD_NOTES_SECOND_MANIFEST.json"}


def pages(path: Path) -> list[str]:
    out, start = [], None
    while True:
        out.append(documents.listing(path, start, warnings=True))
        after = re.search(r"--from (\S+)$", out[-1])
        if not after:
            return out
        start = after[1]


def exchange(e: dict, rnd: random.Random) -> tuple[list, str] | None:
    """A word that is there once, outside the fixed pieces, exchanged: as a pair, and as the whole text."""
    text = e["text"]
    once = [text[a:b] for a, b in free(text, e.get("fixed", [])) if re.fullmatch(r"[^\W\d_]{4,}", text[a:b]) and text.count(text[a:b]) == 1]
    if not once:
        return None
    word = rnd.choice(once)
    return [[word, word + "s"]], text.replace(word, word + "s")


def one(path: Path, rnd: random.Random) -> Counter:
    ir = docx.extract(path, other_parts=True)
    rows = [e for e in [*ir["elements"], *ir["other_parts"]] if e["text"].strip()]
    said = pages(path)
    lines = [line for page in said for line in page.split("\n")]
    expected = [documents._row(e) for e in rows]
    got = [line for line in "\n".join(lines).split("\n") if re.match(r"(?:p\d+|\w+:p\d+)(?: |$)", line)]
    row = Counter(files=1, pages=len(said), paragraphs=len(rows), lost=got != "\n".join(expected).split("\n"), long=sum(len(p) > documents.PAGE * 1.05 for p in said),
                  letters=sum(len(e["text"]) for e in rows), json=len(json.dumps(ir, ensure_ascii=False, indent=2)), listed=sum(map(len, said)))
    asked = {e["id"]: x for e in rows if (e["editable"] or e.get("in_place")) and (x := exchange(e, rnd))}
    if asked:
        with tempfile.TemporaryDirectory() as folder:
            a, b = Path(folder) / "pairs.docx", Path(folder) / "whole.docx"
            docx.apply(path, {k: v[0] for k, v in asked.items()}, a)
            docx.apply(path, {k: v[1] for k, v in asked.items()}, b)
            row.update(exchanges=len(asked), copies_differ=a.read_bytes() != b.read_bytes())
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out")
    args = ap.parse_args()
    rnd, total, errors = random.Random(104), Counter(), {}
    for folder, manifest in FOLDERS.items():
        for item in json.loads((ROOT / "evals" / manifest).read_text(encoding="utf-8"))["items"]:
            path = Path("~/.voznativa").expanduser() / folder / f"{item['record']}.docx"
            try:
                total.update(one(path, rnd))
            except Exception as error:  # noqa: BLE001 - the conference counts what was not handled
                errors[path.stem] = f"{type(error).__name__}: {error}"[:200]
    report = {**total, "errors": errors}
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
