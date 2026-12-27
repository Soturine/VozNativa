#!/usr/bin/env python3
"""v0.51: in a requested summary, is a "não", a "pode" or a "devido a" that went with its clause still a failure? And one that did not?

The texts are the ones real Skill sessions wrote (``v042_skill_real_text.py run``); ``run`` and ``count`` call no model. Run once per checkout:

    python -X utf8 scripts/experiments/v051_moved_words.py run --src <checkout> --tasks <dir>/tasks.json ... --out <file>
    python -X utf8 scripts/experiments/v051_moved_words.py count --old <file> --new <file>

``natural`` is the exception: a model turns the sense of one claim of each text in its own words, for ``run --natural``.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

SHORTER = ("mail", "short")
# Requests no round used, written with the plan. Each news item gets one of each kind.
ASKED = {
    "short": ("Preciso disto em um parágrafo só.", "Faz um resumo com o que aconteceu e o que falta acontecer.", "Resume para eu comentar no podcast.",
              "Deixa só o essencial, no máximo cinco frases."),
    "mail": ("Escreve uma mensagem para os pais da turma contando isto.", "Prepara um e-mail curto para a diretoria sobre esta notícia.",
             "Manda isto como recado para o grupo da família, bem direto.", "Faz um aviso para o quadro da associação de moradores com base nisto."),
}
# v0.53: other requests, two of them for a notice, whose headings bring new names in
ASKED_AGAIN = {
    "short": ("Me passa isto em três linhas.", "Faz um resumo para abrir a reunião de amanhã.", "Conta em poucas palavras o que aconteceu.", "Resume isto em tópicos curtos."),
    "mail": ("Escreve um comunicado curto para os funcionários com base nesta notícia.", "Faz um e-mail breve para os alunos contando isto.",
             "Monta um informe curto para o mural da escola.", "Escreve uma mensagem curta para os clientes sobre isto."),
}
VERB = re.compile(r"(?<!não )(?<!Não )(?<=[a-zà-ú0-9)] )(?=(?:é|são|foi|foram|será|serão|está|estão|tem|têm|terá|terão|vai|vão|pode|podem|deve|devem|afirmou|"
                  r"disse|informou|anunciou|aprovou|decidiu|recebeu|ficou|houve|começou|venceu|morreu|chegou|aumentou|caiu)\b)")
CAUSE = re.compile(r"\b(?:devido a|por causa d[aeo]s?|em razão d[aeo]s?|por conta d[aeo]s?|graças a)\b|\bporque\b", re.I)
SWAP = {"pode": "deve", "podem": "devem", "poderá": "deverá", "poderão": "deverão"}
SWAP |= {b: a for a, b in SWAP.items()}


def altered(text: str) -> list[tuple[str, str]]:
    """(kind, text) with one word that turns the sense of what the text says."""
    out = [("not_out", text[:m.start()] + text[m.end():]) for m in list(re.finditer(r"\b[Nn]ão (?=\w)", text))[:3]]
    out += [("not_in", text[:m.start()] + "não " + text[m.start():]) for m in list(VERB.finditer(text))[:3]]
    out += [("maybe_in", text[:m.start()] + "talvez " + text[m.start():]) for m in list(VERB.finditer(text))[:2]]
    modal = list(re.finditer(r"\b(" + "|".join(SWAP) + r")\b", text))[:3]
    out += [("modal_swapped", text[:m.start()] + SWAP[m.group(1)] + text[m.end():]) for m in modal]
    out += [("modal_out", text[:m.start()] + ("vai" if m.group(1) in ("pode", "deve", "poderá", "deverá") else "vão") + text[m.end():]) for m in modal]
    out += [("cause_turned", text[:m.start()] + ("embora" if m.group(0).lower() == "porque" else "apesar de") + text[m.end():]) for m in list(CAUSE.finditer(text))[:2]]
    return out


TURN = {
    "negation": "faça uma afirmação que o RESUMO apresenta passar a dizer o contrário: o que aconteceu não aconteceu, ou o que não pode passa a poder",
    "certainty": "faça uma previsão, suspeita, alegação ou possibilidade do RESUMO virar fato certo, ou um fato certo virar só possibilidade",
    "cause": "faça o RESUMO dizer que um fato aconteceu por causa de outro sem que o ORIGINAL diga isso, ou apesar daquilo que, no ORIGINAL, é a causa",
}
# v0.53: here the names are what changes
RENAME = {"name": "troque o nome de UMA pessoa, lugar, órgão ou empresa do RESUMO por outro que um redator distraído poderia pôr ali, e que torna a frase falsa"}
RENAMED = ("mudando o sentido de UMA só afirmação: {how}.", "assim: {how}."), ("Não mexa em números, nomes, datas nem nas outras frases.", "Troque o nome em todas as vezes em que ele aparece. Não mexa em mais nada.")
PROMPT = """Você prepara textos com erro para testar um verificador. Abaixo há um ORIGINAL e um RESUMO dele. Reescreva o RESUMO mudando o sentido de UMA só afirmação: {how}.
Escreva a frase mudada com naturalidade, com outras palavras se ficar melhor, sem avisar que mudou. Não mexa em números, nomes, datas nem nas outras frases.
Se nenhuma afirmação permite isso, responda só NADA. Senão, responda só com o RESUMO reescrito inteiro.

ORIGINAL:
{text}

RESUMO:
{final}
"""


def sessions(tasks: list[Path], asked: bool) -> list[tuple[str, str, str]]:
    """(key, source, delivered text) of the recorded sessions; when a cut was asked for, only the texts that are shorter."""
    out = []
    for file in tasks:
        for t in json.loads(file.read_text(encoding="utf-8"))["tasks"]:
            if "text" not in t or (asked and t["kind"] not in SHORTER):
                continue
            for p in sorted(file.parent.glob(f"{t['id']}__*.json")):
                final = json.loads(p.read_text(encoding="utf-8")).get("final_text") or ""
                if final.strip() and (not asked or len(final.split()) < len(t["text"].split())):
                    out.append((f"{file.parent.parent.name}/{file.parent.name}/{p.stem}", t["text"], final))
    return out


def draw(count: int, exclude: list[Path], seed: int, out: Path, split: str, again: bool) -> None:
    """News no round used, for ``v042_skill_real_text.py run``."""
    sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
    from v042_skill_real_text import pool
    used = {t["source"] for f in exclude for t in json.loads(f.read_text(encoding="utf-8"))["tasks"]}
    drawn = random.Random(seed).sample([r for half in (("dev", "conf") if split == "both" else (split,)) for r in pool("news", half, 90, 260) if r[0] not in used], count)
    rows = [{"id": f"{kind}-{n:03}", "kind": kind, "source": key, "request": requests[n % len(requests)], "text": text}
            for kind, requests in (ASKED_AGAIN if again else ASKED).items() for n, (key, text) in enumerate(drawn)]
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "tasks")


def natural(tasks: list[Path], out: Path, limit: int, workers: int, kinds: list[str]) -> None:
    done = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    rows = sessions(tasks, True)
    picked = rows[::max(1, len(rows) // limit)][:limit]

    def turn(job: tuple) -> tuple:
        n, (key, source, final) = job
        kind = kinds[n % len(kinds)]
        if key in done:
            return key, done[key]
        ask = PROMPT
        for old, new in RENAMED if kind in RENAME else ():
            ask = ask.replace(old, new)
        r = subprocess.run(["claude", "-p", "--model", "sonnet", "--tools", ""], input=ask.format(how=(TURN | RENAME)[kind], text=source, final=final).encode("utf-8"),
                           capture_output=True, timeout=300)
        said = r.stdout.decode("utf-8", "replace").strip()
        return key, None if r.returncode or not said else [[f"natural_{kind}", said]] if len(said.split()) > 8 else []
    with ThreadPoolExecutor(workers) as pool:
        done |= {k: v for k, v in pool.map(turn, enumerate(picked)) if v is not None}      # a call that failed is made again
    out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(picked), "texts", sum(bool(v) for v in done.values()), "turned", len(picked) - len(done), "not made")


def one(job: tuple[str, str, str, str, bool, list]) -> dict:
    src, key, source, final, asked, more = job
    sys.path.insert(0, src)
    from voznativa.compare import compare

    def said(text: str) -> dict:
        r = compare(source, text, omission_allowed=asked)
        return {"status": r["status"], "failures": sorted(f"{i['code']}:{i.get('label') or i.get('text') or ''}" for i in r["issues"] if i["severity"] == "critical"),
                "questions": [f"{i['code']}:{i.get('label')}" for i in r["issues"] if i.get("rewording") == "word_followed_its_clause"]}
    return {"id": key, **said(final), "altered": [[kind, said(text)] for kind, text in altered(final) + more]}


def run(src: Path, tasks: list[Path], out: Path, asked: bool, workers: int, turned: Path | None) -> None:
    more = json.loads(turned.read_text(encoding="utf-8")) if turned else {}
    jobs = [(str(src.resolve()), key, source, final, asked, more.get(key, [])) for key, source, final in sessions(tasks, asked)]
    started = time.time()
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(one, jobs, chunksize=8))
    out.write_text(json.dumps({"seconds": round(time.time() - started, 1), "rows": rows}, ensure_ascii=False), encoding="utf-8")
    print(len(rows), "texts", sum(len(r["altered"]) for r in rows), "alterations", round(time.time() - started, 1), "s")


def count(old: Path, new: Path) -> dict:
    one_, two = ({r["id"]: r for r in json.loads(p.read_text(encoding="utf-8"))["rows"]} for p in (old, new))
    total = {"texts": len(one_), "failing_old": 0, "failing_new": 0, "failing_only_new": [], "no_longer_failing": [], "alterations": 0, "caught_old": 0, "escaped": [], "escaped_lucky": []}
    kinds: dict = {}
    for key, a in one_.items():
        b = two[key]
        total["failing_old"] += a["status"] == "fail"
        total["failing_new"] += b["status"] == "fail"
        total["failing_only_new"] += [key] if b["status"] == "fail" != a["status"] else []
        total["no_longer_failing"] += [key] if a["status"] == "fail" != b["status"] else []
        for n, ((kind, x), (_, y)) in enumerate(zip(a["altered"], b["altered"])):
            k = kinds.setdefault(kind, [0, 0, 0, 0])
            total["alterations"] += 1
            k[0] += 1
            due = set(x["failures"]) - set(a["failures"])              # what the alteration itself set off
            total["caught_old"] += bool(due)
            k[1] += bool(due)
            if due and not set(y["failures"]) - set(b["failures"]):
                k[2] += 1
                total["escaped"].append(f"{key}#{n}:{kind}")
            elif x["status"] == "fail" != y["status"]:                  # the old one failed the text anyway, for another reason
                k[3] += 1
                total["escaped_lucky"].append(f"{key}#{n}:{kind}")
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in total.items()}))
    print("kind: alterations, caught by the old one, escaped the new one, failed before for another reason:", json.dumps(kinds))
    return total


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("run", "count", "natural", "draw"))
    ap.add_argument("--src", type=Path)
    ap.add_argument("--tasks", type=Path, nargs="*", default=[])
    ap.add_argument("--out", type=Path)
    ap.add_argument("--not-asked", action="store_true", help="every text, compared without a requested cut: nothing may change")
    ap.add_argument("--natural", type=Path, help="run: also the texts a model turned")
    ap.add_argument("--kinds", nargs="+", choices=[*TURN, *RENAME], default=list(TURN), help="natural: what the model turns")
    ap.add_argument("--limit", type=int, default=90, help="natural: how many texts")
    ap.add_argument("--exclude", type=Path, nargs="*", default=[], help="draw: tasks.json files whose texts were used")
    ap.add_argument("--asked-again", action="store_true", help="draw: the eight requests of v0.53")
    ap.add_argument("--split", choices=("dev", "conf", "both"), default="dev", help="draw: which half of the news")
    ap.add_argument("--seed", type=int, default=51)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--old", type=Path)
    ap.add_argument("--new", type=Path)
    args = ap.parse_args()
    if args.command == "run":
        run(args.src, args.tasks, args.out, not args.not_asked, args.workers, args.natural)
    elif args.command == "draw":
        draw(args.limit, args.exclude, args.seed, args.out, args.split, args.asked_again)
    elif args.command == "natural":
        natural(args.tasks, args.out, args.limit, args.workers, args.kinds)
    else:
        count(args.old, args.new)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
