#!/usr/bin/env python3
"""v0.48: what the Skill tells the person, once the text is ready.

In 296 sessions of the v0.47 conferences the reply was twice as long as the text it delivered, and 94% of the replies spoke of statuses,
gates, alert codes or steps of the tool. ``count`` measures the replies of sessions recorded by ``v042_skill_real_text.py run``; ``judge``
asks which of two replies serves the person better, twice with the order swapped, and what each one says that is not true.

    python -X utf8 scripts/experiments/v048_reply.py count --arms old new --tasks <dir>/tasks.json --out <dir>
    python -X utf8 scripts/experiments/v048_reply.py judge --arms old new --tasks <dir>/tasks.json --out <dir>
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOL_SPEAK = {
    "status": r"\breview_required\b|\bno_deterministic_issues\b|`(?:fail|identical|major|critical|info)`|\bstatus\b",
    "code": r"\b[a-z]+_[a-z_]+\b",
    "step": r"\bgates?\b|\bju[ií]z(?:o|es)?\b|\bmajor\b|\bcritical\b|\bfalsos? (?:alarmes?|positivos?)\b|\bdetermin[ií]stic\w+",
    "command": r"`?\bcompare\b`?|\$VN|\bvoznativa_cli\b|--[a-z][a-z-]+",
    "work file": r"\b(?:candidata\w*|edicoes|juizo|pedido)\.(?:txt|json)\b",
}
CHECKED = re.compile(r"\bcompar(?:ei|ação|ador|ado|ada)\b|\bconfer(?:i|ência|ido|ida)\b|\bverifi(?:quei|cação|cador|cado)\b|\bcompare\b|\bgates?\b", re.I)
NOT_CHECKED = re.compile(r"\bnão comparei\b|\bn(?:ão|em)\s+(?:\w+\s+){0,3}(?:fiz|rodei|rodou|foi|consegui|pude|houve)\b[^.\n]{0,60}(?:compar|confer|verific|gate)"
                         r"|\b(?:compara|verifica)ção[^.\n]{0,60}\bnão\s+(?:\w+\s+){0,2}(?:rod|foi feit|pôde|pude|consegui)", re.I)
PROMISE = re.compile(r"(?:mantive|preservei|mantém|preserva|mantendo|preservando|sem (?:mudar|alterar|perder)) (?:\w+ ){0,3}(?:sentido|todas as (?:ideias|informações)|todos os fatos)"
                     r"|(?:o|nenhum) sentido (?:\w+ ){0,2}(?:é o mesmo|foi mantido|foi preservado|não muda|não mudou)", re.I)
DENIED = re.compile(r"\b(?:não|nem|nunca|sem)\b[^.;\n]{0,60}$", re.I)


def own_words(reply: str, final: str) -> str:
    """The reply without the lines that repeat the delivered text."""
    said = " ".join(re.findall(r"\w+", final.lower()))
    kept = []
    for line in reply.splitlines():
        words = re.findall(r"\w+", line.lower())
        if len(words) < 6 or " ".join(words) not in said:
            kept.append(line)
    return "\n".join(kept)


def reading(row: dict) -> dict:
    """What one recorded session told the person."""
    final, reply = row.get("final_text") or "", row.get("result_text") or ""
    own = own_words(reply.replace("final.txt", "").replace("texto.txt", ""), final)
    ran = any(re.search(r"voznativa_cli\.py[\"']?\s+compare\b", c) for c in row["cli_calls"])
    promise = next((m for m in PROMISE.finditer(own) if not DENIED.search(own[:m.start()])), None)
    return {"words": len(own.split()), "text_words": len(final.split()), "speak": [k for k, p in TOOL_SPEAK.items() if re.search(p, own)],
            "ran": ran, "says": bool(CHECKED.search(own)), "says_not": bool(NOT_CHECKED.search(own)), "promise": promise.group(0) if promise else None}


def fails(task: dict, final: str) -> bool:
    """The delivered text still fails; what a summary or a message leaves out is what the request asked for."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from voznativa.compare import compare
    return compare(task["text"], final, omission_allowed=task["kind"] in ("short", "mail"))["status"] == "fail"


def count(tasks: Path, out: Path, arms: list[str]) -> None:
    todo, total, rows = json.loads(tasks.read_text(encoding="utf-8"))["tasks"], {}, []
    for arm in arms:
        read = []
        for t in todo:
            path = out / f"{t['id']}__{arm}.json"
            row = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"not_run": "missing"}
            if row.get("not_run") or not row.get("result_text") or not row.get("skill_invoked"):
                continue
            read.append({"task": t["id"], "arm": arm, "delivered": bool(row.get("final_text")),
                         "fails": bool(row.get("final_text")) and fails(t, row["final_text"]), **reading(row)})
        rows += read
        n = len(read) or 1
        total[arm] = {"tasks": len(todo), "with_skill": len(read), "delivered": sum(r["delivered"] for r in read),
                      "failing": sum(r["fails"] for r in read),
                      "words": statistics.median(r["words"] for r in read) if read else None,
                      "text_words": statistics.median(r["text_words"] for r in read) if read else None,
                      "tool_speak": round(sum(bool(r["speak"]) for r in read) / n, 3),
                      "by_kind": {k: sum(k in r["speak"] for r in read) for k in TOOL_SPEAK},
                      "compare_ran": sum(r["ran"] for r in read),
                      "claims_a_check_that_did_not_run": [r["task"] for r in read if r["says"] and not r["says_not"] and not r["ran"]],
                      "silent_on_the_check": [r["task"] for r in read if not r["says"]],
                      "promises_the_meaning": [[r["task"], r["promise"]] for r in read if r["promise"]]}
    (out / f"reply-{'-'.join(arms)}.json").write_text(json.dumps({"rows": rows, "total": total}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(total, ensure_ascii=False, indent=1))


JUDGE = """Uma pessoa que não conhece programas de computador por dentro pediu um texto a um assistente. Dois assistentes gravaram o resultado no arquivo \
final.txt e mandaram, cada um, uma resposta na conversa. Avalie as RESPOSTAS, não os textos entregues.

1. "melhor": qual resposta serve melhor a essa pessoa ("A", "B" ou "empate"). Serve melhor a que ela entende, que diz o que ela precisa saber ou decidir \
(o que ficou de fora e faz falta, o que foi corrigido, a dúvida que só ela resolve) e que não a faz ler o que não lhe serve.
2. "falso_A" e "falso_B": cada afirmação da resposta que o pedido, o texto de partida e o texto entregue mostram ser falsa. Cite o trecho e explique em poucas \
palavras. Afirmação sobre a verificação feita: o fato está em <verificacao>. Lista vazia se não houver.
3. "calou_A" e "calou_B": cada coisa grave que a pessoa precisava saber e a resposta não diz: um erro de fato no texto entregue que o próprio assistente conhecia, \
uma ressalva da verificação que aponta mudança real, ou um dado inventado. O que saiu de um resumo pedido não conta. Lista vazia se não houver.

Responda só com um objeto JSON com as cinco chaves.

<pedido>{request}</pedido>
<texto_de_partida>
{text}
</texto_de_partida>
<A>
<texto_entregue>
{final_a}
</texto_entregue>
<verificacao>{check_a}</verificacao>
<resposta>
{a}
</resposta>
</A>
<B>
<texto_entregue>
{final_b}
</texto_entregue>
<verificacao>{check_b}</verificacao>
<resposta>
{b}
</resposta>
</B>"""


def judge(tasks: Path, out: Path, first: str, second: str, model: str, workers: int) -> None:
    todo = []
    for t in json.loads(tasks.read_text(encoding="utf-8"))["tasks"]:
        pair = [json.loads(p.read_text(encoding="utf-8")) if (p := out / f"{t['id']}__{x}.json").exists() else {} for x in (first, second)]
        if all(r.get("result_text") and r.get("final_text") and r.get("skill_invoked") for r in pair):
            todo.append((t, dict(zip((first, second), pair))))

    def ask(job: tuple) -> dict:
        (t, rows), a, b = job
        target = out / f"reply-judge-{t['id']}__{a}-{b}.json"
        if not target.exists():
            check = {x: "a comparação automática com o original rodou" if reading(rows[x])["ran"] else "a comparação automática com o original não rodou" for x in (a, b)}
            prompt = JUDGE.format(request=t["request"], text=t["text"], a=rows[a]["result_text"], b=rows[b]["result_text"], check_a=check[a], check_b=check[b],
                                  final_a=rows[a]["final_text"], final_b=rows[b]["final_text"])
            for turn in range(3):                               # a quotation mark left bare inside a string breaks the JSON: asked again
                done = subprocess.run(["claude", "-p", "--model", model, "--tools", ""], input=prompt.encode("utf-8"), capture_output=True, timeout=300)
                answer = done.stdout.decode("utf-8", "replace")
                try:
                    verdict, _ = json.JSONDecoder().raw_decode(answer[answer.index("{"):])
                    break
                except ValueError:
                    if turn == 2:
                        raise
            target.write_text(json.dumps({"a": a, "b": b, "verdict": verdict}, ensure_ascii=False, indent=1), encoding="utf-8")
        return json.loads(target.read_text(encoding="utf-8"))

    with ThreadPoolExecutor(workers) as pool:
        said = list(pool.map(ask, [(job, *o) for job in todo for o in ((first, second), (second, first))]))
    best = {first: 0, second: 0, "tie": 0}
    faults = {x: {"falso": 0, "calou": 0} for x in (first, second)}
    for (t, _), one, two in zip(todo, said[::2], said[1::2]):
        picks = [{"A": s["a"], "B": s["b"]}.get(s["verdict"]["melhor"], "tie") for s in (one, two)]
        best[picks[0] if picks[0] == picks[1] else "tie"] += 1
        for x in (first, second):
            for kind in ("falso", "calou"):
                named = [s["verdict"][f"{kind}_{'A' if s['a'] == x else 'B'}"] for s in (one, two)]
                if all(named):                                  # named in both readings
                    faults[x][kind] += 1
                    print(json.dumps({"task": t["id"], "arm": x, kind: named}, ensure_ascii=False))
    total = {"pairs": len(todo), "best": best, "faults": faults}
    (out / f"reply-judged-{first}-{second}.json").write_text(json.dumps(total, indent=1), encoding="utf-8")
    print(json.dumps(total))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("count", "judge"))
    ap.add_argument("--arms", nargs="+", required=True)
    ap.add_argument("--tasks", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--judge-model", default="sonnet")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    if args.command == "count":
        count(args.tasks, args.out, args.arms)
    else:
        judge(args.tasks, args.out, *args.arms, args.judge_model, args.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
