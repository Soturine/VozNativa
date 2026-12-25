#!/usr/bin/env python3
"""v0.31: the search of v0.30 (``v030_doubled.py``: the same word twice in a row in published pages) on three dumps that no
round has opened. ``half`` splits the pages by a hash of the page id before any of them is read: ``first`` is the conference
of the first attempt, ``second`` the one of a second attempt, if there is one. Pages of any earlier manifest are left out.

    python scripts/experiments/v031_doubled.py collect --half first --out <file outside the checkout>
    python scripts/experiments/v030_doubled.py measure --code <checkout> --cases <file> --out <file>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DUMPS = {"wikipedia-2": ("ptwiki-20261201-pages-articles2.xml-p105696p513712.bz2", "26a0e700874975cb9fbd7e6b06360fc92b13f271"),
         "wikibooks": ("ptwikibooks-20261201-pages-articles.xml.bz2", "55443820636427fd5a845c24f575aac618de7a07"),
         "wikiquote": ("ptwikiquote-20261201-pages-articles.xml.bz2", "1ee456577873717878368973e8f0d1fd4fde0f40")}


def half(site: str, pageid: int) -> str:
    return "first" if hashlib.sha256(f"v031:{site}:{pageid}".encode()).digest()[0] % 2 == 0 else "second"


def _collect(job: tuple[str, str]) -> tuple[str, dict, list[dict]]:
    site, wanted = job
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import v030_doubled as search
    search.DUMPS = DUMPS
    search.half = lambda site, pageid: "conf" if half(site, pageid) == wanted else "other"      # "conf" skips earlier pages
    return search._collect((site, "conf"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    c = ap.add_subparsers(dest="command", required=True).add_parser("collect")
    c.add_argument("--half", choices=("first", "second"), required=True)
    c.add_argument("--out", type=Path, required=True)
    a, cases = ap.parse_args(argv), []
    with ProcessPoolExecutor(len(DUMPS)) as pool:
        for site, counts, found in pool.map(_collect, [(s, a.half) for s in DUMPS]):
            print(site, counts, flush=True)
            cases += found
    a.out.write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
