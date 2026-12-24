#!/usr/bin/env python3
"""Twelfth conference set for the v0.25 round (T1): text no measure of this project has read.

Selection, fixed before reading any text:

* ``news-thirteenth``: the next 120 Wikinotícias pages after ``news-twelfth``, same pool, shuffle and criteria of
  ``scripts/v024_build_conference_corpora.py`` (ids ``n13-0001``...).
* ``science-2025c``: the next 120 articles of the 2025 walk of ``scripts/v024_build_second_conference.py``. They were
  accepted and stored in v0.24 after its set was full, and never read or measured. Nothing is downloaded
  (ids ``s13-0001``...).
* ``foreign-wiki``: Portuguese Wikipedia pages whose source marks a passage as French or English with ``{{lang|fr|...}}``
  or ``{{lang|en|...}}``. The label is the page editors', not this project's. All page ids of the search, sorted and
  shuffled with ``SEED``; per page, the first plain paragraph (not a heading, list, table or reference) where a marked
  passage has at least ``MIN_FOREIGN`` words and the paragraph at least ``MIN_WORDS`` words. First 60 of each language
  (ids ``fw-0001``...). Each item keeps the position and the language of every marked passage in ``foreign``.

The last set is chosen by the mark, so it says whether a rule works, never how often the case occurs. It stays a set
chosen by the developer, not an independent holdout. Text goes to ``~/.voznativa/fire-trial-<corpus>/items.jsonl``; the
repository gets only manifests in ``evals/v025/``. Wikipedia text is CC BY-SA 4.0: read locally, never redistributed.

    python scripts/v025_build_conference_corpora.py news|science|wiki
"""
from __future__ import annotations

import argparse
import hashlib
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

import v013_build_science_corpus as science
import v024_build_conference_corpora as first
import v024_build_second_conference as second
from v0105_build_corpus import item

HOME = Path("~/.voznativa").expanduser()
MANIFESTS = ROOT / "evals" / "v025"
USED_NEWS = second.USED_NEWS + ("evals/v024/NEWS_TWELFTH_MANIFEST.json",)
USED_SCIENCE = second.USED_SCIENCE + ("evals/v024/SCIENCE_2025B_MANIFEST.json", "evals/v024/CRASE_SCIENCE_MANIFEST.json")
WIKI = "https://pt.wikipedia.org/w/api.php"
AGENT = "corpus-research-client/1.0"
SEED, TARGET, PER_LANGUAGE, MIN_FOREIGN, MIN_WORDS, MAX_PAGES = 7, 120, 60, 5, 20, 3000


def _path(corpus: str) -> Path:
    return HOME / f"fire-trial-{corpus}" / "items.jsonl"


def build_news() -> dict:
    first.MANIFESTS = MANIFESTS
    return first.build_news(out=_path("news-thirteenth"), prefix="n13", name="NEWS_THIRTEENTH", used_paths=USED_NEWS)


def build_science(corpus="science-2025c", prefix="s13", name="SCIENCE_2025C",
                  rule="scripts/v025_build_conference_corpora.py science") -> dict:
    old = [i for path in USED_SCIENCE for i in first._items(path)]
    used_pid, used_doi = {i["pid"] for i in old}, {(i.get("doi") or "").lower() for i in old} - {""}
    decided = [json.loads(x) for x in second.SCIENCE_OUT.with_name("decisions.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [(d, d["text"]) for d in decided if not d["skip"] and d["code"] not in used_pid
            and (d.get("doi") or "").lower() not in used_doi][:TARGET]
    items, manifest = [], []
    for n, (d, text) in enumerate(rows, 1):
        it = item("scielo", "academic", "discussão de artigo científico", text, "cc_by", d["url"], d["code"])
        it["id"] = f"{prefix}-{n:04d}"
        items.append(it)
        manifest.append({"id": it["id"], "pid": d["code"], "doi": d["doi"], "license": f"CC-BY-{d['version']}",
                         "words": it["words"], "band": it["band"], "sha256": it["sha256"]})
    first._write(_path(corpus), items)
    summary = {"kept": len(items), "words": sum(i["words"] for i in items)}
    _manifest(name, {
        "source": "scielo-brasil-cc-by", "license": "CC-BY (version per item)", "role": "fresh_holdout",
        "attribution": "the authors of each article, SciELO Brasil (https://www.scielo.br); each item names its pid and DOI",
        "selection": {"rule": rule, "collection": "scl",
                      "window": list(first.SCIENCE_WINDOW), "seed": science.SEED,
                      "excluded": "pid or DOI in " + ", ".join(USED_SCIENCE), **summary}, "items": manifest})
    return summary


def _manifest(name: str, body: dict) -> None:
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    (MANIFESTS / f"{name}_MANIFEST.json").write_text(
        json.dumps({"kind": "voznativa.corpus_manifest", **body}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _call(**params) -> dict:
    params.update(format="json", formatversion="2")
    request = urllib.request.Request(WIKI, data=urllib.parse.urlencode(params).encode(), headers={"User-Agent": AGENT})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = json.load(response)
            break
        except urllib.error.HTTPError as error:         # 429/503: wait as told (or back off), never hammer
            if error.code not in (429, 503) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 0) or 10 * 2 ** attempt)
    time.sleep(1)
    return data


def _search(language: str) -> list[int]:
    ids, offset = [], 0
    while offset is not None and offset < 10000:
        data = _call(action="query", list="search", srsearch=f'hastemplate:Lang insource:"lang|{language}"',
                     srnamespace=0, srlimit=500, sroffset=offset, srprop="", srinfo="")
        ids += [h["pageid"] for h in data["query"]["search"]]
        offset = data.get("continue", {}).get("sroffset")
    return sorted(set(ids))


_LANG = re.compile(r"\{\{\s*[Ll]ang\s*\|\s*([a-z]{2})\s*\|\s*(?:1=|2=)?([^{}|]+)\}\}")
_REF = re.compile(r"<ref[^>/]*/>|<ref.*?</ref>", re.S | re.I)
_LINK = re.compile(r"\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]")
_EXTERNAL = re.compile(r"\[https?://\S+\s+([^\]]+)\]")
_NOT_PROSE = tuple("=*#|!:;{<[-")


def paragraphs(source: str) -> list[tuple[str, list[dict]]]:
    """Plain paragraphs of a page with the marked passages in place; a paragraph with other markup is left out."""
    out = []
    for raw in _REF.sub("", re.sub(r"<!--.*?-->", "", source, flags=re.S)).split("\n"):
        raw = raw.strip()
        if not raw or (raw.startswith(_NOT_PROSE) and not raw.startswith(("{{lang", "{{Lang", "[["))):
            continue
        marks: list[str] = []
        plain = _LANG.sub(lambda m: marks.append(m.group(1)) or f"\x01{m.group(2)}\x02", raw)
        plain = _EXTERNAL.sub(r"\1", _LINK.sub(r"\1", plain))
        plain = re.sub(r"[ \t\u00a0]+", " ", re.sub(r"'{2,}", "", plain).replace("&nbsp;", " ")).strip()
        if re.search(r"\{\{|\}\}|\[\[|\]\]|<[a-z/]", plain, re.I):
            continue
        text, foreign, start = [], [], 0
        for c in plain:
            if c == "\x01":
                start = len(text)
            elif c == "\x02":
                foreign.append({"start": start, "end": len(text), "language": marks[len(foreign)]})
            else:
                text.append(c)
        out.append(("".join(text), foreign))
    return out


def build_wiki() -> dict:
    kept, pools, read = [], {}, {}
    taken: set[int] = set()
    for language in ("fr", "en"):
        pool = _search(language)
        pools[language] = len(pool)
        random.Random(SEED).shuffle(pool)
        found, read[language] = 0, 0
        for start in range(0, min(len(pool), MAX_PAGES), 50):
            batch = [p for p in pool[start:start + 50] if p not in taken]
            data = _call(action="query", pageids="|".join(map(str, batch)), prop="revisions", rvprop="ids|content",
                         rvslots="main")
            pages = {p["pageid"]: p for p in data["query"]["pages"] if p.get("revisions")}
            for pageid in batch:
                if pageid not in pages or found == PER_LANGUAGE:
                    continue
                read[language] += 1
                rev = pages[pageid]["revisions"][0]
                hit = next(((t, f) for t, f in paragraphs(rev["slots"]["main"]["content"])
                            if len(t.split()) >= MIN_WORDS and any(
                                x["language"] == language and len(t[x["start"]:x["end"]].split()) >= MIN_FOREIGN
                                for x in f)), None)
                if hit:
                    taken.add(pageid)
                    found += 1
                    kept.append((language, pages[pageid], rev, *hit))
            print(language, start, found, file=sys.stderr, flush=True)
            if found == PER_LANGUAGE:
                break
    items, manifest = [], []
    for n, (language, page, rev, text, foreign) in enumerate(kept, 1):
        it = item("wikipedia-pt", "encyclopedia", "verbete", text, "cc_by_sa",
                  f"https://pt.wikipedia.org/w/index.php?oldid={rev['revid']}", page["title"])
        it.update(id=f"fw-{n:04d}", foreign=foreign, language=language)
        if it["text"] != text:
            raise SystemExit(f"{it['id']}: the text changed on the way, so the positions would be wrong")
        items.append(it)
        manifest.append({"id": it["id"], "pageid": page["pageid"], "revid": rev["revid"], "language": language,
                         "words": len(text.split()), "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()})
    first._write(_path("foreign-wiki"), items)
    summary = {"pool": pools, "read": read, "kept": len(items), "words": sum(m["words"] for m in manifest)}
    _manifest("FOREIGN_WIKI", {
        "source": "wikipedia-pt", "license": "CC-BY-SA-4.0", "role": "targeted_holdout",
        "attribution": "Wikipedia contributors, https://pt.wikipedia.org (CC BY-SA 4.0); each item names its revision",
        "selection": {"rule": "scripts/v025_build_conference_corpora.py wiki", "seed": SEED, "per_language": PER_LANGUAGE,
                      "min_foreign_words": MIN_FOREIGN, "min_words": MIN_WORDS, **summary}, "items": manifest})
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("corpus", choices=("news", "science", "wiki"))
    args = ap.parse_args()
    print(args.corpus, json.dumps({"news": build_news, "science": build_science, "wiki": build_wiki}[args.corpus]()), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
