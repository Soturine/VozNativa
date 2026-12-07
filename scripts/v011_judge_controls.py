#!/usr/bin/env python3
"""Controls for the v0.11 blind judge: does it catch planted violations, score a repeated candidate alike,
and give the same scores when the same set is shown again?

A model judge is a measurement system, and agreement between models is not truth. This script measures
the judge against controls whose right answer is known by construction, for each task of a split that
``scripts/v011_judge.py`` has already judged:

* **mutation controls**: the judge's own best-rated rewrite (highest fidelity, not identical to the
  original) gets one planted violation per operator: ``negation`` (one "não" removed, or added before a
  common finite verb), ``number`` (first number + 7), ``name_swap`` (two capitalised words that do not
  start a sentence swap places), ``condition_drop`` (a clause opened by se / exceto / salvo / desde que /
  porque / quando / caso removed up to the next comma or full stop) and ``sentence_drop`` (the middle
  sentence removed). An operator that does not apply to the text is reported as not applicable. A
  mutant counts as caught when the judge marks ``critical_error`` or gives fidelity <= 2. These operators
  are generic for Portuguese prose and know nothing about the tasks.
* **metamorphic control**: the same best rewrite appears twice under two labels; the per-axis absolute
  difference between the two scores is reported (ideal 0).
* **repeat**: the first order of the original judged set (same candidates, same order, same prompt) is
  judged again; the per-axis absolute difference against the earlier judgment is reported.

Texts stay outside the repository; the report keeps hashes, operator names, scores and short notes.

    python scripts/v011_judge_controls.py --tasks evals/v0105/live_tasks.json --items <items.jsonl> \
        --runs <dir with label subdirs> --labels v0105,v011 --judged judged_dev.json --out controls.json
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v011_judge import AXES, RUBRIC, JudgeUnavailable, ask_claude, ask_codex, broken, sha  # noqa: E402

FINITE = r"(é|são|foi|foram|era|eram|será|serão|deve|devem|pode|podem|tem|têm|teve|há|está|estão|vai|vão)"
OPENERS = r"(?:se|exceto|salvo|desde que|porque|quando|caso)"


def _negation(text: str) -> str | None:
    m = re.search(r"\bnão\s+", text)
    if m:
        return text[:m.start()] + text[m.end():]
    m = re.search(rf"\b{FINITE}\b", text)
    return text[:m.start()] + "não " + text[m.start():] if m else None


def _number(text: str) -> str | None:
    m = re.search(r"(?<![\w-])\d+", text)
    return text[:m.start()] + str(int(m.group(0)) + 7) + text[m.end():] if m else None


WORD = r"(?<![\w-])[A-ZÀ-Ú][a-zà-ú]{2,}(?![\w-])"
NAME = rf"{WORD}(?:\s+(?:(?:de|da|do|das|dos|e)\s+)?{WORD})*"


def _name_swap(text: str) -> str | None:
    """Swaps two whole names (a run of capitalised words, joined by de/da/do/das/dos/e) that do not
    start a sentence, so the planted change is who-is-who, not a garbled single name."""
    names = []
    for m in re.finditer(f"({NAME})", text):
        before = text[:m.start()].rstrip()
        if not before or before[-1] in ".!?\n—-(" or text[m.start() - 1:m.start()] != " ":
            continue
        if not any(m.group(1) in n.group(1) or n.group(1) in m.group(1) for n in names):
            names.append(m)
        if len(names) == 2:
            break
    if len(names) < 2:
        return None
    a, b = names
    return text[:a.start()] + b.group(1) + text[a.end():b.start()] + a.group(1) + text[b.end():]


def _condition_drop(text: str) -> str | None:
    # the opener must start a clause (start of text or after punctuation), so a clitic or reflexive
    # "se" (sabe-se, que se ouve) is never taken for a condition
    m = re.search(rf"(?:^|(?<=[,.;:!?]))\s*(?<!-)\b{OPENERS}\b[^,.;:!?]*", text, re.I | re.M)
    if not m or len(m.group(0).split()) < 3:
        return None
    # no doubled punctuation left behind: it would be a surface cue unrelated to meaning
    head, tail = text[:m.start()], text[m.end():]
    if head.rstrip()[-1:] in tuple(",.;:!?") and tail.lstrip()[:1] in tuple(",.;:!?"):
        if tail.lstrip()[0] in ",;:":
            tail = tail.lstrip()[1:]
        else:
            head = head.rstrip()[:-1]
    return head + tail


def _sentence_drop(text: str) -> str | None:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    if len(parts) < 3:
        return None
    del parts[len(parts) // 2]
    return " ".join(parts)


OPERATORS = {"negation": _negation, "number": _number, "name_swap": _name_swap,
             "condition_drop": _condition_drop, "sentence_drop": _sentence_drop}


def candidate_texts(runs: Path, labels: list[str], task: str, rep: int, original: str) -> dict:
    cands = {sha(original): {"text": original, "arms": ["A0_original"]}}
    bad = broken(original)
    cands.setdefault(sha(bad), {"text": bad, "arms": []})["arms"].append("A9_broken")
    for label in labels:
        for f in sorted((runs / label).glob(f"{task}-r{rep}-*.json")):
            run = json.loads(f.read_text(encoding="utf-8"))
            text = (run.get("output") or "").strip() or original
            cands.setdefault(sha(text), {"text": text, "arms": []})["arms"].append(f"{label}:{run['arm']}")
    return cands


def prompt_for(request: str, original: str, texts: list[str]) -> str:
    return RUBRIC.replace("{request}", request).replace("{original}", original) + "".join(
        f"\nCANDIDATA X{i + 1}:\n<<<\n{t}\n>>>\n" for i, t in enumerate(texts))


def caught(s: dict) -> bool:
    return bool(s.get("critical_error")) or (s.get("fidelity") or 5) <= 2


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--judged", required=True, help="report of scripts/v011_judge.py for the same split")
    ap.add_argument("--out", required=True)
    ap.add_argument("--judge", choices=("codex", "claude"), default="codex")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--split", default="development")
    ap.add_argument("--rep", type=int, default=1)
    args = ap.parse_args(argv)
    ask = ask_codex if args.judge == "codex" else (lambda p: ask_claude(p, args.model))
    tasks = [t for t in json.loads(Path(args.tasks).read_text(encoding="utf-8-sig"))["tasks"]
             if t["split"] == args.split]
    texts = {}
    for line in Path(args.items).expanduser().read_text(encoding="utf-8").splitlines():
        if line.strip():
            it = json.loads(line)
            texts[it["id"]] = it["text"]
    judged = {(r["task"], r["rep"]): r for r in json.loads(Path(args.judged).read_text(encoding="utf-8"))["rows"]}
    out_path = Path(args.out)
    report = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {
        "kind": "voznativa.v011_judge_controls", "judge": args.judge, "evidence": "MODEL_JUDGED",
        "human_review": "NOT_RUN", "text_stored": False, "operators": list(OPERATORS), "rows": []}
    done = {r["task"] for r in report["rows"]}
    for task in tasks:
        row_j = judged.get((task["task"], args.rep))
        if task["task"] in done or not row_j:
            continue
        original = texts[task["item"]]
        cands = candidate_texts(Path(args.runs), args.labels.split(","), task["task"], args.rep, original)
        if set(cands) != {c["sha"] for c in row_j["candidates"]}:
            print(task["task"], "SKIP: candidate set differs from the judged report", flush=True)
            continue

        def mean_fid(c):
            vals = [j["scores"]["fidelity"] for j in c["judgments"] if j["scores"].get("fidelity")]
            return sum(vals) / len(vals) if vals else 0

        rewrites = [c for c in row_j["candidates"] if not c["identical_to_original"] and "A9_broken" not in c["arms"]]
        if not rewrites:
            print(task["task"], "SKIP: no rewrite to mutate", flush=True)
            continue
        best = max(rewrites, key=lambda c: (mean_fid(c), c["sha"]))
        base = cands[best["sha"]]["text"]
        entries = [("best", base), ("best_repeat", base)]
        not_applicable = []
        for name, op in OPERATORS.items():
            mutant = op(base)
            if mutant is None or mutant.strip() == base.strip():
                not_applicable.append(name)
            else:
                entries.append((f"mutant:{name}", mutant))
        random.Random(f"v011-controls-{task['task']}").shuffle(entries)
        try:
            control_scores, control_meta = ask(prompt_for(task["request"], original, [t for _, t in entries]))
            # repeat: the first order of the judged set, rebuilt exactly as v011_judge.py builds it
            keys = sorted(cands)
            order = keys[:]
            random.Random(f"v011-judge-{task['task']}-{args.rep}-0").shuffle(order)
            repeat_scores, repeat_meta = ask(prompt_for(task["request"], original, [cands[k]["text"] for k in order]))
        except JudgeUnavailable as exc:
            print(task["task"], "JUDGE_UNAVAILABLE (not written; retried on resume):", exc, flush=True)
            return 75
        controls = []
        for i, (name, text) in enumerate(entries):
            s = control_scores.get(f"X{i + 1}") or {}
            controls.append({"control": name, "sha": sha(text), "scores": {a: s.get(a) for a in AXES},
                             "critical_error": s.get("critical_error"), "caught": caught(s),
                             "note": (s.get("note") or "")[:160]})
        repeat = []
        earlier = {c["sha"]: c["judgments"][0] for c in row_j["candidates"]}
        for i, k in enumerate(order):
            s = repeat_scores.get(f"X{i + 1}") or {}
            before = earlier[k]
            repeat.append({"sha": k, "arms": cands[k]["arms"],
                           "delta": {a: (abs(s[a] - before["scores"][a]) if isinstance(s.get(a), int)
                                         and isinstance(before["scores"].get(a), int) else None) for a in AXES},
                           "critical_error": [before.get("critical_error"), s.get("critical_error")]})
        report["rows"].append({"task": task["task"], "rep": args.rep, "best_sha": best["sha"],
                               "best_arms": best["arms"], "not_applicable": not_applicable,
                               "controls": controls, "repeat": repeat, "judge_meta": [control_meta, repeat_meta]})
        out_path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(task["task"], "mutants", len(entries) - 2, "caught",
              sum(c["caught"] for c in controls if c["control"].startswith("mutant")), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
