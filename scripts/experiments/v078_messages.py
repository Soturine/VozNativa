#!/usr/bin/env python3
"""v0.78: one short sentence by itself ("Ele nao veio."), and how people write in messages ("agente vai", "por ai", "esta tudo certo", "chego as 8h").

    python scripts/experiments/v078_messages.py collect --split conf|second --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v078_messages.py foreign --dir <folder>
    python scripts/experiments/v078_messages.py measure --old <checkout> --new <checkout> --dir <folder> [--take 60]

``collect`` reads the talk pages and the articles of the dumps of ``v077_govern.py``, one third of the pages by number (the other two in the second reading), and keeps two things: short closed
sentences (3 to 12 words) drawn by their place and not by what they say, each to be given alone to ``diagnose``; and the paragraphs with a pattern of
``govern._in_messages``. ``foreign`` takes sentences of the first lines of random Wikipedia articles in six languages: no Portuguese slip can be there.
``measure`` lists for a person what only the new version says, counts what it says of the foreign sentences, and takes the accents off the short sentences
to see how many are pointed at. The text stays outside the repository.
"""
from __future__ import annotations

import argparse
import bz2
import json
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v064_slips as base  # noqa: E402
from v068_nearwords import pages  # noqa: E402

_SHORT = re.compile(r"[A-ZÀ-Ú][^.!?:;|=\[\]{}<>/*#\n]{5,90}[.!?]")
_EVERY, _KEPT, _LANGUAGES = 40, 6000, ("es", "it", "fr", "la", "ca", "en")
_REGISTER = {"register": {"value": "professional-formal"}}


def _collect(job: tuple) -> tuple[list, list]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import govern
    from voznativa.text import sentences
    (source, name, spaces, parts), root, short, found = job, None, [], []
    rules = (govern._AT_THE_HOUR, govern._THERE, govern._HERE_ARE)          # two more were read in both draws and left the program
    for event, page in ElementTree.iterparse(bz2.open(base.HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = page.find("{*}id").text
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None and int(pageid) % 3 in parts:
            for k, p in enumerate(_clean(page.findtext("{*}revision/{*}text") or "").split("\n\n")):
                if any(r.search(p) for r in rules) and any(govern._in_messages(s.text, govern._word_set(s.text)) for s in sentences(p)):
                    found.append({"id": f"{source}:{pageid}:{k}", "text": p})
                if source == "talk" and zlib.crc32(f"{pageid}:{k}".encode()) % _EVERY == 0:
                    short += [{"id": f"{source}:{pageid}:{k}.{n}", "text": s.text.strip()} for n, s in enumerate(sentences(p))
                              if _SHORT.fullmatch(s.text.strip()) and 3 <= len(s.text.split()) <= 12]
        root.clear()
    return short, found


def collect(split: str, folder: Path, skip: list[Path]) -> None:
    from v077_govern import _FILES
    parts = {"conf": (0,), "second": (1, 2)}[split]                 # the first reading found too few of the rarer kinds
    with ProcessPoolExecutor(3) as pool:
        got = list(pool.map(_collect, [(*f, parts) for f in _FILES]))
    seen = set().union(*map(pages, skip))
    folder.mkdir(parents=True, exist_ok=True)
    for name, k in (("short", 0), ("paragraphs", 1)):
        rows = {r["text"]: r for g in got for r in g[k] if r["id"].split(":")[1] not in seen}
        rows = sorted(rows.values(), key=lambda r: r["id"])
        random.Random(78).shuffle(rows)
        rows = rows[:_KEPT] if name == "short" else rows
        (folder / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        print(name, len(rows))


def _ask(url: str) -> dict:
    for attempt in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "corpus-research-client/1.0"}), timeout=60) as answer:
                return json.load(answer)
        except urllib.error.HTTPError as error:                 # wait as told, or longer each time
            if error.code not in (429, 503) or attempt == 5:
                raise
            time.sleep(int(error.headers.get("Retry-After") or 0) or 20 * 2 ** attempt)
    raise AssertionError


def foreign(folder: Path, each: int = 250) -> None:
    out = []
    for language in _LANGUAGES:
        kept = []
        while len(kept) < each:
            query = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "random", "grnnamespace": 0, "grnlimit": 20, "prop": "extracts", "exintro": 1, "explaintext": 1, "exlimit": 20})
            got = _ask(f"https://{language}.wikipedia.org/w/api.php?{query}")
            for page in got.get("query", {}).get("pages", {}).values():
                lines = [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú])", page.get("extract") or "")]
                kept += [{"id": f"{language}:{page['pageid']}", "text": s} for s in lines if _SHORT.fullmatch(s) and 3 <= len(s.split()) <= 12][:3]
            time.sleep(5)
        out += kept[:each]
        print(language, len(kept[:each]), flush=True)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "foreign.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")


def _bare(text: str) -> str:
    return unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", text) if c not in "\u0301\u0302\u0303\u0300\u0327"))


def _say(job: tuple[str, list[str]]) -> list[list[dict]]:
    root, texts = job
    if sys.path[0] != root:
        sys.path.insert(0, root)
    from voznativa.diagnose import diagnose
    return [[{k: d.get(k) for k in ("type", "start", "end", "fix", "action")} for d in diagnose(t, _REGISTER)["diagnostics"]] for t in texts]


def _all(root: Path, texts: list[str]) -> list[list[dict]]:
    with ProcessPoolExecutor(5) as pool:
        return [d for r in pool.map(_say, [(str(root.resolve()), texts[i:i + 100]) for i in range(0, len(texts), 100)]) for d in r]


def measure(old: Path, new: Path, folder: Path, take: int) -> None:
    rows, lost = [], Counter()
    for name in ("short", "paragraphs"):
        texts = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
        for r, a, b in zip(texts, _all(old, [t["text"] for t in texts]), _all(new, [t["text"] for t in texts])):
            before = {(d["type"], d["start"]) for d in a}
            lost.update(d["type"] for d in a if not any(x["start"] < d["end"] and d["start"] < x["end"] for x in b))
            for d in b:
                if (d["type"], d["start"]) not in before:
                    t = r["text"]
                    rows.append({**d, "set": name, "id": r["id"], "text": t[max(0, d["start"] - 150):d["start"]] + "[[" + t[d["start"]:d["end"]] + "]]" + t[d["end"]:d["end"] + 100]})
    random.Random(78).shuffle(rows)
    count, chosen, seen = Counter(), [], set()
    for r in rows:
        kind, page = (r["set"], r["type"]), (r["type"], r["id"].split(":")[1])
        if count[kind] < take and page not in seen:
            count[kind] += 1
            seen.add(page)
            chosen.append({**r, "n": len(chosen) + 1})
    (folder / "list.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=0), encoding="utf-8")
    print("only the new version says:", Counter((r["set"], r["type"]) for r in rows).most_common(), "| to read:", len(chosen), "| only the old one:", dict(lost), "| fixes made alone:", Counter(r["action"] for r in rows))
    abroad = json.loads((folder / "foreign.json").read_text(encoding="utf-8"))
    for name, root in (("old", old), ("new", new)):
        said = [(t["id"][:2], d["type"], t["text"][d["start"]:d["end"]], d["fix"], t["text"]) for t, ds in zip(abroad, _all(root, [t["text"] for t in abroad])) for d in ds if d["fix"]]
        print("foreign,", name, len({s[4] for s in said}), "of", len(abroad), "sentences", *(said if name == "new" else ()), sep="\n   ")
    short = [t["text"] for t in json.loads((folder / "short.json").read_text(encoding="utf-8")) if _bare(t["text"]) != t["text"]]
    short = [t for t, d in zip(short, _all(new, short)) if not d][:1000]
    bare = [_bare(t) for t in short]
    for name, root in (("old", old), ("new", new)):
        print("without accents,", name, sum(any(d["fix"] for d in ds) for ds in _all(root, bare)), "of", len(bare))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step", choices=("collect", "foreign", "measure"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--split", choices=("conf", "second"), default="conf")
    ap.add_argument("--skip", type=Path, action="append", default=[])
    ap.add_argument("--old", type=Path)
    ap.add_argument("--new", type=Path, default=HERE.parent.parent)
    ap.add_argument("--take", type=int, default=60)
    a = ap.parse_args()
    if a.step == "collect":
        collect(a.split, a.dir, a.skip)
    elif a.step == "foreign":
        foreign(a.dir)
    else:
        measure(a.old, a.new, a.dir, a.take)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
