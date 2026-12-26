#!/usr/bin/env python3
"""v0.40 (O2): which spellings were in use in old books, and which still are. Counted, not listed by hand.

* old: books of Project Gutenberg in Portuguese whose hash is even (``v040_old_spelling.even``); the others are for the conference;
* current: running prose of the Portuguese Wikipedia, dump of 01/12/2026.

    python -X utf8 scripts/experiments/v040_period_words.py count --out <dir outside the checkout>
    python -X utf8 scripts/experiments/v040_period_words.py build --out <dir> --data voznativa/data/period_words_pt_br.json
"""
from __future__ import annotations

import argparse
import bz2
import csv
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
from v040_old_spelling import HOME, even  # noqa: E402

WORD = re.compile(r"[^\W\d_]+(?:[’'][^\W\d_]+)*")
DUMPS = {"ptwiki-20261201-pages-articles2.xml-p105696p513712.bz2": 60000, "ptwiki-20261201-pages-articles3.xml-p513713p1629224.bz2": 60000,
         "ptwiki-20261201-pages-articles5.xml-p2880805p4380804.bz2": 60000}


def words(text: str) -> list[str]:
    return [w.replace("’", "'") for w in WORD.findall(text) if w.islower()]


def book(i: int):
    path = HOME / f"gutenberg-pt/txt/{i}.txt"
    if not path.is_file():
        return i, None
    text = path.read_text(encoding="utf-8", errors="replace")
    a, b = re.search(r"\*\*\* ?START.*?\*\*\*", text), re.search(r"\*\*\* ?END", text)
    return i, Counter(words(text[a.end() if a else 0:b.start() if b else len(text)]))


def wiki(job):
    from v039_values import _text
    name, pages = job
    n, seen = 0, Counter()
    for _, page in ElementTree.iterparse(bz2.open(HOME / "dumps-20261201" / name)):
        if page.tag.endswith("}page"):
            if page.find("{*}ns").text == "0" and page.find("{*}redirect") is None:
                n += 1
                for line in _text(page.find("{*}revision/{*}text").text or ""):
                    seen.update(words(line))
            page.clear()
            if n >= pages:
                break
    return seen


def count(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (HOME / "gutenberg-pt/pg_catalog.csv").open(encoding="utf-8") as f:
        ids = sorted(int(r["Text#"]) for r in csv.DictReader(f) if r["Language"] == "pt" and r["Type"] == "Text")
    with ProcessPoolExecutor(5) as pool:
        later = [pool.submit(wiki, job) for job in DUMPS.items()]
        books, old, n = Counter(), Counter(), 0
        for i, c in pool.map(book, [i for i in ids if even(f"pg:{i}")], chunksize=8):
            if c:
                n += 1
                books.update(c.keys())
                old.update(c)
        now = Counter()
        for job in later:
            now.update(job.result())
    print(n, "books,", sum(old.values()), "words;", sum(now.values()), "words of Wikipedia")
    (out / "counts.json").write_text(json.dumps({"n_books": n, "books": books, "old": old, "now": now}, ensure_ascii=False), encoding="utf-8")


LEVELS = (40, 150, 600)                                                     # how common: see ``score``


def lists(books: dict, old: dict, now: dict) -> dict[str, list[str]]:
    """``period``: in two books or more, ten times as frequent there as today, and the same word as one of today in another spelling;
    ``rare``: the same, with no such word (literary words, mostly); ``current``: ten times or more in today's prose. The digit after
    the name says how common the word is, from 0 to 3."""
    from voznativa.oldspelling import key
    so, sn, out = sum(old.values()), sum(now.values()), {}

    def ratio(w):
        return (old.get(w, 0) / so) / ((now.get(w, 0) + .5) / sn)

    def put(name, w):
        score = 3 * books.get(w, 0) + min(now.get(w, 0), 3000) / 10
        out.setdefault(f"{name}{sum(score >= level for level in LEVELS)}", []).append(w)
    current = [w for w in now if now[w] >= 10 and "'" not in w and ratio(w) < 10]
    keys = {key(w) for w in current}
    for w in current:
        put("current", w)
    for w in old:
        if books[w] >= 2 and "'" not in w and ratio(w) >= 10:
            put("period" if key(w) in keys else "rare", w)
    return {name: sorted(ws) for name, ws in sorted(out.items())}


def build(out: Path, data: Path) -> None:
    c = json.loads((out / "counts.json").read_text(encoding="utf-8"))
    found = lists(c["books"], c["old"], c["now"])
    data.write_text(json.dumps({
        "kind": "voznativa.period_words", "schema_version": 1,
        "source": f"{c['n_books']} books in Portuguese of Project Gutenberg (most of them of the 19th century, more from Portugal than from Brazil); "
                  "ptwiki 20261201; word counts only",
        "evidence": {"level": "counted", "basis": "word counts in published text, not reviewed by a person",
                     "use": "compare: spelling_modernized; atlas orthography: period_spelling"},
        **{name: " ".join(ws) for name, ws in found.items()}}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print({name: len(ws) for name, ws in found.items()}, data.stat().st_size, "bytes")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("count", "build"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--data", type=Path)
    a = ap.parse_args()
    if a.command == "count":
        count(a.out)
    else:
        build(a.out, a.data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
