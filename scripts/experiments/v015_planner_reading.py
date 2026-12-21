#!/usr/bin/env python3
"""F3 (v0.15, A7 part 3): list the sentences the planner would edit unprompted in scientific discussions, for a
reading with the rubric frozen in ``docs/releases/v0.15/PLAN_F1_F2.md``.

For each item whose plan decision is ``edit`` (``route`` then ``plan``, as in the offline campaign), every sentence
with an operation other than ``keep`` is written with its reasons to ``<out>/f3-<corpus>.jsonl`` (outside the
checkout: it holds sentences of the corpus), with an empty ``label`` for the reader to fill. ``--summary`` counts a
labelled file.

    python scripts/experiments/v015_planner_reading.py --corpus science --out <dir>
    python scripts/experiments/v015_planner_reading.py --summary <dir>/f3-science.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

CORPORA = {"science": "~/.voznativa/fire-trial-science/items.jsonl",
           "science-2023": "~/.voznativa/fire-trial-science-2023/items.jsonl"}
LABELS = ("justified", "debatable", "unjustified", "meaning_risk")


def extract(corpus: str, out: Path) -> dict:
    from voznativa import planner
    from voznativa.planner import plan
    from voznativa.router import route
    rows, items, edited = [], 0, 0
    for line in Path(CORPORA[corpus]).expanduser().read_text(encoding="utf-8").splitlines():
        it = json.loads(line)
        items += 1
        p = plan(it["text"], route(it["text"]))
        if p["decision"] != "edit":
            continue
        edited += 1
        full = {x.index: x.text for x in planner.sentences(planner.canonical(it["text"]))}
        for s in p["sentences"]:
            if s["op"] == "keep":
                continue
            rows.append({"id": it["id"], "sentence": s["index"], "op": s["op"], "text": full.get(s["index"]),
                         "reasons": [{"id": r.get("id", r.get("family")), "match": r.get("text"),
                                      "suggestion": r.get("suggestion")} for r in s.get("reasons", [])], "label": None, "note": None})
    out.mkdir(parents=True, exist_ok=True)
    with (out / f"f3-{corpus}.jsonl").open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return {"items": items, "edited": edited, "sentences": len(rows),
            "by_reason": dict(Counter(x["id"] for r in rows for x in r["reasons"]).most_common())}


def summary(path: Path) -> dict:
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x]
    by_reason = {}
    for r in rows:
        for x in r["reasons"]:
            by_reason.setdefault(x["id"], Counter())[r["label"]] += 1
    return {"sentences": len(rows), "labels": dict(Counter(r["label"] for r in rows)),
            "by_reason": {k: dict(v) for k, v in by_reason.items()}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--corpus", choices=tuple(CORPORA))
    ap.add_argument("--out")
    ap.add_argument("--summary")
    args = ap.parse_args(argv)
    if args.summary:
        print(json.dumps(summary(Path(args.summary)), ensure_ascii=False, indent=1))
        return 0
    out = Path(args.out).expanduser().resolve()
    if ROOT in out.parents or out == ROOT:
        raise SystemExit("--out must be outside the checkout")
    print(json.dumps(extract(args.corpus, out), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
