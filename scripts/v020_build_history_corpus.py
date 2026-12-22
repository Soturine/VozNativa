#!/usr/bin/env python3
"""A historical stratum for the v0.20 round (C1): dated letters and speeches by Brazilian authors, from Wikisource.

Every corpus measured so far is news (Wikinotícias) or scientific prose (SciELO), plus one literary set. This
stratum adds two genres and older periods, for a fire trial of the diagnosis, the router and the planner on
historical text. The selection rule below was written and committed before any text was fetched:

* **Pool:** the pages of ``Categoria:Cartas`` and ``Categoria:Discursos`` on pt.wikisource.org (main namespace),
  in pageid order, shuffled with seed 13.
* **Kept:** a page with all of the following:
  - a year, from a category named with the year alone (``Categoria:1863``) or ``Categoria:Obras publicadas em
    <ano>``, between 1800 and 1980;
  - no category containing "Tradu" (translations);
  - an author category whose own parent categories name Brazil ("Brasil" or "brasileir");
  - 120 words or more in the plain text, which is cut at 600 words at a paragraph boundary.
* **Order:** pages are taken in shuffled order until ``TARGET`` are kept.

This is a fresh set chosen by the team, not an independent holdout. Text goes to
``~/.voznativa/fire-trial-history/items.jsonl`` (outside the checkout). The repository gets only the manifest in
``evals/v020/HISTORY_MANIFEST.json``: titles, ids, years and hashes, never text. Wikisource hosts public-domain
texts; its transcriptions are CC BY-SA, and each item names its revision.

    python scripts/v020_build_history_corpus.py
"""
from __future__ import annotations

import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from v0105_build_corpus import item  # noqa: E402

API = "https://pt.wikisource.org/w/api.php"
AGENT = "corpus-research-client/1.0 (offline evaluation; one request at a time)"
SEED = 13
TARGET = 120
MIN_WORDS = 120
MAX_WORDS = 600
YEARS = (1800, 1980)
POOL = ("Categoria:Cartas", "Categoria:Discursos")
OUT = Path("~/.voznativa/fire-trial-history/items.jsonl").expanduser()
MANIFEST = ROOT / "evals" / "v020" / "HISTORY_MANIFEST.json"
_YEAR = re.compile(r"^Categoria:(?:Obras publicadas em )?(\d{4})$")


def call(**params) -> dict:
    params.update(format="json", formatversion="2")
    request = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": AGENT})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = json.load(response)
            break
        except urllib.error.HTTPError as error:  # 429/503: wait as told (or back off), never hammer
            if error.code not in (429, 503) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 0) or 10 * 2 ** attempt)
    time.sleep(1)
    return data


def members(category: str, namespace: int = 0) -> list[dict]:
    out, cont = [], {}
    while True:
        data = call(action="query", list="categorymembers", cmtitle=category, cmnamespace=namespace, cmlimit=500,
                    **cont)
        out += data["query"]["categorymembers"]
        if "continue" not in data:
            return out
        cont = {"cmcontinue": data["continue"]["cmcontinue"], "continue": data["continue"]["continue"]}


def categories(title: str) -> list[str]:
    data = call(action="query", titles=title, prop="categories", cllimit="max")
    page = data["query"]["pages"][0]
    return [c["title"] for c in page.get("categories", [])]


def page_meta(pageid: int) -> dict:
    data = call(action="query", pageids=pageid, prop="categories|revisions", cllimit="max", rvprop="ids|timestamp")
    return data["query"]["pages"][0]


def extract(pageid: int) -> str:
    data = call(action="query", pageids=pageid, prop="extracts", explaintext=1)
    return data["query"]["pages"][0].get("extract") or ""


def cut(text: str) -> str:
    out, words = [], 0
    for para in (p.strip() for p in text.split("\n") if p.strip()):
        if para.startswith("=="):
            continue
        out.append(para)
        words += len(para.split())
        if words >= MAX_WORDS:
            break
    return "\n\n".join(out)


_BRAZILIAN: dict[str, bool] = {}


def brazilian(category: str) -> bool:
    if category not in _BRAZILIAN:
        parents = categories(category)
        _BRAZILIAN[category] = any(("Brasil" in p or "brasileir" in p.lower()) for p in parents)
    return _BRAZILIAN[category]


def main() -> int:
    pool = {}
    for cat in POOL:
        for m in members(cat):
            pool.setdefault(m["pageid"], (m["title"], cat))
    ids = sorted(pool)
    random.Random(SEED).shuffle(ids)
    kept, skipped = [], {"no_year": 0, "out_of_years": 0, "translation": 0, "not_brazilian": 0, "short": 0}
    for pid in ids:
        meta = page_meta(pid)
        cats = [c["title"] for c in meta.get("categories", [])]
        years = [int(m.group(1)) for c in cats for m in [_YEAR.match(c)] if m]
        if not years:
            skipped["no_year"] += 1
            continue
        year = min(years)
        if not YEARS[0] <= year <= YEARS[1]:
            skipped["out_of_years"] += 1
            continue
        if any("Tradu" in c for c in cats):
            skipped["translation"] += 1
            continue
        authors = [c for c in cats if not c.startswith("Categoria:!") and not _YEAR.match(c) and c not in POOL]
        if not any(brazilian(a) for a in authors):
            skipped["not_brazilian"] += 1
            continue
        text = cut(extract(pid))
        if len(text.split()) < MIN_WORDS:
            skipped["short"] += 1
            continue
        kept.append((pid, meta, pool[pid], year, text))
        print(f"{len(kept)}/{TARGET} {pool[pid][0]}", file=sys.stderr)
        if len(kept) == TARGET:
            break
    items, manifest = [], []
    for n, (pid, meta, (title, cat), year, text) in enumerate(kept, 1):
        rev = meta["revisions"][0]
        genre = "carta" if cat == "Categoria:Cartas" else "discurso"
        it = item("wikisource", "historical", f"{genre} ({year})", text, "public_domain",
                  f"https://pt.wikisource.org/w/index.php?oldid={rev['revid']}", title)
        it["id"] = f"h-{n:04d}"
        it["year"] = year
        items.append(it)
        manifest.append({"id": it["id"], "pageid": pid, "revid": rev["revid"], "title": title, "genre": genre,
                         "year": year, "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    summary = {"pool": len(pool), "kept": len(items), "skipped": skipped, "words": sum(i["words"] for i in items)}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "wikisource-pt", "role": "fresh_stratum",
        "license": "public-domain texts; Wikisource transcriptions CC BY-SA 4.0",
        "attribution": "Wikisource contributors, https://pt.wikisource.org; each item names its revision",
        "selection": {"rule": "scripts/v020_build_history_corpus.py", "pool": list(POOL), "seed": SEED,
                      "target": TARGET, "years": list(YEARS), "min_words": MIN_WORDS, "max_words": MAX_WORDS,
                      **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
