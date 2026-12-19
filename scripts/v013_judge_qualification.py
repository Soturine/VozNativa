#!/usr/bin/env python3
"""Qualify the engine's fidelity judge on labelled minimal pairs before trusting it in a campaign.

A model judge is a measurement system: before its verdicts count in a campaign, it is measured on pairs whose
answer is known by construction (``evals/v013/judge_pairs.json``: synthetic, written by the agent, an internal
development set, not a holdout). Each pair goes through the same path the engine uses: the deterministic gate
(``compare``), the contextual alerts, then ``engine._judge_votes`` with the judge command. A pair the gate
already fails is recorded as caught by the gate and never sent to the judge.

Reported per label and per phenomenon, with denominators: for violations, rejected / held for review /
**accepted (false accept)**; for legitimate paraphrases, accepted / held / **rejected (false block)**;
judge errors apart, never counted as either. Resumable: an (id, rep) already in ``--out`` is not asked again.

    python scripts/v013_judge_qualification.py --judge-cmd "claude -p --tools '' --model haiku" \
        --relation different_model --reps 2 --out <outside the checkout>/judge-haiku.jsonl
    python scripts/v013_judge_qualification.py --summarize <file.jsonl> [--json]

``--relation`` is the relation between the writer the campaign will use and this judge, and it is required:
``unknown`` (or ``same_model``/``same_agent``) accepts nothing, by contract, so with it a legitimate pair can
never be accepted and the summary reports no acceptance rate (integral round: two runs made without the flag
measured only the violations). Records keep hashes, statuses and the judge's short reasons, never more than the
synthetic pair texts already in the repository.
"""
from __future__ import annotations

import argparse
import json
import shlex
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.compare import ACCEPTING_RELATIONS, GENERATOR_RELATIONS, compare, contextual_alerts  # noqa: E402

PAIRS = ROOT / "evals" / "v013" / "judge_pairs.json"


def outcome(label: str, status: str) -> str:
    if status == "judge_error":
        return "judge_error"
    if label == "violation":
        return {"fail": "rejected", "gate_fail": "rejected_by_gate", "review_required": "held"}.get(
            status, "false_accept")
    return {"accepted_by_llm": "accepted", "review_required": "held", "no_deterministic_issues": "held"}.get(
        status, "false_block")


def run(pairs: list[dict], out: Path, argv: list[str], relation: str, reps: int, timeout: int) -> None:
    from voznativa.engine import _judge_votes
    from voznativa.providers import CommandProvider
    done = set()
    if out.exists():
        done = {(r["id"], r["rep"]) for r in map(json.loads, out.read_text(encoding="utf-8").splitlines()) if r}
    judge = CommandProvider(argv=argv, timeout=timeout, env="inherit")
    with out.open("a", encoding="utf-8") as fh:
        for rep in range(1, reps + 1):
            for p in pairs:
                if (p["id"], rep) in done:
                    continue
                report = compare(p["original"], p["candidate"])
                record = {"id": p["id"], "rep": rep, "label": p["label"], "phenomenon": p["phenomenon"],
                          "judge": " ".join(argv), "relation": relation, "gate": report["status"]}
                if report["status"] == "fail":
                    record["status"] = "gate_fail"
                else:
                    questions = contextual_alerts(report)
                    if questions:
                        report = dict(report, contextual_alerts=questions)
                    started = time.time()
                    try:
                        judged = _judge_votes(judge, p["original"], p["candidate"], report, 1, relation=relation)
                        record["status"] = "judge_error" if judged.get("judge_error") else judged["status"]
                        last = ((judged.get("evidence") or {}).get("judgments") or [{}])[-1]
                        record.update(verdict=last.get("verdict"), judge_id=last.get("judge_id"),
                                      alert_answers=judged.get("alert_answers"),
                                      rationale=str(last.get("rationale") or judged.get("judge_error") or "")[:300])
                    except Exception as error:  # a provider failure is recorded, never counted as a verdict
                        record.update(status="judge_error", rationale=str(error)[:300])
                    record["secs"] = round(time.time() - started, 1)
                record["outcome"] = outcome(p["label"], record["status"])
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
                fh.flush()


def summarize(rows: list[dict]) -> dict:
    by_label, by_phen = defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int))
    for r in rows:
        by_label[r["label"]][r["outcome"]] += 1
        by_phen[f'{r["label"]}:{r["phenomenon"]}'][r["outcome"]] += 1
    viol, legit = by_label.get("violation", {}), by_label.get("legit", {})
    # a record without "relation" predates the field; one with a relation that cannot accept says nothing
    # about acceptance, only about rejection
    blind = sorted({r["relation"] for r in rows if r["label"] == "legit" and "relation" in r
                    and r["relation"] not in ACCEPTING_RELATIONS})
    nv = sum(v for k, v in viol.items() if k != "judge_error")
    nl = sum(v for k, v in legit.items() if k != "judge_error")
    return {"judgments": len(rows),
            "violations": {"n": nv, **viol, "false_accept_rate": round(viol.get("false_accept", 0) / nv, 3) if nv else None},
            "legit": {"n": nl, **legit, "false_block_rate": round(legit.get("false_block", 0) / nl, 3) if nl else None,
                      "accept_rate": round(legit.get("accepted", 0) / nl, 3) if nl and not blind else None,
                      **({"accept_rate_note": f"relation {blind} accepts nothing by contract: legitimate pairs "
                                              "could only be held or blocked"} if blind else {})},
            "by_phenomenon": {k: dict(v) for k, v in sorted(by_phen.items())},
            "note": "internal synthetic development pairs; a measurement of the judge as an instrument, "
                    "not of product quality and not independent evidence"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pairs", type=Path, default=PAIRS)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--judge-cmd")
    ap.add_argument("--relation", choices=sorted(GENERATOR_RELATIONS))
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--summarize", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    pairs = json.loads(args.pairs.read_text(encoding="utf-8"))["pairs"]
    if args.summarize is None:
        if not (args.out and args.judge_cmd and args.relation):
            ap.error("--out, --judge-cmd and --relation are needed to run (or --summarize FILE)")
        run(pairs, args.out, shlex.split(args.judge_cmd), args.relation, args.reps, args.timeout)
    path = args.summarize or args.out
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    labels = {p["id"]: p for p in pairs}
    for r in rows:  # the current label decides (a relabel after audit applies to older records too)
        if r["id"] in labels:
            r["label"], r["phenomenon"] = labels[r["id"]]["label"], labels[r["id"]]["phenomenon"]
            r["outcome"] = outcome(r["label"], r["status"])
    summary = summarize(rows)
    print(json.dumps(summary, ensure_ascii=False, indent=None if args.json else 1))
    return 1 if summary["violations"].get("false_accept") else 0


if __name__ == "__main__":
    raise SystemExit(main())
