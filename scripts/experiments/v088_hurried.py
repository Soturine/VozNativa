#!/usr/bin/env python3
"""v0.88: "no inicio", "e esta funcionando", "o problema e que", "todos os campos tem", "se alguém saber".
Are the new suggestions right in questions and answers nobody opened for these rules?

    python scripts/experiments/v088_hurried.py collect --dir <folder outside the checkout, with Posts.xml in it>
    python scripts/experiments/v088_hurried.py measure --src <checkout> --name old|new --part conf|second|kept --dir <folder>
    python scripts/experiments/v088_hurried.py sample --part conf|second|kept --dir <folder> [--take 50]

Posts.xml is the public dump of pt.stackoverflow.com (archive.org, "stackexchange"), each post under CC BY-SA 3.0 or 4.0.
Prose only, no code. The threads are split in four by their number: dev (the rules were written on it), conf, second and kept.
"""
from __future__ import annotations

import argparse
import html
import json
import random
import re
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

PARTS = ("dev", "conf", "second", "kept")
NEW = ("accent_in_context", "esta_estar", "e_is", "plural_accent", "future_subjunctive")
_BLOCK = re.compile(r"<pre.*?</pre>|<blockquote.*?</blockquote>|<h\d.*?</h\d>|<table.*?</table>", re.S)
_PARAGRAPH = re.compile(r"<(p|li)>(.*?)</\1>", re.S)


def collect(folder: Path) -> None:
    parts, seen = {name: [] for name in PARTS}, set()
    for _, row in ElementTree.iterparse(folder / "Posts.xml"):
        if row.tag != "row":
            continue
        if row.get("PostTypeId") in ("1", "2") and (row.get("ContentLicense") or "").startswith("CC BY-SA"):
            thread = int(row.get("ParentId") or row.get("Id"))
            for k, m in enumerate(_PARAGRAPH.finditer(_BLOCK.sub(" ", row.get("Body") or ""))):
                if "<code>" in m[2] or "<img" in m[2] or "http" in re.sub(r"<[^>]*>", "", m[2]):
                    continue
                text = " ".join(html.unescape(re.sub(r"<[^>]+>", "", m[2])).split())
                if len(text.split()) >= 8 and text not in seen and sum(c in "{}[]=<>|_\\;$" for c in text) <= 2:
                    seen.add(text)
                    parts[PARTS[thread % 4]].append({"id": f"so:{thread}:{row.get('Id')}-{k}", "text": text})
        row.clear()
    for name, rows in parts.items():
        (folder / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        print(name, len(rows))


def _read(job: tuple[str, list[dict]]) -> list[dict]:
    src, rows = job
    if sys.path[0] != src:
        sys.path.insert(0, src)
    from voznativa.compare import compare
    from voznativa.diagnose import diagnose
    out = []
    for row in rows:
        text = row["text"]
        for d in diagnose(text)["diagnostics"]:
            found = {"id": row["id"], "type": d["type"], "start": d["start"], "end": d["end"], "fix": d.get("fix"), "action": d["action"],
                     "seen": f"{text[max(0, d['start'] - 70):d['start']]}[[{text[d['start']:d['end']]}]]{text[d['end']:d['end'] + 60]}"}
            if d["type"] in NEW and d.get("fix"):
                found["compare"] = compare(text, text[:d["start"]] + d["fix"] + text[d["end"]:])["status"]
            out.append(found)
    return out


def measure(folder: Path, src: str, name: str, part: str) -> None:
    rows = json.loads((folder / f"{part}.json").read_text(encoding="utf-8"))
    jobs = [(str(Path(src).resolve()), rows[k:k + 400]) for k in range(0, len(rows), 400)]
    with ProcessPoolExecutor(9) as pool:
        found = [f for batch in pool.map(_read, jobs) for f in batch]
    (folder / f"found-{part}-{name}.json").write_text(json.dumps(found, ensure_ascii=False), encoding="utf-8")
    print(part, name, len(rows), "paragraphs", len(found), "findings")


def sample(folder: Path, part: str, take: int) -> None:
    old, new = (json.loads((folder / f"found-{part}-{name}.json").read_text(encoding="utf-8")) for name in ("old", "new"))
    where = defaultdict(list)
    for f in new:
        where[f["id"]].append(f)
    lost = [f for f in old if not any(g["start"] < f["end"] and f["start"] < g["end"] for g in where[f["id"]])]
    said = {(f["id"], f["start"], f["end"], f["type"]) for f in old}
    fresh = [f for f in new if (f["id"], f["start"], f["end"], f["type"]) not in said and f["type"] in NEW]
    checked = [f["compare"] for f in fresh if "compare" in f]
    print("lost", len(lost), "| new", len(fresh), "| forms", len(checked), "failing", checked.count("fail"), "| actions", sorted({f["action"] for f in fresh}))
    groups = defaultdict(dict)
    random.Random(88).shuffle(fresh)
    for f in fresh:
        groups[f["type"]].setdefault(f["id"].split(":")[1], f)                      # one for each thread
    chosen = {kind: list(threads.values())[:take] for kind, threads in groups.items()}
    (folder / f"sample-{part}.json").write_text(json.dumps(chosen, ensure_ascii=False, indent=1), encoding="utf-8")
    for kind, rows in chosen.items():
        print("##", kind, len(rows), "of", sum(f["type"] == kind for f in fresh))
        for n, f in enumerate(rows, 1):
            print(n, f["seen"], "=>", f["fix"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("collect", "measure", "sample"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--src", default=".")
    ap.add_argument("--name", choices=("old", "new"), default="new")
    ap.add_argument("--part", choices=PARTS, default="conf")
    ap.add_argument("--take", type=int, default=50)
    a = ap.parse_args()
    if a.step == "collect":
        collect(a.dir)
    elif a.step == "measure":
        measure(a.dir, a.src, a.name, a.part)
    else:
        sample(a.dir, a.part, a.take)
