#!/usr/bin/env python3
"""v0.54, development: requested summaries that fail only for a "não", a "deve" or a "pode" counted once more or once less. No model is called.

    python -X utf8 scripts/experiments/v054_counted_words.py read --src <checkout> --evidence <dir> --out <file>
    python -X utf8 scripts/experiments/v054_counted_words.py count --old <file> --new <file>
    python -X utf8 scripts/experiments/v054_counted_words.py why --src <checkout> --evidence <dir>

``read`` takes the texts real sessions wrote, the same texts with one word that turns the sense (``v051_moved_words.altered``) and the ones a
model turned in its own words. ``why`` shows, for each text that fails for nothing else, which word left the source or came to the text.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from v051_moved_words import altered, sessions

ROUNDS = ("v047-conf", "v047-conf2", "v048-conf", "v049-conf", "v051-conf", "v052-conf", "v053-conf", "v053-conf2")
TURNED = ("v051-dev", "v051-conf", "v052-conf")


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
    ap.add_argument("what", choices=("read", "count", "why"))
    ap.add_argument("--workers", type=int, default=5)
    for name in ("src", "evidence", "out", "old", "new"):
        ap.add_argument(f"--{name}", type=Path)
    args = ap.parse_args()
    if args.what == "read":
        read(args.src, args.evidence, args.out, args.workers)
    elif args.what == "count":
        count(args.old, args.new)
    else:
        why(args.src, args.evidence)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
