#!/usr/bin/env python3
"""Eleventh conference set for the v0.24 round (T1): text no measure of this project has read.

The v0.23 tenth set was read in that round and is development now. Selection, fixed before reading any text:

* ``news-eleventh``: the Wikinotícias pool (``Categoria:Brasil``), shuffle (seed 7) and criteria of
  ``scripts/v013_build_news_corpus.py``, first 120 kept pages after the pages of every earlier news manifest
  (ids ``n11-0001``...).
* ``science-2025``: the criteria of ``scripts/v013_build_science_corpus.py`` on the identifiers of the ``scl``
  collection processed in 2025, shuffled with seed 11, minus every pid or DOI of an earlier science manifest
  (ids ``s11-0001``...). The first window was 2014, one year before the last set: 139 articles decided, none kept,
  because those pages use an older markup without the discussion section this rule reads. No text of 2014 was read or
  stored; the window changed before any article of 2025 was fetched.
* ``crase-news``: Wikinotícias pages where "à" comes before a word in -ar, -er or -ir other than "mulher" and
  "partir", found by the form with the site search, sorted by page id and shuffled with seed 7; the news criteria
  apply and the cut text must have the form. First 40 kept, minus every earlier news manifest and ``news-eleventh``
  (ids ``cn-0001``...).
* ``crase-speech``: floor speeches of 2022 in the Câmara dos Deputados, the criteria of
  ``scripts/v022_build_speech_corpora.py`` on the people of the 56th legislature: for each person the first spoken,
  unrevised speech whose cut text has the same form. First 60 kept, at most 8 per state (ids ``cs-0001``...).

The last two are chosen by the form of the word, never by a list of words, so they also hold the words a rule does not
know. They say whether a rule works, never how often the case occurs. It stays a set chosen by the developer, not an
independent holdout. Text goes to ``~/.voznativa/<corpus>/items.jsonl``; the repository gets only manifests in
``evals/v024/`` (never text).

    python scripts/v024_build_conference_corpora.py news crase-news
    python scripts/v024_build_conference_corpora.py crase-speech
    python scripts/v024_build_conference_corpora.py science
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import urllib.parse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import v013_build_news_corpus as news
import v013_build_science_corpus as science
import v022_build_speech_corpora as speech
from v0105_build_corpus import item

news.AGENT = science.AGENT = "corpus-research-client/1.0"
TARGET = 120
NEWS_OUT = Path("~/.voznativa/fire-trial-news-eleventh/items.jsonl").expanduser()
SCIENCE_OUT = Path("~/.voznativa/fire-trial-science-2025/items.jsonl").expanduser()
CRASE_NEWS_OUT = Path("~/.voznativa/fire-trial-crase-news/items.jsonl").expanduser()
CRASE_SPEECH_OUT = Path("~/.voznativa/fire-trial-crase-speech/items.jsonl").expanduser()
CRASE_NEWS_TARGET, CRASE_SPEECH_TARGET, SPEECH_YEAR, LEGISLATURE = 40, 60, 2022, 56
# the form, not a list of words: "à" and a lower-case word in -ar, -er or -ir, without the two frequent known ones
_FORM = re.compile(r"\bà\s+(?!(?:mulher|partir)\b)[a-zà-ÿ]+(?:ar|er|ir)\b")
_SEARCH = "insource:/ à [a-zçãâáéêíóôú]+(ar|er|ir)[ ,.;:]/"
SCIENCE_WINDOW = ("2025-01-01", "2025-12-31")
MANIFESTS = ROOT / "evals" / "v024"
USED_NEWS = ("evals/v013/NEWS_MANIFEST.json", "evals/v015/NEWS_FRESH_MANIFEST.json",
             "evals/v016/NEWS_THIRD_MANIFEST.json", "evals/v017/NEWS_FOURTH_MANIFEST.json",
             "evals/v018/NEWS_FIFTH_MANIFEST.json", "evals/v019/NEWS_SIXTH_MANIFEST.json",
             "evals/v020/NEWS_SEVENTH_MANIFEST.json", "evals/v021/NEWS_EIGHTH_MANIFEST.json",
             "evals/v022/NEWS_NINTH_MANIFEST.json", "evals/v023/NEWS_TENTH_MANIFEST.json",
             "evals/v023/FOOTBALL_MANIFEST.json")
USED_SCIENCE = ("evals/v013/SCIENCE_MANIFEST.json", "evals/v015/SCIENCE_2023_MANIFEST.json",
                "evals/v016/SCIENCE_2022_MANIFEST.json", "evals/v017/SCIENCE_2021_MANIFEST.json",
                "evals/v018/SCIENCE_2020_MANIFEST.json", "evals/v019/SCIENCE_2019_MANIFEST.json",
                "evals/v020/SCIENCE_2018_MANIFEST.json", "evals/v021/SCIENCE_2017_MANIFEST.json",
                "evals/v022/SCIENCE_2016_MANIFEST.json", "evals/v023/SCIENCE_2015_MANIFEST.json",
                "evals/v023/SPECIES_MANIFEST.json")


def _items(path: str) -> list[dict]:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))["items"]


def _write(out: Path, items: list[dict]) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")


def build_news(category="Categoria:Brasil", target=TARGET, out=NEWS_OUT, prefix="n11", name="NEWS_ELEVENTH",
               role="fresh_holdout", used_paths=USED_NEWS, pool=None, form=None, after=None,
               rule="scripts/v024_build_conference_corpora.py") -> dict:
    """``after``: a page id; the walk starts at the page that follows it in the shuffled pool."""
    used = {i["pageid"] for path in used_paths for i in _items(path)}
    pool = news.members(category) if pool is None else pool
    random.Random(news.SEED).shuffle(pool)
    if after:
        pool = pool[pool.index(after) + 1:]
    kept, skipped = [], {"portugal": 0, "other_terms": 0, "short": 0, "used_before": 0,
                     **({"cut_text_without_the_form": 0} if form else {})}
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
            elif form and not form.search(text):
                skipped["cut_text_without_the_form"] += 1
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
        "selection": {"rule": rule, "category": category, **({"after_page": after} if after else {}),
                      "seed": news.SEED, "target": target, "min_words": news.MIN_WORDS, "max_words": news.MAX_WORDS,
                      "excluded": "pages in " + ", ".join(used_paths), **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def _pages_with_the_form() -> list[int]:
    ids, cont = [], {}
    while True:
        data = news.call(action="query", list="search", srsearch=_SEARCH, srnamespace=0, srlimit=500, srprop="", **cont)
        ids += [h["pageid"] for h in data["query"]["search"]]
        if "continue" not in data:
            return sorted(set(ids))
        cont = data["continue"]


def build_crase_news() -> dict:
    return build_news(f"site search {_SEARCH}", CRASE_NEWS_TARGET, CRASE_NEWS_OUT, "cn", "CRASE_NEWS",
                      "targeted_holdout", USED_NEWS + ("evals/v024/NEWS_ELEVENTH_MANIFEST.json",),
                      _pages_with_the_form(), _FORM)


def _speech_with_the_form(person: dict) -> dict | None:
    data = speech.get(f"{speech.API}deputados/{person['id']}/discursos?dataInicio={SPEECH_YEAR}-01-01"
                      f"&dataFim={SPEECH_YEAR}-12-31&itens=100&ordem=ASC&ordenarPor=dataHoraInicio")["dados"]
    if data is None:
        return {"error": True}
    for d in sorted(data, key=lambda x: x.get("dataHoraInicio") or ""):
        text = speech.spoken(d.get("transcricao") or "")
        if text and len(text.split()) >= speech.MIN_WORDS and _FORM.search(speech.cut(text)):
            return {"id": person["id"], "state": person["siglaUf"], "when": d["dataHoraInicio"],
                    "kind": d.get("tipoDiscurso"), "text": speech.cut(text)}
    return None


def build_crase_speech() -> dict:
    people = {}
    for p in speech.get(f"{speech.API}deputados?idLegislatura={LEGISLATURE}&itens=1000&ordem=ASC&ordenarPor=id")["dados"]:
        people.setdefault(p["id"], p)
    order = [people[i] for i in sorted(people)]
    random.Random(speech.SEED).shuffle(order)
    with ThreadPoolExecutor(3) as pool:                       # three at a time: gentle with a public service
        found = list(pool.map(_speech_with_the_form, order))
    kept, states, skipped = [], Counter(), Counter()
    for f in found:                                           # the order of the shuffle, whatever finished first
        if f is None or f.get("error"):
            skipped["unavailable" if f else "no_speech_with_the_form"] += 1
        elif states[f["state"]] >= speech.PER_STATE:
            skipped["state_full"] += 1
        elif len(kept) < CRASE_SPEECH_TARGET:
            states[f["state"]] += 1
            kept.append(f)
        else:
            skipped["target_reached"] += 1
    items, manifest = [], []
    for n, f in enumerate(kept, 1):
        it = item("camara-discursos", "speech", "fala transcrita", f["text"], "public_domain",
                  f"{speech.API}deputados/{f['id']}/discursos ({f['when']})", f["kind"])
        it["id"] = f"cs-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "speaker_id": f["id"], "when": f["when"], "elected_by": f["state"],
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(CRASE_SPEECH_OUT, items)
    summary = {"people": len(order), "kept": len(items), "skipped": dict(skipped), "states": len(states),
               "words": sum(i["words"] for i in items)}
    (MANIFESTS / "CRASE_SPEECH_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "camara-discursos", "license": "public domain, source cited",
        "role": "targeted_holdout",
        "attribution": "Câmara dos Deputados, Dados Abertos (https://dadosabertos.camara.leg.br)",
        "selection": {"rule": "scripts/v024_build_conference_corpora.py crase-speech", "year": SPEECH_YEAR,
                      "legislature": LEGISLATURE, "form": _FORM.pattern, "seed": speech.SEED,
                      "target": CRASE_SPEECH_TARGET, "per_state": speech.PER_STATE, "min_words": speech.MIN_WORDS,
                      "max_words": speech.MAX_WORDS, **summary},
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
        it["id"] = f"s11-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": code, "doi": doi, "license": f"CC-BY-{version}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    _write(SCIENCE_OUT, items)
    summary = {"pool": len(codes), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    (MANIFESTS / "SCIENCE_2025_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)",
        "role": "fresh_holdout",
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"rule": "scripts/v024_build_conference_corpora.py science", "collection": "scl",
                      "window": list(SCIENCE_WINDOW), "seed": science.SEED, "target": TARGET,
                      "min_words": science.MIN_WORDS, "max_words": science.MAX_WORDS,
                      "excluded": "pid or DOI in " + ", ".join(USED_SCIENCE), **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


BUILDERS = {"news": build_news, "crase-news": build_crase_news, "crase-speech": build_crase_speech,
            "science": build_science}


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
