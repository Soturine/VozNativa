#!/usr/bin/env python3
"""Contemporary journalism for the offline campaign: Wikinotícias (pt.wikinews.org), CC BY 4.0.

Integral round (I-07): every text corpus so far is literature, law, abstracts, reviews or treebanks; news written
in the last two decades was missing. Wikinotícias states "Conteúdo disponibilizado nos termos da Creative Commons
Attribution 4.0, salvo indicação em contrário" and became read-only in May 2026, so a revision is stable.

Selection, fixed before reading any text: pages of ``Categoria:Brasil`` (namespace 0), shuffled with ``SEED``; a
page is kept when it is not also in ``Categoria:Portugal`` (PT-PT is not a PT-BR oracle), uses no template that
marks text imported from another source (``OTHER_TERMS``, surveyed on metadata before any text was read), and has at least ``MIN_WORDS`` words of plain text;
the first ``TARGET`` kept pages form the corpus. One item per page, cut at a paragraph boundary near
``MAX_WORDS``. Text goes to ``~/.voznativa/fire-trial-news/items.jsonl``; the repository gets only
``evals/v013/NEWS_MANIFEST.json`` (page ids, revision ids, sha256, counts, never text).

    python scripts/v013_build_news_corpus.py
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from v0105_build_corpus import item  # noqa: E402

API = "https://pt.wikinews.org/w/api.php"
AGENT = "VozNativa-corpus-builder/0.1 (offline evaluation; one request at a time)"
SEED = 7
TARGET = 120
MIN_WORDS = 80
MAX_WORDS = 600
# templates that mark text imported from (or contributed by) another source, whose own terms then apply
# ("salvo indicação em contrário"); surveyed on the first 100 pages of the shuffled pool, metadata only
OTHER_TERMS = ("agência brasil", "contrib-abr", "agência senado", "câmara dos deputados", "acn",
               "brasil 61", "ipea", "tradução", "cc-by-sa", "uso justo", "copyvio")
OUT = Path("~/.voznativa/fire-trial-news/items.jsonl").expanduser()
MANIFEST = ROOT / "evals" / "v013" / "NEWS_MANIFEST.json"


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
    time.sleep(2)
    return data


def members(category: str) -> list[int]:
    ids, cont = [], {}
    while True:
        data = call(action="query", list="categorymembers", cmtitle=category, cmnamespace=0, cmlimit=500, **cont)
        ids += [m["pageid"] for m in data["query"]["categorymembers"]]
        if "continue" not in data:
            return ids
        cont = {"cmcontinue": data["continue"]["cmcontinue"], "continue": data["continue"]["continue"]}


def details(ids: list[int]) -> list[dict]:
    """Categories, templates and revision of up to 20 pages (metadata only)."""
    data = call(action="query", pageids="|".join(map(str, ids)), prop="categories|templates|revisions",
                cllimit="max", tllimit="max", rvprop="ids|timestamp")
    return data["query"]["pages"]


def extract(pageid: int) -> str:
    """Plain text of one page: the extracts API returns a whole text only for one page per request."""
    data = call(action="query", pageids=pageid, prop="extracts", explaintext=1)
    return data["query"]["pages"][0].get("extract") or ""


def cut(text: str) -> str:
    out, words = [], 0
    for para in (p.strip() for p in text.split("\n") if p.strip()):
        if para.startswith("==") or para.lower().startswith(("fontes", "referências", "notícias relacionadas")):
            break
        out.append(para)
        words += len(para.split())
        if words >= MAX_WORDS:
            break
    return "\n\n".join(out)


def main() -> int:
    pool = members("Categoria:Brasil")
    random.Random(SEED).shuffle(pool)
    kept, skipped = [], {"portugal": 0, "other_terms": 0, "short": 0}
    for start in range(0, len(pool), 20):
        for page in details(pool[start:start + 20]):
            cats = {c["title"] for c in page.get("categories", [])}
            templates = [t["title"].split(":", 1)[-1].lower() for t in page.get("templates", [])]
            if "Categoria:Portugal" in cats:
                skipped["portugal"] += 1
                continue
            if any(name == term or name.startswith(term) for name in templates for term in OTHER_TERMS):
                skipped["other_terms"] += 1
                continue
            text = cut(extract(page["pageid"]))
            if len(text.split()) < MIN_WORDS:
                skipped["short"] += 1
            else:
                kept.append((page, page["revisions"][0], text))
            if len(kept) == TARGET:
                break
        if len(kept) == TARGET:
            break
    OUT.parent.mkdir(parents=True, exist_ok=True)
    items, manifest = [], []
    for n, (page, rev, text) in enumerate(kept, 1):
        it = item("wikinoticias", "journalism", "notícia", text, "cc_by",
                  f"https://pt.wikinews.org/w/index.php?oldid={rev['revid']}", page["title"])
        it["id"] = f"news-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pageid": page["pageid"], "revid": rev["revid"], "timestamp": rev["timestamp"],
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    with OUT.open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    MANIFEST.write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "wikinoticias", "license": "CC-BY-4.0",
        "attribution": "Wikinotícias contributors, https://pt.wikinews.org (CC BY 4.0); each item names its revision",
        "selection": {"category": "Categoria:Brasil", "seed": SEED, "target": TARGET, "min_words": MIN_WORDS,
                      "max_words": MAX_WORDS, "pool": len(pool), "skipped": skipped},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"pool": len(pool), "kept": len(items), "skipped": skipped,
                      "words": sum(i["words"] for i in items)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
