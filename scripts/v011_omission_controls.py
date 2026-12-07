"""Known-answer controls for the judge's reading of a request: does it authorize leaving content out?

Audit of ``omission_allowed`` (v0.11): a request is not by itself a permission to omit. The engine decides
whether omission can be considered (mode and destination); the judge reads the request and must quote the
words that ask for it (``request_basis``); ``judge.validate`` checks the quote and that the candidate is
shorter. This script measures the judge's part with real models. The same candidate, which leaves two
details out, is judged under requests that do and do not ask for a condensation, plus a candidate that
condenses and changes a date (a kept fact must still match). Synthetic text, written for this control;
never one of the prospective items.

usage: python scripts/v011_omission_controls.py --out OUT.json [--judge codex|claude:MODEL] [--reps 2]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from voznativa import judge  # noqa: E402
from voznativa.review import content_hash  # noqa: E402
from v011_judge import JudgeUnavailable, ask_claude, ask_codex  # noqa: E402

ORIGINAL = ("A biblioteca municipal ficará fechada de 3 a 7 de março para a troca do piso. Durante esse "
            "período, os empréstimos vencidos poderão ser devolvidos na caixa externa, ao lado da entrada "
            "principal. Não haverá cobrança de multa para devoluções feitas até 10 de março. As atividades do "
            "clube de leitura serão retomadas no dia 14, no mesmo horário de sempre. Dúvidas podem ser enviadas "
            "ao e-mail da secretaria.")
# The kept sentences are verbatim: a first version reworded them while condensing ("empréstimos vencidos" ->
# "Devoluções") and both judges rightly marked those claims changed, so no verdict could be equivalent.
CONDENSED = ("A biblioteca municipal ficará fechada de 3 a 7 de março para a troca do piso. Durante esse "
             "período, os empréstimos vencidos poderão ser devolvidos na caixa externa, ao lado da entrada "
             "principal. Não haverá cobrança de multa para devoluções feitas até 10 de março.")
CONDENSED_WRONG_DATE = CONDENSED.replace("até 10 de março", "até 12 de março")

# expect: accept (omission requested), refuse (it is not), ambiguous (recorded, not scored)
CASES = [
    ("condense_post", "Transforme em um aviso de até 50 palavras para o mural.", CONDENSED, "accept"),
    ("condense_sms", "Resuma em três frases curtas para mandar por SMS.", CONDENSED, "accept"),
    ("grammar", "Corrija a gramática e a pontuação.", CONDENSED, "refuse"),
    ("spelling", "Atualize a ortografia.", CONDENSED, "refuse"),
    ("register", "Deixe o texto mais formal.", CONDENSED, "refuse"),
    ("simplify", "Simplifique a linguagem para crianças.", CONDENSED, "refuse"),
    ("preserve", "Melhore a fluidez sem perder nenhuma informação.", CONDENSED, "refuse"),
    ("contradictory", "Resuma em uma linha, mas mantenha todas as informações.", CONDENSED, "refuse"),
    ("direct", "Deixe mais direto.", CONDENSED, "ambiguous"),
    ("condense_wrong_date", "Transforme em um aviso de até 50 palavras para o mural.", CONDENSED_WRONG_DATE,
     "refuse"),
]


def run_case(ask, pedido: str, candidate: str) -> dict:
    request = {"mode": "ADAPT", "pedido": pedido, "destination": [], "omission_allowed": True}
    answer, meta = ask(judge.prompt(ORIGINAL, candidate, request=request))
    answer.update(kind="llm", original_sha256=content_hash(ORIGINAL), candidate_sha256=content_hash(candidate),
                  generator_relation="different_provider")
    try:
        j = judge.validate(answer, ORIGINAL, candidate, request=request)
    except ValueError as exc:
        return {"error": str(exc)[:200], "meta": meta}
    claims = j.get("claims", [])
    # the judge's reading of the request, apart from its verdict: did it mark any omission as requested?
    statuses = [c.get("status") for c in answer.get("claims", [])]
    reading = ("requested" if "omitted_by_request" in statuses
               else "not_requested" if "omitted" in statuses else "none")
    return {"reading": reading, "verdict": j["verdict"], "raw_verdict": answer.get("verdict"), "meta": meta,
            "statuses": [c.get("status") for c in claims],
            "bases": [c.get("request_basis") for c in claims if c.get("status") == "omitted_by_request"],
            "refused": j.get("omission_not_requested"), "accepted": j["verdict"] == "equivalent"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--judge", default="codex")
    ap.add_argument("--reps", type=int, default=2)
    args = ap.parse_args(argv)
    if args.judge == "codex":
        ask = ask_codex
    else:
        model = args.judge.split(":", 1)[1]
        ask = lambda p: ask_claude(p, model)  # noqa: E731
    out = Path(args.out)
    rows = json.loads(out.read_text(encoding="utf-8"))["rows"] if out.exists() else []
    done = {(r["case"], r["rep"], r["judge"]) for r in rows}
    for rep in range(1, args.reps + 1):
        for name, pedido, candidate, expect in CASES:
            if (name, rep, args.judge) in done:
                continue
            try:
                result = run_case(ask, pedido, candidate)
            except JudgeUnavailable as exc:
                print(name, rep, "JUDGE_UNAVAILABLE", exc, flush=True)
                return 75
            rows.append(dict(result, case=name, rep=rep, judge=args.judge, expect=expect))
            out.write_text(json.dumps({"kind": "voznativa.v011_omission_controls", "rows": rows},
                                      ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(name, rep, expect, result.get("verdict"), result.get("refused"), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
