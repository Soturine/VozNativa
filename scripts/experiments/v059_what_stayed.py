#!/usr/bin/env python3
"""v0.59: in a cut somebody asked for, are the questions of ``compare`` only about what stayed in the text?

    python -X utf8 scripts/experiments/v059_what_stayed.py --old-src <checkout> --src <checkout> --tasks <dir>/tasks.json ... --out <folder>

Compares texts that real sessions delivered with both versions: the size of the page the Skill reads, the result, and the questions
that are gone (100 drawn, to be read). Then it plants changes in the same texts: a word of quantity, condition or certainty taken out,
one put in, and a claim written as if it were the greeting. What the old version asked about, the new one still has to ask about.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
KINDS = ("quantifier", "condition", "aspect", "negation", "modality", "causality")
PUT = ("cerca de", "mais de", "até", "pelo menos", "apenas")
CLAIMS = ("Olá, pessoal, o diretor saiu.", "Aviso aos moradores: a água acabou.", "Prezados, a obra parou.", "Atenciosamente, o síndico demitido.")


def _use(src: str) -> None:
    sys.path[:] = [src] + [p for p in sys.path if not (Path(p or ".") / "voznativa").is_dir()]
    import voznativa
    assert Path(voznativa.__file__).resolve().parents[1] == Path(src), voznativa.__file__


def _asked(report: dict) -> list[tuple]:
    return sorted({(i["code"], i.get("label") or "", str(i.get("after")), (i.get("sentence") or "")[:80]) for i in report["issues"] if i["severity"] in ("major", "critical")})


def _one(job: tuple) -> dict:
    from voznativa.compare import compare
    from voznativa.plain import page
    source, text, planted = job
    begun = time.perf_counter()
    report = compare(source, text, omission_allowed=True)
    spent = time.perf_counter() - begun
    shown = page(report, True)
    points = [i for i in report["issues"] if i["severity"] == "major"]
    return {"status": report["status"], "asked": _asked(report), "seconds": spent, "words": len(shown.split()), "points": sum(line.startswith("- ") for line in shown.splitlines()),
            "issues": [(i["code"], i.get("label"), i["message"][:90], i.get("sentence") or i.get("clause"), i.get("examples"), i.get("location")) for i in points],
            "planted": [_asked(compare(source, other, omission_allowed=True)) for _, _, other in planted]}


def plant(text: str, seed: int) -> list[tuple[str, str, str]]:
    from voznativa import ledger
    rng, taken, put = random.Random(seed), [], []
    for e in ledger.build(text).entries:
        for m in e.markers:
            if m.category in KINDS:
                a, b = e.sentence.start + m.start, e.sentence.start + m.end
                taken.append(("taken out", f"{text[max(0, a - 50):a]}[[{text[a:b]}]]{text[b:b + 50]}", text[:a].rstrip() + " " + text[b:].lstrip()))
    for m in re.finditer(r"(?<=[a-zà-ú] )\d[\d.,]*(?= [a-zà-ú]{4,})", text):
        word = rng.choice(PUT)
        put.append(("put in", f"{text[max(0, m.start() - 50):m.start()]}[[{word}]] {text[m.start():m.start() + 50]}", f"{text[:m.start()]}{word} {text[m.start():]}"))
    claim = rng.choice(CLAIMS)
    return rng.sample(taken, min(4, len(taken))) + rng.sample(put, min(2, len(put))) + [("claim", claim, claim + "\n\n" + text)]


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
    pairs = [(k, s, t) for k, s, t in sessions(a.tasks, True) if len(t.split()) < len(s.split())]
    jobs = [(s, t, plant(t, n)) for n, (_, s, t) in enumerate(pairs)]
    sides = []
    for src in (a.old_src, a.src):                              # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(a.workers, initializer=_use, initargs=(str(src.resolve()),)) as pool:
            sides.append(list(pool.map(_one, jobs, chunksize=4)))
    old, new = sides
    for name, rows in (("old", old), ("new", new)):
        half = lambda key, at: sorted(r[key] for r in rows)[int(len(rows) * at)]
        print(name, "| words of the page:", half("words", .5), half("words", .9), "| points:", half("points", .5), half("points", .9), "| seconds:", round(sum(r["seconds"] for r in rows), 1))
    count, gone = Counter(), []
    for (key, _, text), (_, _, planted), x, y in zip(pairs, jobs, old, new):
        count["texts"] += 1
        count["another status"] += x["status"] != y["status"]
        count["asked only by the new"] += bool(set(y["asked"]) - set(x["asked"]))
        gone += [(key, issue, text) for issue in x["issues"] if issue not in y["issues"]]
        for (kind, words, _), p, q in zip(planted, x["planted"], y["planted"]):
            fresh = {i[:2] if kind != "claim" else i for i in set(p) - set(x["asked"])}
            if fresh:
                count[kind, "asked by the old"] += 1
                if fresh & {i[:2] if kind != "claim" else i for i in q}:
                    count[kind, "asked by both"] += 1
                else:
                    print("no longer asked:", kind, "|", sorted(fresh)[0][:2], "|", " ".join(words.split()))
    for k, v in count.items():
        print(k, v)
    print(len(gone), "questions gone:", Counter(i[0] for _, i, _ in gone).most_common(12))
    random.Random(59).shuffle(gone)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "gone.json").write_text(json.dumps(gone, ensure_ascii=False), encoding="utf-8")
    source = {k: s for k, s, _ in pairs}
    from voznativa import ledger

    def said(where: str, label: str) -> str:
        """The sentences that have the marker, with the marker between brackets."""
        return " / ".join(f"{e.sentence.text[:m.start]}[[{m.phrase}]]{e.sentence.text[m.end:]}" for e in ledger.build(where).entries for m in e.markers if m.label == label)
    gone = [g for g in gone if g[1][0] != "length_ratio"]
    (a.out / "gone.txt").write_text("\n\n".join(f"#{n} {i[2]}" + (f"\n O: {said(source[k], i[1])}\n HAS: {said(t, i[1])}\n T: {t}" if i[1] else f" | {i[3]}") for n, (k, i, t) in enumerate(gone[:100], 1)), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
