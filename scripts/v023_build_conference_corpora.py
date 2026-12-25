#!/usr/bin/env python3
"""Tenth conference set for the v0.23 round (T1): text no measure of this project has read.

The v0.22 ninth set was read in that round and is development now. The last two conferences had no case of the rules
they conferred, so this set adds two strata where the cases are likely. Selection, fixed before reading any text:

* ``news-tenth``: the Wikinotícias pool (``Categoria:Brasil``), shuffle (seed 7) and criteria of
  ``scripts/v013_build_news_corpus.py``, first 120 kept pages after the pages of every earlier news manifest
  (ids ``n10-0001``...).
* ``science-2015``: the criteria of ``scripts/v013_build_science_corpus.py`` on the identifiers of the ``scl``
  collection processed in 2015, shuffled with seed 11, minus every pid or DOI of an earlier science manifest
  (ids ``s10-0001``...).
* ``football``: the same news criteria on ``Categoria:Futebol``, first 60 kept pages, minus every earlier news
  manifest and ``news-tenth`` (ids ``fb-0001``...). Scores are likely there; no page is chosen for having one.
* ``species``: articles of five zoology, veterinary and agriculture journals whose metadata (title, abstract,
  keywords) has a genus followed by the same word in lower case ("Gallus gallus"). Metadata pages of 20 in an order
  shuffled with seed 11; the article criteria of ``science-2015`` apply, the 2015 window is left out, and the cut text
  must have the pattern too. First 20 kept, or what 150 metadata pages give (ids ``sp-0001``...).

The last two are chosen for the cases, so they say whether a rule works, never how often the case occurs.
It stays a set chosen by the developer, not an independent holdout. Text goes to
``~/.voznativa/<corpus>/items.jsonl``; the repository gets only manifests in ``evals/v023/`` (never text).

    python scripts/v023_build_conference_corpora.py news football
    python scripts/v023_build_conference_corpora.py science species
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import v013_build_news_corpus as news
import v013_build_science_corpus as science
from v0105_build_corpus import item

TARGET = 120
NEWS_OUT = Path("~/.voznativa/fire-trial-news-tenth/items.jsonl").expanduser()
SCIENCE_OUT = Path("~/.voznativa/fire-trial-science-2015/items.jsonl").expanduser()
FOOTBALL_OUT = Path("~/.voznativa/fire-trial-football/items.jsonl").expanduser()
SPECIES_OUT = Path("~/.voznativa/fire-trial-species/items.jsonl").expanduser()
FOOTBALL_TARGET = 60
SPECIES_TARGET = 20
SPECIES_PAGES = 150   # of 20 articles
# Iheringia (Zoologia), Ciência Animal Brasileira, Arquivos do Instituto Biológico, Biota Neotropica, Arquivo
# Brasileiro de Medicina Veterinária e Zootecnia; the licence is read on each article page, as for science
SPECIES_JOURNALS = ("0073-4721", "1809-6891", "1808-1657", "1676-0603", "0102-0935")
_REPEATED_NAME = re.compile(r"\b([A-Z][a-z]{3,})\s+(?=([a-z]{4,})\b)")
SCIENCE_WINDOW = ("2015-01-01", "2015-12-31")
MANIFESTS = ROOT / "evals" / "v023"
USED_NEWS = ("evals/v013/NEWS_MANIFEST.json", "evals/v015/NEWS_FRESH_MANIFEST.json",
             "evals/v016/NEWS_THIRD_MANIFEST.json", "evals/v017/NEWS_FOURTH_MANIFEST.json",
             "evals/v018/NEWS_FIFTH_MANIFEST.json", "evals/v019/NEWS_SIXTH_MANIFEST.json",
             "evals/v020/NEWS_SEVENTH_MANIFEST.json", "evals/v021/NEWS_EIGHTH_MANIFEST.json",
             "evals/v022/NEWS_NINTH_MANIFEST.json")
USED_SCIENCE = ("evals/v013/SCIENCE_MANIFEST.json", "evals/v015/SCIENCE_2023_MANIFEST.json",
                "evals/v016/SCIENCE_2022_MANIFEST.json", "evals/v017/SCIENCE_2021_MANIFEST.json",
                "evals/v018/SCIENCE_2020_MANIFEST.json", "evals/v019/SCIENCE_2019_MANIFEST.json",
                "evals/v020/SCIENCE_2018_MANIFEST.json", "evals/v021/SCIENCE_2017_MANIFEST.json",
                "evals/v022/SCIENCE_2016_MANIFEST.json")


def _items(path: str) -> list[dict]:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))["items"]


def _write(out: Path, items: list[dict]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")


def build_news(category="Categoria:Brasil", target=TARGET, out=NEWS_OUT, prefix="n10", name="NEWS_TENTH",
               role="fresh_holdout", used_paths=USED_NEWS) -> dict:
    used = {i["pageid"] for path in used_paths for i in _items(path)}
    pool = news.members(category)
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
            if any(t == term or t.startswith(term) for t in templates for term in news.OTHER_TERMS):
                skipped["other_terms"] += 1
                continue
            text = news.cut(news.extract(page["pageid"]))
            if len(text.split()) < news.MIN_WORDS:
                skipped["short"] += 1
            else:
                kept.append((page, page["revisions"][0], text))
            if len(kept) == target:
                break
        if len(kept) == target:
            break
    items, manifest = [], []
    for n, (page, rev, text) in enumerate(kept, 1):
        it = item("wikinoticias", "journalism", "notícia", text, "cc_by",
                  f"https://pt.wikinews.org/w/index.php?oldid={rev['revid']}", page["title"])
        it["id"] = f"{prefix}-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pageid": page["pageid"], "revid": rev["revid"], "timestamp": rev["timestamp"],
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(out, items)
    summary = {"pool": len(pool), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / f"{name}_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "wikinoticias", "license": "CC-BY-4.0", "role": role,
        "attribution": "Wikinotícias contributors, https://pt.wikinews.org (CC BY 4.0); each item names its revision",
        "selection": {"rule": "scripts/v023_build_conference_corpora.py", "category": category,
                      "seed": news.SEED, "target": target, "min_words": news.MIN_WORDS, "max_words": news.MAX_WORDS,
                      "excluded": "pages in " + ", ".join(used_paths), **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def build_football() -> dict:
    return build_news("Categoria:Futebol", FOOTBALL_TARGET, FOOTBALL_OUT, "fb", "FOOTBALL", "targeted_holdout",
                      USED_NEWS + ("evals/v023/NEWS_TENTH_MANIFEST.json",))


def _science_pool(out: Path = SCIENCE_OUT, window=SCIENCE_WINDOW) -> list[str]:
    saved = out.with_name("pool.json")
    if saved.exists():
        return json.loads(saved.read_text(encoding="utf-8"))
    codes, offset = [], 0
    while True:
        query = urllib.parse.urlencode({"collection": "scl", "from": window[0], "until": window[1],
                                        "limit": 1000, "offset": offset})
        data = science.get(science.META + "identifiers/?" + query)
        codes += [o["code"] for o in data["objects"]]
        offset += 1000
        if offset >= data["meta"]["total"]:
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_text(json.dumps(codes), encoding="utf-8")
            return codes


def build_science(out: Path = SCIENCE_OUT, window=SCIENCE_WINDOW, prefix="s10", name="SCIENCE_2015", used_paths=USED_SCIENCE,
                  rule="scripts/v023_build_conference_corpora.py science") -> dict:
    old = [i for path in used_paths for i in _items(path)]
    used_pid, used_doi = {i["pid"] for i in old}, {(i.get("doi") or "").lower() for i in old} - {""}
    codes = _science_pool(out, window)
    random.Random(science.SEED).shuffle(codes)
    cache = out.with_name("decisions.jsonl")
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
        it["id"] = f"{prefix}-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": code, "doi": doi, "license": f"CC-BY-{version}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(out, items)
    summary = {"pool": len(codes), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / f"{name}_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)",
        "role": "fresh_holdout",
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"rule": rule, "collection": "scl",
                      "window": list(window), "seed": science.SEED, "target": TARGET,
                      "min_words": science.MIN_WORDS, "max_words": science.MAX_WORDS,
                      "excluded": "pid or DOI in " + ", ".join(used_paths), **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def repeated_name(text: str) -> bool:
    return any(m.group(1).lower() == m.group(2) for m in _REPEATED_NAME.finditer(text))


def _metadata_text(article: dict) -> str:
    values = [x.get("_", "") for x in article.get("v12", [])] + [x.get("a", "") for x in article.get("v83", [])]
    return science.plain(" . ".join(values + [x.get("k", "") for x in article.get("v85", [])]))


def _articles(issn: str, limit: int, offset: int) -> dict:
    return science.get(science.META.replace("/article/", "/articles/") + "?" + urllib.parse.urlencode(
        {"collection": "scl", "issn": issn, "limit": limit, "offset": offset, "body": "false"}))


def build_species() -> dict:
    old = [i for path in USED_SCIENCE for i in _items(path)]
    used_pid, used_doi = {i["pid"] for i in old}, {(i.get("doi") or "").lower() for i in old} - {""}
    pages = [(issn, offset) for issn in SPECIES_JOURNALS
             for offset in range(0, _articles(issn, 1, 0)["meta"]["total"], 20)]
    random.Random(science.SEED).shuffle(pages)
    kept, read = [], 0
    skipped = {"no_repeated_name": 0, "used_before": 0, "window_2015": 0, "text_without_the_name": 0,
               "not_pt_original": 0, "not_research": 0, "no_pt_text": 0, "license": 0, "short": 0, "page_unavailable": 0}
    for issn, offset in pages[:SPECIES_PAGES]:
        for o in _articles(issn, 20, offset)["objects"]:
            read += 1
            if not repeated_name(_metadata_text(o["article"])):
                skipped["no_repeated_name"] += 1
            elif o["code"] in used_pid:
                skipped["used_before"] += 1
            elif str(o.get("processing_date"))[:4] == "2015":
                skipped["window_2015"] += 1
            else:
                d = science.decide(o["code"])
                if d["skip"]:
                    skipped[d["skip"]] += 1
                elif (d.get("doi") or "").lower() in used_doi:
                    skipped["used_before"] += 1
                elif not repeated_name(d["text"]):
                    skipped["text_without_the_name"] += 1
                else:
                    kept.append(d)
                    print(f"{len(kept)}/{SPECIES_TARGET} {o['code']}", file=sys.stderr, flush=True)
        if len(kept) >= SPECIES_TARGET:
            break
    items, manifest = [], []
    for n, d in enumerate(kept[:SPECIES_TARGET], 1):
        it = item("scielo", "academic", "discussão de artigo científico", d["text"], "cc_by", d["url"], d["code"])
        it["id"] = f"sp-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": d["code"], "doi": d["doi"], "license": f"CC-BY-{d['version']}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(SPECIES_OUT, items)
    summary = {"metadata_read": read, "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / "SPECIES_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)",
        "role": "targeted_holdout",
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"rule": "scripts/v023_build_conference_corpora.py species", "journals": list(SPECIES_JOURNALS),
                      "seed": science.SEED, "target": SPECIES_TARGET, "max_metadata_pages": SPECIES_PAGES,
                      "excluded": "pid or DOI in " + ", ".join(USED_SCIENCE) + "; processed in 2015", **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


BUILDERS = {"news": build_news, "football": build_football, "science": build_science, "species": build_species}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("corpora", nargs="+", choices=tuple(BUILDERS))
    args = ap.parse_args()
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    for name in args.corpora:
        print(name, json.dumps(BUILDERS[name]()), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
