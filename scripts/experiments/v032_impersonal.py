#!/usr/bin/env python3
"""v0.32: a plural "fazer" with a length of time ("fazem dois anos") and a plural "haver" ("houveram atrasos") in published
pages. Does PROOFREAD, with a formal register declared, fix a slip or spoil a plural that was right?

Every page of ten dumps of 01/12/2026 is searched. ``half`` splits the pages by a hash of the page id: ``dev`` may be read at
any time; ``conf`` is read once, after the plan and the code are frozen. ``READ`` lists pages of either half whose cases were
seen in the scan that found the problem: they are left out of ``conf``.

``second`` is the conference of the second attempt (PLAN_2.md): two Wikipedia dumps and the scanned pages of Wikisource
(namespace 106), whole, none of them opened before. ``--seen`` drops a case whose words are already in an earlier file: a
scanned page may also exist as a text of the main namespace.

    python scripts/experiments/v032_impersonal.py collect --half dev|conf|second [--seen <file>] --out <file outside the checkout>
    python scripts/experiments/v032_impersonal.py measure --code <checkout> --cases <file> --out <file>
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
DUMPS = {"ptwiki2": "ptwiki-20261201-pages-articles2.xml-p105696p513712.bz2",
         "ptwiki3": "ptwiki-20261201-pages-articles3.xml-p513713p1629224.bz2",
         "ptwiki4": "ptwiki-20261201-pages-articles4.xml-p1629225p2880804.bz2",
         "ptwiki5": "ptwiki-20261201-pages-articles5.xml-p4380805p5024908.bz2",
         "ptwikisource": "ptwikisource-latest-pages-articles.xml.bz2",
         "ptwikinews": "ptwikinews-latest-pages-articles.xml.bz2",
         "ptwikibooks": "ptwikibooks-20261201-pages-articles.xml.bz2",
         "ptwikiversity": "ptwikiversity-20261201-pages-articles.xml.bz2",
         "ptwikiquote": "ptwikiquote-20261201-pages-articles.xml.bz2",
         "ptwikivoyage": "ptwikivoyage-20261201-pages-articles.xml.bz2"}
SECOND = {"ptwiki5a": ("ptwiki-20261201-pages-articles5.xml-p2880805p4380804.bz2", "0", "d049e2e808032a31177b205e8731ff2604e26f70"),
          "ptwiki1": ("ptwiki-20261201-pages-articles1.xml-p1p105695.bz2", "0", "80fff563acf52fe8ffba7cf63dd18dddb02266f0"),
          "ptwikisource106": ("ptwikisource-latest-pages-articles.xml.bz2", "106", "f0c03305246abff7581172052b4573396919928d")}
READ = frozenset(
    "ptwiki3:540721 ptwikinews:10376 ptwikinews:21567 ptwikinews:41372 ptwikisource:11430 ptwikisource:11431 "
    "ptwikisource:11432 ptwikisource:11433 ptwikisource:11434 ptwikisource:11440 ptwikisource:11441 ptwikisource:11443 "
    "ptwikisource:1341 ptwikisource:13577 ptwikisource:13860 ptwikisource:13874 ptwikisource:13885 ptwikisource:13887 "
    "ptwikisource:14056 ptwikisource:14057 ptwikisource:5315 ptwikiversity:12400 ptwikiversity:12425 ptwikiversity:13583 "
    "ptwikiversity:15162 ptwikiversity:15174 ptwikiversity:16624 ptwikiversity:17051 ptwikivoyage:2797".split())
MANY = (r"(?:\d+|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|vinte|trinta|muit[oa]s|vári[oa]s|pouc[oa]s|algu(?:ns|mas)|"
        r"divers[oa]s|inúmer[oa]s|tant[oa]s|uns|umas|uma?)\b")
PLURAL = re.compile(r"\b(?:(?:fazem|faziam|fizeram|farão)\s+" + MANY + r"\s+(?:anos?|meses|mês|dias?|semanas?|horas?|minutos?|"
                    r"décadas?|séculos?)\b|(?:haviam|haveriam)\s+" + MANY + r"|(?:houveram|haverão|hajam)\s+[^\W\d_]+)", re.I)
RULES = ("impersonal_fazer", "existential_haver")
FORMAL = {"register": {"value": "academic", "source": "explicit"}}
AROUND = 2                                                                    # paragraphs on each side


def half(site: str, pageid: str) -> str:
    return "dev" if hashlib.sha256(f"v032:{site}:{pageid}".encode()).digest()[0] % 2 == 0 else "conf"


def _collect(job: tuple[str, str]) -> tuple[str, dict, list[dict]]:
    site, wanted = job
    sys.path[:0] = [str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    n, cases = Counter(), []
    name, space, sha1 = SECOND[site] if wanted == "second" else (DUMPS[site], "0", None)
    if sha1 and hashlib.sha1((DUMP_DIR / name).read_bytes()).hexdigest() != sha1:
        raise SystemExit(f"{name} is not the dump this rule names")
    for _, page in ElementTree.iterparse(bz2.open(DUMP_DIR / name)):
        if not page.tag.endswith("}page"):
            continue
        if page.find("{*}ns").text == space and page.find("{*}redirect") is None:
            pageid, source = page.find("{*}id").text, page.find("{*}revision/{*}text").text or ""
            if wanted == "second" or half(site, pageid) == wanted and not (wanted == "conf" and f"{site}:{pageid}" in READ):
                n["pages"] += 1
                if PLURAL.search(source):
                    paragraphs, at = _clean(source).split("\n\n"), 0
                    for k, p in enumerate(paragraphs):
                        before = "\n\n".join(paragraphs[max(0, k - AROUND):k])
                        text = "\n\n".join(paragraphs[max(0, k - AROUND):k + AROUND + 1])
                        for m in PLURAL.finditer(p):
                            start = len(before) + 2 * bool(before) + m.start()
                            cases.append({"id": f"{site}:{pageid}:{at + m.start()}", "text": text, "start": start,
                                          "end": start + len(m.group(0))})
                        at += len(p) + 2
        page.clear()
    n["cases"] = len(cases)
    return site, dict(n), cases


def _words_around(case: dict) -> str:
    """The letters around the verb, without spelling of spaces and marks: the same passage twice reads the same."""
    return "".join(re.findall(r"[^\W\d_]", case["text"][max(0, case["start"] - 50):case["end"] + 50].lower()))[15:-15]


def _measure(chunk: list[dict]) -> list[list]:
    from voznativa.diagnose import diagnose
    out = []
    for c in chunk:
        for register, context in (("formal", FORMAL), ("unknown", None)):
            d = next((d for d in diagnose(c["text"], context)["diagnostics"]
                      if d["start"] == c["start"] and d["type"] in RULES), None)
            out.append([f"{c['id']}|{register}", d["action"] if d else "none"])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--half", choices=("dev", "conf", "second"), required=True)
    c.add_argument("--seen", type=Path)
    m = sub.add_parser("measure")
    m.add_argument("--code", required=True)
    m.add_argument("--cases", type=Path, required=True)
    for p in (c, m):
        p.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "collect":
        cases, sites = [], list(SECOND) if a.half == "second" else sorted(
            DUMPS, key=lambda s: -(DUMP_DIR / DUMPS[s]).stat().st_size)
        with ProcessPoolExecutor(5) as pool:
            for site, counts, found in pool.map(_collect, [(s, a.half) for s in sites]):
                print(site, counts, flush=True)
                cases += found
        if a.seen:
            seen = " ".join(_words_around(c) for c in json.loads(a.seen.read_text(encoding="utf-8")))
            fresh = [c for c in cases if _words_around(c) not in seen]
            print("already seen:", len(cases) - len(fresh))
            cases = fresh
        a.out.write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")
        return 0
    sys.path.insert(0, a.code)
    import voznativa
    assert Path(a.code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__
    done = dict(_measure(json.loads(a.cases.read_text(encoding="utf-8"))))
    a.out.write_text(json.dumps(done), encoding="utf-8")
    print({r: dict(Counter(v for k, v in done.items() if k.endswith(r))) for r in ("formal", "unknown")})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
