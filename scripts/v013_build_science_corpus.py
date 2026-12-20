#!/usr/bin/env python3
"""Scientific argument for the offline campaign: discussions of SciELO Brasil articles under CC BY.

Integral round (I-06, I-07): the scientific text in the campaign so far is abstracts, which state results and seldom
argue; the hedges, limits and comparisons a careful edit must keep ("os achados sugerem", "não é possível afirmar")
live in the discussion. SciELO states the licence on each article page, so it is checked per item.

Selection, fixed before reading any text: the article identifiers of the ``scl`` collection processed in 2024
(ArticleMeta API), shuffled with ``SEED``. An article is kept when its original language is Portuguese (a
translation is not a PT-BR oracle), its type is ``research-article``, its page links a CC BY licence (``/by/``;
BY-NC, BY-NC-ND and pages with no licence are left out) and its body has a section whose heading names the
discussion (or, failing that, the conclusion) with at least ``MIN_WORDS`` words. The first ``TARGET`` kept articles
form the corpus; one item per article, from that heading to a paragraph boundary near ``MAX_WORDS``. Text goes to
``~/.voznativa/fire-trial-science/items.jsonl``; the repository gets only ``evals/v013/SCIENCE_MANIFEST.json``
(article ids, DOI, licence URL, sha256, counts, never text).

    python scripts/v013_build_science_corpus.py
"""
from __future__ import annotations

import html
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

META = "https://articlemeta.scielo.org/api/v1/article/"
AGENT = "VozNativa-corpus-builder/0.1 (offline evaluation; one request at a time)"
SEED = 11
TARGET = 120
MIN_WORDS = 150
MAX_WORDS = 600
WINDOW = ("2024-01-01", "2024-12-31")
OUT = Path("~/.voznativa/fire-trial-science/items.jsonl").expanduser()
# one line per candidate already decided (kept with its text, or the skip reason), next to the items and never in
# the repository: an interrupted build resumes in the same order and reaches the same corpus
CACHE = OUT.with_name("decisions.jsonl")
MANIFEST = ROOT / "evals" / "v013" / "SCIENCE_MANIFEST.json"
_LICENSE = re.compile(r"creativecommons\.org/licenses/([a-z-]+)/(\d\.\d)")
_HEADING = re.compile(r"<h([1-4])[^>]*>(.*?)</h\1>|<p[^>]*>(.*?)</p>", re.S)


def get(url: str, as_json: bool = True):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
                final = response.geturl()
            break
        except urllib.error.HTTPError as error:  # 429/503: wait as told (or back off), never hammer
            if error.code not in (429, 503) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 0) or 10 * 2 ** attempt)
        except (TimeoutError, urllib.error.URLError, ConnectionError):  # a dropped connection: back off, retry
            if attempt == 5:
                raise
            time.sleep(10 * 2 ** attempt)
    time.sleep(2)
    return json.loads(data) if as_json else (data.decode("utf-8", "replace"), final)


def pool() -> list[str]:
    """The window's identifiers, read once and kept next to the items, so a resumed build sees the same pool."""
    saved = OUT.with_name("pool.json")
    if saved.exists():
        return json.loads(saved.read_text(encoding="utf-8"))
    codes, offset = [], 0
    while True:
        query = urllib.parse.urlencode({"collection": "scl", "from": WINDOW[0], "until": WINDOW[1],
                                        "limit": 1000, "offset": offset})
        data = get(META + "identifiers/?" + query)
        codes += [o["code"] for o in data["objects"]]
        offset += 1000
        if offset >= data["meta"]["total"]:
            saved.parent.mkdir(parents=True, exist_ok=True)
            saved.write_text(json.dumps(codes), encoding="utf-8")
            return codes


def plain(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def discussion(page: str) -> str:
    """The body from the discussion heading (else the conclusion) to a paragraph boundary near MAX_WORDS."""
    start, end = page.find('data-anchor="Text"'), page.find('class="articleSection', page.find('data-anchor="Text"') + 1)
    if start < 0:
        return ""
    blocks = [("h", plain(m.group(2))) if m.group(1) else ("p", plain(m.group(3)))
              for m in _HEADING.finditer(page[start:end if end > 0 else None])]
    for wanted in ("discuss", "conclus"):
        at = next((n for n, (kind, text) in enumerate(blocks) if kind == "h" and wanted in text.lower()), None)
        if at is None:
            continue
        out, words = [], 0
        for kind, text in blocks[at + 1:]:
            if kind == "h" and re.search(r"refer|agradec|financ|contribu", text, re.I):
                break
            if kind == "p" and len(text.split()) >= 8:  # captions and table cells are short
                out.append(text)
                words += len(text.split())
                if words >= MAX_WORDS:
                    break
        return "\n\n".join(out)
    return ""


def decide(code: str) -> dict:
    """Read one candidate: the skip reason, or what the item needs."""
    out = {"code": code, "skip": None}
    meta = get(META + "?" + urllib.parse.urlencode({"collection": "scl", "code": code, "format": "json"}))
    if [x.get("_") for x in meta.get("article", {}).get("v40", [])][:1] != ["pt"]:
        return {**out, "skip": "not_pt_original"}
    if meta.get("document_type") != "research-article":
        return {**out, "skip": "not_research"}
    url = (meta.get("fulltexts") or {}).get("html", {}).get("pt")
    if not url:
        return {**out, "skip": "no_pt_text"}
    try:
        page, final = get(url.replace("http://", "https://", 1), as_json=False)
    except urllib.error.HTTPError:  # a page that cannot be read (404, a redirect loop) is a skip, not a stop
        return {**out, "skip": "page_unavailable"}
    licences = {m.groups() for m in _LICENSE.finditer(page)}
    if len(licences) != 1 or next(iter(licences))[0] != "by":
        return {**out, "skip": "license"}
    text = discussion(page)
    if len(text.split()) < MIN_WORDS:
        return {**out, "skip": "short"}
    return {**out, "doi": meta.get("doi"), "url": final, "version": next(iter(licences))[1], "text": text}


def main() -> int:
    codes = pool()
    random.Random(SEED).shuffle(codes)
    kept, skipped = [], {"not_pt_original": 0, "not_research": 0, "no_pt_text": 0, "license": 0, "short": 0,
                     "page_unavailable": 0}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    decided = {}
    if CACHE.exists():
        decided = {d["code"]: d for d in map(json.loads, CACHE.read_text(encoding="utf-8").splitlines())}
    for code in codes:
        if code not in decided:
            decided[code] = decide(code)
            with CACHE.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(decided[code], ensure_ascii=False) + "\n")
        d = decided[code]
        if d["skip"]:
            skipped[d["skip"]] += 1
            continue
        kept.append((code, d["doi"], d["url"], d["version"], d["text"]))
        print(f"{len(kept)}/{TARGET} {code}", file=sys.stderr)
        if len(kept) == TARGET:
            break
    OUT.parent.mkdir(parents=True, exist_ok=True)
    items, manifest = [], []
    for n, (code, doi, final, version, text) in enumerate(kept, 1):
        it = item("scielo", "academic", "discussão de artigo científico", text, "cc_by", final, code)
        it["id"] = f"sci-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": code, "doi": doi, "license": f"CC-BY-{version}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    with OUT.open("w", encoding="utf-8") as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    MANIFEST.write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)",
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"collection": "scl", "window": list(WINDOW), "seed": SEED, "target": TARGET,
                      "min_words": MIN_WORDS, "max_words": MAX_WORDS, "pool": len(codes), "skipped": skipped},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"pool": len(codes), "kept": len(items), "skipped": skipped,
                      "words": sum(i["words"] for i in items)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
