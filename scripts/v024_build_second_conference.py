#!/usr/bin/env python3
"""Twelfth conference set (v0.24, second conference): text no measure of this project has read.

The first conference of v0.24 found a harm of the new rule ("à super terça-feira" lost a correct crase). The maintainer
asked for the correction and a second conference, so the eleventh set is development now. Selection, fixed before reading
any text:

* ``news-twelfth``: the next 120 Wikinotícias pages after ``news-eleventh``, same pool, shuffle and criteria of
  ``scripts/v024_build_conference_corpora.py`` (ids ``n12-0001``...).
* ``science-2025b``: the next 120 articles of the 2025 window after ``science-2025``, same shuffle and criteria
  (ids ``s12-0001``...).
* ``crase-science``: from the same walk over the 2025 window, every open-licence article in Portuguese that is not in
  ``science-2025``: the first paragraph of its body where "à" comes before a lower-case word in -ar, -er or -ir other
  than "mulher" and "partir" (ids ``cz-0001``...). An article without a discussion section counts here too, because only
  the paragraph is taken. At most 40.

The walk stops when both science corpora are full or after ``MAX_DECISIONS`` articles, whichever comes first. The news
stratum of the first conference cannot be repeated: the site has no more unused page with the form. ``crase-science`` is
chosen by the form of the word, never by a list of words, so it says whether the rule works, never how often the case
occurs. Text goes to ``~/.voznativa/<corpus>/items.jsonl``; the repository gets only manifests in ``evals/v024/``.

    python scripts/v024_build_second_conference.py news
    python scripts/v024_build_second_conference.py science
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import urllib.error
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import v013_build_science_corpus as science
import v024_build_conference_corpora as first
from v0105_build_corpus import item

SCIENCE_OUT = Path("~/.voznativa/fire-trial-science-2025b/items.jsonl").expanduser()
CRASE_OUT = Path("~/.voznativa/fire-trial-crase-science/items.jsonl").expanduser()
NEWS_OUT = Path("~/.voznativa/fire-trial-news-twelfth/items.jsonl").expanduser()
USED_NEWS = first.USED_NEWS + ("evals/v024/NEWS_ELEVENTH_MANIFEST.json", "evals/v024/CRASE_NEWS_MANIFEST.json")
USED_SCIENCE = first.USED_SCIENCE + ("evals/v024/SCIENCE_2025_MANIFEST.json",)
TARGET, CRASE_TARGET, MAX_DECISIONS = 120, 40, 2400


def build_news() -> dict:
    return first.build_news(out=NEWS_OUT, prefix="n12", name="NEWS_TWELFTH", used_paths=USED_NEWS)


def _body(page: str) -> list[str]:
    start = page.find('data-anchor="Text"')
    if start < 0:
        return []
    end = page.find('class="articleSection', start + 1)
    return [science.plain(m.group(3)) for m in science._HEADING.finditer(page[start:end if end > 0 else None])
            if m.group(3)]


def decide(code: str) -> dict:
    """``science.decide`` that also keeps the first paragraph with the form."""
    out = {"code": code, "skip": None, "passage": None}
    meta = science.get(science.META + "?" + urllib.parse.urlencode({"collection": "scl", "code": code, "format": "json"}))
    if [x.get("_") for x in meta.get("article", {}).get("v40", [])][:1] != ["pt"]:
        return {**out, "skip": "not_pt_original"}
    if meta.get("document_type") != "research-article":
        return {**out, "skip": "not_research"}
    url = (meta.get("fulltexts") or {}).get("html", {}).get("pt")
    if not url:
        return {**out, "skip": "no_pt_text"}
    try:
        page, final = science.get(url.replace("http://", "https://", 1), as_json=False)
    except urllib.error.HTTPError:
        return {**out, "skip": "page_unavailable"}
    licences = {m.groups() for m in science._LICENSE.finditer(page)}
    if len(licences) != 1 or next(iter(licences))[0] != "by":
        return {**out, "skip": "license"}
    text = science.discussion(page)
    out.update(doi=meta.get("doi"), url=final, version=next(iter(licences))[1], text=text,
               passage=next((p for p in _body(page) if first._FORM.search(p)), None))
    return {**out, "skip": "short"} if len(text.split()) < science.MIN_WORDS else out


def _save(path: Path, name: str, prefix: str, role: str, rows: list[tuple[dict, str]], selection: dict) -> dict:
    items, manifest = [], []
    for n, (d, text) in enumerate(rows, 1):
        it = item("scielo", "academic", "discussão de artigo científico", text, "cc_by", d["url"], d["code"])
        it["id"] = f"{prefix}-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": d["code"], "doi": d["doi"], "license": f"CC-BY-{d['version']}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    first._write(path, items)
    summary = {**selection, "kept": len(items), "words": sum(i["words"] for i in items)}
    (first.MANIFESTS / f"{name}_MANIFEST.json").write_text(json.dumps({
        "kind": "voznativa.corpus_manifest", "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)",
        "role": role,
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"rule": "scripts/v024_build_second_conference.py science", "collection": "scl",
                      "window": list(first.SCIENCE_WINDOW), "seed": science.SEED,
                      "excluded": "pid or DOI in " + ", ".join(USED_SCIENCE), **summary},
        "items": manifest}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"kept": len(items), "words": summary["words"]}


def build_science() -> dict:
    old = [i for path in USED_SCIENCE for i in first._items(path)]
    used_pid, used_doi = {i["pid"] for i in old}, {(i.get("doi") or "").lower() for i in old} - {""}
    codes = json.loads(first.SCIENCE_OUT.with_name("pool.json").read_text(encoding="utf-8"))
    random.Random(science.SEED).shuffle(codes)
    # what the first collection refused for language, type or licence stays refused; "short" ones are read again
    refused = {d["code"] for d in map(json.loads, first.SCIENCE_OUT.with_name("decisions.jsonl").read_text(
        encoding="utf-8").splitlines()) if d["skip"] not in (None, "short")}
    cache = SCIENCE_OUT.with_name("decisions.jsonl")
    cache.parent.mkdir(parents=True, exist_ok=True)
    decided = {}
    if cache.exists():
        decided = {d["code"]: d for d in map(json.loads, cache.read_text(encoding="utf-8").splitlines())}
    kept, passages, skipped, read = [], [], {}, 0
    for code in codes:
        if (len(kept) == TARGET and len(passages) == CRASE_TARGET) or read == MAX_DECISIONS:
            break
        if code in used_pid or code in refused:
            continue
        read += 1
        if code not in decided:
            decided[code] = decide(code)
            with cache.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(decided[code], ensure_ascii=False) + "\n")
            print(read, len(kept), len(passages), file=sys.stderr, flush=True)
        d = decided[code]
        if d["skip"]:
            skipped[d["skip"]] = skipped.get(d["skip"], 0) + 1
        if (d.get("doi") or "").lower() in used_doi:
            continue
        in_science = not d["skip"] and len(kept) < TARGET
        if in_science:
            kept.append((d, d["text"]))
        # one article never gives the same words to both corpora
        if d.get("passage") and len(passages) < CRASE_TARGET and not (in_science and d["passage"] in d["text"]):
            passages.append((d, d["passage"]))
    shared = {"articles_read": read, "skipped": skipped}
    return {"science-2025b": _save(SCIENCE_OUT, "SCIENCE_2025B", "s12", "fresh_holdout", kept, shared),
            "crase-science": _save(CRASE_OUT, "CRASE_SCIENCE", "cz", "targeted_holdout", passages, shared), **shared}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("corpus", choices=("news", "science"))
    args = ap.parse_args()
    print(args.corpus, json.dumps(build_news() if args.corpus == "news" else build_science()), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
