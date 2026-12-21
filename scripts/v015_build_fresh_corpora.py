#!/usr/bin/env python3
"""Fresh conference corpora for the v0.15 round (F1, F4): text no measure of this project has read.

The 0.13 diagnosis change (I-18) and every ``compare`` change since were checked on the news and literary corpora,
so those are development now. A conference set must be new and fixed before anyone reads it. Selection, written
here and committed before the first text is fetched, reuses the 0.13 builders unchanged:

* ``news-fresh``: the same Wikinotícias pool (``Categoria:Brasil``), shuffle (seed 7) and criteria as
  ``scripts/v013_build_news_corpus.py``; a page already in ``evals/v013/NEWS_MANIFEST.json`` is passed over; the
  first ``TARGET`` other kept pages form the corpus (ids ``nf-0001``...).
* ``science-2023``: the criteria of ``scripts/v013_build_science_corpus.py`` (Portuguese original, research article,
  CC BY on the page, a discussion or conclusion of at least 150 words) on the identifiers of the ``scl`` collection
  processed in 2023, shuffled with seed 11; an article whose pid or DOI is in ``evals/v013/SCIENCE_MANIFEST.json`` is
  passed over (ids ``sf-0001``...).

This is a fresh holdout chosen by a mechanical rule, not an independent one: the team picked the sources. Text goes
to ``~/.voznativa/<corpus>/items.jsonl``; the repository gets only manifests in ``evals/v015/`` (ids, revision or
pid, DOI, licence, sha256, counts; never text).

    python scripts/v015_build_fresh_corpora.py news
    python scripts/v015_build_fresh_corpora.py science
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
NEWS_OUT = Path("~/.voznativa/fire-trial-news-fresh/items.jsonl").expanduser()
SCIENCE_OUT = Path("~/.voznativa/fire-trial-science-2023/items.jsonl").expanduser()
SCIENCE_WINDOW = ("2023-01-01", "2023-12-31")
MANIFESTS = ROOT / "evals" / "v015"


def _write(out: Path, items: list[dict]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")


def build_news() -> dict:
    used = {i["pageid"] for i in json.loads((ROOT / "evals/v013/NEWS_MANIFEST.json").read_text(encoding="utf-8"))["items"]}
    pool = news.members("Categoria:Brasil")
    random.Random(news.SEED).shuffle(pool)
    kept, skipped = [], {"portugal": 0, "other_terms": 0, "short": 0, "used_in_v013": 0}
    for start in range(0, len(pool), 20):
        batch = [p for p in pool[start:start + 20] if p not in used]
        skipped["used_in_v013"] += len(pool[start:start + 20]) - len(batch)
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
        it["id"] = f"nf-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pageid": page["pageid"], "revid": rev["revid"], "timestamp": rev["timestamp"],
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(NEWS_OUT, items)
    summary = {"pool": len(pool), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / "NEWS_FRESH_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "wikinoticias", "license": "CC-BY-4.0", "role": "fresh_holdout",
        "attribution": "Wikinotícias contributors, https://pt.wikinews.org (CC BY 4.0); each item names its revision",
        "selection": {"rule": "scripts/v015_build_fresh_corpora.py news", "category": "Categoria:Brasil",
                      "seed": news.SEED, "target": TARGET, "min_words": news.MIN_WORDS, "max_words": news.MAX_WORDS,
                      "excluded": "pages in evals/v013/NEWS_MANIFEST.json", **summary},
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
    old = json.loads((ROOT / "evals/v013/SCIENCE_MANIFEST.json").read_text(encoding="utf-8"))["items"]
    used_pid, used_doi = {i["pid"] for i in old}, {(i.get("doi") or "").lower() for i in old} - {""}
    codes = _science_pool()
    random.Random(science.SEED).shuffle(codes)
    cache = SCIENCE_OUT.with_name("decisions.jsonl")
    decided = {}
    if cache.exists():
        decided = {d["code"]: d for d in map(json.loads, cache.read_text(encoding="utf-8").splitlines())}
    kept = []
    skipped = {"not_pt_original": 0, "not_research": 0, "no_pt_text": 0, "license": 0, "short": 0,
               "page_unavailable": 0, "used_in_v013": 0}
    for code in codes:
        if code in used_pid:
            skipped["used_in_v013"] += 1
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
            skipped["used_in_v013"] += 1
            continue
        kept.append((code, d["doi"], d["url"], d["version"], d["text"]))
        print(f"{len(kept)}/{TARGET} {code}", file=sys.stderr)
        if len(kept) == TARGET:
            break
    items, manifest = [], []
    for n, (code, doi, final, version, text) in enumerate(kept, 1):
        it = item("scielo", "academic", "discussão de artigo científico", text, "cc_by", final, code)
        it["id"] = f"sf-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": code, "doi": doi, "license": f"CC-BY-{version}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(SCIENCE_OUT, items)
    summary = {"pool": len(codes), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / "SCIENCE_2023_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)",
        "role": "fresh_holdout",
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"rule": "scripts/v015_build_fresh_corpora.py science", "collection": "scl",
                      "window": list(SCIENCE_WINDOW), "seed": science.SEED, "target": TARGET,
                      "min_words": science.MIN_WORDS, "max_words": science.MAX_WORDS,
                      "excluded": "pid or DOI in evals/v013/SCIENCE_MANIFEST.json", **summary},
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
