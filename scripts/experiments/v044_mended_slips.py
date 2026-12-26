#!/usr/bin/env python3
"""v0.44: does ``compare`` take a slip put right for a change of meaning, and does it still see a real change beside it?

Everything runs on this machine, with no model. Each checkout is measured on the same texts, so run it once per version:

    python -X utf8 scripts/experiments/v044_mended_slips.py run --src <checkout> --split conf --texts 400 --seed 1 --out <file outside the checkout> [--exclude tasks.json ...]
    python -X utf8 scripts/experiments/v044_mended_slips.py words --split conf --out <file outside the checkout>
    python -X utf8 scripts/experiments/v044_mended_slips.py count --old <file> --new <file>
"""
from __future__ import annotations

import argparse
import bz2
import json
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
QUOTE = re.compile(r'["“”«»]')
# one change of meaning in the corrected text: (what is looked for, what it becomes)
CHANGES = {
    "negation": (r"\bnão (?=\w)", ""), "certainty": (r"\bpode\b", "deve"), "certainty_plural": (r"\bpodem\b", "devem"),
    "direction": (r"\bmais (?=de \d|que\b)", "menos "), "order": (r"\bantes d(?=[aeo]s?\b)", "depois d"),
    "number": (r"\b(\d{2,3})\b(?![.,/:]\d)", lambda m: str(int(m.group(1)) + 1)),
    "quantifier": (r"\btodos os\b", "alguns"), "attempt": (r"\btentou (?=\w+r\b)", "conseguiu "),
}


def _paths(src: Path) -> None:
    sys.path[:0] = [str(src), str(HERE), str(HERE.parent), str(HERE.parent.parent)]


def changed(text: str) -> tuple[str, str] | None:
    """The text with the first change of meaning that fits, taken in an order that varies with the text."""
    kinds = sorted(CHANGES)
    random.Random(text[:40]).shuffle(kinds)
    for kind in kinds:
        find, put = CHANGES[kind]
        new = re.sub(find, put, text, count=1)
        if new != text:
            return kind, new
    return None


def one(job: tuple[str, str, str, str]) -> dict:
    src, key, text, published = job
    _paths(Path(src))
    from voznativa import oldspelling
    from voznativa.compare import compare

    def alerts(a: str, b: str) -> list[list]:
        return [[i["code"], i["severity"], i.get("message", "")[:160]] for i in compare(a, b)["issues"] if i["severity"] != "info"]
    began = time.perf_counter()
    fixed = alerts(text, published)
    seconds = time.perf_counter() - began
    row = {"id": key, "fixed": fixed, "seconds": seconds, "old_spelling": oldspelling.has_old_spelling(text)}
    if hit := changed(published):
        row |= {"kind": hit[0], "change_alone": alerts(published, hit[1]), "change_beside": alerts(text, hit[1])}
    return row


def draw(split: str, n: int, seed: int, exclude: list[Path], sources=("news", "essay")) -> list[tuple[str, str, str]]:
    """Texts whose slips are outside quotations: inside one, a change of letters is an alert on purpose."""
    from v042_skill_real_text import pool
    from v043_skill_proofread import plant
    from voznativa.spans import across_paragraphs, quotations
    used = {t["source"] for f in exclude for t in json.loads(f.read_text(encoding="utf-8"))["tasks"]}
    rows = [r for source in sources for r in pool(source, split, 90, 220) if r[0] not in used]
    random.Random(seed).shuffle(rows)
    out = []
    for key, text in rows:
        wrong, slips = plant(text, random.Random(f"{seed}:{key}"))
        inside, shift = quotations(wrong) + across_paragraphs(wrong), 0
        for s in slips:
            a, shift = s["start"] + shift, shift + len(s["wrong"]) - len(s["right"])
            if any(x < a + len(s["wrong"]) and a < y for x, y in inside):
                break
        else:
            if slips:
                out.append((key, wrong, text))
        if len(out) == n:
            break
    return out


def run(src: Path, split: str, n: int, seed: int, out: Path, exclude: list[Path], sources=("news", "essay")) -> None:
    _paths(src)
    jobs = [(str(src), *r) for r in draw(split, n, seed, exclude, sources)]
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(one, jobs, chunksize=10))
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "texts;", sum(bool(r["fixed"]) for r in rows), "with an alert for slips put right")


def _found(row: tuple[str, str]) -> tuple[int, list]:
    _paths(HERE.parent.parent)
    from voznativa.compare import compare
    from voznativa import oldspelling
    from voznativa.oldspelling import has_old_spelling, slip_of
    key, text = row
    if has_old_spelling(text):
        return 0, []
    words, hits = list(re.finditer(r"(?<![\w'’-])[^\W\d_]+(?![\w'’-])", text)), []
    for m in words:
        new = slip_of(m.group(0))
        if new and oldspelling.mended(text, text[:m.start()] + new + text[m.end():])[1]:      # the whole decision, not only the word
            a, b = max(0, m.start() - 60), m.end() + 50
            before, after = text[a:m.start()], text[m.end():b]
            here, there = before + m.group(0) + after, before + new + after
            with_rule = [i["code"] for i in compare(here, there)["issues"] if i["severity"] != "info"]
            rule, oldspelling.mended = oldspelling.mended, lambda original, candidate, keep=None: (original, [], [])
            without = [i["code"] for i in compare(here, there)["issues"] if i["severity"] != "info"]
            oldspelling.mended = rule
            hits.append([m.group(0), new, here, key, sorted(set(without) - set(with_rule))])
    return len(words), hits


def talk(split: str, total: int, out: Path, skip: int = 0) -> None:
    """Paragraphs of the pages where readers and editors of the Portuguese Wikipedia talk to each other: people typing in a hurry."""
    _paths(HERE.parent.parent)
    from v030_doubled import _clean
    from v036_para_mim import FILES, HOME, SECOND
    source, name, spaces = next(f for f in (FILES if split == "dev" else SECOND) if f[0] == "talk")
    root, found, size, passed = None, {}, 0, 0
    for event, page in ElementTree.iterparse(bz2.open(HOME / name), events=("start", "end")):
        root = page if root is None else root
        if event == "start" or not page.tag.endswith("}page"):
            continue
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None:
            number = page.find("{*}id").text
            for k, p in enumerate(_clean(page.findtext("{*}revision/{*}text") or "").split("\n\n")):
                n = len(p.split())
                if 15 <= n <= 300 and p[:60] not in found:                   # a notice pasted on many pages counts once
                    if passed < skip:                                        # what an earlier round read
                        passed += n
                        found[p[:60]] = None
                        continue
                    found[p[:60]] = (f"talk:{number}:{k}", p)
                    size += n
        root.clear()
        if size >= total:
            break
    out.write_text(json.dumps([v for v in found.values() if v], ensure_ascii=False), encoding="utf-8")
    print(sum(v is not None for v in found.values()), "paragraphs", size, "words")


def words(split: str, out: Path, texts: Path | None = None) -> None:
    """Every published word taken for a slip, for a person to say whether it is one, and the alerts that this silences."""
    _paths(HERE.parent.parent)
    from v042_skill_real_text import HOME, _split
    seen = dict(json.loads(texts.read_text(encoding="utf-8"))) if texts else {}
    for path in [] if texts else sorted(HOME.glob("fire-trial*/items.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            if _split(item["id"]) == split:
                seen[item["id"]] = item["text"]
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(_found, seen.items(), chunksize=20))
    forms = {}
    for _, hits in rows:
        for h in hits:
            forms.setdefault((h[0], h[1]), h)
    out.write_text(json.dumps(list(forms.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(seen), "texts", sum(n for n, _ in rows), "words", len(forms), "forms")


def count(old: Path, new: Path) -> dict:
    a, b = ({r["id"]: r for r in json.loads(p.read_text(encoding="utf-8"))} for p in (old, new))
    assert a.keys() == b.keys()
    both = [(a[k], b[k]) for k in a]
    seen = [(x, y) for x, y in both if x.get("change_alone")]
    lost = [y["id"] for x, y in seen if not y["change_beside"]]
    return {"texts": len(both), "alert_old": sum(bool(x["fixed"]) for x, _ in both), "alert_new": sum(bool(y["fixed"]) for _, y in both),
            "only_in_new": [y["id"] for x, y in both if y["fixed"] and not x["fixed"]],
            "changes": len(seen), "kinds": dict(Counter(x["kind"] for x, _ in seen)), "changes_lost": lost,
            "alone_differs": [y["id"] for x, y in both if x.get("change_alone") != y.get("change_alone")],
            "seconds_old": round(sum(x["seconds"] for x, _ in both), 1), "seconds_new": round(sum(y["seconds"] for _, y in both), 1),
            "left": Counter(c for _, y in both for c, _, _ in y["fixed"]).most_common(8)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=("run", "talk", "words", "count"))
    ap.add_argument("--src", type=Path)
    ap.add_argument("--split", choices=("dev", "conf"))
    ap.add_argument("--texts", type=int, default=400)
    ap.add_argument("--seed", type=int, default=44)
    ap.add_argument("--words", type=int, default=1_500_000, help="how much of the talk pages to read")
    ap.add_argument("--skip", type=int, default=0, help="words of the talk pages to pass over first")
    ap.add_argument("--from", dest="source", type=Path, help="the file `talk` wrote, for `words`")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--sources", nargs="*", default=["news", "essay"])
    ap.add_argument("--exclude", type=Path, nargs="*", default=[])
    ap.add_argument("--old", type=Path)
    ap.add_argument("--new", type=Path)
    args = ap.parse_args()
    if args.command == "run":
        run(args.src.resolve(), args.split, args.texts, args.seed, args.out, args.exclude, args.sources)
    elif args.command == "words":
        words(args.split, args.out, args.source)
    elif args.command == "talk":
        talk(args.split, args.words, args.out, args.skip)
    else:
        print(json.dumps(count(args.old, args.new), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
