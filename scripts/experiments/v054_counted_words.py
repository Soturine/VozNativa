#!/usr/bin/env python3
"""v0.54: requested summaries that fail only for a "não", a "deve" or a "pode" counted once more or once less. No model is called.

    python -X utf8 scripts/experiments/v054_counted_words.py read --src <checkout> --evidence <dir> --out <file>
    python -X utf8 scripts/experiments/v054_counted_words.py count --old <file> --new <file>
    python -X utf8 scripts/experiments/v054_counted_words.py why --src <checkout> --evidence <dir>
    python -X utf8 scripts/experiments/v054_counted_words.py draw --evidence <dir> --out <conference>
    python -X utf8 scripts/experiments/v054_counted_words.py report --old-src <checkout> --src <checkout> --out <conference>

``read`` takes the texts real sessions wrote, the same texts with one word that turns the sense (``v051_moved_words.altered``) and the ones a
model turned in its own words. ``why`` shows, for each text that fails for nothing else, which word left the source or came to the text.
``draw`` takes the texts of the conference, in four genres; ``report`` reads the criteria of the plan on what the sessions wrote.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from v051_moved_words import altered, sessions

ROUNDS = ("v047-conf", "v047-conf2", "v048-conf", "v049-conf", "v051-conf", "v052-conf", "v053-conf", "v053-conf2")
TURNED = ("v051-dev", "v051-conf", "v052-conf")
# The conference: genre -> (texts, words of the passage), and requests no round used
GENRES = {"news": (130, 90, 260), "science": (40, 110, 260), "essay": (40, 110, 260), "speech": (40, 110, 260)}
ASKED = {"short": ("Resume isto para mim, por favor.", "Quero só o que importa daqui, em poucas frases.", "Faz um resumo deste texto para eu ler em voz alta na aula.", "Corta isto para um terço do tamanho."),
         "mail": ("Escreve uma mensagem curta contando isto a um colega.", "Faz um e-mail pequeno para o grupo de estudos sobre este texto.",
                  "Passa isto para a coordenação num recado breve.", "Monta um aviso curto para os voluntários com base nisto.")}


def one(job: tuple) -> list:
    src, key, source, final, more = job
    sys.path.insert(0, src)
    from voznativa.compare import compare

    def said(text: str) -> list:
        r = compare(source, text, omission_allowed=True)
        return [r["status"], sorted({f"{i['code']}:{i.get('label') or i.get('text') or ''}"[:80] for i in r["issues"] if i["severity"] == "critical"})]
    return [key, said(final), [[kind, said(text)] for kind, text in altered(final) + more]]


def delivered(evidence: Path) -> list[tuple[str, str, str]]:
    return sessions([evidence / name / "tasks.json" for name in ROUNDS], True)


def read(src: Path, evidence: Path, out: Path, workers: int) -> None:
    turned = defaultdict(list)
    for name in TURNED:
        for key, texts in json.loads((evidence / name / "natural.json").read_text(encoding="utf-8")).items():
            turned[key] += [tuple(t) for t in texts]
    jobs = [(str(src.resolve()), k, s, f, turned.get(k, [])) for k, s, f in delivered(evidence)]
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(one, jobs, chunksize=8))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")


def count(old: Path, new: Path) -> None:
    a, b = (json.loads(p.read_text(encoding="utf-8")) for p in (old, new))
    fails = [[row[1][0] == "fail" for row in rows] for rows in (a, b)]
    print(len(a), "texts, failing", sum(fails[0]), "->", sum(fails[1]), "; only in the new one:", [y[0] for x, y, p, q in zip(a, b, *fails) if q and not p])
    kinds: dict[str, list[int]] = defaultdict(lambda: [0] * 6)
    for x, y, p, q in zip(a, b, *fails):
        if p and q:
            continue                                            # it fails anyway: the alteration shows nothing
        for (kind, u), (_, v) in zip(x[2], y[2], strict=True):
            at = 3 if p else 0
            for i, n in enumerate((1, u[0] == "fail", v[0] == "fail")):
                kinds[kind][at + i] += n
    print("altered texts: of a text that passed, failing in the old, in the new | of a text the new one frees, failing in the old, in the new")
    for kind, row in kinds.items():
        print(f"  {kind:18}", row)


def draw(evidence: Path, out: Path, seed: int) -> None:
    """Texts no session has used: the news collected for this round, and passages of articles, essays and speeches."""
    sys.path[:0] = [str(HERE.parent), str(HERE.parents[1]), str(HERE.parents[2])]
    import v042_skill_real_text as real
    real.SOURCES["speech"] = {"camara-discursos"}
    used = {t["source"] for f in evidence.glob("v0*/tasks.json") for t in json.loads(f.read_text(encoding="utf-8"))["tasks"] if "source" in t}
    rows = []
    for genre, (count, low, high) in GENRES.items():
        free = [r for half in ("dev", "conf") for r in real.pool(genre, half, low, high) if r[0] not in used and (genre != "news" or r[0].startswith("n19-"))]
        print(genre, len(free), "free")
        for n, (key, text) in enumerate(random.Random(seed).sample(free, count)):
            rows += [{"id": f"{kind}-{genre}-{n:03}", "kind": kind, "genre": genre, "source": key, "request": asked[n % len(asked)], "text": text} for kind, asked in ASKED.items()]
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "tasks")


def full(job: tuple) -> dict:
    src, source, final = job
    sys.path.insert(0, src)
    from voznativa.compare import compare
    return compare(source, final)


def report(old_src: Path, src: Path, out: Path, workers: int) -> None:
    turned = {k.split("/", 1)[1]: v for k, v in json.loads((out / "natural.json").read_text(encoding="utf-8")).items()}
    texts = sessions([out / "tasks.json"], True)
    asked = {t["id"]: t for t in json.loads((out / "tasks.json").read_text(encoding="utf-8"))["tasks"]}
    task = {k: asked[k.rsplit("/", 1)[-1].split("__")[0]] for k, _, _ in texts}
    rows, plain = [], []
    for one_src in (old_src, src):                              # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(workers) as pool:
            rows.append(list(pool.map(one, [(str(one_src.resolve()), k, s, f, [tuple(t) for t in turned.get(k.split("/", 1)[1], [])]) for k, s, f in texts], chunksize=4)))
    for one_src in (old_src, src):
        with ProcessPoolExecutor(workers) as pool:
            plain.append(list(pool.map(full, [(str(one_src.resolve()), s, f) for _, s, f in texts], chunksize=8)))
    (out / "report.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    genres: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    kinds: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0, 0])
    for a, b in zip(*rows):
        genre = task[a[0]]["genre"]
        p, q = a[1][0] == "fail", b[1][0] == "fail"
        genres[genre] = [x + y for x, y in zip(genres[genre], (1, p, q))]
        if q and not p:
            print("2. failing only in the new one:", a[0], b[1][1])
        if p and not q:
            print("1. freed:", a[0], "|", task[a[0]]["request"], "|", a[1][1])
        for (kind, x), (_, y) in zip(a[2], b[2], strict=True):
            due = bool(set(x[1]) - set(a[1][1])) and x[0] == "fail"
            passed = due and not set(y[1]) - set(b[1][1])
            kinds[kind, genre] = [m + n for m, n in zip(kinds[kind, genre], (1, due, passed))]
            if passed:
                print("3. passed:", a[0], kind, y[0], sorted(set(x[1]) - set(a[1][1])))
    print("texts, failing in the old, in the new, by genre:", dict(genres), "| all:", [sum(g[i] for g in genres.values()) for i in range(3)])
    print("3. alterations, pointed out by the old one, passed by the new one:")
    for kind in dict.fromkeys(k for k, _ in kinds):
        print(f"  {kind:18}", [sum(v[i] for (k, _), v in kinds.items() if k == kind) for i in range(3)], {g: v for (k, g), v in kinds.items() if k == kind})
    print("4. without a requested cut, equal:", plain[0] == plain[1])


def why(src: Path, evidence: Path) -> None:
    sys.path.insert(0, str(src.resolve()))
    from voznativa import compare as c
    from voznativa import ledger
    total = failing = alone = 0
    for key, source, final in delivered(evidence):
        r, total = c.compare(source, final, omission_allowed=True), total + 1
        labels = {i.get("label") for i in r["issues"] if i["severity"] == "critical" and i["code"] in c._FOLLOWS}
        failing += r["status"] == "fail"
        if r["status"] != "fail" or not all(i["code"] in c._FOLLOWS and (i.get("label") or "").startswith(("neg", "mod")) for i in r["issues"] if i["severity"] == "critical"):
            continue
        alone += 1
        print("\n##", key.split("/", 1)[1])
        for label in labels:
            category = label.split(".")[0]
            ours, theirs = c._uses(ledger.build(source), category), c._uses(ledger.build(final), category)
            for sign, some, others in (("left", ours, theirs), ("came", theirs, ours)):
                for mine, sense, said, _ in some:
                    if mine and label in (mine, category) and not any(sense == o[1] and c._same_use(said, o[2]) for o in others):
                        print(f"  {sign:5}", sense, said)
    print(f"\n{total} texts, {failing} failing, {alone} for nothing else")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("read", "count", "why", "draw", "report"))
    ap.add_argument("--seed", type=int, default=54)
    ap.add_argument("--workers", type=int, default=5)
    for name in ("src", "old-src", "evidence", "out", "old", "new"):
        ap.add_argument(f"--{name}", type=Path)
    args = ap.parse_args()
    if args.what == "read":
        read(args.src, args.evidence, args.out, args.workers)
    elif args.what == "count":
        count(args.old, args.new)
    elif args.what == "draw":
        draw(args.evidence, args.out, args.seed)
    elif args.what == "report":
        report(args.old_src, args.src, args.out, args.workers)
    else:
        why(args.src, args.evidence)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
