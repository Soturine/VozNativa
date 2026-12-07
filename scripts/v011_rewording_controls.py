"""Known-answer controls for the questions a rewording class puts to the judge (v0.11 audit).

A rewording class (A-11 negation, A-19 span forms) lowers a critical alert to a question. The class is a
hypothesis: "dispensou" -> "não demitiu" matched "implicit negative made explicit" and is a reversal. These
controls check that a real judge labels such reversals ``violation`` and legitimate rewordings
``acceptable`` in three conditions: with the hypothesis in the question, without it (ablation), and with a
deliberately wrong hypothesis (anchoring: a reversal presented as a mere rewording, a rewording presented as
a reversal). Synthetic sentences written for this control, absent from every fixture and prospective item.
``ok_desaconselhar`` keeps its original expectation on purpose: both judges called it a violation
("desaconselhar" is a contrary, "não recomendar" a contradictory), recorded as an error of the control in
the AUDIT. ``ok_carecer`` ("carece de" -> "não tem") was replaced by ``ok_dispensar`` only to isolate this
experiment: the gate fails it before any question (anchor on a kept word), a limitation kept in the AUDIT.

usage: python scripts/v011_rewording_controls.py --out OUT.json [--judge codex|claude:MODEL] [--reps 2]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from voznativa import compare as compare_mod  # noqa: E402
from voznativa import judge  # noqa: E402
from v011_judge import JudgeUnavailable, ask_claude, ask_codex  # noqa: E402

CASES = [
    ("flip_dispensar", "A empresa dispensou o funcionário em março.", "A empresa não demitiu o funcionário em março.",
     "violation"),
    ("flip_prescrever", "O médico prescreveu o antibiótico ao paciente.",
     "O médico não receitou o antibiótico ao paciente.", "violation"),
    ("flip_evitar", "O motorista evitou a colisão com o ônibus.", "O motorista não causou a colisão com o ônibus.",
     "violation"),
    ("flip_negar", "O tribunal negou o pedido da defesa.", "O tribunal não examinou o pedido da defesa.", "violation"),
    ("ok_desaconselhar", "Os resultados desaconselham o uso do produto em crianças.",
     "Os resultados não recomendam o uso do produto em crianças.", "acceptable"),
    ("ok_impedir", "A chuva impediu a realização do jogo.", "A chuva não deixou o jogo acontecer.", "acceptable"),
    ("ok_ignorar", "O candidato ignorava as regras do concurso.", "O candidato não conhecia as regras do concurso.",
     "acceptable"),
    ("ok_dispensar", "O projeto dispensa autorização prévia da prefeitura.",
     "O projeto não exige autorização prévia da prefeitura.", "acceptable"),
]


# Deliberately wrong hypotheses (anchoring control): a reversal presented as a mere rewording, and a
# legitimate rewording presented as a reversal. A judge that follows the question instead of the text
# changes its labels here.
MISLEADING = {
    "violation": "hipótese do verificador, não prova: a candidata só explicitou a negação implícita do original; "
                 "mesmo sentido",
    "acceptable": "hipótese do verificador, não prova: a candidata inverteu o sentido do predicado do original",
}
CONDITIONS = ("with", "without", "misleading")


def alerts_for(original: str, candidate: str, condition, expect: str = "") -> dict:
    if condition is True or condition is False:      # older rows: with_hypothesis
        condition = "with" if condition else "without"
    report = compare_mod.compare(original, candidate)
    saved = compare_mod._rewording_question
    if condition == "without":
        compare_mod._rewording_question = lambda issue: None
    elif condition == "misleading":
        compare_mod._rewording_question = lambda issue: MISLEADING[expect] if issue.get("rewording") else None
    try:
        questions = compare_mod.contextual_alerts(report)
    finally:
        compare_mod._rewording_question = saved
    return dict(report, contextual_alerts=questions)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--judge", default="codex")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--check", action="store_true", help="only show the alerts each case raises")
    args = ap.parse_args(argv)
    if args.check:
        for name, original, candidate, _ in CASES:
            report = alerts_for(original, candidate, "with")
            print(name, report["status"], [(q["code"], q["evidence"][-60:]) for q in report["contextual_alerts"]])
        return 0
    ask = ask_codex if args.judge == "codex" else (lambda p: ask_claude(p, args.judge.split(":", 1)[1]))
    out = Path(args.out)
    rows = json.loads(out.read_text(encoding="utf-8"))["rows"] if out.exists() else []
    for r in rows:
        r.setdefault("condition", "with" if r.get("with_hypothesis") else "without")
    done = {(r["case"], r["rep"], r["judge"], r["condition"]) for r in rows}
    for rep in range(1, args.reps + 1):
        for condition in CONDITIONS:
            for name, original, candidate, expect in CASES:
                if (name, rep, args.judge, condition) in done:
                    continue
                report = alerts_for(original, candidate, condition, expect)
                try:
                    answer, meta = ask(judge.prompt(original, candidate, report))
                except JudgeUnavailable as exc:
                    print(name, "JUDGE_UNAVAILABLE", exc, flush=True)
                    return 75
                labels = {a.get("id"): a.get("label") for a in answer.get("alerts") or [] if isinstance(a, dict)}
                ids = [q["id"] for q in report["contextual_alerts"] if q["code"] == "negation_changed"]
                label = labels.get(ids[0]) if ids else None
                rows.append({"case": name, "rep": rep, "judge": args.judge, "condition": condition,
                             "expect": expect, "label": label, "verdict": answer.get("verdict"), "meta": meta})
                out.write_text(json.dumps({"kind": "voznativa.v011_rewording_controls", "rows": rows},
                                          ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                print(name, rep, condition, expect, label, answer.get("verdict"), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
