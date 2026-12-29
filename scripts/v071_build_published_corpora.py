#!/usr/bin/env python3
"""Whole published texts for the v0.71 measure of false alarms: what ``diagnose`` says of texts that somebody already edited.

The earlier sets were passages chosen for a rule. These are whole texts, drawn without looking at them (seed 71):

* ``voices``: 300 articles of Global Voices em Português (CC BY 3.0), out of all of those published before December 2026, less
  the ones any earlier set used;
* ``science``: 90 SciELO Brasil articles (CC BY, checked on each page) processed in 2026, written in Portuguese; every paragraph
  of eight words or more, not only the discussion;
* ``speech``: floor speeches of the Câmara dos Deputados of 2025 and 2026, spoken and not revised, up to two a person;
* ``news``: the next Wikinotícias pages of the walk of ``scripts/v024_build_conference_corpora.py``, as many as are left (up to 480).

The script prints counts only: nobody reads a text before the plan that uses it is committed. Text goes to
``~/.voznativa/published-v071/<stratum>.jsonl``; the repository gets the manifests in ``evals/v071/``.

    python scripts/v071_build_published_corpora.py voices|science|speech|news [second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth]

``second`` draws the texts that follow those in the same shuffled lists, for the second conference: ``~/.voznativa/published-v071-second/`` and the
manifests ``evals/v071/<STRATUM>_SECOND_MANIFEST.json``. ``third`` goes on from there, for the measure of v0.76: ``~/.voznativa/published-v076/`` and ``evals/v076/``; ``fourth`` is its second reading
(``published-v076-second/``, ``evals/v076/<STRATUM>_SECOND_MANIFEST.json``), with no speeches: the third draw took the last of them.
``fifth`` is for the second reading of v0.79, if there has to be one (``published-v079/``, ``evals/v079/``), and
``sixth`` and ``seventh`` are the two readings of v0.91 (``published-v091/``, ``published-v091-second/``, ``evals/v091/``). ``eighth`` and ``ninth`` are the two of v0.93, of 180 scientific
articles each and nothing else (``published-v093/``, ``published-v093-second/``, ``evals/v093/``). ``tenth`` is for v0.95, 300 articles of Global Voices and nothing else (``published-v095/``, ``evals/v095/``),
and ``eleventh`` is its second reading, of 180 scientific articles (``published-v095-second/``). ``twelfth`` is for v0.98, 180 scientific
articles (``published-v098/``). ``thirteenth`` is for v0.100, 180 more (``published-v100/``).
"""
from __future__ import annotations

import html
import json
import random
import re
import sys
import urllib.error
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import v013_build_science_corpus as science
import v022_build_speech_corpora as speech
import v024_build_conference_corpora as first
import v024_build_second_conference as second
import v025_build_conference_corpora as last
import v028_build_conference_corpora as v028

HOME = Path("~/.voznativa").expanduser()
SEED, VOICES, ARTICLES, NEWS = 71, 300, 90, 480
# The word that asks for each draw, the folder of its texts, the folder of its manifests, and whether these are the second ones there
DRAWS = (("first", "published-v071", "v071", False), ("second", "published-v071-second", "v071", True), ("third", "published-v076", "v076", False), ("fourth", "published-v076-second", "v076", True),
         ("fifth", "published-v079", "v079", False), ("sixth", "published-v091", "v091", False), ("seventh", "published-v091-second", "v091", True),
         ("eighth", "published-v093", "v093", False), ("ninth", "published-v093-second", "v093", True), ("tenth", "published-v095", "v095", False),
         ("eleventh", "published-v095-second", "v095", True), ("twelfth", "published-v098", "v098", False),
         ("thirteenth", "published-v100", "v100", False))
ONLY = {"eighth": "SCIENCE", "ninth": "SCIENCE", "tenth": "VOICES", "eleventh": "SCIENCE", "twelfth": "SCIENCE", "thirteenth": "SCIENCE"}      # draws of one stratum
DRAW = next((n for n, (word, *_) in enumerate(DRAWS) if n and word in sys.argv[2:]), 0)
OUT, MANIFESTS = HOME / DRAWS[DRAW][1], ROOT / "evals" / DRAWS[DRAW][2]
NAME = "{}_SECOND_MANIFEST.json" if DRAWS[DRAW][3] else "{}_MANIFEST.json"
WORD = " " + DRAWS[DRAW][0] if DRAW else ""
BEFORE = [ROOT / "evals" / home / ("{}_SECOND_MANIFEST.json" if second else "{}_MANIFEST.json") for _, _, home, second in DRAWS[:DRAW]]          # what the draws before this one kept
HOLDS = [ONLY.get(word) for word, *_ in DRAWS[:DRAW]]
SCIENCE_WINDOW, SPEECH_YEARS, PER_PERSON, MIN_WORDS = ("2026-01-01", "2026-11-30"), (2025, 2026), 2, 150


def _save(stratum: str, rows: list[dict], source: str, licence: str, attribution: str, **selection) -> dict:
    """``rows``: id, text and what the manifest keeps of each text."""
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"{stratum}.jsonl").open("w", encoding="utf-8") as out:
        for r in rows:
            out.write(json.dumps({"stratum": stratum, **r}, ensure_ascii=False) + "\n")
    summary = {"kept": len(rows), "words": sum(len(r["text"].split()) for r in rows)}
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / NAME.format(stratum.upper())).write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": source, "license": licence, "role": "unread_until_the_plan", "attribution": attribution,
        "selection": {"rule": f"scripts/v071_build_published_corpora.py {stratum}" + WORD, "seed": SEED, **selection, **summary},
        "items": [{**{k: v for k, v in r.items() if k != "text"}, "words": len(r["text"].split())} for r in rows]},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return summary


def _first(stratum: str, key: str) -> set:
    """What the draws before this one kept."""
    return {i.get(key) for path, only in zip(BEFORE, HOLDS) if only in (None, stratum) for i in json.loads(Path(str(path).format(stratum)).read_text(encoding="utf-8"))["items"]}


def _used_links() -> set[str]:
    return {json.loads(line).get("url") for f in HOME.glob("fire-trial*/items.jsonl") for line in f.read_text(encoding="utf-8").splitlines()}


def build_voices() -> dict:
    used = _used_links() | _first("VOICES", "url")
    pool = [a for a in v028._articles() if a["link"] not in used]
    random.Random(SEED).shuffle(pool)
    rows = []
    for a in pool:
        text = v028._paragraphs(a["content"]["rendered"])
        if len(text.split()) >= MIN_WORDS:
            rows.append({"id": f"p{'vwxyzcdefghi'[DRAW]}-{len(rows) + 1:04d}", "url": a["link"], "title": html.unescape(a["title"]["rendered"]), "text": text})
        if len(rows) == VOICES:
            break
    return _save("voices", rows, "globalvoices-pt", "CC-BY-3.0", "Global Voices em Português and its authors and translators, https://pt.globalvoices.org (CC BY 3.0)", pool=len(pool))


def _whole(code: str) -> dict:
    out = {"code": code, "skip": None}
    meta = science.get(science.META + "?" + urllib.parse.urlencode({"collection": "scl", "code": code, "format": "json"}))
    if [x.get("_") for x in meta.get("article", {}).get("v40", [])][:1] != ["pt"]:
        return {**out, "skip": "not_pt_original"}
    url = (meta.get("fulltexts") or {}).get("html", {}).get("pt")
    if meta.get("document_type") != "research-article" or not url:
        return {**out, "skip": "not_research" if url else "no_pt_text"}
    try:
        page, final = science.get(url.replace("http://", "https://", 1), as_json=False)
    except urllib.error.HTTPError:
        return {**out, "skip": "page_unavailable"}
    licences = {m.groups() for m in science._LICENSE.finditer(page)}
    if len(licences) != 1 or next(iter(licences))[0] != "by":
        return {**out, "skip": "license"}
    text = "\n\n".join(p for p in second._body(page) if len(p.split()) >= 8)
    return {**out, "doi": meta.get("doi"), "url": final, "version": next(iter(licences))[1], "text": text, "skip": None if len(text.split()) >= 1000 else "short"}


def build_science() -> dict:
    science.AGENT = "corpus-research-client/1.0"
    science.WINDOW, science.OUT = SCIENCE_WINDOW, OUT / "science-pool" / "items.jsonl"      # pool() keeps its list there
    old = [i for path in (ROOT / "evals").glob("v*/*SCIENCE*_MANIFEST.json") if path.parent.name != MANIFESTS.name for i in json.loads(path.read_text(encoding="utf-8"))["items"]]
    used = _first("SCIENCE", "pid") | {i.get("pid") for i in old} | {(i.get("doi") or "").lower() for i in old} - {""}
    codes = [c for c in science.pool() if c not in used]
    random.Random(SEED).shuffle(codes)
    cache, decided, rows, skipped = science.OUT.with_name("decisions.jsonl"), {}, [], {}
    if cache.exists():
        decided = {d["code"]: d for d in map(json.loads, cache.read_text(encoding="utf-8").splitlines())}
    for code in codes:
        if code not in decided:
            decided[code] = _whole(code)
            with cache.open("a", encoding="utf-8") as out:
                out.write(json.dumps(decided[code], ensure_ascii=False) + "\n")
        d = decided[code]
        if d["skip"] or (d["doi"] or "").lower() in used:
            skipped[d["skip"] or "used"] = skipped.get(d["skip"] or "used", 0) + 1
            continue
        rows.append({"id": f"p{'stuabeqijklmn'[DRAW]}-{len(rows) + 1:04d}", "pid": code, "doi": d["doi"], "url": d["url"], "license": f"CC-BY-{d['version']}", "text": d["text"]})
        print(len(rows), file=sys.stderr, flush=True)
        if len(rows) == (180 if DRAW > 6 else ARTICLES):
            break
    return _save("science", rows, "scielo-brasil-cc-by", "CC-BY (version per item)", "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
                 window=list(SCIENCE_WINDOW), pool=len(codes), skipped=skipped)


def build_speech() -> dict:
    if DRAW > 2:
        raise SystemExit("the third draw took the speeches of everybody left in the list")
    people = {}
    for legislature in (57,):
        page = 1
        while data := speech.get(f"{speech.API}deputados?idLegislatura={legislature}&itens=1000&pagina={page}&ordem=ASC&ordenarPor=id")["dados"]:
            people.update({p["id"]: p for p in data})
            page += 1
            if len(data) < 1000:
                break
    order = sorted(people)
    random.Random(SEED).shuffle(order)
    rows = []
    for person in [order[:200], order[200:500], order[500:]][DRAW]:
        kept = 0
        for year in SPEECH_YEARS:
            url = f"{speech.API}deputados/{person}/discursos?dataInicio={year}-01-01&dataFim={year}-11-30&itens=30&ordem=ASC&ordenarPor=dataHoraInicio"
            for d in sorted(speech.get(url)["dados"] or [], key=lambda x: x.get("dataHoraInicio") or ""):
                text = speech.spoken(d.get("transcricao") or "")
                if text and len(text.split()) >= MIN_WORDS and kept < PER_PERSON * (1 + (year == SPEECH_YEARS[1])) / 2:
                    kept += 1
                    rows.append({"id": f"p{'fgh'[DRAW]}-{len(rows) + 1:04d}", "when": d["dataHoraInicio"], "text": text})
    return _save("speech", rows, "camara-dos-deputados", "public domain, naming the source", "Câmara dos Deputados, floor speeches, https://dadosabertos.camara.leg.br", years=list(SPEECH_YEARS), people=(200, "200 to 500 of the shuffled list", "from 500 on in the shuffled list")[DRAW])


def build_news() -> dict:
    used = []
    for path in sorted((ROOT / "evals").glob("v*/*_MANIFEST.json")):
        manifest = json.loads(path.read_text(encoding="utf-8"))
        items = manifest.get("items") or []
        if (path.parent.name not in {home for _, _, home, _ in DRAWS} or path in [Path(str(b).format("NEWS")) for b in BEFORE]) and manifest.get("source") == "wikinoticias" and items and all("pageid" in i for i in items):
            used.append(path.relative_to(ROOT).as_posix())
    start = first._items(str(BEFORE[-1]).format("NEWS") if DRAW else "evals/v054/NEWS_NINETEENTH_MANIFEST.json")[-1]["pageid"]
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    first.MANIFESTS = MANIFESTS
    return first.build_news(target=NEWS, out=OUT / "news.jsonl", prefix=f"n{20 + DRAW}", name="NEWS_SECOND" if DRAWS[DRAW][3] else "NEWS", after=start,
                            rule="scripts/v071_build_published_corpora.py news" + WORD, used_paths=tuple(used))


if __name__ == "__main__":
    print(json.dumps({"voices": build_voices, "science": build_science, "speech": build_speech, "news": build_news}[sys.argv[1]]()))
