#!/usr/bin/env python3
"""v0.61: does ``compare`` point at a number of the source put in the place of another, and does it leave the right numbers alone?

    python -X utf8 scripts/experiments/v061_numbers.py --old-src <checkout> --src <checkout> --tasks <dir>/tasks.json ... --out <folder>

Takes the texts that real sessions delivered. Every ``number_traded`` is written to be read (``asked.txt``). Then it plants, in each text:
two of its numbers traded, one number replaced by another the source has, and a score with one goal more. "Pointed at" is an alert about
the number that is there (``POINTS``), or a text that starts to fail; a number that is only missing says nothing of the one in its place.
``--whole`` takes the texts of which no cut was asked, only to read the questions.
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
NUMBER = re.compile(r"(?<![\w.,/:°-])\d+(?:[.,]\d+)*(?![\w/:°-]|[.,]\d)")
YEAR = re.compile(r"^(?:19|20)\d\d$")
SCORE = re.compile(r"(?<![\w.,/$-])(?<!de )(\d{1,2})(\s?x\s?|\sa\s)(\d{1,2})(?=\s*(?:$|[.,;:)])|\s(?:no|na|em|sobre|contra|para)\b)")
POINTS = {"span_added", "binding_changed", "number_traded"}


def plant(source: str, text: str, seed: int) -> list[tuple[str, str, str]]:
    rng, out = random.Random(seed), []
    here, there = list(NUMBER.finditer(text)), {m[0] for m in NUMBER.finditer(source)}
    alike = lambda a, b: a != b and bool(YEAR.match(a)) == bool(YEAR.match(b))
    two = [(a, b) for i, a in enumerate(here) for b in here[i + 1:] if alike(a[0], b[0])]
    for a, b in rng.sample(two, min(2, len(two))):
        out.append(("two traded", f"{a[0]} <-> {b[0]}", text[:a.start()] + b[0] + text[a.end():b.start()] + a[0] + text[b.end():]))
    one = [(a, v) for a in here for v in sorted(there - {m[0] for m in here}) if alike(a[0], v)]
    for a, v in rng.sample(one, min(1, len(one))):
        out.append(("another of the source", f"{a[0]} -> {v}", text[:a.start()] + v + text[a.end():]))
    for m in list(SCORE.finditer(text))[:1]:
        out.append(("score", m[0], text[:m.start(3)] + str(int(m[3]) + 1) + text[m.end(3):]))
    return out


def _use(src: str) -> None:
    sys.path[:] = [src] + [p for p in sys.path if not (Path(p or ".") / "voznativa").is_dir()]
    import voznativa
    assert Path(voznativa.__file__).resolve().parents[1] == Path(src), voznativa.__file__


def _one(job: tuple) -> tuple:
    from voznativa.compare import compare
    source, text, cut, planted = job
    begun = time.process_time()
    report = compare(source, text, omission_allowed=cut)
    spent = time.process_time() - begun
    said = lambda r: {(i["code"], i["severity"], i.get("label") or "", str(i.get("after")), i["message"][:120]) for i in r["issues"] if i["severity"] in ("major", "critical")}
    before = said(report)
    after = [compare(source, other, omission_allowed=cut) for _, _, other in planted]
    return (report["status"], sorted(before), [i for i in report["issues"] if i["code"] == "number_traded"], spent,
            [(r["status"] == "fail" and report["status"] != "fail" or any(i[0] in POINTS for i in said(r) - before), any(i[0] == "number_traded" for i in said(r) - before)) for r in after])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--src", type=Path, default=HERE.parents[1])
    ap.add_argument("--old-src", type=Path, required=True)
    ap.add_argument("--tasks", type=Path, nargs="+", required=True)
    ap.add_argument("--whole", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    sys.path[:0] = [str(HERE), str(HERE.parents[1])]
    from v051_moved_words import sessions
    asked_a_cut = {k for k, _, _ in sessions(a.tasks, True)}
    pairs = [(k, s, t) for k, s, t in sessions(a.tasks, not a.whole) if not a.whole or k not in asked_a_cut and s != t]
    jobs = [(s, t, not a.whole, [] if a.whole else plant(s, t, n)) for n, (_, s, t) in enumerate(pairs)]
    sides = []
    for src in (a.old_src, a.src):                              # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(a.workers, initializer=_use, initargs=(str(src.resolve()),)) as pool:
            sides.append(list(pool.map(_one, jobs, chunksize=4)))
    count, asked, silent = Counter(), [], []
    for (key, _, text), (_, _, _, planted), old, new in zip(pairs, jobs, *sides):
        count["texts"] += 1
        count["texts with number_traded"] += bool(new[2])
        count["fail in one only"] += (old[0] == "fail") != (new[0] == "fail")
        count["another alert changed"] += {i for i in new[1] if i[0] != "number_traded"} != set(old[1])
        asked += [(key, i) for i in new[2]]
        for (kind, words, other), x, y in zip(planted, old[4], new[4]):
            count[kind, "planted"] += 1
            count[kind, "pointed at by the old"] += x[0]
            count[kind, "pointed at by the new"] += y[0]
            count[kind, "number_traded"] += y[1]
            silent += [] if y[0] else [(key, kind, words, other)]
    print("seconds of compare, old and new:", *(round(sum(r[3] for r in side), 1) for side in sides))
    for k in sorted(count, key=str):
        print(k, count[k])
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "asked.txt").write_text("\n\n".join(f"#{n} {k} | {i['number']} | {i['other']}\n T: {i['location']['candidate_sentence']}\n O: {i['location']['source_sentence']}"
                                                 for n, (k, i) in enumerate(asked, 1)), encoding="utf-8")
    (a.out / "silent.json").write_text(json.dumps(silent, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
