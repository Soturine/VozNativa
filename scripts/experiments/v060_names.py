#!/usr/bin/env python3
"""v0.60: does ``compare`` see a name put where the source has another, and does it leave the right names alone?

    python -X utf8 scripts/experiments/v060_names.py --old-src <checkout> --src <checkout> --tasks <dir>/tasks.json ... --out <folder>

Takes the texts that real sessions delivered. Every ``name_traded`` of the new version is written to be read (``asked.txt``). Then it
plants: two people of the text traded, and one person replaced by another the source names; the same for places and bodies. For each,
whether either version says anything it did not say of the text as it was.
"""
from __future__ import annotations

import argparse
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST = frozenset(
    "flavio jose joao antonio francisco carlos paulo pedro lucas luiz luis marcos marcelo rafael daniel bruno eduardo felipe rodrigo gustavo fernando fabio ricardo sergio andre alexandre jair joe "
    "donald nicolas emmanuel vladimir hugo mauro simone maria ana marina juliana adriana patricia fernanda camila marisa rogerio roberto silvio geraldo gilmar luciana cristina sebastiao arthur "
    "michel dilma rita jorge walter celso claudio diego renan ciro helder wilson cesar raul fidel evo barack angela boris elon mark bill george david michael james robert richard thomas peter "
    "juan miguel pablo javier alberto mario luigi giuseppe helena beatriz leticia renata sandra teresa rosa vera isabel julia laura sofia amanda bianca carla denise elaine gabriela".split())
PLACES = frozenset(("sao paulo|rio de janeiro|minas gerais|rio grande do sul|santa catarina|mato grosso|estados unidos|reino unido|belo horizonte|porto alegre|brasil|china|russia|ucrania|argentina|chile|venezuela|"
                    "colombia|peru|bolivia|paraguai|uruguai|mexico|franca|alemanha|italia|espanha|portugal|india|japao|israel|egito|bahia|ceara|pernambuco|brasilia|recife|salvador|curitiba|cuba|haiti|angola|iraque|siria").split("|"))
BODY = re.compile(r"(?:minist|secretar|tribunal|supremo|policia|partido|instituto|universidade|fundacao|prefeitura|camara|senado|conselho|agencia|banco|comissao|procuradoria|associacao|organizacao)")
NAME = re.compile(r"(?<![\w'’-])[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\w'’-]+(?:\s+(?:(?:d[aeo]s?)\s+)?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\w'’-]+)*")


def _kind(name: str, fold) -> str:
    plain = fold(name)
    return "place" if plain in PLACES else "person" if plain.split()[0] in FIRST and len(plain.split()) > 1 else "body" if BODY.match(plain) and " " in plain else ""


def plant(source: str, text: str, seed: int, fold) -> list[tuple[str, str, str]]:
    rng, out = random.Random(seed), []
    here = [(n, k) for n in dict.fromkeys(m[0] for m in NAME.finditer(text)) if (k := _kind(n, fold))]
    there = [(n, k) for n in dict.fromkeys(m[0] for m in NAME.finditer(source)) if (k := _kind(n, fold)) and n not in text]
    two = [(a, b) for i, a in enumerate(here) for b in here[i + 1:] if a[1] == b[1] and a[0] not in b[0] and b[0] not in a[0]]
    for (a, kind), (b, _) in rng.sample(two, min(2, len(two))):
        out.append((f"{kind}, two traded", f"{a} <-> {b}", text.replace(a, "\0").replace(b, a).replace("\0", b)))
    one = [(a, b) for a in here for b in there if a[1] == b[1] and not set(fold(a[0]).split()) & set(fold(b[0]).split())]
    for (a, kind), (b, _) in rng.sample(one, min(1, len(one))):
        out.append((f"{kind}, another of the source", f"{a} -> {b}", text.replace(a, b)))
    return out


def _use(src: str) -> None:
    sys.path[:] = [src] + [p for p in sys.path if not (Path(p or ".") / "voznativa").is_dir()]
    import voznativa
    assert Path(voznativa.__file__).resolve().parents[1] == Path(src), voznativa.__file__


def _one(job: tuple) -> tuple:
    from voznativa.compare import compare
    source, text, cut, planted = job
    begun = time.perf_counter()
    report = compare(source, text, omission_allowed=cut)
    spent = time.perf_counter() - begun
    said = lambda r: {(i["code"], i["severity"], i.get("label") or "", str(i.get("after")), i["message"][:120]) for i in r["issues"] if i["severity"] in ("major", "critical")}
    before = said(report)
    after = [compare(source, other, omission_allowed=cut) for _, _, other in planted]
    return (report["status"], sorted(before), [i for i in report["issues"] if i["code"] == "name_traded"], spent,
            [(r["status"] == "fail", bool(said(r) - before), any(i["code"] == "name_traded" for i in r["issues"])) for r in after])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--src", type=Path, default=HERE.parents[1])
    ap.add_argument("--old-src", type=Path, required=True)
    ap.add_argument("--tasks", type=Path, nargs="+", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    sys.path[:0] = [str(HERE), str(HERE.parents[1])]
    from v051_moved_words import sessions
    from voznativa.text import fold
    pairs = [(k, s, t) for k, s, t in sessions(a.tasks, True)]
    jobs = [(s, t, True, plant(s, t, n, fold)) for n, (_, s, t) in enumerate(pairs)]
    sides = []
    for src in (a.old_src, a.src):                              # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(a.workers, initializer=_use, initargs=(str(src.resolve()),)) as pool:
            sides.append(list(pool.map(_one, jobs, chunksize=4)))
    count, asked = Counter(), []
    for (key, _, text), (_, _, _, planted), old, new in zip(pairs, jobs, *sides):
        count["texts"] += 1
        count["texts with name_traded"] += bool(new[2])
        count["fail in one only"] += (old[0] == "fail") != (new[0] == "fail")
        count["another alert changed"] += {i for i in new[1] if i[0] != "name_traded"} != set(old[1])
        asked += [(key, i) for i in new[2]]
        for (kind, words, _), x, y in zip(planted, old[4], new[4]):
            count[kind, "planted"] += 1
            count[kind, "said by the old"] += x[0] or x[1]
            count[kind, "said by the new"] += y[0] or y[1]
            count[kind, "name_traded"] += y[2]
    print("seconds of compare, old and new:", *(round(sum(r[3] for r in side), 1) for side in sides))
    for k in sorted(count, key=str):
        print(k, count[k])
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "asked.txt").write_text("\n\n".join(f"#{n} {k} | {i['how']} | {i['name']} | {i['other']} | {i['office']}\n T: {i['location']['candidate_sentence']}\n O: {i['location']['source_sentence']}"
                                                 for n, (k, i) in enumerate(asked, 1)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
