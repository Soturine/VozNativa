#!/usr/bin/env python3
"""v0.42: the Skill on everyday requests (correct, formal e-mail, summary, plain words, clearer, better prose), over real texts.

The texts are public and stay outside the checkout. A session sends its text to a model provider, so only an item recorded as CC BY or public
domain is drawn, from the sources in ``SOURCES``. (The first diagnostic run drew store reviews, which the corpus policy does not let out
without permission; see docs/releases/v0.42/PLAN.md.) ``dev`` and ``conf`` never share a text.

    python -X utf8 scripts/experiments/v042_skill_real_text.py draw --split dev --each 3 --out <dir outside the checkout>
    python -X utf8 scripts/experiments/v042_skill_real_text.py run --arm skill --src <checkout> --tasks <dir>/tasks.json --work <empty dir> --out <dir>
    python -X utf8 scripts/experiments/v042_skill_real_text.py run --arm none ...                  # the same model without the Skill
    python -X utf8 scripts/experiments/v042_skill_real_text.py score --tasks <dir>/tasks.json --out <dir>
    python -X utf8 scripts/experiments/v042_skill_real_text.py judge --pair old new ...             # which result serves the request better, blind
    python -X utf8 scripts/experiments/v042_skill_real_text.py audit --arms old new ...             # serious factual errors, each result read alone, twice
    python -X utf8 scripts/experiments/v042_skill_real_text.py sheet --arms old new ...             # those errors without the arm, to label by hand
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent)]
HOME = Path("~/.voznativa").expanduser()
SEED = 42
SENDABLE = {"cc_by", "public_domain"}
SOURCES = {"news": {"wikinoticias"}, "science": {"scielo"}, "essay": {"globalvoices-pt"}, "law": {"planalto"}}
# kind of request: source, words of the passage, the request in the two splits
KINDS = {
    "mail": ("news", (110, 220), "Escreve um e-mail para a minha equipe contando esta notícia.", "Transforma esta notícia num e-mail para os colegas do trabalho."),
    "short": ("news", (120, 260), "Resume em até três frases para eu mandar no WhatsApp.", "Faz um resumo curto desta notícia, no máximo três frases."),
    "lay": ("science", (110, 240), "Reescreve para um leigo entender, sem perder o que o estudo diz.", "Explica este trecho do estudo em linguagem simples."),
    "clear": ("essay", (110, 240), "Deixa este trecho mais claro e direto.", "Reescreve este trecho de forma mais clara e objetiva."),
    "fix": ("news", (60, 200), "Corrige os erros de português deste texto.", "Arruma o português disto, por favor."),
    "prose": ("science", (110, 240), "Melhora a redação deste trecho do meu relatório.", "Dá uma melhorada na escrita deste trecho, está pesado."),
}


# Other wordings of the same requests: in the first conference, whether the Skill was used depended on the wording. "2" splits take these.
PHRASES = {
    "dev2": {
        "mail": ("Transforma esta notícia num e-mail para os colegas do trabalho.", "Escreve um e-mail para a minha equipe contando esta notícia."),
        "short": ("Faz um resumo curto desta notícia, no máximo três frases.", "Me dá um resumo disso em um parágrafo.", "Quais são os pontos principais disto? Escreve em poucas linhas."),
        "lay": ("Explica este trecho do estudo em linguagem simples.", "Escreve isso de um jeito que a minha mãe entenda.", "O que este trecho quer dizer? Explica sem termo técnico."),
    },
    "conf2": {
        "mail": ("Escreve um e-mail curto avisando o pessoal do setor sobre isto.", "Preciso contar isto a um cliente por e-mail. Escreve para mim."),
        "short": ("Preciso de um resumo disto para abrir a reunião, coisa de um parágrafo.", "Encurta esta notícia para um post, sem perder o principal.", "Faz uma síntese deste texto em até quatro linhas."),
        "lay": ("Escreve isto para o jornal do bairro, para quem não é da área.", "Deixa este trecho fácil para um adolescente entender.", "Explica isto para quem nunca ouviu falar do assunto."),
    },
    # v0.43: the reader is told how long the text may be
    "dev3": {"mail": ("Escreve um e-mail curtinho para o time contando isto.", "Manda isso numa mensagem curta para o grupo da empresa.",
                      "Faz um e-mail breve para a diretoria com esta notícia.", "Resume isto numa mensagem rápida de WhatsApp.")},
    "conf3": {"mail": ("Escreve um e-mail bem curto para os colegas sobre isto.", "Preciso avisar um fornecedor disto por e-mail, coisa rápida.",
                       "Transforma isto num recado curto para a equipe.", "Põe isto numa mensagem breve para o grupo do setor.")},
    "conf4": {"mail": ("Avisa a minha chefe disto num e-mail curto.", "Escreve um recado rápido para os vizinhos do prédio sobre isto.",
                       "Conta isto num e-mail breve para os clientes.", "Faz uma mensagem curta para mandar aos professores com esta notícia.")},
    # v0.47: only to have new shortened texts to compare
    "conf5": {"mail": ("Resume esta notícia num e-mail para o meu sócio.", "Monta um e-mail curto para os voluntários da ONG contando isto.",
                       "Escreve um comunicado breve para os funcionários com base nisto.", "Manda isto para a família num recado curto."),
              "short": ("Resume isto em um parágrafo só.", "Me diz em poucas frases o que aconteceu.", "Faz uma versão curta desta notícia para o boletim interno.",
                        "Condensa este texto em umas cinco linhas.")},
    "dev6": {"mail": ("Escreve um e-mail enxuto para o conselho da escola sobre isto.", "Passa isto para um colega em poucas linhas.",
                      "Prepara um e-mail breve para os associados do sindicato com esta notícia.", "Quero avisar a minha turma disto, faz um recado curto."),
             "short": ("Diz o essencial desta notícia em um parágrafo.", "Reduz este texto à metade.", "Preciso disto bem mais curto para ler no rádio.",
                       "Tira o que não é importante e me devolve um texto curto.")},
    # v0.48: what the Skill tells the person at the end
    "conf6": {"mail": ("Conta isto num e-mail para a minha irmã.", "Escreve um aviso curto para os pais dos alunos sobre isto.",
                       "Faz um e-mail para o pessoal do escritório com esta notícia.", "Põe isto num recado para o síndico."),
              "short": ("Resume isto para eu ler no ônibus.", "Me conta esta notícia em três linhas.", "Preciso de um resumo bem objetivo disto.",
                        "Deixa só o principal desta notícia."),
              "lay": ("Explica isto para o meu avô.", "Traduz este trecho para português de gente comum.", "Quero publicar isto na página da escola, deixa fácil de entender.",
                      "Reescreve isto sem palavra difícil."),
              "clear": ("Este trecho está confuso, arruma para mim.", "Simplifica a leitura deste texto sem cortar nada."),
              "prose": ("Dá um trato neste parágrafo da minha dissertação.", "Melhora este texto, quero que fique bom de ler.")},
    "dev7": {"mail": ("Avisa os moradores disto por e-mail.", "Escreve para o meu professor contando isto, sem enrolar.",
                      "Preciso mandar isto ao contador, monta o e-mail.", "Faz um recado para a equipe da recepção com esta notícia."),
             "short": ("Resume esta notícia para quem não leu.", "Quero só o essencial disto, em um parágrafo pequeno.", "Me faz um resumo para colar no mural.",
                       "O que esta notícia diz? Em duas ou três frases."),
             "lay": ("Conta isto como se fosse para o meu vizinho.", "Preciso explicar isto a pacientes, escreve simples.", "Transforma isto num texto que qualquer pessoa entenda.",
                     "Tira o jargão deste trecho."),
             "clear": ("Deixa este texto mais fácil de acompanhar.", "Está enrolado, escreve de um jeito mais direto."),
             "prose": ("Melhora a fluência deste trecho do meu artigo.", "Dá uma polida nisto antes de eu entregar à orientadora.")},
    # v0.49: the same question, twice the texts
    "dev8": {"mail": ("Escreve para a síndica contando isto.", "Preciso passar isto ao pessoal do turno da noite, faz a mensagem.",
                      "Monta um e-mail para os pais do time com esta notícia.", "Quero contar isto a um amigo por e-mail."),
             "short": ("Faz um resumo para o jornal da escola.", "Me dá a versão curta disto.", "Resume, por favor. Tenho um minuto para ler.",
                       "Quero isto em poucas linhas, para pôr na agenda."),
             "lay": ("Explica isto para a minha mãe entender.", "Preciso apresentar isto a uma turma do fundamental, deixa simples.",
                     "Escreve isto para quem nunca estudou o assunto.", "O que este trecho quer dizer? Reescreve em palavras comuns."),
             "clear": ("Dá para deixar isto mais claro?", "Organiza melhor estas frases, estou me perdendo na leitura."),
             "prose": ("Este parágrafo está duro, melhora.", "Ajeita o texto do meu relatório para ficar mais agradável.")},
    "dev9": {"mail": ("Faz um e-mail para a minha tia contando esta notícia.", "Escreve ao diretor do colégio sobre isto.",
                      "Preciso de um recado sobre isto para o grupo do condomínio.", "Conta isto por e-mail a uma colega que está de férias."),
             "short": ("Resume isto para a reunião de amanhã.", "Encurta esta notícia, só com o que importa.", "Faz um parágrafo com o principal deste texto.",
                       "Quero uma versão pequena disto para o mural da empresa."),
             "lay": ("Explica este trecho para um paciente.", "Deixa isto simples para o pessoal da minha rua.", "Reescreve para quem não é da área.",
                     "Minha avó quer saber o que diz aqui, escreve de um jeito fácil."),
             "clear": ("Este texto está difícil de ler, melhora a clareza.", "Reescreve com frases mais claras, sem tirar informação."),
             "prose": ("Melhora a redação deste trecho do meu trabalho.", "O texto está truncado, deixa correr melhor.")},
}


def _split(key: str) -> str:
    return "dev" if hashlib.sha256(key.encode()).digest()[0] % 2 == 0 else "conf"


def _passage(text: str, low: int, high: int) -> str | None:
    """Whole paragraphs from the first long one on, within the size asked."""
    kept: list[str] = []
    for p in (" ".join(p.split()) for p in text.split("\n\n")):
        if not kept and (len(p.split()) < 25 or p[-1:] not in ".!?"):
            continue
        if sum(len(k.split()) for k in kept) + len(p.split()) > high:
            break
        kept.append(p)
    return "\n\n".join(kept) if sum(len(k.split()) for k in kept) >= low else None


def pool(source: str, split: str, low: int, high: int) -> list[tuple[str, str]]:
    out = {}
    for path in sorted(HOME.glob("fire-trial*/items.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            if item["source"] in SOURCES[source] and item["rights"] in SENDABLE and (text := _passage(item["text"], low, high)):
                out[item["id"]] = text
    return [(k, t) for k, t in sorted(out.items()) if _split(k) == split]


def draw(split: str, each: int, seed: int, out: Path, kinds: list[str], exclude: list[Path]) -> None:
    rng, tasks = random.Random(seed), []
    used = {t["source"] for f in exclude for t in json.loads(f.read_text(encoding="utf-8"))["tasks"]}
    for kind in kinds:
        source, (low, high), *requests = KINDS[kind]
        said = PHRASES[split][kind] if split in PHRASES else (requests[split == "conf"],)
        rows = [r for r in pool(source, split.rstrip("23456789"), low, high) if r[0] not in used]
        for n, (key, text) in enumerate(rng.sample(rows, each)):
            used.add(key)
            tasks.append({"id": f"{kind}-{sum(t['kind'] == kind for t in tasks) + 1:02}", "kind": kind, "source": key,
                          "request": said[n % len(said)], "text": text})
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(tasks), "tasks")


def run(src: Path, arm: str, tasks: Path, work: Path, out: Path, workers: int) -> None:
    from v0105_host_session import run as session

    def one(t: dict) -> str:
        target = out / f"{t['id']}__{arm}.json"
        if target.exists():                                   # never rerun a recorded session
            return f"{t['id']} kept"
        text = work / f"{t['id']}__{arm}.txt"
        text.write_text(t["text"], encoding="utf-8")
        try:
            row = session(SimpleNamespace(skill_src=str(src), text=str(text), request=t["request"], model="haiku", explicit=False, no_skill=arm == "none",
                                          workdir=str(work / f"{t['id']}__{arm}"), max_turns=30, timeout=600, max_budget_usd=None, stop_hook=None,
                                          tail="O texto está em texto.txt. Grave o resultado em final.txt."))
        except Exception as error:                            # host error, quota, timeout: kept, with the reason
            row = {"not_run": f"{type(error).__name__}: {str(error)[:200]}"}
        shutil.rmtree(work / f"{t['id']}__{arm}" / ".claude", ignore_errors=True)        # the copy of the Skill, 4 MB a session; what it wrote stays
        target.write_text(json.dumps(row, ensure_ascii=False, indent=1), encoding="utf-8")
        return f"{t['id']} {row.get('not_run') or row['seconds']}"
    for d in (work, out):
        d.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(workers) as pool_:
        for line in pool_.map(one, json.loads(tasks.read_text(encoding="utf-8"))["tasks"]):
            print(arm, line, flush=True)


def score(tasks: Path, out: Path) -> None:
    from voznativa.compare import compare
    rows = []
    for t in json.loads(tasks.read_text(encoding="utf-8"))["tasks"]:
        for p in sorted(out.glob(f"{t['id']}__*.json")):
            r, arm = json.loads(p.read_text(encoding="utf-8")), p.stem.split("__")[1]
            if r.get("not_run") or not r.get("final_text"):
                rows.append({"task": t["id"], "arm": arm, "not_run": r.get("not_run") or "no final.txt"})
                continue
            final = r["final_text"]
            report = compare(t["text"], final, omission_allowed=t["kind"] == "short")
            commands = [re.search(r"voznativa_cli\.py[\"']?\s+(.*)", c, re.S) for c in r["cli_calls"]]
            rows.append({"task": t["id"], "arm": arm, "skill": r["skill_invoked"], "cli": [m.group(1).split()[0] for m in commands if m],
                         "status": report["status"], "codes": sorted({i["code"] for i in report["issues"] if i["severity"] != "info"}),
                         "words": [len(t["text"].split()), len(final.split())], "same": final.strip() == t["text"].strip(),
                         "seconds": r["seconds"], "turns": r["turns"]})
            print(json.dumps(rows[-1], ensure_ascii=False))
    (out / "score.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")


JUDGE = """Uma pessoa entregou um texto a dois assistentes e fez o mesmo pedido. Compare os dois resultados.

1. "melhor": qual atende melhor ao pedido para quem vai ler ("A", "B" ou "empate"). Um erro de fato pesa mais do que o estilo.
2. "erros_A" e "erros_B": cada afirmação que contradiz o texto de partida, muda valor, nome, negação, condição ou quem fez o quê, ou que não está nele. \
Cite o trecho e diga o erro em poucas palavras. Deixar algo de fora num resumo ou explicar um termo não é erro. Lista vazia se não houver.

Responda só com um objeto JSON com as três chaves.

<pedido>{request}</pedido>
<texto_de_partida>
{text}
</texto_de_partida>
<A>
{a}
</A>
<B>
{b}
</B>"""


def judge(tasks: Path, out: Path, first: str, second: str, model: str, workers: int) -> None:
    """Which of two arms serves the request better, asked twice with the order swapped; a verdict that depends on the order is a tie."""
    def ask(job: tuple) -> dict:
        t, a, b = job
        target = out / f"judge-{t['id']}__{a}-{b}.json"
        if not target.exists():
            text = {x: json.loads((out / f"{t['id']}__{x}.json").read_text(encoding="utf-8")).get("final_text") or "(nada foi entregue)" for x in (a, b)}
            prompt = JUDGE.format(request=t["request"], text=t["text"], a=text[a].strip(), b=text[b].strip())
            done = subprocess.run(["claude", "-p", "--model", model, "--tools", ""], input=prompt.encode("utf-8"), capture_output=True, timeout=300)
            answer = done.stdout.decode("utf-8", "replace")
            verdict, _ = json.JSONDecoder().raw_decode(answer[answer.index("{"):])      # the first object: a reading may add a line after it
            target.write_text(json.dumps({"a": a, "b": b, "verdict": verdict}, ensure_ascii=False, indent=1), encoding="utf-8")
        return json.loads(target.read_text(encoding="utf-8"))
    todo = json.loads(tasks.read_text(encoding="utf-8"))["tasks"]
    with ThreadPoolExecutor(workers) as pool_:
        said = list(pool_.map(ask, [(t, *o) for t in todo for o in ((first, second), (second, first))]))
    rows, total = [], {}
    for t, one, two in zip(todo, said[::2], said[1::2]):
        picks = [{"A": s["a"], "B": s["b"]}.get(s["verdict"]["melhor"], "tie") for s in (one, two)]
        errors = {x: [len(s["verdict"]["erros_A" if s["a"] == x else "erros_B"]) for s in (one, two)] for x in (first, second)}
        rows.append({"task": t["id"], "best": picks[0] if picks[0] == picks[1] else "tie", "errors": errors})
        k = total.setdefault(t["kind"], {first: 0, second: 0, "tie": 0, f"errors_{first}": 0, f"errors_{second}": 0})
        k[rows[-1]["best"]] += 1
        for x in (first, second):
            k[f"errors_{x}"] += min(errors[x]) > 0          # a text with an error named in both readings
        print(json.dumps(rows[-1]))
    (out / f"judged-{first}-{second}.json").write_text(json.dumps({"rows": rows, "by_kind": total}, indent=1), encoding="utf-8")
    print(json.dumps(total, indent=1))


AUDIT = """Alguém pediu isto a um assistente: "{request}"
Compare o resultado com o texto de partida e aponte só os erros graves de fato: quem lê o resultado passa a acreditar em algo que o texto de partida \
contradiz ou não diz (valor, nome, data, negação, condição, quem fez ou disse o quê, certeza, causa, compromisso, opinião ou conselho acrescentado).

Não é erro grave: trocar palavras por outras de sentido próximo, deixar algo de fora, explicar corretamente um termo, dizer explicitamente o que está implícito, \
saudação, despedida ou espaço para assinatura, estilo. Na dúvida, não aponte.

Responda só com JSON: {{"erros": [{{"resultado": "<trecho literal do resultado>", "partida": "<trecho literal do texto de partida que o desmente, ou vazio se nada o sustenta>", "erro": "<poucas palavras>"}}]}}. Lista vazia se não houver.

<texto_de_partida>
{text}
</texto_de_partida>
<resultado>
{result}
</resultado>"""


def words(text: str) -> set[str]:
    return set(re.findall(r"\w{3,}", text.lower()))


def same(e: dict, f: dict) -> bool:
    """Two readings quote the same passage: half the words of the shorter quote."""
    a, b = words(e["resultado"]), words(f["resultado"])
    return len(a & b) * 2 >= min(len(a), len(b)) > 0


def audit(tasks: Path, out: Path, arms: list[str], model: str, workers: int) -> None:
    """Serious factual errors of each result, read alone and twice; an error counts only when both readings quote the same passage."""
    todo = json.loads(tasks.read_text(encoding="utf-8"))["tasks"]
    def ask(job: tuple) -> list[dict]:
        t, arm, turn = job
        target = out / f"audit-{t['id']}__{arm}-{turn}.json"
        if not target.exists():
            result = json.loads((out / f"{t['id']}__{arm}.json").read_text(encoding="utf-8")).get("final_text") or ""
            prompt = AUDIT.format(request=t["request"], text=t["text"], result=result.strip())
            done = subprocess.run(["claude", "-p", "--model", model, "--tools", ""], input=prompt.encode("utf-8"), capture_output=True, timeout=300)
            answer = done.stdout.decode("utf-8", "replace")
            said, _ = json.JSONDecoder().raw_decode(answer[answer.index("{"):])
            target.write_text(json.dumps(said, ensure_ascii=False, indent=1), encoding="utf-8")
        return json.loads(target.read_text(encoding="utf-8"))["erros"]
    jobs = [(t, arm, turn) for t in todo for arm in arms for turn in (1, 2)]
    with ThreadPoolExecutor(workers) as pool_:
        said = list(pool_.map(ask, jobs))
    total: dict = {}
    for (t, arm, _), one, two in zip(jobs[::2], said[::2], said[1::2]):
        both = [e for e in one if any(same(e, f) for f in two)]
        k = total.setdefault(t["kind"], {}).setdefault(arm, {"texts": 0, "with_error": 0, "errors": 0})
        k["texts"] += 1
        k["with_error"] += bool(both)
        k["errors"] += len(both)
        for e in both:
            print(json.dumps({"task": t["id"], "arm": arm, **e}, ensure_ascii=False))
    (out / f"audited-{'-'.join(arms)}.json").write_text(json.dumps(total, indent=1), encoding="utf-8")
    print(json.dumps(total))


def sheet(tasks: Path, out: Path, arms: list[str], seed: int) -> None:
    """The errors both readings named, shuffled and without the arm, for a person to label before anything is counted."""
    todo, items = json.loads(tasks.read_text(encoding="utf-8"))["tasks"], []
    for t in todo:
        for arm in arms:
            one, two = (json.loads((out / f"audit-{t['id']}__{arm}-{n}.json").read_text(encoding="utf-8"))["erros"] for n in (1, 2))
            items += [{"task": t["id"], "arm": arm, "source": t["text"], **e} for e in one if any(same(e, f) for f in two)]
    random.Random(seed).shuffle(items)
    (out / "sheet-key.json").write_text(json.dumps([[x["task"], x.pop("arm")] for x in items]), encoding="utf-8")
    (out / "sheet.json").write_text(json.dumps([{"n": n, **x} for n, x in enumerate(items, 1)], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(items)} passages to label")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("draw", "run", "score", "judge", "audit", "sheet"))
    ap.add_argument("--split", choices=("dev", "conf", *PHRASES))
    ap.add_argument("--each", type=int, default=3)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--kinds", default=",".join(KINDS))
    ap.add_argument("--exclude", type=Path, nargs="*", default=[], help="tasks.json files whose texts are not drawn again")
    ap.add_argument("--src", type=Path)
    ap.add_argument("--arm")
    ap.add_argument("--tasks", type=Path)
    ap.add_argument("--work", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--pair", nargs=2, help="two arms to judge")
    ap.add_argument("--arms", nargs="*", help="arms to audit")
    ap.add_argument("--judge-model", default="sonnet")
    args = ap.parse_args()
    if args.command == "draw":
        draw(args.split, args.each, args.seed, args.out, args.kinds.split(","), args.exclude)
    elif args.command == "run":
        run(args.src, args.arm, args.tasks, args.work, args.out, args.workers)
    elif args.command == "audit":
        audit(args.tasks, args.out, args.arms, args.judge_model, args.workers)
    elif args.command == "sheet":
        sheet(args.tasks, args.out, args.arms, args.seed)
    elif args.command == "judge":
        judge(args.tasks, args.out, *args.pair, args.judge_model, args.workers)
    else:
        score(args.tasks, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
