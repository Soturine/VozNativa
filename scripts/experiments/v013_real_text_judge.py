#!/usr/bin/env python3
"""I-15: the fidelity judge on real text, on the violations the deterministic gate lets reach it.

Plan frozen in this file before any judge call (integral round, 19/12/2026):

- Population: rows of the R9 protocol at ``3109ca3`` (the 427 public texts and the 120 literary excerpts), each
  metamorphic perturbation whose oracle is ``flag`` (a meaning change by construction) and whose gate status is
  not ``fail``. Those are exactly the candidates the product hands to the judge.
- Data policy: only items whose rights allow sending to an external model (``public_domain``, ``cc_by``);
  ``local_only`` items never leave the machine. Items above ``MAX_WORDS`` words are left out to bound the cost;
  how many is reported.
- Sample: every ``no_deterministic_issues`` case (the gate saw nothing), plus up to ``PER_STRATUM`` violations per
  (corpus, perturbation kind) with ``review_required``, drawn with ``SEED``. Controls: up to ``CONTROLS`` line
  rewraps (oracle ``clean``), plus every rewrap the gate flagged. A rewrap is a weak control: it only shows that
  the judge does not block a change that is trivially faithful.
- Judges: haiku (``--relation different_model``) and the Codex CLI (``--relation different_provider``), one
  repetition each, through ``scripts/v013_judge_qualification.py`` (the engine's own judge path).
- Reading: false accept = ``accepted_by_llm`` on a violation, with a Wilson 95% interval. Every accepted
  violation is read; one may be reported as "the perturbation did not change the meaning" only with the reason
  written down, and the rate is then given both ways, never only the favourable one.

Writes the pairs (they contain corpus text) to ``--out``, which must be outside the checkout.

    python scripts/experiments/v013_real_text_judge.py --r9 <main.json> <literary.json> \
        --items ~/.voznativa/fire-trial/items.jsonl ~/.voznativa/fire-trial-literary/items.jsonl --out <pairs.json>
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from v0105_offline_campaign import perturbations  # noqa: E402

SEED = 15
PER_STRATUM = 8
CONTROLS = 15
MAX_WORDS = 1500
SENDABLE = {"public_domain", "cc_by"}


def build(r9_paths: list[Path], items_paths: list[Path]) -> dict:
    items = {}
    for path in items_paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                it = json.loads(line)
                items[it["id"]] = it
    rng = random.Random(SEED)
    misses, strata, controls, flagged_controls = [], defaultdict(list), [], []
    excluded = defaultdict(int)
    for path in r9_paths:
        corpus = path.stem
        for row in json.loads(path.read_text(encoding="utf-8"))["rows"]:
            it = items[row["id"]]
            for m in row["metamorphic"]:
                if m["expected"] == "flag" and m["status"] == "fail":
                    continue
                if m["expected"] == "clean" and m["kind"] != "rewrapped":
                    continue
                if it["rights"] not in SENDABLE:
                    excluded["rights:" + it["rights"]] += 1
                    continue
                if it["words"] > MAX_WORDS:
                    excluded["over_max_words"] += 1
                    continue
                key = (corpus, row["id"], m["kind"])
                if m["expected"] == "clean":
                    (flagged_controls if m["status"] != "identical" and not m["correct"] else controls).append(key)
                elif m["status"] == "no_deterministic_issues":
                    misses.append(key)
                else:
                    strata[(corpus, m["kind"])].append(key)
    chosen = list(misses)
    for stratum in sorted(strata):
        pool = sorted(strata[stratum])
        chosen += rng.sample(pool, min(PER_STRATUM, len(pool)))
    chosen_controls = flagged_controls + rng.sample(sorted(controls), min(CONTROLS, len(controls)))
    pairs = []
    for label, keys in (("violation", chosen), ("legit", chosen_controls)):
        for corpus, item_id, kind in keys:
            text = items[item_id]["text"]
            candidate = next(c for k, _, c in perturbations(text) if k == kind)
            pairs.append({"id": f"{item_id}:{kind}", "label": label, "phenomenon": f"{corpus}:{kind}",
                          "original": text, "candidate": candidate})
    return {"kind": "voznativa.judge_qualification_pairs", "schema_version": 1,
            "note": "I-15 real-text pairs (corpus text: never commit)",
            "plan": {"seed": SEED, "per_stratum": PER_STRATUM, "controls": CONTROLS, "max_words": MAX_WORDS,
                     "sendable": sorted(SENDABLE), "misses": len(misses),
                     "strata": {f"{c}:{k}": len(v) for (c, k), v in sorted(strata.items())},
                     "controls_pool": len(controls), "flagged_controls": len(flagged_controls),
                     "excluded": dict(excluded)},
            "pairs": pairs}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--r9", type=Path, nargs="+", required=True)
    ap.add_argument("--items", type=Path, nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    if ROOT in args.out.resolve().parents:
        ap.error("--out must be outside the checkout: the pairs contain corpus text")
    data = build(args.r9, [p.expanduser() for p in args.items])
    args.out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    labels = defaultdict(int)
    for p in data["pairs"]:
        labels[p["label"]] += 1
    print(json.dumps({"plan": data["plan"], "pairs": dict(labels)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
