#!/usr/bin/env python3
"""Ninth conference set for the v0.22 round (P1): text no measure of this project has read.

The v0.21 eighth set (``news-eighth``, ``science-2017``) was read in that round and is development now. Selection,
written here and committed before the first text is fetched, reuses the 0.13 builders unchanged:

* ``news-ninth``: the Wikinotícias pool (``Categoria:Brasil``), shuffle (seed 7) and criteria of
  ``scripts/v013_build_news_corpus.py``; a page in ``evals/v013/NEWS_MANIFEST.json``,
  ``evals/v015/NEWS_FRESH_MANIFEST.json``, ``evals/v016/NEWS_THIRD_MANIFEST.json``,
  ``evals/v017/NEWS_FOURTH_MANIFEST.json``, ``evals/v018/NEWS_FIFTH_MANIFEST.json``,
  ``evals/v019/NEWS_SIXTH_MANIFEST.json``, ``evals/v020/NEWS_SEVENTH_MANIFEST.json`` or
  ``evals/v021/NEWS_EIGHTH_MANIFEST.json`` is passed
  over; the first ``TARGET`` other kept pages form the corpus
  (ids ``n9-0001``...).
* ``science-2016``: the criteria of ``scripts/v013_build_science_corpus.py`` on the identifiers of the ``scl``
  collection processed in 2016, shuffled with seed 11; an article whose pid or DOI is in the 0.13, 0.15, 0.16, 0.17,
  0.18, 0.19, 0.20 or 0.21 science manifest is passed over (ids ``s9-0001``...).

A fresh holdout chosen by a mechanical rule, not an independent one: the team picked the sources. Text goes to
``~/.voznativa/<corpus>/items.jsonl``; the repository gets only manifests in ``evals/v022/`` (never text).

    python scripts/v022_build_conference_corpora.py news
    python scripts/v022_build_conference_corpora.py science
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import v013_build_news_corpus as news  # noqa: E402
import v013_build_science_corpus as science  # noqa: E402
from v0105_build_corpus import item  # noqa: E402

TARGET = 120
NEWS_OUT = Path("~/.voznativa/fire-trial-news-ninth/items.jsonl").expanduser()
SCIENCE_OUT = Path("~/.voznativa/fire-trial-science-2016/items.jsonl").expanduser()
SCIENCE_WINDOW = ("2016-01-01", "2016-12-31")
MANIFESTS = ROOT / "evals" / "v022"
USED_NEWS = ("evals/v013/NEWS_MANIFEST.json", "evals/v015/NEWS_FRESH_MANIFEST.json",
             "evals/v016/NEWS_THIRD_MANIFEST.json", "evals/v017/NEWS_FOURTH_MANIFEST.json",
             "evals/v018/NEWS_FIFTH_MANIFEST.json", "evals/v019/NEWS_SIXTH_MANIFEST.json",
             "evals/v020/NEWS_SEVENTH_MANIFEST.json", "evals/v021/NEWS_EIGHTH_MANIFEST.json")
USED_SCIENCE = ("evals/v013/SCIENCE_MANIFEST.json", "evals/v015/SCIENCE_2023_MANIFEST.json",
                "evals/v016/SCIENCE_2022_MANIFEST.json", "evals/v017/SCIENCE_2021_MANIFEST.json",
                "evals/v018/SCIENCE_2020_MANIFEST.json", "evals/v019/SCIENCE_2019_MANIFEST.json",
                "evals/v020/SCIENCE_2018_MANIFEST.json", "evals/v021/SCIENCE_2017_MANIFEST.json")


def _items(path: str) -> list[dict]:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))["items"]


def _write(out: Path, items: list[dict]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")


def build_news() -> dict:
    used = {i["pageid"] for path in USED_NEWS for i in _items(path)}
    pool = news.members("Categoria:Brasil")
    random.Random(news.SEED).shuffle(pool)
    kept, skipped = [], {"portugal": 0, "other_terms": 0, "short": 0, "used_before": 0}
    for start in range(0, len(pool), 20):
        batch = [p for p in pool[start:start + 20] if p not in used]
        skipped["used_before"] += len(pool[start:start + 20]) - len(batch)
        if not batch:
            continue
        for page in news.details(batch):
            cats = {c["title"] for c in page.get("categories", [])}
            templates = [t["title"].split(":", 1)[-1].lower() for t in page.get("templates", [])]
            if "Categoria:Portugal" in cats:
                skipped["portugal"] += 1
                continue
            if any(name == term or name.startswith(term) for name in templates for term in news.OTHER_TERMS):
                skipped["other_terms"] += 1
                continue
            text = news.cut(news.extract(page["pageid"]))
            if len(text.split()) < news.MIN_WORDS:
                skipped["short"] += 1
            else:
                kept.append((page, page["revisions"][0], text))
            if len(kept) == TARGET:
                break
        if len(kept) == TARGET:
            break
    items, manifest = [], []
    for n, (page, rev, text) in enumerate(kept, 1):
        it = item("wikinoticias", "journalism", "notícia", text, "cc_by",
                  f"https://pt.wikinews.org/w/index.php?oldid={rev['revid']}", page["title"])
        it["id"] = f"n9-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pageid": page["pageid"], "revid": rev["revid"], "timestamp": rev["timestamp"],
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(NEWS_OUT, items)
    summary = {"pool": len(pool), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / "NEWS_NINTH_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "wikinoticias", "license": "CC-BY-4.0", "role": "fresh_holdout",
        "attribution": "Wikinotícias contributors, https://pt.wikinews.org (CC BY 4.0); each item names its revision",
        "selection": {"rule": "scripts/v022_build_conference_corpora.py news", "category": "Categoria:Brasil",
                      "seed": news.SEED, "target": TARGET, "min_words": news.MIN_WORDS, "max_words": news.MAX_WORDS,
                      "excluded": "pages in " + ", ".join(USED_NEWS), **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def _science_pool() -> list[str]:
    saved = SCIENCE_OUT.with_name("pool.json")
    if saved.exists():
        return json.loads(saved.read_text(encoding="utf-8"))
    codes, offset = [], 0
    while True:
        query = urllib.parse.urlencode({"collection": "scl", "from": SCIENCE_WINDOW[0], "until": SCIENCE_WINDOW[1],
                                        "limit": 1000, "offset": offset})
        data = science.get(science.META + "identifiers/?" + query)
        codes += [o["code"] for o in data["objects"]]
        offset += 1000
        if offset >= data["meta"]["total"]:
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_text(json.dumps(codes), encoding="utf-8")
            return codes


def build_science() -> dict:
    old = [i for path in USED_SCIENCE for i in _items(path)]
    used_pid, used_doi = {i["pid"] for i in old}, {(i.get("doi") or "").lower() for i in old} - {""}
    codes = _science_pool()
    random.Random(science.SEED).shuffle(codes)
    cache = SCIENCE_OUT.with_name("decisions.jsonl")
    decided = {}
    if cache.exists():
        decided = {d["code"]: d for d in map(json.loads, cache.read_text(encoding="utf-8").splitlines())}
    kept = []
    skipped = {"not_pt_original": 0, "not_research": 0, "no_pt_text": 0, "license": 0, "short": 0,
               "page_unavailable": 0, "used_before": 0}
    for code in codes:
        if code in used_pid:
            skipped["used_before"] += 1
            continue
        if code not in decided:
            decided[code] = science.decide(code)
            with cache.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(decided[code], ensure_ascii=False) + "\n")
        d = decided[code]
        if d["skip"]:
            skipped[d["skip"]] += 1
            continue
        if (d.get("doi") or "").lower() in used_doi:
            skipped["used_before"] += 1
            continue
        kept.append((code, d["doi"], d["url"], d["version"], d["text"]))
        print(f"{len(kept)}/{TARGET} {code}", file=sys.stderr)
        if len(kept) == TARGET:
            break
    items, manifest = [], []
    for n, (code, doi, final, version, text) in enumerate(kept, 1):
        it = item("scielo", "academic", "discussão de artigo científico", text, "cc_by", final, code)
        it["id"] = f"s9-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": code, "doi": doi, "license": f"CC-BY-{version}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(SCIENCE_OUT, items)
    summary = {"pool": len(codes), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / "SCIENCE_2016_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)",
        "role": "fresh_holdout",
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"rule": "scripts/v022_build_conference_corpora.py science", "collection": "scl",
                      "window": list(SCIENCE_WINDOW), "seed": science.SEED, "target": TARGET,
                      "min_words": science.MIN_WORDS, "max_words": science.MAX_WORDS,
                      "excluded": "pid or DOI in " + ", ".join(USED_SCIENCE), **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("corpus", choices=("news", "science"))
    args = ap.parse_args()
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    print(json.dumps(build_news() if args.corpus == "news" else build_science()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
