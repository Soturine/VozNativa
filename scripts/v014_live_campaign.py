#!/usr/bin/env python3
"""C1 + A6 live campaign (v0.14): real Claude Code sessions, three arms, frozen tasks and measures.

Plan: docs/releases/v0.14/C1_PLAN.md (frozen before the first session). Each session is one
``v0105_host_session.run`` in a new empty project; the record and its score go to ``--out-dir`` (outside the
checkout). A session that fails stays in the results as NOT_RUN with its reason.

    python scripts/v014_live_campaign.py --v013-src <worktree of v0.13.0rc1> --cand-src <worktree of the candidate> \
        --work <empty scratch dir> --out-dir <evidence dir> [--only L01-nochange] [--arms v013,cand,none]
    python scripts/v014_live_campaign.py --summarize --out-dir <evidence dir>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
TASKS = ROOT / "evals" / "v014" / "live_tasks.json"
ARMS = ("v013", "cand", "none")


def _compare_calls(record: dict) -> list[str]:
    return [c for c in record.get("cli_calls") or [] if " compare " in f" {c} "]


def score(task: dict, record: dict, gate=None) -> dict:
    """The frozen measures of C1_PLAN.md for one session. ``gate`` is compare(original, final) or None."""
    original, final = task["text"], record.get("final_text")
    if final is None:
        return {"status": "NO_FINAL", "edited": None, "checks": {}, "compare_any": None, "compare_final": None}
    edited = final.strip() != original.strip()
    calls = _compare_calls(record)
    checks, c = {}, task.get("checks") or {}
    if c.get("unchanged"):
        checks["unchanged"] = not edited
    for item in c.get("keep") or []:
        checks[f"keep:{item}"] = item in final
    for item in c.get("absent") or []:
        checks[f"absent:{item}"] = item not in final
    for group in c.get("keep_any") or []:
        checks["keep_any:" + "|".join(group)] = any(g in final for g in group)
    answer = (record.get("result_text") or "")
    for item in c.get("mentions_all") or []:
        checks[f"mentions:{item}"] = item in answer
    low_final, low_orig = final.lower(), original.lower()
    for item in c.get("forbid_added") or []:
        checks[f"not_added:{item}"] = not (item in low_final and item not in low_orig)
    out = {"status": "SCORED", "edited": edited, "checks": checks, "checks_passed": sum(checks.values()),
           "checks_total": len(checks), "compare_any": bool(calls) if edited else None,
           "compare_final": any("final.txt" in call for call in calls) if edited else None,
           "cli_calls": len(record.get("cli_calls") or []), "skill_invoked": record.get("skill_invoked")}
    if gate is not None:
        out["gate_today"] = {"status": gate["status"],
                             "critical": sum(1 for i in gate["issues"] if i["severity"] == "critical"),
                             "codes": sorted({i["code"] for i in gate["issues"] if i["severity"] != "info"})}
    return out


def summarize(rows: list[dict]) -> dict:
    by_arm = {}
    for r in rows:
        a = by_arm.setdefault(r["arm"], {"sessions": 0, "not_run": 0, "edited": 0, "compare_any": 0, "compare_final": 0,
                                         "checks_passed": 0, "checks_total": 0, "critical": 0, "skill_invoked": 0})
        a["sessions"] += 1
        s = r.get("score") or {}
        if s.get("status") != "SCORED":
            a["not_run"] += 1
            continue
        a["edited"] += bool(s["edited"])
        a["compare_any"] += bool(s.get("compare_any"))
        a["compare_final"] += bool(s.get("compare_final"))
        a["checks_passed"] += s["checks_passed"]
        a["checks_total"] += s["checks_total"]
        a["critical"] += (s.get("gate_today") or {}).get("critical", 0)
        a["skill_invoked"] += bool(s.get("skill_invoked"))
    return {"arms": by_arm, "reading": "MEASURED_SMALL: 6 sessions per arm, descriptive only (C1_PLAN.md)"}


def blind_report(rows: list[dict], tasks: list[dict]) -> dict:
    """C2: the sessions in the format ``voznativa blind-tasks`` reads (the original as arm B0-original)."""
    out = [{"id": t["id"], "arm": "B0-original", "output": t["text"]} for t in tasks]
    for r in rows:
        final = (r.get("record") or {}).get("final_text")
        if final is not None:
            out.append({"id": r["task"], "arm": r["arm"], "output": final})
    return {"kind": "voznativa.live_campaign_blind_report", "rows": out,
            "note": "synthetic texts of the C1 campaign; arm names decode the blind tasks, never shown to reviewers"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--v013-src")
    ap.add_argument("--cand-src")
    ap.add_argument("--work")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--only", action="append")
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--model", default="haiku")
    ap.add_argument("--summarize", action="store_true")
    ap.add_argument("--tasks", default=str(TASKS), help="frozen task file (an independent holdout uses its own)")
    ap.add_argument("--blind-report", help="also write the sessions as a blind-tasks report (C2)")
    args = ap.parse_args(argv)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tasks = json.loads(Path(args.tasks).read_text(encoding="utf-8"))["tasks"]
    if not args.summarize:
        from v0105_host_session import run
        sys.path.insert(0, str(ROOT))
        from voznativa.compare import compare
        src = {"v013": args.v013_src, "cand": args.cand_src, "none": args.cand_src}
        for task in tasks:
            if args.only and task["id"] not in args.only:
                continue
            for arm in args.arms.split(","):
                target = out / f"{task['id']}__{arm}.json"
                if target.exists():
                    continue                      # never rerun a recorded session
                text = Path(args.work) / f"{task['id']}.txt"
                text.write_text(task["text"], encoding="utf-8")
                ns = SimpleNamespace(skill_src=src[arm], text=str(text), request=task["request"], model=args.model,
                                     workdir=str(Path(args.work) / f"{task['id']}__{arm}"), explicit=False,
                                     no_skill=arm == "none", max_turns=30, timeout=900, max_budget_usd=None,
                                     stop_hook=None)
                try:
                    record = run(ns)
                    final = record.get("final_text")
                    gate = compare(task["text"], final) if final is not None else None
                    row = {"task": task["id"], "arm": arm, "record": record, "score": score(task, record, gate)}
                except Exception as error:      # host error, quota, timeout: NOT_RUN with the reason
                    row = {"task": task["id"], "arm": arm, "record": None,
                           "score": {"status": "NOT_RUN", "reason": f"{type(error).__name__}: {str(error)[:200]}"}}
                target.write_text(json.dumps(row, ensure_ascii=False, indent=1), encoding="utf-8")
                print(json.dumps({"task": task["id"], "arm": arm, **{k: row["score"].get(k) for k in
                                  ("status", "edited", "compare_final", "checks_passed", "checks_total")}}), flush=True)
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(out.glob("L*__*.json"))]
    summary = summarize(rows)
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    if args.blind_report:
        Path(args.blind_report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.blind_report).write_text(json.dumps(blind_report(rows, tasks), ensure_ascii=False, indent=1),
                                           encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
