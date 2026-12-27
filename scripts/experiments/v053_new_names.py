#!/usr/bin/env python3
"""v0.53: what a new name in a requested summary does to the names and numbers that were left out. The two versions read each delivered text, the
same text with a name or a number changed, and the texts in which a model changed a name (``v051_moved_words.py natural --kinds name``).

    python -X utf8 scripts/experiments/v053_new_names.py --old <checkout> --new <checkout> --dir <conference>
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from v051_moved_words import sessions

NAMES = ("Teobaldo", "Jurandir", "Valdelice", "Itaporã", "Quixaba", "Heliodora", "Arlindo", "Zenaide")


def planted(source: str, final: str) -> list[tuple[str, str]]:
    """Up to three names of the news turned into others, everywhere or only the first time, and up to two numbers one unit up."""
    names = sorted({w for w in re.findall(r"(?<=[a-zà-ú,] )[A-ZÀ-Ý][a-zà-ú]{3,}", final) if re.search(rf"\b{w}\b", source)})
    out = []
    for n, name in enumerate(random.Random(len(final)).sample(names, min(3, len(names)))):
        new, places = NAMES[(n + len(final)) % len(NAMES)], list(re.finditer(rf"\b{name}\b", final))
        out.append(("name_everywhere", re.sub(rf"\b{name}\b", new, final)))
        if len(places) > 1:
            out.append(("name_once", final[:places[0].start()] + new + final[places[0].end():]))
    numbers = [m for m in re.finditer(r"(?<![\d.,/])\d{1,3}(?![\d.,/ºª])", final) if re.search(rf"(?<![\d.,]){m.group()}(?![\d.,])", source)][:2]
    return out + [("number", final[:m.start()] + str(int(m.group()) + 1) + final[m.end():]) for m in numbers]


def one(job: tuple) -> dict:
    src, key, source, final, more = job
    sys.path.insert(0, src)
    from voznativa.compare import compare

    def said(text: str, asked: bool = True) -> dict:
        r = compare(source, text, omission_allowed=asked)
        return {"status": r["status"], "failures": sorted({f"{i['code']}:{i.get('label') or i.get('text') or ''}" for i in r["issues"] if i["severity"] == "critical"})}
    return {"id": key, **said(final), "full": compare(source, final), "altered": [[kind, said(text)] for kind, text in planted(source, final) + more]}


def read(src: Path, folder: Path, workers: int) -> list[dict]:
    turned = json.loads((folder / "names.json").read_text(encoding="utf-8"))
    jobs = [(str(src.resolve()), k, s, f, [tuple(t) for t in turned.get(k, [])]) for k, s, f in sessions([folder / "tasks.json"], True)]
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(one, jobs, chunksize=8))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--old", type=Path, required=True)
    ap.add_argument("--new", type=Path, required=True)
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    old, new = read(args.old, args.dir, args.workers), read(args.new, args.dir, args.workers)
    asked = {t["id"]: t["request"] for t in json.loads((args.dir / "tasks.json").read_text(encoding="utf-8"))["tasks"]}
    (args.dir / "new-names.json").write_text(json.dumps({"old": old, "new": new}, ensure_ascii=False), encoding="utf-8")
    failing = [sum(r["status"] == "fail" for r in rows) for rows in (old, new)]
    print(f"1. {len(old)} shortened texts, failing {failing[0]} -> {failing[1]} ({failing[1] / failing[0]:.0%})")
    print("2. failing only in the new one:", [b["id"] for a, b in zip(old, new) if b["status"] == "fail" != a["status"]])
    kinds: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
    for a, b in zip(old, new):
        for (kind, x), (_, y) in zip(a["altered"], b["altered"], strict=True):
            k, due = kinds[kind], set(x["failures"]) - set(a["failures"])
            passed = bool(due) and not set(y["failures"]) - set(b["failures"])
            kinds[kind] = [k[0] + 1, k[1] + bool(due), k[2] + passed, k[3] + (not passed and x["status"] == "fail" != y["status"])]
            if passed:
                print("   passed:", b["id"].rsplit("/", 1)[-1], kind, y["status"], sorted(due)[:3])
    print("3. kind: alterations, pointed out by the old one, passed by the new one, failed before for another reason:", dict(kinds))
    print("4. without a requested cut, equal:", all(a["full"] == b["full"] for a, b in zip(old, new)))
    for a, b in zip(old, new):
        if a["status"] == "fail" != b["status"]:
            print("   freed:", b["id"].rsplit("/", 1)[-1], "|", asked[b["id"].rsplit("/", 1)[-1].split("__")[0]], "|", a["failures"][:6])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
