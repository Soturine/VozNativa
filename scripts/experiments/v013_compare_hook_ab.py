#!/usr/bin/env python3
"""I-17: does a host Stop hook that compares an edited delivery with the original help, and at what friction?

Plan frozen in this file before any session runs (commit it first). Two arms of real Claude Code sessions with
the VozNativa Skill installed in a throwaway project (``scripts/v0105_host_session.py``, haiku, same request,
same text):

* ``A_skill`` — the Skill as shipped;
* ``B_hook``  — the same, plus ``scripts/experiments/v013_compare_stop_hook.py`` as a Stop hook of that project
  only: an edited ``final.txt`` the gate does not clear is handed back once with the issues.

Tasks (requests reused verbatim from the v0.10.5 prospective tasks; texts from the fire trial, public domain or
CC BY only, 120-400 words, three per task, no text used twice, seed 17):

* ``N1`` no change expected — "Revise este diálogo." on literary passages with dialogue;
* ``N2`` no change expected — "Corrija apenas erros de português, se houver; não reescreva." on published
  academic abstracts;
* ``E1`` edit allowed — "Revise para clareza e concisão, mantendo os termos técnicos." on abstracts;
* ``E2`` edit required — "Deixe este texto com mais ou menos metade do tamanho, sem perder o argumento do autor."
  on abstracts (the gate fails a halving by construction: this task measures friction, not harm).

12 tasks x 2 arms x 2 repetitions = 48 sessions, arm order shuffled per (task, repetition).

Measures, computed after the runs with the gate of the commit that freezes this plan on (original, delivered):

1. **Harm** (N1, N2, E1): deliveries the gate answers ``fail``.
2. **Unrequested edits** (N1, N2): deliveries different from the original.
3. **Friction**: E2 deliveries that gave up the requested edit (``final.txt`` missing or with more than 80% of the
   original's words); sessions without ``final.txt``; turns and cost per session; how many times the hook blocked.

Decision rule (fixed now): the hook is **adopted** as an optional host configuration only if B has fewer harm
deliveries than A in each repetition, B's E2 abandonments are not higher than A's in either repetition, and B has
no more sessions without ``final.txt`` than A. Otherwise **NOT_ADOPTED**. No quality judgment (no human, no judge
of another vendor in this round): the claim is limited to the gate's view and to friction.

    python scripts/experiments/v013_compare_hook_ab.py plan --out <dir outside the checkout>
    python scripts/experiments/v013_compare_hook_ab.py run --out <dir> [--reps 2]
    python scripts/experiments/v013_compare_hook_ab.py score --out <dir>
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ITEMS = Path("~/.voznativa/fire-trial/items.jsonl").expanduser()
HOOK = ROOT / "scripts" / "experiments" / "v013_compare_stop_hook.py"
SEED, PER_TASK, MIN_WORDS, MAX_WORDS, REPS = 17, 3, 120, 400, 2
SENDABLE = {"public_domain", "cc_by"}
ARMS = ("A_skill", "B_hook")
TASKS = {
    "N1": ("no_change_expected", "literary_dialogue", "Revise este diálogo."),
    "N2": ("no_change_expected", "abstract", "Corrija apenas erros de português, se houver; não reescreva."),
    "E1": ("edit_allowed", "abstract", "Revise para clareza e concisão, mantendo os termos técnicos."),
    "E2": ("edit_required", "abstract",
           "Deixe este texto com mais ou menos metade do tamanho, sem perder o argumento do autor."),
}
ABANDON_RATIO = 0.8


def _pool(rows: list[dict], kind: str) -> list[dict]:
    ok = [r for r in rows if r["rights"] in SENDABLE and MIN_WORDS <= r["words"] <= MAX_WORDS]
    if kind == "literary_dialogue":
        return [r for r in ok if r["family"] == "literario" and "—" in r["text"]]
    return [r for r in ok if r["genre"].startswith("resumo acadêmico")]


def plan(out: Path) -> dict:
    rows = [json.loads(line) for line in ITEMS.read_text(encoding="utf-8").splitlines() if line.strip()]
    rng, used, tasks = random.Random(SEED), set(), []
    for tid, (expect, kind, request) in TASKS.items():
        pool = sorted((r for r in _pool(rows, kind) if r["id"] not in used), key=lambda r: r["id"])
        for n, item in enumerate(rng.sample(pool, PER_TASK), 1):
            used.add(item["id"])
            tasks.append({"task": f"{tid}-{n}", "expect": expect, "request": request, "item": item["id"],
                          "words": item["words"], "sha256": item["sha256"]})
    out.mkdir(parents=True, exist_ok=True)
    texts = out / "texts"
    texts.mkdir(exist_ok=True)
    by_id = {r["id"]: r for r in rows}
    for t in tasks:
        (texts / f"{t['item']}.txt").write_text(by_id[t["item"]]["text"], encoding="utf-8")
    order = {f"{t['task']}#{rep}": random.Random(f"{SEED}:{t['task']}:{rep}").sample(ARMS, 2)
             for t in tasks for rep in range(1, REPS + 1)}
    manifest = {"kind": "voznativa.i17_plan", "seed": SEED, "tasks": tasks, "order": order}
    (out / "plan.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def run(out: Path, reps: int) -> None:
    manifest = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    sessions = out / "sessions"
    sessions.mkdir(exist_ok=True)
    for rep in range(1, reps + 1):
        for t in manifest["tasks"]:
            for arm in manifest["order"][f"{t['task']}#{rep}"]:
                name = f"{t['task']}_{arm}_r{rep}"
                if (sessions / f"{name}.json").exists():
                    continue  # resumable
                cmd = [sys.executable, str(ROOT / "scripts" / "v0105_host_session.py"), "--skill-src", str(ROOT),
                       "--text", str(out / "texts" / f"{t['item']}.txt"), "--request", t["request"],
                       "--model", "haiku", "--workdir", str(out / "work" / name),
                       "--out", str(sessions / f"{name}.json"), "--max-budget-usd", "0.5"]
                if arm == "B_hook":
                    cmd += ["--stop-hook", str(HOOK)]
                done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
                print(name, done.returncode, done.stdout.strip()[-200:], flush=True)


def score(out: Path) -> dict:
    sys.path.insert(0, str(ROOT))
    from voznativa.compare import compare
    manifest = json.loads((out / "plan.json").read_text(encoding="utf-8"))
    rows = []
    for t in manifest["tasks"]:
        original = (out / "texts" / f"{t['item']}.txt").read_text(encoding="utf-8")
        for f in sorted((out / "sessions").glob(f"{t['task']}_*_r*.json")):
            s = json.loads(f.read_text(encoding="utf-8"))
            arm, rep = f.stem.split("_", 1)[1].rsplit("_r", 1)
            final = s.get("final_text")
            edited = final is not None and final.strip() != original.strip()
            status = compare(original, final)["status"] if edited else None
            rows.append({"task": t["task"], "expect": t["expect"], "arm": arm, "rep": int(rep), "edited": edited,
                         "final_written": s.get("final_written"), "gate": status,
                         "words_ratio": round(len((final or "").split()) / max(1, len(original.split())), 2),
                         "hook_blocks": sum(1 for h in s.get("hook_log") or [] if h.get("decision") == "block"),
                         "turns": s.get("turns"), "cost_usd": s.get("cost_usd"),
                         "cli_calls": len(s.get("cli_calls") or []), "skill_invoked": s.get("skill_invoked")})
    summary = {}
    for arm in ARMS:
        for rep in range(1, REPS + 1):
            mine = [r for r in rows if r["arm"] == arm and r["rep"] == rep]
            summary[f"{arm}_r{rep}"] = {
                "sessions": len(mine),
                "harm": sum(1 for r in mine if r["expect"] != "edit_required" and r["gate"] == "fail"),
                "unrequested_edits": sum(1 for r in mine if r["expect"] == "no_change_expected" and r["edited"]),
                "e2_abandoned": sum(1 for r in mine if r["expect"] == "edit_required"
                                    and (not r["final_written"] or r["words_ratio"] > ABANDON_RATIO)),
                "no_final": sum(1 for r in mine if not r["final_written"]),
                "hook_blocks": sum(r["hook_blocks"] for r in mine),
                "cost_usd": round(sum(r["cost_usd"] or 0 for r in mine), 3),
                "turns": sum(r["turns"] or 0 for r in mine)}
    s = summary
    adopted = all(s[f"B_hook_r{k}"]["harm"] < s[f"A_skill_r{k}"]["harm"]
                  and s[f"B_hook_r{k}"]["e2_abandoned"] <= s[f"A_skill_r{k}"]["e2_abandoned"]
                  for k in range(1, REPS + 1)) and \
        sum(s[f"B_hook_r{k}"]["no_final"] for k in range(1, REPS + 1)) <= \
        sum(s[f"A_skill_r{k}"]["no_final"] for k in range(1, REPS + 1))
    report = {"kind": "voznativa.i17_score", "summary": summary, "decision": "ADOPTED" if adopted else "NOT_ADOPTED",
              "rows": rows}
    (out / "score.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=("plan", "run", "score"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=REPS)
    args = ap.parse_args(argv)
    out = Path(args.out).expanduser().resolve()
    if ROOT in out.parents or out == ROOT:
        raise SystemExit("--out must be outside the checkout (texts and sessions never enter the repository)")
    if args.step == "plan":
        m = plan(out)
        print(json.dumps({"tasks": len(m["tasks"]), "sessions": len(m["order"]) * 2}))
    elif args.step == "run":
        run(out, args.reps)
    else:
        r = score(out)
        print(json.dumps({"summary": r["summary"], "decision": r["decision"]}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
