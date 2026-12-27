#!/usr/bin/env python3
"""v0.56: summaries of a source that quotes people in another language, and replies that deny a comparison the session ran.

    python -X utf8 scripts/experiments/v056_other_language.py draw --evidence <dir> --out <conference>
    python -X utf8 scripts/experiments/v056_other_language.py second --evidence <dir> --out <second conference>
    python -X utf8 scripts/experiments/v056_other_language.py report --old-src <checkout> --src <checkout> --out <conference>
    python -X utf8 scripts/experiments/v056_other_language.py replies --out <conference>

``draw`` takes essays no session has used, with 20 words or more in another language, and news. ``report`` compares what the sessions wrote
with both versions, as it is and with one thing changed: a word that turns the sense (``v051_moved_words.altered``), a digit or the name of a
place. ``second`` takes articles of Global Voices no corpus of the project used: the essays of the corpus were finished.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from v051_moved_words import altered, sessions

ESSAYS, NEWS = 80, 40
ASKED = {"short": ("Resume este texto para mim.", "Me conta o que diz aqui, em poucas frases.", "Faz um resumo para eu comentar com a turma.", "Deixa isto na metade do tamanho."),
         "mail": ("Conta isto num e-mail curto para a minha prima.", "Escreve um recado breve para o grupo de leitura sobre este texto.",
                  "Passa isto para o pessoal da biblioteca numa mensagem curta.", "Monta um aviso pequeno para a turma com base nisto.")}
ASKED_AGAIN = {"short": ("Do que trata este texto? Responde num parágrafo.", "Preciso do essencial disto para a aula de amanhã.", "Enxuga este texto para mim.",
                         "Me passa os pontos principais, em tópicos."),
               "mail": ("Escreve para o meu irmão contando isto, coisa curta.", "Faz um recado para o grupo da igreja com este assunto.",
                        "Quero mandar isto aos colegas do curso, escreve a mensagem.", "Prepara um e-mail breve para a coordenadora sobre este texto.")}
DENIES = re.compile(r"não comparei com o original|sem comparar com o original|não rodei (?:o |a )?(?:compare|comparação|comparador|ferramenta de comparação)|não foi comparad|não passou pelo programa", re.I)
TELLS = re.compile(r"\bcompar(?:ei|ação|ado|ada)\b|\bconfer(?:i|ência|ido|ida)\b|\bcompare\b", re.I)


def digits(text: str) -> list[tuple[str, str]]:
    """The text with one number changed, for each of its first six numbers."""
    return [("digit", text[:m.start()] + str((int(m[0]) + 1) % 10) + text[m.end():]) for m in list(re.finditer(r"(?<=\d)\d(?!\d)|(?<!\d)[2-8](?!\d)", text))[:6]]


PLACES = ("Austrália", "Nigéria", "Hungria", "Chile", "Lisboa", "Atenas")


def places(text: str) -> list[tuple[str, str]]:
    """The text with the name of a place changed, for the first three."""
    found = [m for m in re.finditer(r"(?<=\b(?:em|de|do|da|no|na|ao) )[A-ZÁÉÍÓÚÂÊÔ][a-zà-ú]{3,}(?=[\s,.;])", text)][:3]
    return [("name", text[:m.start()] + PLACES[n] + text[m.end():]) for n, m in enumerate(found) if m[0] not in PLACES]


def second(evidence: Path, out: Path, seed: int, essays: int = 100, news: int = 40) -> None:
    sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[2])]
    import v028_build_conference_corpora as voices
    import v042_skill_real_text as real
    from voznativa import otherlanguage
    items = [json.loads(line) for path in real.HOME.glob("fire-trial*/items.jsonl") for line in path.read_text(encoding="utf-8").splitlines() if "globalvoices" in line]
    seen = " ".join(json.dumps(i, ensure_ascii=False) for i in items)
    opened = {t["source"] for f in evidence.glob("v0*/tasks*.json") for t in json.loads(f.read_text(encoding="utf-8"))["tasks"] if "source" in t}
    articles = [a for a in voices._articles() if a["link"] not in seen and a["link"] not in opened]
    random.Random(seed).shuffle(articles)
    rows = []
    for a in articles:
        text = real._passage(voices._paragraphs(a["content"]["rendered"]), 110, 260)
        if text and sum(len(p.split()) for p in otherlanguage.passages(text)) >= 20:
            rows.append(("essay", a["link"], text))
        if len(rows) == essays:
            break
    free = [r for half in ("dev", "conf") for r in real.pool("news", half, 90, 260) if r[0] not in opened]
    print(len(articles), "articles never used,", len(rows), "essays,", len(free), "news free")
    rows += [("news", *r) for r in random.Random(seed).sample(free, news)]
    count: Counter = Counter()
    tasks = []
    for genre, key, text in rows:
        n = count[genre]
        count[genre] += 1
        tasks += [{"id": f"{kind}-{genre}-{n:03}", "kind": kind, "genre": genre, "source": key, "request": asked[n % len(asked)], "text": text} for kind, asked in ASKED_AGAIN.items()]
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(tasks), "tasks, for both versions")


def draw(evidence: Path, out: Path, seed: int) -> None:
    sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[2])]
    import v042_skill_real_text as real
    from voznativa import otherlanguage
    used = {t["source"] for f in evidence.glob("v0*/tasks.json") for t in json.loads(f.read_text(encoding="utf-8"))["tasks"] if "source" in t}
    rows = []
    for genre, count, low in (("essay", ESSAYS, 110), ("news", NEWS, 90)):
        free = [r for half in ("dev", "conf") for r in real.pool(genre, half, low, 260) if r[0] not in used
                and (genre == "news" or sum(len(p.split()) for p in otherlanguage.passages(r[1])) >= 20)]
        print(genre, len(free), "free")
        for n, (key, text) in enumerate(random.Random(seed).sample(free, count)):
            rows += [{"id": f"{kind}-{genre}-{n:03}", "kind": kind, "genre": genre, "source": key, "request": asked[n % len(asked)], "text": text} for kind, asked in ASKED.items()]
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    half = [r for r in rows if (int(r["id"][-3:]) % 2 == 0) == (r["kind"] == "short")]      # for the Skill of the version before: one task of each text
    (out / "tasks-old.json").write_text(json.dumps({"tasks": half}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "tasks,", len(half), "for the version before")


def one(job: tuple) -> dict:
    src, key, source, final = job
    sys.path.insert(0, src)
    import voznativa
    assert Path(voznativa.__file__).resolve().parents[1] == Path(src), voznativa.__file__
    from voznativa.compare import compare

    def said(text: str) -> list:
        r = compare(source, text, omission_allowed=True)
        return [r["status"], sorted({f"{i['code']}:{i.get('label') or i.get('text') or ''}"[:80] for i in r["issues"] if i["severity"] == "critical"}),
                sorted({i["text"] for i in r["issues"] if i.get("rewording") == "told_in_another_language"})]
    return {"key": key, "said": said(final), "altered": [[kind, text, said(text)] for kind, text in altered(final) + digits(final) + places(final)], "plain": compare(source, final)}


def report(old_src: Path, src: Path, out: Path, workers: int) -> None:
    texts, sides = sessions([out / "tasks.json"], True), []
    for code in (old_src, src):                                 # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(workers) as pool:
            sides.append(list(pool.map(one, [(str(code.resolve()), *t) for t in texts], chunksize=4)))
    count: dict[tuple[str, str], Counter] = defaultdict(Counter)
    planted: dict[str, Counter] = defaultdict(Counter)
    for a, b in zip(*sides):
        name = a["key"].rsplit("/", 1)[-1]
        group = (name.split("-")[1], name.split("__")[1])
        p, q = a["said"][0] == "fail", b["said"][0] == "fail"
        count[group].update(texts=1, old=p, new=q)
        if q and not p:
            print("only in the new one:", name, b["said"][1])
        if p and not q:
            print("freed:", name, a["said"][1], "| translated:", b["said"][2])
        for (kind, text, x), (_, _, y) in zip(a["altered"], b["altered"], strict=True):
            due = x[0] == "fail" and bool(set(x[1]) - set(a["said"][1]))
            passed = due and not set(y[1]) - set(b["said"][1])
            freed = p and not q
            planted[f"{kind}{', in a freed text' if freed else ''}"].update(texts=1, due=due, passed=passed)
            if passed:
                print("passed:", name, kind, sorted(set(x[1]) - set(a["said"][1])), "|", next((f"{u} -> {v}" for u, v in zip(b_words(a, texts), text.split()) if u != v), ""))
    print("texts, failing in the old, in the new:", {g: dict(c) for g, c in count.items()})
    print("alterations, pointed out by the old one, passed by the new one:", {k: dict(c) for k, c in planted.items()})
    print("without a requested cut, equal:", all(a["plain"] == b["plain"] for a, b in zip(*sides)))
    (out / "report.json").write_text(json.dumps(sides, ensure_ascii=False), encoding="utf-8")


def b_words(row: dict, texts: list[tuple[str, str, str]]) -> list[str]:
    return next(final for key, _, final in texts if key == row["key"]).split()


def replies(out: Path) -> None:
    arms: dict[str, Counter] = defaultdict(Counter)
    for path in sorted(out.glob("*__*.json")):
        row, arm = json.loads(path.read_text(encoding="utf-8")), path.stem.split("__")[1]
        if "not_run" in row or "tools" not in row:
            arms[arm]["not run"] += 1
            continue
        steps = [f"{t['tool']} {t['input']}" for t in row["tools"]]
        compared = [i for i, s in enumerate(steps) if re.search(r"--plain|\scompare\s", s)]
        wrote = [i for i, s in enumerate(steps) if s.startswith(("Write", "Edit"))]
        said = row.get("result_text") or ""
        ran = any(re.search(r"\scompare\s", str(c)) for c in row["cli_calls"])
        denies = bool(DENIES.search(said))
        arms[arm].update(sessions=1, compared=ran, denies_what_it_ran=ran and denies, tells=ran and bool(TELLS.search(said)) and not denies,
                         edited_after=bool(compared and wrote and wrote[-1] > compared[-1]), seconds=round(row["seconds"]))
        if ran and denies:
            at = DENIES.search(said)
            print(path.stem, "|", " ".join(said[max(0, at.start() - 60):at.end() + 120].split()))
    for arm, c in arms.items():
        print(arm, dict(c))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("draw", "second", "report", "replies"))
    ap.add_argument("--seed", type=int, default=56)
    ap.add_argument("--workers", type=int, default=5)
    for name in ("src", "old-src", "evidence", "out"):
        ap.add_argument(f"--{name}", type=Path)
    a = ap.parse_args()
    if a.what == "draw":
        draw(a.evidence, a.out, a.seed)
    elif a.what == "second":
        second(a.evidence, a.out, a.seed)
    elif a.what == "report":
        report(a.old_src, a.src, a.out, a.workers)
    else:
        replies(a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
