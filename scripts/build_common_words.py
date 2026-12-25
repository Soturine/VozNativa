#!/usr/bin/env python3
"""The 20,000 most common words of the pages v0.30 left for development: ``voznativa/data/common_words_pt_br.txt``.

Only words and their order leave the dumps, no text. A word counts once per page, and only in lower case, so that names stay
out. The order is that of the geometric mean of the two sites, so that a word common in one and rare in the other comes late.

    python scripts/build_common_words.py [--check]
"""
from __future__ import annotations

import bz2
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from math import log
from pathlib import Path

DUMP_DIR = Path("~/.voznativa/dumps-20261201").expanduser()
DUMPS = ("ptwikinews-latest-pages-articles.xml.bz2", "ptwiki-20261201-pages-articles5.xml-p4380805p5024908.bz2")
OUT = Path(__file__).resolve().parents[1] / "voznativa" / "data" / "common_words_pt_br.txt"
SIZE = 20_000
_WORD = re.compile(r"(?<![^\W_])(?<![&\\])[a-zà-öø-ÿ]{2,24}(?![^\W_])")
_MARKUP = re.compile(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->|\{\|.*?\|\}|\{\{[^{}]*\}\}|\[\[[^|\]]*\||https?://\S+|<[^>]+>|&\w+;"
                     r"|\[\[\w+:", re.S)


def count(pages: list[str]) -> Counter:
    found = Counter()
    for text in pages:
        for _ in range(2):
            text = _MARKUP.sub(" ", text)
        found.update(set(_WORD.findall(text)))
    return found


def articles(path: Path):
    keep, inside, lines = False, False, []
    with bz2.open(path, "rt", encoding="utf-8") as dump:
        for line in dump:
            if "<page>" in line:
                keep, inside, lines = False, False, []
            elif "<ns>" in line:
                keep = "<ns>0</ns>" in line
            elif "<redirect" in line:
                keep = False
            elif "<text" in line:
                inside, lines = "</text>" not in line, [line.split(">", 1)[1]]
            elif inside:
                lines.append(line)
                inside = "</text>" not in line
            if "</page>" in line and keep:
                yield "".join(lines)


def frequencies(name: str, pool: ProcessPoolExecutor) -> tuple[Counter, int]:
    jobs, chunk, n = [], [], 0
    for text in articles(DUMP_DIR / name):
        chunk.append(text)
        n += 1
        if len(chunk) == 1500:
            jobs.append(pool.submit(count, chunk))
            chunk = []
    jobs.append(pool.submit(count, chunk))
    return sum((j.result() for j in jobs), Counter()), n


def main() -> int:
    with ProcessPoolExecutor(4) as pool:
        (a, na), (b, nb) = (frequencies(name, pool) for name in DUMPS)
    words = sorted((w for w in a if w in b), key=lambda w: (-log(a[w] / na) - log(b[w] / nb), w))[:SIZE]
    text = "\n".join(words) + "\n"
    if "--check" in sys.argv:
        same = OUT.read_text(encoding="utf-8") == text
        print("same" if same else "DIFFERENT")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(len(words), "words", OUT.stat().st_size, "bytes; the last ones:", ", ".join(words[-12:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
