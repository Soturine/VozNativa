#!/usr/bin/env python3
"""v0.63: does a text fail for a value its source states in another form, and does a wrong value still get noticed?

    python -X utf8 scripts/experiments/v063_stated.py --old-src ../v062 --src . --tasks <folder>/tasks.json ... --out <folder>

Every text of a session is compared as it was delivered, and with one wrong value planted at a time: a number, a unit or a part of a date
the source does not have, and a number the source has of another thing.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
UNITS = {"dias": "meses", "meses": "dias", "anos": "meses", "horas": "dias", "semanas": "meses", "km": "metros", "metros": "quilômetros", "minutos": "horas", "toneladas": "quilos"}
MONTHS = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


def _use(src: str) -> None:
    sys.path.insert(0, src)


def plant(source: str, text: str, seed: int) -> list[tuple[str, str, str]]:
    rng, out = random.Random(seed), []
    has = set(re.findall(r"\d+", source))
    put = lambda kind, m, new, group=0: out.append((kind, f"{m[group]} -> {new}", text[:m.start(group)] + new + text[m.end(group):]))
    figures = [m for m in re.finditer(r"(?<![\w.,/-])\d{1,3}(?:\.\d{3})*(?![\w/]|[.,]\d)", text) if m[0].replace(".", "") in {n.replace(".", "") for n in re.findall(r"\d[\d.]*", source)}]
    rng.shuffle(figures)
    for m in figures[:2]:
        new = next(n for n in iter(lambda: str(rng.randint(2, 10 ** len(re.sub(r"\D", "", m[0])) + 5)), None) if n not in has)
        put("a number nobody wrote", m, new)
    units = [m for m in re.finditer(r"\d[\d.,]*(?: mil)? (" + "|".join(UNITS) + r")\b", text)]
    rng.shuffle(units)
    for m in units[:1]:
        if UNITS[m[1]] not in source:
            put("another unit", m, UNITS[m[1]], 1)
    dates = [m for m in re.finditer(r"\b(?:(\d{1,2})[º°]? de )?(" + "|".join(MONTHS) + r")(?: de (\d{4}))?\b", text, re.I)]
    rng.shuffle(dates)
    for m in dates[:1]:
        months = [x for x in MONTHS if x not in source.lower()]
        if months:
            put("another month", m, rng.choice(months), 2)
        if m[1]:
            put("another day", m, next(str(d) for d in rng.sample(range(1, 29), 28) if str(d) not in has), 1)
        if m[3]:
            put("another year", m, next(str(y) for y in rng.sample(range(1950, 2030), 80) if str(y) not in has), 3)
    for m in figures[2:4]:
        others = [n for n in re.findall(r"(?<![\w.,/-])\d{1,3}(?:\.\d{3})*(?![\w/]|[.,]\d)", source) if n != m[0] and n not in text]
        if others:
            put("the number of another thing", m, rng.choice(others))
    return out


def _one(job):
    source, text, cut, planted = job
    import time

    from voznativa.compare import compare
    begun = time.process_time()
    report = compare(source, text, omission_allowed=cut)
    spent = time.process_time() - begun
    said = lambda r: {(i["code"], i["severity"], i.get("label") or "", i["message"][:140]) for i in r["issues"] if i["severity"] in ("major", "critical")}
    before = said(report)
    after = [compare(source, other, omission_allowed=cut) for _, _, other in planted]
    return report["status"], sorted(before), spent, [(r["status"], sorted(said(r) - before)) for r in after]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--src", type=Path, default=HERE.parents[1])
    ap.add_argument("--old-src", type=Path, required=True)
    ap.add_argument("--tasks", type=Path, nargs="+", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--no-cut", action="store_true", help="the texts of which no cut was asked, compared as edits")
    a = ap.parse_args()
    sys.path[:0] = [str(HERE), str(HERE.parents[1])]
    from v051_moved_words import sessions
    pairs = list(sessions(a.tasks, not a.no_cut))
    if a.no_cut:
        pairs = [p for p in pairs if p[0].split("/")[-1].split("-")[0] in ("prose", "clear", "fix", "slip", "cslip", "dslip")]
    jobs = [(s, t, not a.no_cut, plant(s, t, n)) for n, (_, s, t) in enumerate(pairs)]
    sides = []
    for src in (a.old_src, a.src):                              # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(a.workers, initializer=_use, initargs=(str(src.resolve()),)) as pool:
            sides.append(list(pool.map(_one, jobs, chunksize=4)))
    count, rows, unseen = Counter(), [], []
    for (key, source, text), (_, _, _, planted), old, new in zip(pairs, jobs, *sides):
        count["texts"] += 1
        count["texts that failed"] += old[0] == "fail"
        count["texts that fail"] += new[0] == "fail"
        count["fail only now"] += old[0] != "fail" and new[0] == "fail"
        count["points to check, before"] += len(old[1])
        count["points to check, now"] += len(new[1])
        if set(map(tuple, old[1])) != set(map(tuple, new[1])):
            rows.append({"key": key, "status": [old[0], new[0]], "gone": sorted(set(old[1]) - set(new[1])), "came": sorted(set(new[1]) - set(old[1])), "source": source, "text": text})
        for (kind, what, _), x, y in zip(planted, old[3], new[3]):
            count[kind, "planted"] += 1
            count[kind, "fails, before"] += x[0] == "fail"
            count[kind, "fails, now"] += y[0] == "fail"
            count[kind, "fails for it, before"] += any(i[1] == "critical" for i in x[1])
            count[kind, "fails for it, now"] += any(i[1] == "critical" for i in y[1])
            count[kind, "noticed, before"] += bool(x[1])
            count[kind, "noticed, now"] += bool(y[1])
            if x[1] and not y[1]:
                unseen.append({"key": key, "kind": kind, "planted": what, "said before": x[1]})
    print("seconds of compare, old and new:", *(round(sum(r[2] for r in side), 1) for side in sides))
    for k in sorted(count, key=str):
        print(k, count[k])
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "changed.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    (a.out / "unseen.json").write_text(json.dumps(unseen, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
