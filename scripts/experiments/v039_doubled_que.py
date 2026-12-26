#!/usr/bin/env python3
"""v0.39 C10: every "que que" of sources nobody opened for this pair (plan: docs/releases/v0.39/PLAN_QUE.md).

``collect`` keeps the paragraphs and writes the shuffled list to read, before the rule runs on any of them; ``score`` takes the
numbers of the list that are not slips and compares the diagnosis of a frozen checkout with this one.

    python scripts/experiments/v039_doubled_que.py collect --dir <folder outside the checkout>
    python scripts/experiments/v039_doubled_que.py diagnose --code <checkout> --name frozen|new --dir <folder>
    python scripts/experiments/v039_doubled_que.py score --labels evals/v039/QUE_LABELS.json --dir <folder>
"""
from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
HOME = Path("~/.voznativa").expanduser()
PAIR = re.compile(r"\bque[ \t]+que\b", re.I)
# (source, file, namespaces, only after this page, pages)
FILES = (("articles", "dumps-20261201/ptwiki-20261201-pages-articles4.xml-p1629225p2880804.bz2", ("0",), 0, 60000),
         ("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", ("1", "3", "5"), 0, 40000),
         ("versity", "dumps-20261201/ptwikiversity-20261201-pages-articles.xml.bz2", ("0",), 0, 10 ** 9))


def _collect(job: tuple) -> tuple[int, list[dict]]:
    from v030_doubled import _clean
    (source, name, spaces, after, pages), found, root, read = job, [], None, 0
    for event, page in ElementTree.iterparse(bz2.open(HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = int(page.find("{*}id").text)
        if pageid > after and page.find("{*}ns").text in spaces and page.find("{*}redirect") is None:
            read += 1
            raw = (page.findtext("{*}revision/{*}text") or "")[:60000]
            if PAIR.search(raw):
                found += [{"id": f"{source}:{pageid}:{k}", "text": p} for k, p in enumerate(_clean(raw).split("\n\n"))
                          if 30 <= len(p) <= 3000 and PAIR.search(p)]
        root.clear()
        if read == pages:
            break
    return read, found


def _diagnose(p: dict) -> tuple[str, list]:
    from voznativa.diagnose import diagnose
    return p["id"], [[d["type"], d["start"], d["end"], d["action"]] for d in diagnose(p["text"])["diagnostics"]]


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _pairs(paragraphs: list[dict]) -> list[dict]:
    """One entry for each pair; the same words around it (a page copied) count once; order by hash, not by page."""
    seen, out = set(), []
    for p in paragraphs:
        for m in PAIR.finditer(p["text"]):
            around = p["text"][max(0, m.start() - 40):m.end() + 40]
            if around not in seen:
                seen.add(around)
                out.append({"id": f"{p['id']}:{m.start()}", "start": m.start(), "paragraph": p["id"], "text": p["text"]})
    return sorted(out, key=lambda i: hashlib.sha256(f"v039q:{i['id']}".encode()).hexdigest())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("step", choices=("collect", "diagnose", "score"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--code", default=str(HERE.parents[1]))
    ap.add_argument("--name", default="new")
    ap.add_argument("--labels", type=Path)
    args = ap.parse_args()
    args.dir.mkdir(parents=True, exist_ok=True)
    sys.path[:0] = [args.code, str(HERE.parent), str(HERE)]
    if args.step == "collect":
        with ProcessPoolExecutor(3) as pool:
            parts = list(pool.map(_collect, FILES))
        paragraphs = [p for _, found in parts for p in found]
        (args.dir / "paragraphs.json").write_text(json.dumps(paragraphs, ensure_ascii=False), encoding="utf-8")
        lines = [f"{n} | {p['text'][max(0, p['start'] - 90):p['start']]}[[que que]]{p['text'][p['start'] + 7:p['start'] + 80]}"
                 .replace("\n", " ") for n, p in enumerate(_pairs(paragraphs), 1)]
        text = "\n".join(lines) + "\n"
        (args.dir / "list.txt").write_text(text, encoding="utf-8", newline="\n")
        print({f[0]: [n, len(found)] for f, (n, found) in zip(FILES, parts)}, "pairs", len(lines),
              "sha256", hashlib.sha256(text.encode()).hexdigest())
        return 0
    paragraphs = _load(args.dir / "paragraphs.json")
    if args.step == "diagnose":
        import voznativa
        assert Path(args.code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__
        (args.dir / f"{args.name}.json").write_text(json.dumps(dict(map(_diagnose, paragraphs))), encoding="utf-8")
        return 0
    old, new = _load(args.dir / "frozen.json"), _load(args.dir / "new.json")
    right = set(_load(args.labels)["not_slips"])
    named = {n for n, p in enumerate(_pairs(paragraphs), 1)
             if any(d[0] == "repeated_word" and d[1] == p["start"] for d in new[p["paragraph"]])}
    pairs = {(p["paragraph"], p["start"]) for p in _pairs(paragraphs)}
    total = len(pairs)
    slips = set(range(1, total + 1)) - right
    texts = {p["id"]: p["text"] for p in paragraphs}
    other = [i for i in old if [d for d in new[i] if not (d[0] == "repeated_word" and PAIR.match(texts[i], d[1]))] != old[i]]
    print(json.dumps({"pairs": total, "slips": len(slips), "named": len(named), "named_slips": len(named & slips),
                      "precision": round(len(named & slips) / max(1, len(named)), 4), "recall": round(len(named & slips) / max(1, len(slips)), 4),
                      "named_not_slips": sorted(named & right), "slips_not_named": sorted(slips - named),
                      "paragraphs_with_another_change": len(other),
                      "auto": sum(d[3] == "auto_fix" for v in new.values() for d in v) - sum(d[3] == "auto_fix" for v in old.values() for d in v)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
