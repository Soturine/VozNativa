#!/usr/bin/env python3
"""Fourteenth conference set for the v0.27 round (T1): text no measure of this project has read.

Selection, fixed before reading any text:

* ``news-fifteenth``: the next 120 Wikinotícias pages of the walk of ``scripts/v024_build_conference_corpora.py``, from
  the page that follows the last one of ``long-quotes`` (which left out the pages without a long quotation, so starting
  before it would give a set short of them) (ids ``n15-0001``...).
* ``science-2014``: the criteria of ``science-2015`` (``scripts/v023_build_conference_corpora.py``) on the 2014 window,
  minus every pid or DOI of an earlier manifest (ids ``s15-0001``...).
* ``mixed-quotes``: Wikinotícias pages, found by searching the page source for a quotation opened by one kind of mark and
  closed by another; ids sorted and shuffled, with the criteria of the walk, and a ``mixed`` quotation of
  ``scripts/experiments/v027_quotes.py`` in the cut text. First 60 (ids ``mq-0001``...).
* ``cross-quotes``: the same with a quotation that opens in a paragraph and closes in a later one (``cross``). Up to 40
  Wikinotícias pages, whole search (ids ``xn-0001``...), and 40 pages of Wikisource (ids ``xs-0001``...), no more than
  ``PER_WORK`` of one work; of these the text is the quotation and ``AROUND`` paragraphs before and after it, between
  ``news.MIN_WORDS`` and ``MAX_WORDS`` words.
* ``science2``: almost nothing of 2014 is CC BY (2 of 568 read), so ``science-2014`` was given up unread; in its place,
  the 120 articles that follow, in the walk of 2023, the ones v0.15 used (``science-2023b``, ids ``s16-0001``...).
* ``cross2``: the news of ``cross-quotes`` were read before their conference (``docs/releases/v0.27/PLAN_2.md``), so the
  rest of the same search is read in the same order, without the pages of any other set (up to 40, ids ``xo-0001``...).
* ``mixed2``, ``news2`` and ``nested`` (``docs/releases/v0.27/PLAN_3.md``): the next 60 pages of the ``mixed-quotes`` walk
  (ids ``mr-``), the next 120 of the ``news-fifteenth`` walk (ids ``n16-``), and up to 40 pages with a straight mark that
  opens while another is open, in which ``nested`` of ``scripts/experiments/v027_quotes.py`` finds one (ids ``nq-``).

The directed sets are chosen by form, so they say whether a rule works, never how often the case occurs. They stay sets chosen
by the developer, not an independent holdout. Text goes to ``~/.voznativa/fire-trial-<corpus>/items.jsonl``; the
repository gets only manifests in ``evals/v027/``. Wikisource hosts public domain works; its transcriptions are CC BY-SA.

    python scripts/v027_build_conference_corpora.py news|science|mixed|cross|cross2|science2|nested|mixed2|news2
"""
from __future__ import annotations

import argparse
import json
import random
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))

import v013_build_news_corpus as news
import v020_build_history_corpus as wikisource
import v023_build_conference_corpora as older
import v024_build_conference_corpora as first
import v025_build_conference_corpora as last
import v026_build_conference_corpora as v026
from v0105_build_corpus import item
from v027_quotes import PARAGRAPH, broken, nested

RULE = "scripts/v027_build_conference_corpora.py"
MANIFESTS = ROOT / "evals" / "v027"
USED_NEWS = v026.USED_NEWS + ("evals/v026/NEWS_FOURTEENTH_MANIFEST.json", "evals/v026/LONG_QUOTES_MANIFEST.json")
USED_SCIENCE = tuple(dict.fromkeys(last.USED_SCIENCE + ("evals/v025/SCIENCE_2025C_MANIFEST.json",
                                                        "evals/v026/SCIENCE_2025D_MANIFEST.json")))
MIXED = "evals/v027/MIXED_QUOTES_MANIFEST.json"
CROSS_NEWS = "evals/v027/CROSS_QUOTES_NEWS_MANIFEST.json"
SEED, PER_SOURCE, PER_WORK, AROUND, MAX_WORDS = 7, 40, 2, 2, 900

# the search reads the page source; "\\n" is the letter n there, so a line break is a character outside space-U+D7FF
_IN, _BREAK = r'[^”“«»\"]+', "[^ -\ud7ff]"
_MIXED = (rf'insource:/“{_IN}\"[ ,.;)]/', rf'insource:/[ (]\"{_IN}”/')
_NESTED = (r'insource:/ \"[^ \"][^\"]* \"[^ \"]/', r'insource:/\(\"[^ \"][^\"]* \"[^ \"]/')
_CROSS = tuple(f"insource:/{a}{_IN}{_BREAK}{again}{_IN}{b}/" for a, b in ("“”", "«»") for again in ("", a))


def _search(call, queries) -> list[int]:
    ids: set[int] = set()
    for query in queries:
        cont: dict = {}
        while True:
            data = call(action="query", list="search", srsearch=query, srnamespace=0, srlimit=500, srprop="", **cont)
            ids |= {h["pageid"] for h in data["query"]["search"]}
            if "continue" not in data:
                break
            cont = data["continue"]
    return sorted(ids)


def _form(kind: str):
    """Stands for the pattern ``build_news`` asks of a page."""
    return type("Form", (), {"search": staticmethod(lambda text: any(k == kind for k, _, _ in broken(text) + nested(text)))})


def build_news() -> dict:
    start = first._items("evals/v026/LONG_QUOTES_MANIFEST.json")[-1]["pageid"]
    return first.build_news(out=last._path("news-fifteenth"), prefix="n15", name="NEWS_FIFTEENTH", after=start, rule=RULE,
                            used_paths=USED_NEWS + (MIXED, CROSS_NEWS))


def build_science() -> dict:
    return older.build_science(last._path("science-2014"), ("2014-01-01", "2014-12-31"), "s15", "SCIENCE_2014", USED_SCIENCE,
                               RULE + " science")


def build_science2() -> dict:
    out, walked = last._path("science-2023b"), last._path("science-2023")
    out.parent.mkdir(parents=True, exist_ok=True)
    for name in ("pool.json", "decisions.jsonl"):              # the same walk, resumed
        if not out.with_name(name).exists():
            shutil.copyfile(walked.with_name(name), out.with_name(name))
    return older.build_science(out, ("2023-01-01", "2023-12-31"), "s16", "SCIENCE_2023B", USED_SCIENCE, RULE + " science2")


def build_mixed() -> dict:
    return first.build_news("search: " + " | ".join(_MIXED), 60, last._path("mixed-quotes"), "mq", "MIXED_QUOTES",
                            "targeted_holdout", USED_NEWS, _search(news.call, _MIXED), _form("mixed"), rule=RULE)


def _around(text: str) -> str | None:
    """The first crossing quotation with the paragraphs around it, when that is long enough and not too long."""
    text = "\n\n".join(p.strip() for p in text.split("\n") if p.strip())
    paragraphs = [m.span() for m in PARAGRAPH.finditer(text)]
    for kind, start, end in broken(text):
        if kind != "cross":
            continue
        a = next(i for i, p in enumerate(paragraphs) if start < p[1])
        b = next(i for i, p in enumerate(paragraphs) if end <= p[1])
        passage = text[paragraphs[max(0, a - AROUND)][0]:paragraphs[min(len(paragraphs) - 1, b + AROUND)][1]].strip()
        if news.MIN_WORDS <= len(passage.split()) <= MAX_WORDS and any(k == "cross" for k, _, _ in broken(passage)):
            return passage
    return None


def build_cross() -> dict:
    out = last._path("cross-quotes")
    from_news = first.build_news("search: " + " | ".join(_CROSS), PER_SOURCE, out, "xn", "CROSS_QUOTES_NEWS",
                                 "targeted_holdout", USED_NEWS + (MIXED,), _search(news.call, _CROSS), _form("cross"),
                                 rule=RULE)
    items = [json.loads(x) for x in out.read_text(encoding="utf-8").splitlines()]
    used = {i["pageid"] for i in first._items("evals/v020/HISTORY_MANIFEST.json") if "pageid" in i}
    pool = [p for p in _search(wikisource.call, _CROSS) if p not in used]
    random.Random(SEED).shuffle(pool)
    works, skipped, manifest, read = Counter(), Counter(), [], 0
    for pageid in pool:
        if len(manifest) == PER_SOURCE:
            break
        read += 1
        page = wikisource.call(action="query", pageids=pageid, prop="extracts|revisions", explaintext=1,
                               rvprop="ids")["query"]["pages"][0]
        work = page["title"].split("/")[0]
        if works[work] == PER_WORK:
            skipped["work_full"] += 1
            continue
        passage = _around(page.get("extract") or "")
        if not passage:
            skipped["no_passage"] += 1
            continue
        works[work] += 1
        rev = page["revisions"][0]["revid"]
        it = item("wikisource", "literary", "texto histórico", passage, "public_domain",
                  f"https://pt.wikisource.org/w/index.php?oldid={rev}", page["title"])
        it["id"] = f"xs-{len(manifest) + 1:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pageid": pageid, "revid": rev, "title": page["title"], "words": it["words"],
                         "band": it["band"], "sha256": it["sha256"]})
    first._write(out, items)
    summary = {"pool": len(pool), "read": read, "kept": len(manifest), "skipped": dict(skipped),
               "words": sum(m["words"] for m in manifest)}
    last._manifest("CROSS_QUOTES_SOURCE", {
        "source": "wikisource-pt", "license": "public domain works; transcription CC-BY-SA-4.0", "role": "targeted_holdout",
        "attribution": "Wikisource contributors, https://pt.wikisource.org; each item names its revision",
        "selection": {"rule": RULE + " cross", "search": list(_CROSS), "seed": SEED, "target": PER_SOURCE,
                      "per_work": PER_WORK, "paragraphs_around": AROUND, "max_words": MAX_WORDS, **summary},
        "items": manifest})
    return {"news": from_news, "wikisource": summary}


def build_cross2() -> dict:
    used = USED_NEWS + (MIXED, CROSS_NEWS, "evals/v027/NEWS_FIFTEENTH_MANIFEST.json")
    return first.build_news("search: " + " | ".join(_CROSS), PER_SOURCE, last._path("cross-quotes-2"), "xo",
                            "CROSS_QUOTES_NEWS_2", "targeted_holdout", used, _search(news.call, _CROSS), _form("cross"),
                            rule=RULE)


THIRD = USED_NEWS + (MIXED, CROSS_NEWS, "evals/v027/CROSS_QUOTES_NEWS_2_MANIFEST.json",
                     "evals/v027/NEWS_FIFTEENTH_MANIFEST.json")


def build_nested() -> dict:
    return first.build_news("search: " + " | ".join(_NESTED), PER_SOURCE, last._path("nested-quotes"), "nq", "NESTED_QUOTES",
                            "targeted_holdout", THIRD, _search(news.call, _NESTED), _form("nested"), rule=RULE)


def build_mixed2() -> dict:
    return first.build_news("search: " + " | ".join(_MIXED), 60, last._path("mixed-quotes-2"), "mr", "MIXED_QUOTES_2",
                            "targeted_holdout", THIRD + ("evals/v027/NESTED_QUOTES_MANIFEST.json",),
                            _search(news.call, _MIXED), _form("mixed"), after=first._items(MIXED)[-1]["pageid"], rule=RULE)


def build_news2() -> dict:
    start = first._items("evals/v027/NEWS_FIFTEENTH_MANIFEST.json")[-1]["pageid"]
    return first.build_news(out=last._path("news-sixteenth"), prefix="n16", name="NEWS_SIXTEENTH", after=start, rule=RULE,
                            used_paths=THIRD + ("evals/v027/NESTED_QUOTES_MANIFEST.json",
                                                "evals/v027/MIXED_QUOTES_2_MANIFEST.json"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("corpus", choices=("news", "science", "mixed", "cross", "cross2", "science2", "nested", "mixed2",
                                       "news2"))
    args = ap.parse_args()
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    first.MANIFESTS = last.MANIFESTS = older.MANIFESTS = MANIFESTS
    print(args.corpus, json.dumps({"news": build_news, "science": build_science, "mixed": build_mixed,
                                   "cross": build_cross, "cross2": build_cross2,
                                   "science2": build_science2, "nested": build_nested, "mixed2": build_mixed2,
                                   "news2": build_news2}[args.corpus]()), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
