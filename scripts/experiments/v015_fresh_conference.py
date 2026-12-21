#!/usr/bin/env python3
"""F1 (v0.15, A7 part 1): the I-18 injectors, unchanged, on the fresh conference corpora and, as today's baseline,
on the development corpora. Plan: ``docs/releases/v0.15/PLAN_F1_F2.md`` (frozen before the first run).

The injectors, seed, per-type cap and oracle are those of ``v013_injected_errors.py``; only the corpus list and
the role of each corpus change. Output (passages of the corpora) goes outside the checkout.

    python scripts/experiments/v015_fresh_conference.py --out <dir outside the checkout>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import v013_injected_errors as i18  # noqa: E402

ROLES = {"fire-trial": "development", "news": "development", "literary": "development", "science": "development",
         "news-fresh": "conference", "science-2023": "conference"}
CORPORA = {"fire-trial": "~/.voznativa/fire-trial/items.jsonl", "news": "~/.voznativa/fire-trial-news/items.jsonl",
           "literary": "~/.voznativa/fire-trial-literary/items.jsonl",
           "science": "~/.voznativa/fire-trial-science/items.jsonl",
           "news-fresh": "~/.voznativa/fire-trial-news-fresh/items.jsonl",
           "science-2023": "~/.voznativa/fire-trial-science-2023/items.jsonl"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    out = Path(args.out).expanduser().resolve()
    if i18.ROOT in out.parents or out == i18.ROOT:
        raise SystemExit("--out must be outside the checkout (it holds passages of the corpora)")
    i18.CORPORA = CORPORA
    report = i18.run(out)
    for name, c in report["corpora"].items():
        c["role"] = ROLES[name]
    report["kind"] = "voznativa.v015_f1_fresh_conference"
    (out / "i18.json").unlink()
    (out / "f1.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, c in report["corpora"].items():
        print(name, c["role"], "texts:", c["texts"], "published-text signals:", len(c["published_signals"]))
        for kind, t in c["types"].items():
            print(f"  {kind:24} {t['caught']}/{t['n']}  {t['wilson']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
