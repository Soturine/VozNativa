#!/usr/bin/env python3
"""v0.34: two warnings on published pages. "Tem uma licenciatura em Direito." is somebody having something, not "ter" for
"haver"; "é difícil para mim aceitar" is what the standard asks. How many of the warnings are false, and does the new code keep the
right ones?

Two sources nobody opened for these rules, both in the Portuguese Wikipedia dump of 01/12/2026:

* ``articles``: the articles of parts 1, 2 and 3;
* ``talk``: the project pages (namespace 4) of every part, where editors discuss and write much as they speak.

``collect`` writes every warning of the code under test. ``sample`` keeps, in the order of a hash, ``AT_MOST`` "ter" warnings of
each source with at most ``PER_PAGE`` of one page, and every "para mim" one. ``measure`` runs another code on the same paragraphs.

    python scripts/experiments/v034_ter.py collect --out <file outside the checkout>
    python scripts/experiments/v034_ter.py sample --cases <file> --out <file>
    python scripts/experiments/v034_ter.py measure --code <checkout> --cases <file> --out <file>
"""
from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
DUMP_DIR = Path("~/.voznativa/dumps-20261201").expanduser()
PART = "ptwiki-20261201-pages-articles{}.bz2"
ARTICLES = ("1.xml-p1p105695", "2.xml-p105696p513712", "3.xml-p513713p1629224")
PARTS = (*ARTICLES, "4.xml-p1629225p2880804", "5.xml-p2880805p4380804", "5.xml-p4380805p5024908", "6.xml-p5024909p6524908",
         "6.xml-p6524909p8024908", "6.xml-p8024909p8032091")
CANDIDATE = re.compile(r"\b(?:Tem|Tinha|Teve)\s+[^\W\d_]|\bpr?a(?:ra)?\s+mim\s+[^\W\d_]+r\b", re.I)
RULES = ("ter_existential", "para_mim_infinitive")
AT_MOST, PER_PAGE = 150, 2


def _warnings(text: str) -> list[dict]:
    from voznativa.diagnose import diagnose
    return [d for d in diagnose(text, None)["diagnostics"] if d["type"] in RULES]


def _collect(part: str) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    found = []
    for _, page in ElementTree.iterparse(bz2.open(DUMP_DIR / PART.format(part))):
        if not page.tag.endswith("}page"):
            continue
        source = {"0": "articles" if part in ARTICLES else None, "4": "talk"}.get(page.find("{*}ns").text)
        if source and page.find("{*}redirect") is None:
            pageid, raw = page.find("{*}id").text, page.find("{*}revision/{*}text").text or ""
            if CANDIDATE.search(raw):
                for k, p in enumerate(_clean(raw).split("\n\n")):
                    if CANDIDATE.search(p):
                        found += [{"id": f"{source}:{pageid}:{k}:{d['start']}", "type": d["type"], "text": p, "start": d["start"],
                                   "end": d["end"]} for d in _warnings(p)]
        page.clear()
    return found


def _measure(chunk: list[dict]) -> dict:
    out = {}
    for c in chunk:
        now = _warnings(c["text"])
        out[c["id"]] = {"kept": any(d["start"] == c["start"] and d["type"] == c["type"] for d in now), "warnings": len(now)}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    parsers = {name: sub.add_parser(name) for name in ("collect", "sample", "measure")}
    parsers["measure"].add_argument("--code", required=True)
    for name, p in parsers.items():
        p.add_argument("--out", type=Path, required=True)
        if name != "collect":
            p.add_argument("--cases", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "collect":
        with ProcessPoolExecutor(5) as pool:
            rows = [c for found in pool.map(_collect, PARTS) for c in found]
        print(Counter((c["id"].split(":")[0], c["type"]) for c in rows))
    elif a.command == "sample":
        rows, taken, said = [], Counter(), set()
        for c in sorted(json.loads(a.cases.read_text(encoding="utf-8")), key=lambda c: hashlib.sha256(f"v034:{c['id']}".encode()).hexdigest()):
            source, page = c["id"].split(":")[0], ":".join(c["id"].split(":")[:2])
            words = c["text"][max(0, c["start"] - 40):c["end"] + 60]
            if words in said or c["type"] == RULES[0] and (taken[source] >= AT_MOST or taken[page] >= PER_PAGE):
                continue
            said.add(words)
            if c["type"] == RULES[0]:
                taken[source] += 1
                taken[page] += 1
            rows.append(c)
        print(Counter((c["id"].split(":")[0], c["type"]) for c in rows))
    else:
        sys.path.insert(0, a.code)
        import voznativa
        assert Path(a.code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__
        rows = _measure(json.loads(a.cases.read_text(encoding="utf-8")))
        print("kept", sum(r["kept"] for r in rows.values()), "of", len(rows))
    a.out.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
