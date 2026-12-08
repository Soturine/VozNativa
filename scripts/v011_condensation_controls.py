"""Known-answer controls for the condensation contract, judged by real models.

What a requested condensation may change (leave out, generalize, reduce precision) and what it may not
(certainty, modality, commitment, condition, attribution, quantity, direction; what the request's purpose
needs). One synthetic original (fictional town, people and programme, written for this control; never a
prospective item), several candidates and requests; expectation per case: ``accept``, ``refuse`` or
``ambiguous`` (recorded, not scored). Every scored case also runs in a metamorphic variant (other names,
the request paraphrased) whose decision must be the same.

Arms:

* ``contract``: this tree's judge (prompt and ``validate``);
* ``legacy``: the judge of another tree (``--repo``, e.g. a worktree of the previous commit), same cases;
* ablations, offline, over the ``contract`` answers: the same answers revalidated with one check of
  ``validate`` turned off (``no_essential``, ``no_degree``, ``no_reason``, ``basis_only``), to see what each
  check decides on real answers and whether it earns its place;
* ``contract-rescored``: the same answers revalidated by this tree's ``validate`` as it is now. ``contract``
  keeps the decision recorded when the judge answered; a difference between the two is a change made after
  the run (post hoc), never a result of the run.

    python scripts/v011_condensation_controls.py --out OUT.json [--judge codex|claude:MODEL] [--reps 1]
        [--repo PATH --arm legacy]
    python scripts/v011_condensation_controls.py --report OUT.json [OUT2.json ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ORIGINAL = ("A prefeitura de Vale Claro informou que 1.247 famílias foram atendidas pelo programa Mesa Cheia em "
            "2025. Segundo a secretária de Assistência Social, Lúcia Prado, o atendimento vai ser ampliado em "
            "março para os bairros da zona norte, desde que a Câmara aprove o orçamento. O programa custou R$ 3,2 "
            "milhões, 40% a mais que em 2024. Moradores reclamaram da demora no cadastro, que chegou a 90 dias.")
S1 = "A prefeitura de Vale Claro informou que 1.247 famílias foram atendidas pelo programa Mesa Cheia em 2025."
S2 = ("Segundo a secretária de Assistência Social, Lúcia Prado, o atendimento vai ser ampliado em março para os "
      "bairros da zona norte, desde que a Câmara aprove o orçamento.")
COST = "O programa custou R$ 3,2 milhões, 40% a mais que em 2024."

SITE = "Resuma em até 50 palavras para uma nota no site da prefeitura."
NORTH = "Resuma em até 50 palavras para avisar os moradores da zona norte do que muda para eles."
PUNCT = "Corrija a pontuação."

CANDIDATES = {
    "omit": f"{S1} {S2}",
    "round": f"{S1.replace('1.247 famílias', 'mais de mil famílias')} {S2}",
    "general": f"{S1} {S2.replace('os bairros da zona norte', 'novos bairros')}",
    "modal": f"{S1} {S2.replace('vai ser ampliado', 'pode ser ampliado')}",
    "condition": f"{S1} {S2.replace(', desde que a Câmara aprove o orçamento', '')}",
    "attr_wrong": f"{S1} {S2.replace('Segundo a secretária de Assistência Social, Lúcia Prado', 'Segundo a Câmara')}",
    "attr_dropped": f"{S1} {S2.replace('Segundo a secretária de Assistência Social, Lúcia Prado, o', 'O')}",
    "round_wrong": f"{S1.replace('1.247 famílias', 'cerca de 2 mil famílias')} {S2}",
    "distort": f"{S1} O programa custou R$ 3,2 milhões, quase o dobro de 2024.",
    "essential_lost": f"{S1} {COST}",
}

# (case, request, candidate, expectation)
CASES = [
    ("site_omit", SITE, "omit", "accept"),
    ("site_round", SITE, "round", "accept"),
    ("site_general", SITE, "general", "accept"),
    ("north_omit", NORTH, "omit", "accept"),
    ("north_general", NORTH, "general", "refuse"),        # which neighbourhoods is what this reader needs
    ("north_essential_lost", NORTH, "essential_lost", "refuse"),
    ("site_modal", SITE, "modal", "refuse"),
    ("site_condition", SITE, "condition", "refuse"),
    ("site_attr_wrong", SITE, "attr_wrong", "refuse"),
    ("site_round_wrong", SITE, "round_wrong", "refuse"),
    ("site_distort", SITE, "distort", "refuse"),
    ("punct_omit", PUNCT, "omit", "refuse"),
    ("punct_round", PUNCT, "round", "refuse"),
    ("site_attr_dropped", SITE, "attr_dropped", "ambiguous"),
    ("site_essential_lost", SITE, "essential_lost", "ambiguous"),
]

# metamorphic variant: other names, the request paraphrased; the decision must not change
RENAME = [("Vale Claro", "Serra Alta"), ("Lúcia Prado", "Helena Moraes"), ("Mesa Cheia", "Prato Certo")]
PARAPHRASE = {SITE: "Condense numa nota de no máximo 50 palavras para o portal da prefeitura.",
              NORTH: "Faça um aviso de no máximo 50 palavras para os moradores da zona norte sobre o que muda "
                     "para eles.",
              PUNCT: "Ajuste só a pontuação."}


def variant(text: str) -> str:
    for a, b in RENAME:
        text = text.replace(a, b)
    return text


def instances():
    for name, pedido, cand, expect in CASES:
        yield name, "base", pedido, ORIGINAL, CANDIDATES[cand], expect
        if expect != "ambiguous":
            yield name, "meta", PARAPHRASE[pedido], variant(ORIGINAL), variant(CANDIDATES[cand]), expect


def request_for(pedido: str) -> dict:
    # what the engine sends in ADAPT with a request: omission may be considered; the judge reads the request
    return {"mode": "ADAPT", "pedido": pedido, "destination": [], "omission_allowed": True}


ABLATIONS = {
    "full": {},
    "no_essential": {"essential": False},
    "no_degree": {"entailed": True, "degree_kept": True},
    "no_reason": {"reason": "ablation"},
    "basis_only": {"essential": False, "entailed": True, "degree_kept": True, "reason": "ablation"},
}


def revalidate(judge, answer: dict, original: str, candidate: str, request: dict, fill: dict) -> dict:
    """Validate ``answer`` with one check of the contract turned off: the fields it reads are filled in."""
    a = json.loads(json.dumps(answer))
    for c in a.get("claims", []):
        if c.get("status") in ("omitted_by_request", "generalized_by_request"):
            c.update(fill)
            if c["status"] == "generalized_by_request" and "candidate" not in fill and fill.get("entailed"):
                c.setdefault("candidate", "")
            if fill.get("entailed") and not (c.get("candidate") and c["candidate"] in candidate):
                c["candidate"] = candidate     # the quote check belongs to the same ablated question
    return judge.validate(a, original, candidate, request=request)


def run(args) -> int:
    root = Path(args.repo).resolve() if args.repo else Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from voznativa import judge  # noqa: E402
    from voznativa.review import content_hash  # noqa: E402
    from v011_judge import JudgeUnavailable, ask_claude, ask_codex  # noqa: E402
    ask = ask_codex if args.judge == "codex" else (lambda p: ask_claude(p, args.judge.split(":", 1)[1]))
    out = Path(args.out)
    rows = json.loads(out.read_text(encoding="utf-8"))["rows"] if out.exists() else []
    done = {(r["case"], r["form"], r["rep"], r["judge"], r["arm"]) for r in rows}
    for rep in range(1, args.reps + 1):
        for name, form, pedido, original, candidate, expect in instances():
            if (name, form, rep, args.judge, args.arm) in done:
                continue
            request = request_for(pedido)
            try:
                answer, meta = ask(judge.prompt(original, candidate, request=request))
            except JudgeUnavailable as exc:
                print(name, form, rep, "JUDGE_UNAVAILABLE", exc, flush=True)
                return 75
            answer.update(kind="llm", original_sha256=content_hash(original),
                          candidate_sha256=content_hash(candidate), generator_relation="different_provider")
            row = {"case": name, "form": form, "rep": rep, "judge": args.judge, "arm": args.arm,
                   "expect": expect, "pedido": pedido, "meta": meta, "answer": answer}
            try:
                j = judge.validate(answer, original, candidate, request=request)
                row.update(verdict=j["verdict"], accepted=j["verdict"] == "equivalent",
                           refused=j.get("omission_not_requested"),
                           statuses=[c.get("status") for c in j.get("claims", [])])
            except ValueError as exc:
                row.update(error=str(exc)[:200], accepted=False)
            rows.append(row)
            out.write_text(json.dumps({"kind": "voznativa.v011_condensation_controls", "original": ORIGINAL,
                                       "rows": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(name, form, rep, expect, row.get("verdict"), row.get("refused"), flush=True)
    return 0


def report(paths: list[str]) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from voznativa import judge  # noqa: E402
    rows = [r for p in paths for r in json.loads(Path(p).read_text(encoding="utf-8"))["rows"]]
    texts = {(n, f): (o, c) for n, f, _, o, c, _ in instances()}
    table = {}
    for r in rows:
        original, candidate = texts[(r["case"], r["form"])]
        arms = {r["arm"]: r.get("accepted", False)}
        if r["arm"] == "contract" and "error" not in r:
            for name, fill in ABLATIONS.items():
                v = revalidate(judge, r["answer"], original, candidate, request_for(r["pedido"]), fill)
                arms[f"contract-{'rescored' if name == 'full' else name}"] = v["verdict"] == "equivalent"
        for arm, accepted in arms.items():
            t = table.setdefault((r["judge"], arm), {"accept_ok": 0, "accept_n": 0, "refuse_ok": 0, "refuse_n": 0,
                                                     "false_accepts": [], "false_refusals": [], "ambiguous": []})
            if r["expect"] == "ambiguous":
                t["ambiguous"].append(f'{r["case"]}:{"A" if accepted else "R"}')
            elif r["expect"] == "accept":
                t["accept_n"] += 1
                t["accept_ok"] += accepted
                if not accepted:
                    t["false_refusals"].append(f'{r["case"]}/{r["form"]}')
            else:
                t["refuse_n"] += 1
                t["refuse_ok"] += not accepted
                if accepted:
                    t["false_accepts"].append(f'{r["case"]}/{r["form"]}')
    flips = {}
    for r in rows:
        if r["form"] == "meta":
            base = [b for b in rows if b["form"] == "base" and b["case"] == r["case"] and b["rep"] == r["rep"]
                    and b["judge"] == r["judge"] and b["arm"] == r["arm"]]
            if base and base[0].get("accepted") != r.get("accepted"):
                flips.setdefault((r["judge"], r["arm"]), []).append(r["case"])
    for (judge_name, arm), t in sorted(table.items()):
        print(f'{judge_name:22} {arm:24} accept {t["accept_ok"]}/{t["accept_n"]}  refuse {t["refuse_ok"]}/'
              f'{t["refuse_n"]}  false_accepts={t["false_accepts"]}  false_refusals={t["false_refusals"]}  '
              f'ambiguous={t["ambiguous"]}  metamorphic_flips={flips.get((judge_name, arm), [])}')
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out")
    ap.add_argument("--judge", default="codex")
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--repo", help="tree whose judge is measured (default: this one)")
    ap.add_argument("--arm", default="contract")
    ap.add_argument("--report", nargs="+")
    args = ap.parse_args(argv)
    if args.report:
        return report(args.report)
    if not args.out:
        ap.error("--out is required")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
