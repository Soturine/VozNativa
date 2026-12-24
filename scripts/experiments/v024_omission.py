#!/usr/bin/env python3
"""v0.24 F1: what ``compare`` says when a run of consecutive units is removed and nothing else changes.

The offline campaign (R9) removes one sentence from the middle of each text. This measure removes runs of one to eight
ledger units, from the middle and from both ends, and adds changes that lose nothing (two sentences joined, a sentence
moved), which must not be reported as a removed sentence. Same seed for every version of the code. Output goes outside
the checkout: the cases hold passages of the corpora.

    python scripts/experiments/v024_omission.py --out <file> --corpora fire-trial literary news [--sample 40]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

SEED, RUNS = 24, (1, 2, 4, 6, 8)
DROPPED = {"sentence_dropped", "possible_omission", "sentence_not_carried"}


def _without(text: str, units: list[str], first: int, last: int) -> str | None:
    """``text`` without the units ``first``..``last``, everything else untouched; None when they are not found."""
    at, spans = 0, []
    for u in units:
        k = text.find(u, at)
        if k < 0:
            return None
        spans.append((k, k + len(u)))
        at = k + len(u)
    return (text[:spans[first][0]] + text[spans[last][1]:].lstrip(" ")).strip()


def cases(text: str, rng: random.Random):
    from voznativa import ledger
    units = [e.sentence.text for e in ledger.build(text).entries]
    n = len(units)
    for size in RUNS:
        if n >= size + 4:
            first = rng.randrange(2, n - size - 1)
            yield f"middle_{size}", True, units[first:first + size], _without(text, units, first, first + size - 1)
    if n >= 5:
        yield "last_1", True, units[-1:], _without(text, units, n - 1, n - 1)
        yield "first_1", True, units[:1], _without(text, units, 0, 0)
        k = rng.randrange(1, n - 1)
        a, b = units[k - 1], units[k]
        if a.endswith(".") and a + " " + b in text and b[:1].isupper() and re.match(r"[A-ZÀ-Ý][a-zà-ÿ]+\s", b):
            yield "joined", False, [a, b], text.replace(a + " " + b, a[:-1] + "; " + b[:1].lower() + b[1:], 1)


def measure(path: str, sample: int) -> dict:
    from voznativa.compare import compare
    rows = [json.loads(line) for line in Path(path).expanduser().read_text(encoding="utf-8").splitlines()]
    rng = random.Random(SEED)
    rng.shuffle(rows)
    counts, missed = Counter(), []
    for row in rows[:sample]:
        for kind, removed, units, candidate in cases(row["text"], random.Random(f"{SEED}-{row['id']}")):
            if not candidate or candidate == row["text"] or (removed and sum(len(u.split()) for u in units) < 3):
                continue
            report = compare(row["text"], candidate)
            silent = report["status"] == "no_deterministic_issues"
            named = any(i["code"] in DROPPED for i in report["issues"])
            counts[kind, "n"] += 1
            counts[kind, "silent"] += silent
            counts[kind, "named"] += named
            if (removed and silent) or (not removed and named):
                missed.append({"id": row["id"], "kind": kind, "status": report["status"], "units": units})
    return {"counts": {f"{k}.{m}": v for (k, m), v in sorted(counts.items())}, "cases": missed}


def main(argv=None) -> int:
    from v024_conference import CORPORA
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--corpora", nargs="+", choices=tuple(CORPORA), required=True)
    ap.add_argument("--sample", type=int, default=40)
    args = ap.parse_args(argv)
    out = Path(args.out).expanduser().resolve()
    if ROOT in out.parents:
        raise SystemExit("--out must be outside the checkout (it holds passages of the corpora)")
    report = {name: measure(CORPORA[name], args.sample) for name in args.corpora}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, r in report.items():
        print(name, r["counts"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
