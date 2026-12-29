#!/usr/bin/env python3
"""v0.99 conference: one letter of one word changed in each formatted paragraph of public Word files (docs/releases/v0.99/PLAN.md). Prints counts only.

    python scripts/experiments/v099_public_word.py [--out report.json]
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
sys.path.insert(0, str(ROOT))
from voznativa import docx  # noqa: E402

FILES = Path("~/.voznativa/docx-v099").expanduser()


def one(path: Path, rnd: random.Random) -> dict:
    before = docx.extract(path)
    words, edits = Counter(), {}
    for e in before["elements"]:
        n = len(e["text"].split())
        if n < 8:
            continue
        words["whole" if e["editable"] else "in_place" if e.get("in_place") else "closed"] += n
        spots = [m for m in re.finditer(r"[^\W\d_]{5,}", e["text"])] if e.get("in_place") else []
        if spots:
            at = rnd.choice(spots).start() + 2
            edits[e["id"]] = e["text"][:at] + ("x" if e["text"][at] != "x" else "y") + e["text"][at + 1:]
    fit, kept = docx.fitting(path, edits)
    row = {"words": dict(words), "tried": len(edits), "refused": len(kept), "why": Counter(re.sub(r"'.*?'", "…", k["reason"])[:60] for k in kept), "delivered": 0, "wrong": 0}
    if fit:
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "copy.docx"
            report = docx.apply(path, fit, copy)
            after = {e["id"]: e for e in docx.extract(copy)["elements"]}
            row["delivered"] = len(report["edited"])
            row["wrong"] = sum(after[e["id"]]["text"] != fit.get(e["id"], e["text"]) for e in before["elements"]) + (docx.check(path, copy, allowed=list(fit))["status"] != "PASS")
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out")
    args = ap.parse_args()
    rnd, rows, errors = random.Random(99), {}, {}
    for item in json.loads((ROOT / "evals" / "v099" / "WORD_FILES_MANIFEST.json").read_text(encoding="utf-8"))["items"]:
        name = str(item["record"])
        try:
            rows[name] = one(FILES / f"{name}.docx", rnd)
        except Exception as error:  # noqa: BLE001 - the conference counts what was not handled
            errors[name] = f"{type(error).__name__}: {error}"[:200]
    words = sum((Counter(r["words"]) for r in rows.values()), Counter())
    total = {k: sum(r[k] for r in rows.values()) for k in ("tried", "refused", "delivered", "wrong")}
    report = {"files": len(rows), "errors": errors, "words": dict(words), **total, "why": dict(sum((r["why"] for r in rows.values()), Counter()))}
    if args.out:
        Path(args.out).write_text(json.dumps({**report, "by_file": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
