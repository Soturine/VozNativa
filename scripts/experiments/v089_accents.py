#!/usr/bin/env python3
"""v0.89: a missing accent beside "divs", "android" or "refresh" was not pointed at. Is it now, and is the warning right?

    python scripts/experiments/v089_accents.py articles --dump <pages-articles file, bz2> --dir <folder> [--skip <paragraphs.json> ...]
    python scripts/experiments/v089_accents.py measure --src <checkout> --name old|new --part second|articles --dir <folder>
    python scripts/experiments/v089_accents.py sample --part second|articles --dir <folder> [--take 50]

``second`` is the third part of the forum texts of ``v088_hurried.py``. ``articles`` are paragraphs of Wikipedia articles, drawn by a number and not by
the rules, from pages no earlier round kept: there a wrong warning weighs more.
"""
from __future__ import annotations

import argparse
import bz2
import json
import random
import re
import sys
import zlib
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v088_hurried as forum  # noqa: E402

# Written without the accent, none of these is a word of today
SEARCHED = "nao voce voces tambem ja porem alguem ninguem entao estao atraves usuario usuarios codigo pagina paginas variavel variaveis numero funcao possivel varios varias conteudo necessario ultimo ultima parametro metodo".split()


def articles(folder: Path, dump: Path, skip: list[Path]) -> None:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent)]
    from v030_doubled import _clean
    seen = {str(p.get("id", "")).split(":")[-2] for path in skip for p in json.loads(path.read_text(encoding="utf-8")) if str(p.get("id", "")).count(":") > 1}
    rows, root = [], None
    for event, page in ElementTree.iterparse(bz2.open(dump), events=("start", "end")):
        root = page if root is None else root
        if event == "start" or not page.tag.endswith("}page"):
            continue
        number = page.find("{*}id").text
        if page.find("{*}ns").text == "0" and page.find("{*}redirect") is None and number not in seen:
            for k, p in enumerate(_clean(page.findtext("{*}revision/{*}text") or "").split("\n\n")):
                if len(p.split()) >= 12 and zlib.crc32(f"89:{number}:{k}".encode()) % 4 == 0:
                    rows.append({"id": f"articles:{number}:{k}", "text": p})
        root.clear()
    (folder / "articles.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    print(len(rows), "paragraphs of", len({r["id"].split(":")[1] for r in rows}), "pages;", len(seen), "earlier pages left out")


def sample(folder: Path, part: str, take: int) -> None:
    texts = {p["id"]: p["text"] for p in json.loads((folder / f"{part}.json").read_text(encoding="utf-8"))}
    old, new = (json.loads((folder / f"found-{part}-{name}.json").read_text(encoding="utf-8")) for name in ("old", "new"))
    where = [{}, {}]
    for found, places in zip((old, new), where):
        for f in found:
            places.setdefault(f["id"], []).append((f["start"], f["end"]))

    def said(places: dict, i: str, a: int, b: int) -> bool:
        return any(x < b and a < y for x, y in places.get(i, ()))

    lost = [f for f in old if not said(where[1], f["id"], f["start"], f["end"])]
    fresh = [f for f in new if not said(where[0], f["id"], f["start"], f["end"])]
    forms = [f["compare"] for f in new if "compare" in f]
    print("texts", len(texts), "| lost", len(lost), "| new", len(fresh), "| warnings", len(old), "->", len(new), "| forms", len(forms), "failing", forms.count("fail"), "| actions", sorted({f["action"] for f in fresh}))
    for f in lost[:20]:
        print("LOST", f["type"], f["seen"])
    count = [0, 0, 0]
    word = re.compile(rf"(?<![\w-])(?:{'|'.join(SEARCHED)})(?![\w-])")
    for i, text in texts.items():
        for m in word.finditer(text):
            count = [count[0] + 1, *(n + said(places, i, *m.span()) for n, places in zip(count[1:], where))]
    print("words searched for", count[0], "| pointed at before", count[1], "| now", count[2])
    random.Random(89).shuffle(fresh)
    groups: dict[str, dict] = {}
    for f in fresh:
        groups.setdefault(f["type"], {}).setdefault(f["id"].split(":")[1], f)           # one a page or thread
    chosen = {kind: list(rows.values())[:take] for kind, rows in groups.items()}
    (folder / f"sample89-{part}.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=1), encoding="utf-8")
    for kind, rows in chosen.items():
        print("##", kind, len(rows), "of", sum(f["type"] == kind for f in fresh))
        for n, f in enumerate(rows, 1):
            print(n, f["seen"][max(0, f["seen"].index("[[") - 45):f["seen"].index("]]") + 32], "=>", f["fix"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("articles", "measure", "sample"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--dump", type=Path)
    ap.add_argument("--skip", type=Path, nargs="*", default=[])
    ap.add_argument("--src", default=".")
    ap.add_argument("--name", choices=("old", "new"), default="new")
    ap.add_argument("--part", choices=("second", "articles"), default="second")
    ap.add_argument("--take", type=int, default=50)
    a = ap.parse_args()
    if a.step == "articles":
        articles(a.dir, a.dump, a.skip)
    elif a.step == "measure":
        forum.measure(a.dir, a.src, a.name, a.part)
    else:
        sample(a.dir, a.part, a.take)
