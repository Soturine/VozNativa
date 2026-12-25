#!/usr/bin/env python3
"""v0.30: a word written twice in published text. Does PROOFREAD fix a slip, or does it spoil what was right?

Earlier rounds placed the error by script. Here nobody placed anything: every page of the dumps in ``DUMPS`` is searched for
the same word twice in a row, and the diagnosis reads the page's paragraph with its neighbours. ``half`` splits the pages by a
hash of the page id, before any of them is read: ``dev`` may be read at any time; ``conf`` prints counts only, and is read
once, after the plan and the code are frozen. Pages of any earlier manifest are left out of ``conf``.

    python scripts/experiments/v030_doubled.py collect --half dev --out <file outside the checkout>
    python scripts/experiments/v030_doubled.py measure --code <checkout> --cases <file> --out <file>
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

ROOT = Path(__file__).resolve().parents[2]
DUMP_DIR = Path("~/.voznativa/dumps-20261201").expanduser()
DUMPS = {"wikinews": ("ptwikinews-latest-pages-articles.xml.bz2", "077807f997b0f15666c004a83dabdbea43267457"),
         "wikisource": ("ptwikisource-latest-pages-articles.xml.bz2", "f0c03305246abff7581172052b4573396919928d"),
         "wikipedia": ("ptwiki-20261201-pages-articles5.xml-p4380805p5024908.bz2", "0d0a357164f29dc0f5647324b32cc0a21b764fac")}
DOUBLED = re.compile(r"(?<![\w-])([^\W\d_]{1,24})[ \t]+\1\b", re.I)          # wider than the rule: longer words too
AROUND = 2                                                                    # paragraphs on each side


def _clean(source: str) -> str:
    """The page source without tables, addresses and the labels of links to other sites: nobody pastes those as prose."""
    from v028_build_conference_corpora import _plain
    source = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", source, flags=re.S)
    source = re.sub(r"<(math|gallery|syntaxhighlight|source|code|pre|nowiki|score)\b.*?</\1>", "…", source, flags=re.S | re.I)
    source = re.sub(r"^[ :*#]*\{\|.*?^\|\}", "", source, flags=re.S | re.M)
    source = re.sub(r"\[(?:https?:)?//[^\]]*\]|https?://\S+", "", source)
    for _ in range(4):                       # what a template showed is not known: a mark keeps the words around it apart
        source = re.sub(r"\{\{[^{}]*\}\}", "…", source)
    return _plain(source)


def half(site: str, pageid: int) -> str:
    return "dev" if hashlib.sha256(f"v030:{site}:{pageid}".encode()).digest()[0] % 2 == 0 else "conf"


def _earlier_pages() -> set[int]:
    """Page ids of every manifest: which site is not always said, so a number is left out in all of them."""
    found = set()
    for path in (ROOT / "evals").glob("v0*/*MANIFEST.json"):
        for i in json.loads(path.read_text(encoding="utf-8")).get("items", []):
            if isinstance(i, dict) and i.get("pageid"):
                found.add(int(i["pageid"]))
    return found


def _collect(job: tuple[str, str]) -> tuple[str, dict, list[dict]]:
    site, wanted = job
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
    name, sha1 = DUMPS[site]
    path = DUMP_DIR / name
    if hashlib.sha1(path.read_bytes()).hexdigest() != sha1:
        raise SystemExit(f"{path} is not the dump this rule names")
    n, cases, earlier = Counter(), [], _earlier_pages() if wanted == "conf" else set()
    for _, page in ElementTree.iterparse(bz2.open(path)):
        if not page.tag.endswith("}page"):
            continue
        get = page.find
        if get("{*}ns").text == "0" and get("{*}redirect") is None:
            pageid, source = int(get("{*}id").text), get("{*}revision/{*}text").text or ""
            if half(site, pageid) == wanted and pageid not in earlier:
                n["pages"] += 1
                if DOUBLED.search(source):                        # the plain text is slow to make
                    plain = _clean(source)
                    paragraphs, at = plain.split("\n\n"), 0
                    n["words"] += len(plain.split())
                    for k, p in enumerate(paragraphs):
                        for m in DOUBLED.finditer(p):
                            before = "\n\n".join(paragraphs[max(0, k - AROUND):k])
                            text = "\n\n".join(paragraphs[max(0, k - AROUND):k + AROUND + 1])
                            start = len(before) + 2 * bool(before) + m.start()
                            if text[start:start + len(m.group(0))] != m.group(0):
                                n["misplaced"] += 1
                                continue
                            cases.append({"id": f"{site}:{pageid}:{at + m.start()}", "title": get("{*}title").text,
                                          "text": text, "start": start, "end": start + len(m.group(0))})
                        at += len(p) + 2
        page.clear()
    n["cases"] = len(cases)
    return site, dict(n), cases


def _measure(chunk: list[dict]) -> list[list]:
    from voznativa.diagnose import diagnose
    out = []
    for c in chunk:
        d = next((d for d in diagnose(c["text"])["diagnostics"] if d["start"] == c["start"] and d["type"] in
                  ("repeated_word", "repetition")), None)
        out.append([c["id"], d["action"] if d else "none"])
    return out


def _use(code: str) -> None:
    sys.path.insert(0, code)
    import voznativa
    assert Path(code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--half", choices=("dev", "conf"), required=True)
    c.add_argument("--out", type=Path, required=True)
    m = sub.add_parser("measure")
    m.add_argument("--code", required=True)
    m.add_argument("--cases", type=Path, required=True)
    m.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "collect":
        cases = []
        with ProcessPoolExecutor(len(DUMPS)) as pool:
            for site, counts, found in pool.map(_collect, [(s, a.half) for s in DUMPS]):
                print(site, counts, flush=True)
                cases += found
        a.out.write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")
        return 0
    cases = json.loads(a.cases.read_text(encoding="utf-8"))
    with ProcessPoolExecutor(4, initializer=_use, initargs=(a.code,)) as pool:
        done = dict(sum(pool.map(_measure, [cases[i::32] for i in range(32)]), []))
    a.out.write_text(json.dumps(done), encoding="utf-8")
    print(len(cases), dict(Counter(done.values())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
