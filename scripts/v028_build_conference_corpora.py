#!/usr/bin/env python3
"""Fifteenth conference set for the v0.28 round (T1): text no measure of this project has read.

The pages come from the dumps Wikimedia publishes for bulk use (``DUMPS``, 1 December 2026, checked by hash), read by a
script that prints only counts. Selection, fixed before reading any text:

* ``cross-news``: every Wikinotícias page of the dump, in no earlier manifest, whose source holds a quotation that opens in
  a paragraph and closes in a later one (``broken`` of ``scripts/experiments/v027_quotes.py``), with the criteria of the
  walk of ``scripts/v024_build_conference_corpora.py`` and the form in the cut text. All of them (ids ``xp-0001``...).
* ``cross-source``: 100 passages of Wikisource with the same form, no more than ``PER_WORK`` of one work; the passage is the
  quotation and ``AROUND`` paragraphs on each side, as in v0.27 (ids ``xw-0001``...).
* ``news-seventeenth``: the next 120 pages of the news walk, after the last one of ``news-sixteenth`` (ids ``n17-0001``...).
* ``source-random``: the first ``AROUND_WORDS`` words of 120 pages of Wikisource drawn without looking at the form, one of
  each work (ids ``sr-0001``...). It says how often the rule joins what it should not where the form is not searched for.
* ``cross-voices`` (``docs/releases/v0.28/PLAN_3.md``): passages with the same form from Global Voices em Português (CC BY
  3.0), all its articles read through the public API with the delay its robots.txt asks for; one passage an article, cut as
  in ``cross-source``; the first 100 of the shuffled pool (ids ``xg-0001``...).

The directed sets are chosen by form, so they say whether a rule works, never how often the case occurs. They stay sets chosen
by the developer, not an independent holdout. Text goes to ``~/.voznativa/fire-trial-<corpus>/items.jsonl``; the
repository gets only manifests in ``evals/v028/``. Wikisource hosts public domain works; its transcriptions are CC BY-SA.

    python scripts/v028_build_conference_corpora.py cross-news|cross-source|cross-voices|news|random
"""
from __future__ import annotations

import argparse
import bz2
import hashlib
import html
import json
import random
import re
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))

import v024_build_conference_corpora as first
import v025_build_conference_corpora as last
import v027_build_conference_corpora as v027
from v0105_build_corpus import item
from v027_quotes import broken

news, wikisource = v027.news, v027.wikisource
news.AGENT = wikisource.AGENT                                                 # the generic client name
RULE = "scripts/v028_build_conference_corpora.py"
MANIFESTS = ROOT / "evals" / "v028"
DUMPS = {"ptwikinews": "077807f997b0f15666c004a83dabdbea43267457", "ptwikisource": "f0c03305246abff7581172052b4573396919928d"}
DUMP_DIR = Path("~/.voznativa/dumps-20261201").expanduser()
USED_NEWS = v027.THIRD + ("evals/v027/NESTED_QUOTES_MANIFEST.json", "evals/v027/MIXED_QUOTES_2_MANIFEST.json",
                          "evals/v027/NEWS_SIXTEENTH_MANIFEST.json")
USED_SOURCE = ("evals/v020/HISTORY_MANIFEST.json", "evals/v027/CROSS_QUOTES_SOURCE_MANIFEST.json")
SEED, PASSAGES, PER_WORK, RANDOM, MIN_WORDS, AROUND_WORDS = 7, 100, 2, 120, 80, 600


def _plain(source: str) -> str:
    """The page source without most of its markup: enough to look for the form, never kept."""
    for _ in range(4):
        source = re.sub(r"\{\{[^{}]*\}\}", "", source)
    source = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", source, flags=re.S)
    source = re.sub(r"<[^>]+>", "", source)
    source = re.sub(r"\[\[(?:Categoria|Ficheiro|Imagem|File|Image|Arquivo):[^\]]*(?:\[\[[^\]]*\]\][^\]]*)*\]\]", "", source,
                    flags=re.I)
    source = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", source)
    return "\n\n".join(p.strip() for p in re.sub(r"'{2,}", "", source).split("\n") if p.strip())


def _pages(wiki: str):
    """``(page id, title, source)`` of the articles of a dump."""
    path = DUMP_DIR / f"{wiki}-latest-pages-articles.xml.bz2"
    if hashlib.sha1(path.read_bytes()).hexdigest() != DUMPS[wiki]:
        raise SystemExit(f"{path} is not the dump this rule names")
    for _, page in ElementTree.iterparse(bz2.open(path)):
        if page.tag.endswith("}page"):
            get = page.find
            if get("{*}ns").text == "0" and get("{*}redirect") is None:
                yield int(get("{*}id").text), get("{*}title").text, get("{*}revision/{*}text").text or ""
            page.clear()


def _with_the_form(wiki: str) -> list[int]:
    return sorted(i for i, _, source in _pages(wiki) if len(source) > 300 and any(k == "cross" for k, _, _ in broken(_plain(source))))


def build_cross_news() -> dict:
    return first.build_news("dump: a quotation that crosses paragraphs", 10 ** 6, last._path("cross-news"), "xp", "CROSS_NEWS",
                            "targeted_holdout", USED_NEWS, _with_the_form("ptwikinews"), v027._form("cross"),
                            rule=RULE + " cross-news")


def build_news() -> dict:
    start = first._items("evals/v027/NEWS_SIXTEENTH_MANIFEST.json")[-1]["pageid"]
    return first.build_news(out=last._path("news-seventeenth"), prefix="n17", name="NEWS_SEVENTEENTH", after=start,
                            rule=RULE + " news", used_paths=USED_NEWS + ("evals/v028/CROSS_NEWS_MANIFEST.json",))


def _source(corpus: str, name: str, prefix: str, pool: list[int], target: int, per_work: int, passage, role: str) -> dict:
    random.Random(SEED).shuffle(pool)
    works, skipped, items, manifest, read = Counter(), Counter(), [], [], 0
    for pageid in pool:
        if len(items) == target:
            break
        read += 1
        page = wikisource.call(action="query", pageids=pageid, prop="extracts|revisions", explaintext=1,
                               rvprop="ids")["query"]["pages"][0]
        work = page.get("title", "").split("/")[0]
        if works[work] == per_work:
            skipped["work_full"] += 1
            continue
        text = passage(page.get("extract") or "")
        if not text:
            skipped["no_passage"] += 1
            continue
        works[work] += 1
        rev = page["revisions"][0]["revid"]
        it = item("wikisource", "literary", "texto histórico", text, "public_domain",
                  f"https://pt.wikisource.org/w/index.php?oldid={rev}", page["title"])
        it["id"] = f"{prefix}-{len(items) + 1:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pageid": pageid, "revid": rev, "title": page["title"], "words": it["words"],
                         "band": it["band"], "sha256": it["sha256"]})
        if read % 20 == 0:
            print(read, len(items), file=sys.stderr, flush=True)
    out = last._path(corpus)
    out.parent.mkdir(parents=True, exist_ok=True)
    first._write(out, items)
    summary = {"pool": len(pool), "read": read, "kept": len(items), "skipped": dict(skipped), "words": sum(m["words"] for m in manifest)}
    last._manifest(name, {
        "source": "wikisource-pt", "license": "public domain works; transcription CC-BY-SA-4.0", "role": role,
        "attribution": "Wikisource contributors, https://pt.wikisource.org; each item names its revision",
        "selection": {"rule": f"{RULE} {corpus}", "dump": DUMPS["ptwikisource"], "seed": SEED, "target": target,
                      "per_work": per_work, "excluded": "pages in " + ", ".join(USED_SOURCE), **summary},
        "items": manifest})
    return summary


def _used_source(*more: str) -> set[int]:
    return {i["pageid"] for path in USED_SOURCE + more for i in first._items(path) if "pageid" in i}


def build_cross_source() -> dict:
    used = _used_source()
    return _source("cross-source", "CROSS_SOURCE", "xw", [i for i in _with_the_form("ptwikisource") if i not in used], PASSAGES,
                   PER_WORK, v027._around, "targeted_holdout")


def _start(text: str) -> str | None:
    out, words = [], 0
    for paragraph in (p.strip() for p in text.split("\n") if p.strip()):
        out.append(paragraph)
        words += len(paragraph.split())
        if words >= AROUND_WORDS:
            break
    return "\n\n".join(out) if words >= MIN_WORDS else None


def build_random() -> dict:
    used = _used_source("evals/v028/CROSS_SOURCE_MANIFEST.json")
    pool = sorted(i for i, _, source in _pages("ptwikisource") if len(source) > 300 and i not in used)
    return _source("source-random", "SOURCE_RANDOM", "sr", pool, RANDOM, 1, _start, "fresh_holdout")


VOICES, DELAY = "https://pt.globalvoices.org/wp-json/wp/v2/posts", 10


def _articles() -> list[dict]:
    """Every article, one page of the API a file, so that a stopped walk goes on."""
    folder = last._path("cross-voices").parent / "articles"
    folder.mkdir(parents=True, exist_ok=True)
    out, page, pages = [], 1, 1
    while page <= pages:
        kept = folder / f"{page:03d}.json"
        if not kept.exists():
            query = f"?per_page=100&page={page}&orderby=id&order=asc&before=2026-12-01T00:00:00&_fields=id,date,link,title,content"
            request = urllib.request.Request(VOICES + query, headers={"User-Agent": wikisource.AGENT})
            with urllib.request.urlopen(request, timeout=120) as response:
                body = {"pages": int(response.headers["X-WP-TotalPages"]), "posts": json.load(response)}
            kept.with_suffix(".tmp").write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
            kept.with_suffix(".tmp").replace(kept)
            print(page, body["pages"], file=sys.stderr, flush=True)
            time.sleep(DELAY)
        body = json.loads(kept.read_text(encoding="utf-8"))
        pages, page = body["pages"], page + 1
        out += body["posts"]
    return out


def _paragraphs(source: str) -> str:
    """The prose of an article: its paragraphs, headings and list items, without captions, scripts and embedded frames."""
    source = re.sub(r"<(script|style|iframe|figure|figcaption|table)\b.*?</\1>|<!--.*?-->", "", source, flags=re.S | re.I)
    source = re.sub(r"<div[^>]*wp-caption.*?</div>", "", source, flags=re.S | re.I)
    source = re.sub(r"<br\s*/?>|</(?:p|h\d|li|blockquote|div)>", "\n\n", source, flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", "", source)).replace("\xa0", " ")
    return "\n\n".join(re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text) if p.strip())


def build_cross_voices() -> dict:
    pool = [(a["id"], a["link"], html.unescape(a["title"]["rendered"]), _paragraphs(a["content"]["rendered"])) for a in _articles()]
    found = [(*a[:3], passage) for a in pool if (passage := v027._around(a[3]))]
    random.Random(SEED).shuffle(found)
    items, manifest = [], []
    for post, link, title, text in found[:PASSAGES]:
        it = item("globalvoices-pt", "journalism", "notícia", text, "cc_by", link, title)
        it["id"] = f"xg-{len(items) + 1:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "post": post, "url": link, "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    out = last._path("cross-voices")
    first._write(out, items)
    summary = {"pool": len(pool), "with_the_form": len(found), "kept": len(items), "words": sum(m["words"] for m in manifest)}
    last._manifest("CROSS_VOICES", {
        "source": "globalvoices-pt", "license": "CC-BY-3.0", "role": "targeted_holdout",
        "attribution": "Global Voices em Português and its authors and translators, https://pt.globalvoices.org (CC BY 3.0); "
                       "each item names its page",
        "selection": {"rule": RULE + " cross-voices", "before": "2026-12-01", "seed": SEED, "target": PASSAGES, **summary},
        "items": manifest})
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    builders = {"cross-news": build_cross_news, "cross-source": build_cross_source, "cross-voices": build_cross_voices,
                "news": build_news, "random": build_random}
    ap.add_argument("corpus", choices=builders)
    args = ap.parse_args()
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    first.MANIFESTS = last.MANIFESTS = MANIFESTS
    print(args.corpus, json.dumps(builders[args.corpus]()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
