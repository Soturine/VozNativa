#!/usr/bin/env python3
"""v0.40 (O1): when only the spelling of an old text is updated, does ``compare`` say so, and say nothing else?

Passages in old spelling, updated by a small model ("atualize só a ortografia"). ``dev`` and ``conf`` never share a book:

* ``dev``: books of Project Gutenberg whose hash is even;
* ``conf``: the other books, and Wikisource pages.

    python -X utf8 scripts/experiments/v040_old_spelling.py collect --split dev --out <dir outside the checkout>
    python -X utf8 scripts/experiments/v040_old_spelling.py rewrite --out <dir>                          # `claude -p`, haiku
    python -X utf8 scripts/experiments/v040_old_spelling.py measure --code <checkout> --name <n> --out <dir>
"""
from __future__ import annotations

import argparse
import bz2
import csv
import hashlib
import json
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
HOME = Path("~/.voznativa").expanduser()
WIKISOURCE = "ptwikisource-latest-pages-articles.xml.bz2"
SEED, PER_SOURCE = 40, 60
# chosen by a rough look of the spelling, on purpose not by the pattern of the product
OLD = re.compile(r"\b\w*(?:ph|th|[aeiou](?:ll|nn|ff|pp|tt|cc|mm)[aeiou]|ct[aeio]|gn[aeio])\w*\b|\b(?:hontem|elle|ella|he|hum|huma|cousa|dous)\b", re.I)
ASK = ("Atualize para a ortografia de hoje do português cada trecho numerado abaixo. Mude só a grafia das palavras: não troque palavra, ordem, "
       "pontuação nem conteúdo. Responda só com um objeto JSON que leva cada número ao trecho com a grafia atualizada.\n\n")


def even(key: str) -> bool:
    return hashlib.sha256(key.encode()).digest()[0] % 2 == 0


def fits(p: str) -> bool:
    return (25 <= len(p.split()) <= 110 and p[-1] in ".!?" and re.match(r"[A-ZÀ-Ú—«“\"]", p) is not None
            and not re.search(r"[{}\[\]|<>=_*]|http|\d{4,}\s*\d{4,}", p) and len(OLD.findall(p)) >= 3)


def books(split: str):
    with (HOME / "gutenberg-pt/pg_catalog.csv").open(encoding="utf-8") as f:
        ids = sorted(int(r["Text#"]) for r in csv.DictReader(f) if r["Language"] == "pt" and r["Type"] == "Text")
    for i in ids:
        path = HOME / f"gutenberg-pt/txt/{i}.txt"
        if even(f"pg:{i}") == (split == "dev") and path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
            found = [q for q in (" ".join(p.split()) for p in text.split("\n\n")[20:-60]) if q and fits(q)]
            if found:
                yield f"pg:{i}", found


def wikisource():
    from v039_values import _text
    for _, page in ElementTree.iterparse(bz2.open(HOME / "dumps-20261201" / WIKISOURCE)):
        if page.tag.endswith("}page"):
            if page.find("{*}ns").text in ("0", "106", "104") and page.find("{*}redirect") is None:
                found = [q for q in _text(page.find("{*}revision/{*}text").text or "") if fits(q)]
                if found:
                    yield f"ws:{page.find('{*}id').text}", found
            page.clear()


def collect(split: str, out: Path) -> None:
    sys.path[:0] = [str(HERE)]
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for source in ([books(split)] if split == "dev" else [books(split), wikisource()]):
        rng = random.Random(SEED)
        group = [{"id": key, "text": rng.choice(found)} for key, found in source]
        rng.shuffle(group)
        print(len(group), "documents with a passage", flush=True)
        rows += group[:PER_SOURCE]
    (out / "to-rewrite.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(Counter(r["id"].split(":")[0] for r in rows))


def rewrite(out: Path) -> None:
    rows, done = json.loads((out / "to-rewrite.json").read_text(encoding="utf-8")), {}

    def ask(batch):
        prompt = ASK + "\n\n".join(f"{n}. {rows[n]['text']}" for n in batch)
        ran = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "claude_cost_provider.py"), "haiku"], input=prompt.encode("utf-8"),
                             capture_output=True, timeout=600)
        answer = ran.stdout.decode("utf-8")
        try:
            return {int(k): v for k, v in json.loads(answer[answer.index("{"):answer.rindex("}") + 1]).items()}
        except ValueError:
            print("lost", batch, ran.stderr.decode("utf-8", "replace")[:200], flush=True)
            return {}
    with ThreadPoolExecutor(5) as pool:
        for got in pool.map(ask, [range(i, min(i + 6, len(rows))) for i in range(0, len(rows), 6)]):
            done.update(got)
    pairs = [{"id": rows[n]["id"], "original": rows[n]["text"], "changed": t} for n, t in sorted(done.items()) if isinstance(t, str)]
    (out / "pairs.json").write_text(json.dumps(pairs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(pairs), "pairs")


def _start(code):
    sys.path[:0] = [code]


def _compare(pair):
    from voznativa.compare import compare
    r = compare(*pair)
    return {"status": r["status"], "issues": r["issues"]}


def measure(out: Path, code: str, name: str, pairs_file: str) -> None:
    pairs = json.loads((out / f"{pairs_file}.json").read_text(encoding="utf-8"))
    with ProcessPoolExecutor(5, initializer=_start, initargs=(code,)) as pool:
        got = list(pool.map(_compare, [(p["original"], p["changed"]) for p in pairs], chunksize=8))
    (out / f"{name}.json").write_text(json.dumps(got, ensure_ascii=False, indent=1), encoding="utf-8")
    print(name, dict(Counter(g["status"] for g in got)),
          dict(Counter(f"{i['code']}/{i['severity']}" for g in got for i in g["issues"]).most_common(30)))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("collect", "rewrite", "measure"))
    ap.add_argument("--split", choices=("dev", "conf"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--code")
    ap.add_argument("--name")
    ap.add_argument("--pairs", default="pairs")
    a = ap.parse_args()
    if a.command == "collect":
        collect(a.split, a.out)
    elif a.command == "rewrite":
        rewrite(a.out)
    else:
        measure(a.out, a.code, a.name, a.pairs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
