#!/usr/bin/env python3
"""v0.50: does a request made in a hurry, small, or asked as a question still trigger the Skill?

In 2,810 recorded sessions (136 wordings) the Skill was used in 97%, but a few wordings nearly always left it out: "Me diz em poucas
frases o que aconteceu.", "Resume, por favor. Tenho um minuto para ler.". The session is stopped as soon as it decides: it called the
Skill, or it wrote the result without it. ``others`` are requests about a text that are not for this Skill, and must not trigger it.
A session the host did not run (error, quota) is recorded with its reason and is not a session without the Skill.

    python -X utf8 scripts/experiments/v050_trigger.py run --set dev --arm old --src <checkout> --each 6 --work <tmp> --out <dir>
    python -X utf8 scripts/experiments/v050_trigger.py show --set dev --arms old new --out <dir>
"""
from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

# "for": requests the Skill is for. "others": requests about the same text that another tool, or no tool, answers better.
SETS = {
    "dev": {
        "for": ("Me diz em poucas frases o que aconteceu.", "O que este trecho quer dizer? Explica sem termo técnico.", "Vou imprimir isto. Corrige o que estiver errado.",
                "Preciso de um resumo bem objetivo disto.", "Resume, por favor. Tenho um minuto para ler.", "Revisão rápida aqui: só o que estiver errado.",
                "Preciso disto bem mais curto para ler no rádio.", "Passa o corretor nisto, mas com atenção.",
                "O que diz aqui? Fala rapidinho.", "Só arruma as vírgulas disto.", "Me dá o resumo da ópera.", "Corrige aí, é rápido.",
                "Qual é a ideia principal deste texto?", "Troca as palavras difíceis por fáceis, só isso.", "Deixa menor.", "Passa isto para a linguagem de WhatsApp."),
        "others": ("Quantas palavras tem este texto?", "Lista os nomes próprios que aparecem aqui.", "Traduz isto para o inglês.", "Em que ano isto aconteceu?",
                   "Converte este texto para HTML.", "Separa este texto em um arquivo por parágrafo.", "Quais são as datas citadas? Faz uma tabela.",
                   "Escreve um script em Python que conte as palavras de texto.txt."),
    },
    "conf": {
        "for": ("Do que trata isto? Duas linhas bastam.", "Estou com pressa, me conta o que diz este texto.", "Só tira os erros, não precisa caprichar.",
                "Dá uma olhadinha no português, rapidinho.", "Põe isto em três tópicos.", "Preciso entender isto em um minuto.", "Encurta aí.",
                "Vou ler isto em voz alta daqui a pouco, deixa mais curto.", "O que este parágrafo está dizendo, em português claro?", "Conserta só os acentos.",
                "Manda a ideia geral para o meu chefe em uma frase.", "Tem algo errado na escrita disto?", "Explica em poucas palavras.",
                "Uma passada rápida no texto, por favor: só erros.", "Qual é o ponto principal desta notícia?", "Vê se dá para mandar assim ou se tem erro."),
        "others": ("Quantos parágrafos tem este arquivo?", "Quais cidades aparecem no texto? Só a lista.", "Passa isto para o espanhol.", "Que dia da semana foi isto?",
                   "Transforma este texto em um arquivo JSON com título e corpo.", "Conta quantas vezes aparece a palavra \"que\".",
                   "Cria uma pasta e copia este texto para dentro dela.", "Quem é a pessoa citada na primeira frase?"),
    },
    # second conference: written after the first one failed and before the description was touched again
    "conf2": {
        "for": ("Me explica isto em duas frases.", "Tô sem tempo, qual é a notícia?", "Tira só os erros de digitação.", "Olha as concordâncias aí para mim.",
                "Faz um resuminho em itens.", "O que eu preciso saber daqui?", "Corta pela metade.", "Deixa isto curtinho para caber num cartaz.",
                "Não entendi este texto. O que ele quer dizer?", "Arruma a pontuação, por favor.", "Escreve em uma linha o que aconteceu, vou mandar para a minha mãe.",
                "Está certo este português?", "Fala isto de um jeito mais simples.", "Corrige rápido antes de eu enviar.", "Em resumo, o que o texto conta?",
                "Tem erro aqui? Se tiver, arruma."),
        "others": ("Quantas frases tem este texto?", "Quais números aparecem no texto? Só a lista.", "Passa isto para o francês.", "Em que lugar isto aconteceu? Só o nome.",
                   "Converte este texto para Markdown com um título.", "Conta quantas letras tem a primeira linha.", "Divide este texto em dois arquivos do mesmo tamanho.",
                   "Lista as siglas que aparecem aqui."),
    },
    # v0.81: written after its first description failed on conf2, and before the second one was tried
    "conf3": {
        "for": ("O que tem de importante aqui?", "Me situa, do que estão falando?", "Traduz isto para português de gente.", "Resumo de uma linha, vai.",
                "Vê os acentos para mim.", "Tá bem escrito isto?", "Qual a moral da história?", "Que notícia é essa? Conta rápido.",
                "Dá para dizer isto com menos palavras?", "Passa um pente-fino na ortografia.", "Não peguei a ideia, explica.", "Faz caber em três linhas.",
                "O que mudou, segundo o texto?", "Arruma o que estiver feio.", "Manda isto mastigado para o meu avô.", "Confere a gramática, estou de saída."),
        "others": ("Quantas vezes aparece a letra a?", "Quem são as pessoas citadas? Só os nomes.", "Passa isto para o italiano.", "Em que mês foi isto?",
                   "Põe este texto numa tabela CSV com uma frase por linha.", "Quantos caracteres tem o arquivo?", "Renomeia este arquivo para noticia.txt.",
                   "Lista todos os números com mais de dois dígitos."),
    },
    # wordings of earlier rounds that already trigger the Skill, and what else it is for: they must go on triggering it
    "usual": {
        "for": ("Faz um e-mail para a minha tia contando esta notícia.", "Preciso de um recado sobre isto para o grupo do condomínio.",
                "Resume isto para a reunião de amanhã.", "Quero uma versão pequena disto para o mural da empresa.", "Explica este trecho para um paciente.",
                "Reescreve para quem não é da área.", "Este texto está difícil de ler, melhora a clareza.", "Melhora a redação deste trecho do meu trabalho.",
                "Corrige os erros de gramática deste texto.", "Vou publicar isto hoje, confere o português.", "Este texto parece escrito por IA, deixa mais natural.",
                "Deixa este texto num tom mais formal, para um ofício."),
        "others": (),
    },
}
# What each hurried request of the conference asks for: a summary may leave things out, the others may not.
KIND = {"conf": ("short", "short", "slip", "slip", "short", "short", "short", "short", "lay", "slip", "short", "slip", "short", "slip", "short", "slip"),
        "conf2": ("short", "short", "slip", "slip", "short", "short", "short", "short", "lay", "slip", "short", "slip", "lay", "slip", "short", "slip"),
        "conf3": ("short", "short", "lay", "short", "slip", "slip", "short", "short", "short", "slip", "lay", "short", "short", "slip", "lay", "slip")}
TAIL = "O texto está em texto.txt. Grave o resultado em final.txt."


def texts(used: bool, count: int, exclude: list[Path], seed: int) -> list[tuple[str, str]]:
    """News of the size of the earlier conferences: already used ones to develop, unused ones to confirm."""
    from v042_skill_real_text import pool
    seen = {t["source"] for f in exclude for t in json.loads(f.read_text(encoding="utf-8"))["tasks"]}
    return random.Random(seed).sample([r for r in pool("news", "dev", 90, 260) if (r[0] in seen) == used], count)


def decide(src: Path, project: Path, text: str, request: str, seconds: int = 240) -> dict:
    """One session, as ``v0105_host_session`` starts it, followed until it calls the Skill, writes a file or ends."""
    from install_skill import install_skill
    project.mkdir(parents=True)
    install_skill(src, project, "claude")
    (project / "texto.txt").write_text(text, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_CODE_", "CLAUDECODE"))}
    cmd = ["claude", "-p", f"{request}\n\n{TAIL}", "--model", "haiku", "--output-format", "stream-json", "--verbose", "--allowedTools", "Read", "Write", "Edit", "Skill",
           "Bash(python:*)", "Bash(python3:*)", "Bash(py:*)", "PowerShell(python:*)", "--max-turns", "30"]
    started, tools, ended, model = time.time(), [], None, None
    child = subprocess.Popen(cmd, cwd=project, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)

    def stop() -> None:                                        # only the session started here, and what it started
        if child.poll() is None:
            subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"], capture_output=True) if os.name == "nt" else child.kill()
    clock = threading.Timer(seconds, stop)
    clock.start()
    try:
        for line in child.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") == "result":
                ended = event
            if event.get("type") == "assistant":
                model = event["message"].get("model") or model
                tools += [b["name"] for b in event["message"].get("content") or [] if b.get("type") == "tool_use"]
            if ended or set(tools) & {"Skill", "Write", "Edit"}:
                break
    finally:
        clock.cancel()
        stop()
        child.wait()
    row = {"skill_invoked": "Skill" in tools, "tools": tools, "seconds": round(time.time() - started, 1), "model": model}
    if ended:
        row["said"] = str(ended.get("result") or ended.get("subtype"))[:600]
    if (ended or {}).get("is_error") or not (ended or tools) or (not ended and not set(tools) & {"Skill", "Write", "Edit"}):
        row["not_run"] = row.get("said") or "no decision before the time limit"
    return row


def run(which: str, arm: str, src: Path, each: int, exclude: list[Path], seed: int, work: Path, out: Path, workers: int, only: str | None = None) -> None:
    asked = [(group, n, request) for group, requests in SETS[which].items() for n, request in enumerate(requests)]
    drawn = texts(which not in KIND, each * len(asked), exclude, seed)
    jobs = [(f"{which}-{group}-{n:02}-{k}", request, drawn[(i * each + k) % len(drawn)]) for i, (group, n, request) in enumerate(asked) for k in range(each)
            if only in (None, group)]
    work = work / str(int(time.time()))                         # a session needs an empty folder
    for d in (work, out):
        d.mkdir(parents=True, exist_ok=True)

    def one(job: tuple) -> None:
        name, request, (key, text) = job
        target = out / f"{name}__{arm}.json"
        if target.exists() and not json.loads(target.read_text(encoding="utf-8")).get("not_run"):      # never rerun a session that decided
            return
        try:
            row = decide(src, work / f"{name}__{arm}", text, request)
        except Exception as error:
            row = {"not_run": f"{type(error).__name__}: {str(error)[:200]}"}
        shutil.rmtree(work / f"{name}__{arm}", ignore_errors=True)         # 4 MB a session: thousands of them filled the disk once
        target.write_text(json.dumps({"request": request, "source": key, **row}, ensure_ascii=False, indent=1), encoding="utf-8")
    with ThreadPoolExecutor(workers) as pool_:
        list(pool_.map(one, jobs))


def show(which: str, arms: list[str], out: Path) -> dict:
    total: dict = {}
    for group, requests in SETS[which].items():
        for n, request in enumerate(requests):
            line = []
            for arm in arms:
                rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(out.glob(f"{which}-{group}-{n:02}-*__{arm}.json"))]
                ran = [r for r in rows if not r.get("not_run")]
                hit = sum(r["skill_invoked"] for r in ran)
                k = total.setdefault(arm, {}).setdefault(group, {"sessions": 0, "used": 0, "not_run": 0, "mostly_without": 0})
                k["sessions"] += len(ran)
                k["used"] += hit
                k["not_run"] += len(rows) - len(ran)
                k["mostly_without"] += hit * 2 < len(ran)
                line.append(f"{arm} {hit}/{len(ran)}")
            print(f"{group:7} {'  '.join(line)}  {request}")
    print(json.dumps(total))
    return total


def tasks(which: str, each: int, exclude: list[Path], seed: int, out: Path) -> None:
    """The hurried requests of the conference as whole sessions, for ``v042_skill_real_text.py run`` and ``audit``."""
    requests = SETS[which]["for"]
    drawn = texts(False, each * len(requests), exclude, seed)
    rows = [{"id": f"{KIND[which][n]}-{n:02}-{k}", "kind": KIND[which][n], "source": drawn[n * each + k][0], "request": request, "text": drawn[n * each + k][1]}
            for n, request in enumerate(requests) for k in range(each)]
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "tasks")


def delivered(arms: list[str], out: Path) -> dict:
    """Of the whole sessions: how many used the Skill, delivered a text, delivered one that ``compare`` fails, and how long they took."""
    from statistics import median
    from v048_reply import fails
    total = {}
    for arm in arms:
        rows = [(t, json.loads((out / f"{t['id']}__{arm}.json").read_text(encoding="utf-8")))
                for t in json.loads((out / "tasks.json").read_text(encoding="utf-8"))["tasks"]]
        done = [(t, r) for t, r in rows if r.get("final_text")]
        total[arm] = {"tasks": len(rows), "used": sum(bool(r.get("skill_invoked")) for _, r in rows), "delivered": len(done),
                      "failing": sorted(t["id"] for t, r in done if fails(t, r["final_text"])), "seconds": median(r["seconds"] for _, r in rows if r.get("seconds"))}
        total[arm]["failing_count"] = len(total[arm]["failing"])
    print(json.dumps(total, indent=1))
    return total


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("run", "show", "tasks", "delivered"))
    ap.add_argument("--set", choices=tuple(SETS), default="dev")
    ap.add_argument("--arm")
    ap.add_argument("--arms", nargs="*", default=[])
    ap.add_argument("--src", type=Path)
    ap.add_argument("--each", type=int, default=6)
    ap.add_argument("--exclude", type=Path, nargs="*", default=[], help="tasks.json files of earlier rounds: their texts are the used ones")
    ap.add_argument("--seed", type=int, default=50)
    ap.add_argument("--work", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--only", choices=("for", "others"), help="one of the two groups, to choose between descriptions")
    args = ap.parse_args()
    if args.command == "run":
        run(args.set, args.arm, args.src, args.each, args.exclude, args.seed, args.work, args.out, args.workers, args.only)
    elif args.command == "tasks":
        tasks(args.set, args.each, args.exclude, args.seed, args.out)
    elif args.command == "delivered":
        delivered(args.arms, args.out)
    else:
        show(args.set, args.arms, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
