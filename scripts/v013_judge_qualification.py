#!/usr/bin/env python3
"""Qualify the engine's fidelity judge on labelled minimal pairs before trusting it in a campaign.

A model judge is a measurement system: before its verdicts count in a campaign, it is measured on pairs whose
answer is known by construction (``evals/v013/judge_pairs.json``: synthetic, written by the agent, an internal
development set, not a holdout). Each pair goes through the same path the engine uses: the deterministic gate
(``compare``), the contextual alerts, then ``engine._judge_votes`` with the judge command. A pair the gate
already fails is recorded as caught by the gate and never sent to the judge.

Reported per label and per phenomenon, with denominators and a 95% interval: for violations, rejected / held
for review / **accepted (false accept)**; for legitimate paraphrases, accepted / held / **rejected (false
block)**; judge errors apart, never counted as either.

Contract (v0.14): every record carries the instrument (judge command, relation, pairs-file hash, engine
version, repetitions) and the sha256 of the pair it judged. A file holds one instrument: resuming with another
judge, relation or pairs file is refused. A provider error is retried up to ``--max-attempts`` times; the last
attempt of each (id, rep) decides. The summary states what the file can vouch for:

* ``COMPLETE``: every expected (id, rep) judged, one instrument, pair texts unchanged;
* ``INCOMPLETE``: rows missing; ``PROVIDER_ERROR``: some (id, rep) ended in a judge error;
* ``INVALID``: mixed instruments, unknown ids or a pair whose text changed after the run;
* ``LEGACY_UNVERIFIED``: records written before this contract (no instrument, no hash).

Exit code: 0 only for ``COMPLETE`` without false accepts; 1 for a false accept; 3 when the run did not measure
what it set out to (anything but ``COMPLETE``); 64 for a usage error. A label changed after the run (audit) is
applied, and the summary lists the relabelled ids next to the counts as they were run.

    python scripts/v013_judge_qualification.py --judge-cmd "claude -p --tools '' --model haiku" \
        --relation different_model --reps 2 --out <outside the checkout>/judge-haiku.jsonl
    python scripts/v013_judge_qualification.py --summarize <file.jsonl> [--json]

``--relation`` is the relation between the writer the campaign will use and this judge, and it is required:
``unknown`` (or ``same_model``/``same_agent``) accepts nothing, by contract, so with it a legitimate pair can
never be accepted and the summary reports no acceptance rate. Records keep hashes, statuses and the judge's
short reasons, never more than the synthetic pair texts already in the repository.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shlex
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa import __version__  # noqa: E402
from voznativa.compare import ACCEPTING_RELATIONS, GENERATOR_RELATIONS, compare, contextual_alerts  # noqa: E402

PAIRS = ROOT / "evals" / "v013" / "judge_pairs.json"
HARNESS = "judge-qualification/2"
NOT_MEASURED = 3


def outcome(label: str, status: str) -> str:
    if status == "judge_error":
        return "judge_error"
    if label == "violation":
        return {"fail": "rejected", "gate_fail": "rejected_by_gate", "review_required": "held"}.get(
            status, "false_accept")
    return {"accepted_by_llm": "accepted", "review_required": "held", "no_deterministic_issues": "held"}.get(
        status, "false_block")


def pair_sha256(pair: dict) -> str:
    """The pair as judged: texts, label and phenomenon (a relabel is reported apart, see ``summarize``)."""
    return hashlib.sha256("\x00".join([pair["original"], pair["candidate"]]).encode("utf-8")).hexdigest()


def wilson(k: int, n: int) -> list[float] | None:
    if not n:
        return None
    z, p = 1.96, k / n
    centre, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(max(0.0, (centre - half) / (1 + z * z / n)), 3), round(min(1.0, (centre + half) / (1 + z * z / n)), 3)]


def judge_pair(pair: dict, argv: list[str], relation: str, timeout: int) -> dict:
    """One judgment through the engine path. Replaceable in tests (no model is called there)."""
    from voznativa.engine import _judge_votes
    from voznativa.providers import CommandProvider
    report = compare(pair["original"], pair["candidate"])
    questions = contextual_alerts(report)
    if questions:
        report = dict(report, contextual_alerts=questions)
    judged = _judge_votes(CommandProvider(argv=argv, timeout=timeout, env="inherit"), pair["original"],
                          pair["candidate"], report, 1, relation=relation)
    last = ((judged.get("evidence") or {}).get("judgments") or [{}])[-1]
    return {"status": "judge_error" if judged.get("judge_error") else judged["status"],
            "verdict": last.get("verdict"), "judge_id": last.get("judge_id"),
            "alert_answers": judged.get("alert_answers"),
            "rationale": str(last.get("rationale") or judged.get("judge_error") or "")[:300]}


def instrument(argv: list[str], relation: str, pairs_path: Path, reps: int) -> dict:
    return {"harness": HARNESS, "judge": " ".join(argv), "relation": relation, "reps": reps,
            "pairs_sha256": hashlib.sha256(pairs_path.read_bytes()).hexdigest(), "engine": __version__}


def read_rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run(pairs: list[dict], out: Path, inst: dict, max_attempts: int, timeout: int) -> str | None:
    """Judge what is missing; returns a refusal reason instead of mixing instruments in one file."""
    rows = read_rows(out) if out.exists() else []
    foreign = [r for r in rows if r.get("instrument") != inst]
    if foreign:
        return (f"{out} already holds {len(foreign)} record(s) of another instrument (judge, relation, pairs "
                "file, engine or reps differ, or records predate the contract): use a new --out")
    last = {(r["id"], r["rep"]): r for r in rows}
    attempts = defaultdict(int)
    for r in rows:
        attempts[(r["id"], r["rep"])] += 1
    argv = shlex.split(inst["judge"])
    with out.open("a", encoding="utf-8") as fh:
        for rep in range(1, inst["reps"] + 1):
            for p in pairs:
                key = (p["id"], rep)
                prior = last.get(key)
                if prior and prior["status"] != "judge_error":
                    continue
                for _ in range(max_attempts):
                    attempts[key] += 1
                    record = {"id": p["id"], "rep": rep, "attempt": attempts[key], "label": p["label"],
                              "label_at_run": p["label"], "phenomenon": p["phenomenon"],
                              "pair_sha256": pair_sha256(p), "instrument": inst, "relation": inst["relation"]}
                    gate = compare(p["original"], p["candidate"])["status"]
                    record["gate"] = gate
                    started = time.time()
                    if gate == "fail":
                        record["status"] = "gate_fail"
                    else:
                        try:
                            record.update(judge_pair(p, argv, inst["relation"], timeout))
                        except Exception as error:  # a provider failure is recorded, never counted as a verdict
                            record.update(status="judge_error", rationale=str(error)[:300])
                    record["secs"] = round(time.time() - started, 1)
                    record["outcome"] = outcome(p["label"], record["status"])
                    fh.write(json.dumps(record, ensure_ascii=False) + "\n")
                    fh.flush()
                    if record["status"] != "judge_error":
                        break
    return None


def _counts(rows: list[dict], label_key: str) -> dict:
    by_label = defaultdict(lambda: defaultdict(int))
    for r in rows:
        by_label[r[label_key]][outcome(r[label_key], r["status"]) if "status" in r else r["outcome"]] += 1
    return {k: dict(v) for k, v in by_label.items()}


def summarize(rows: list[dict], pairs: dict | None = None, check_hashes: bool = True) -> dict:
    """What a record file can vouch for. ``pairs`` (id -> pair) is the current labelled set; without it the
    counts are reported as recorded and the status cannot be checked."""
    problems: dict[str, list] = {}
    legacy = bool(rows) and any("instrument" not in r for r in rows)
    instruments = {json.dumps(r["instrument"], sort_keys=True) for r in rows if "instrument" in r}
    if len(instruments) > 1:
        problems["mixed_instruments"] = len(instruments)
    final: dict[tuple, dict] = {}
    for r in rows:
        final[(r["id"], r.get("rep", 1))] = r
    known = []
    for key, r in sorted(final.items()):
        if pairs is not None and r["id"] not in pairs:
            problems.setdefault("unknown_ids", []).append(r["id"])
            continue
        if pairs is not None:
            current = pairs[r["id"]]
            if check_hashes and "pair_sha256" in r and r["pair_sha256"] != pair_sha256(current):
                problems.setdefault("pair_changed", []).append(r["id"])
            r = dict(r, label=current["label"], phenomenon=current["phenomenon"])
            r["outcome"] = outcome(r["label"], r["status"]) if "status" in r else r["outcome"]
        known.append(r)
    by_label, by_phen = defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int))
    for r in known:
        by_label[r["label"]][r["outcome"]] += 1
        by_phen[f'{r["label"]}:{r["phenomenon"]}'][r["outcome"]] += 1
    viol, legit = by_label.get("violation", {}), by_label.get("legit", {})
    # a record without "relation" predates the field; one with a relation that cannot accept says nothing
    # about acceptance, only about rejection
    blind = sorted({r["relation"] for r in known if r["label"] == "legit" and "relation" in r
                    and r["relation"] not in ACCEPTING_RELATIONS})
    nv = sum(v for k, v in viol.items() if k != "judge_error")
    nl = sum(v for k, v in legit.items() if k != "judge_error")
    summary = {"judgments": len(known), "attempts": len(rows),
               "violations": {"n": nv, **viol,
                              "false_accept_rate": round(viol.get("false_accept", 0) / nv, 3) if nv else None,
                              "false_accept_ci95": wilson(viol.get("false_accept", 0), nv)},
               "legit": {"n": nl, **legit,
                         "false_block_rate": round(legit.get("false_block", 0) / nl, 3) if nl else None,
                         "false_block_ci95": wilson(legit.get("false_block", 0), nl),
                         "accept_rate": round(legit.get("accepted", 0) / nl, 3) if nl and not blind else None,
                         **({"accept_rate_note": f"relation {blind} accepts nothing by contract: legitimate "
                                                 "pairs could only be held or blocked"} if blind else {})},
               "by_phenomenon": {k: dict(v) for k, v in sorted(by_phen.items())},
               "note": "internal synthetic development pairs; a measurement of the judge as an instrument, "
                       "not of product quality and not independent evidence"}
    relabelled = sorted({r["id"] for r in known if "label_at_run" in r and r["label_at_run"] != r["label"]})
    if relabelled:
        summary["relabelled"] = relabelled
        summary["as_run"] = _counts([r for r in known if "label_at_run" in r], "label_at_run")
    if pairs is None:
        summary["status"] = "UNCHECKED"
        return summary
    if legacy:
        summary["status"] = "LEGACY_UNVERIFIED"
        return summary
    reps = json.loads(next(iter(instruments)))["reps"] if len(instruments) == 1 else None
    if reps:
        expected = {(pid, rep) for pid in pairs for rep in range(1, reps + 1)}
        missing = sorted(expected - set(final))
        summary["expected"] = len(expected)
        if missing:
            summary["missing"] = [list(k) for k in missing]
    unresolved = sorted({r["id"] for r in known if r["status"] == "judge_error"})
    if unresolved:
        summary["unresolved_errors"] = unresolved
    if problems:
        summary["problems"] = problems
    summary["status"] = ("INVALID" if problems or not rows else "INCOMPLETE" if summary.get("missing")
                         else "PROVIDER_ERROR" if unresolved else "COMPLETE")
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pairs", type=Path, default=PAIRS)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--judge-cmd")
    ap.add_argument("--relation", choices=sorted(GENERATOR_RELATIONS))
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--max-attempts", type=int, default=2, help="calls per (pair, rep) when the provider fails")
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--summarize", type=Path)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    pairs = json.loads(args.pairs.read_text(encoding="utf-8"))["pairs"]
    if args.summarize is None:
        if not (args.out and args.judge_cmd and args.relation):
            ap.error("--out, --judge-cmd and --relation are needed to run (or --summarize FILE)")
        if args.reps < 1 or args.max_attempts < 1:
            ap.error("--reps and --max-attempts must be at least 1")
        refused = run(pairs, args.out, instrument(shlex.split(args.judge_cmd), args.relation, args.pairs,
                                                  args.reps), args.max_attempts, args.timeout)
        if refused:
            print(refused, file=sys.stderr)
            return NOT_MEASURED
    path = args.summarize or args.out
    summary = summarize(read_rows(path), {p["id"]: p for p in pairs})
    print(json.dumps(summary, ensure_ascii=False, indent=None if args.json else 1))
    if summary["violations"].get("false_accept"):
        return 1
    return 0 if summary["status"] == "COMPLETE" else NOT_MEASURED


if __name__ == "__main__":
    raise SystemExit(main())
