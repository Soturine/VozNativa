#!/usr/bin/env python3
"""v0.33: the plural "fazer" and "haver" of v0.32 again, with the sources apart: is a right plural left alone in current text,
and in text with old spelling is "haver" only suggested?

Two sources nobody opened for these verbs:

* ``current``: the three parts of the Portuguese Wikipedia dump of 01/12/2026 that hold pages 5.024.909 to 8.032.091;
* ``old``: every text in Portuguese of Project Gutenberg, except the twelve books the project has already read. The book is
  read as it is served, hard line breaks included.

The cases, the measure and the paragraphs around a verb are those of ``v032_impersonal.py``. ``--seen`` drops a case whose words
are in an earlier file. ``sample`` keeps, of what the frozen code fixes by itself, at most ``PER_BOOK`` cases of one book and
``AT_MOST`` of one source, in the order of a hash of the case id: one author has fifty books there.

    python scripts/experiments/v033_old_spelling.py collect --seen <file> [--seen <file>] --out <file outside the checkout>
    python scripts/experiments/v032_impersonal.py measure --code <checkout> --cases <file> --out <file>
    python scripts/experiments/v033_old_spelling.py sample --cases <file> --published <measure of the frozen code> --out <file>
"""
from __future__ import annotations

import argparse
import bz2
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
from v032_impersonal import AROUND, DUMP_DIR, PLURAL, _words_around  # noqa: E402

BOOK_DIR = Path("~/.voznativa/gutenberg-pt").expanduser()
CURRENT = {"ptwiki6a": ("ptwiki-20261201-pages-articles6.xml-p5024909p6524908.bz2", "6d6bb3bfe1ccc59aa5784d5c8913d9de70588617"),
           "ptwiki6b": ("ptwiki-20261201-pages-articles6.xml-p6524909p8024908.bz2", "adc03f49003af253ec6a15eefc60a6de43763b4e"),
           "ptwiki6c": ("ptwiki-20261201-pages-articles6.xml-p8024909p8032091.bz2", "08f26b3a4ed98fee1bc71de503434d778899040e")}
BOOKS_READ = frozenset("33611 62896 67535 67594 68541 68635 69187 69229 69239 74475 74854 76030".split())
PER_BOOK, AT_MOST = 6, 250


def _cases(name: str, text: str) -> list[dict]:
    paragraphs, at, cases = text.split("\n\n"), 0, []
    for k, p in enumerate(paragraphs):
        for m in PLURAL.finditer(p):
            before = "\n\n".join(paragraphs[max(0, k - AROUND):k])
            start = len(before) + 2 * bool(before) + m.start()
            cases.append({"id": f"{name}:{at + m.start()}", "text": "\n\n".join(paragraphs[max(0, k - AROUND):k + AROUND + 1]),
                          "start": start, "end": start + len(m.group(0))})
        at += len(p) + 2
    return cases


def _wiki(site: str) -> tuple[str, dict, list[dict]]:
    from v030_doubled import _clean
    name, sha1 = CURRENT[site]
    if hashlib.sha1((DUMP_DIR / name).read_bytes()).hexdigest() != sha1:
        raise SystemExit(f"{name} is not the dump this rule names")
    pages, cases = 0, []
    for _, page in ElementTree.iterparse(bz2.open(DUMP_DIR / name)):
        if not page.tag.endswith("}page"):
            continue
        if page.find("{*}ns").text == "0" and page.find("{*}redirect") is None:
            pages, source = pages + 1, page.find("{*}revision/{*}text").text or ""
            if PLURAL.search(source):
                cases += _cases(f"{site}:{page.find('{*}id').text}", _clean(source))
        page.clear()
    return site, {"pages": pages, "cases": len(cases)}, cases


def _books(_: str) -> tuple[str, dict, list[dict]]:
    n, cases = Counter(), []
    with (BOOK_DIR / "pg_catalog.csv").open(encoding="utf-8") as f:
        ids = sorted(int(r["Text#"]) for r in csv.DictReader(f) if r["Language"] == "pt" and r["Type"] == "Text")
    for i in ids:
        path = BOOK_DIR / "txt" / f"{i}.txt"
        if str(i) in BOOKS_READ or not path.is_file():
            n["already read" if str(i) in BOOKS_READ else "not served"] += 1
            continue
        text = path.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
        body = re.search(r"\*\*\* ?START OF[^\n]*\n(.*?)\n\*\*\* ?END OF", text, re.S)
        if not body:
            n["without marks"] += 1
            continue
        n["books"] += 1
        n["words"] += len(body.group(1).split())
        cases += _cases(f"gutenberg:{i}", body.group(1))
    return "gutenberg", {**n, "cases": len(cases)}, cases


def _collect(site: str) -> tuple[str, dict, list[dict]]:
    return _wiki(site) if site in CURRENT else _books(site)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--seen", type=Path, action="append", default=[])
    s = sub.add_parser("sample")
    s.add_argument("--cases", type=Path, required=True)
    s.add_argument("--published", type=Path, required=True)
    for p in (c, s):
        p.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "collect":
        cases = []
        with ProcessPoolExecutor(4) as pool:
            for site, counts, found in pool.map(_collect, [*CURRENT, "gutenberg"]):
                print(site, counts, flush=True)
                cases += found
        seen = " ".join(_words_around(x) for p in a.seen for x in json.loads(p.read_text(encoding="utf-8")))
        fresh = [x for x in cases if _words_around(x) not in seen]
        print("already seen:", len(cases) - len(fresh))
    else:
        cases, taken, fresh = json.loads(a.cases.read_text(encoding="utf-8")), Counter(), []
        done, said = json.loads(a.published.read_text(encoding="utf-8")), set()
        for x in sorted(cases, key=lambda x: hashlib.sha256(f"v033:{x['id']}".encode()).hexdigest()):
            source, words = x["id"].split(":")[0][:6], _words_around(x)
            book = x["id"].rsplit(":", 1)[0]
            if (done[x["id"] + "|formal"] == "auto_fix" and words not in said and taken[source] < AT_MOST
                    and (source == "ptwiki" or taken[book] < PER_BOOK)):
                said.add(words)
                taken[source] += 1
                taken[book] += 1
                fresh.append(x)
        print({k: v for k, v in taken.items() if ":" not in k})
    a.out.write_text(json.dumps(fresh, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
