#!/usr/bin/env python3
"""v0.57: "devido as chuvas", "a dois anos atrás", "os mesmo artigos", "uma vez definida as rotas", "existe algumas diferenças". The participle ("definida as rotas") failed and left the program.
Are the new suggestions right in text nobody opened for these rules?

    python scripts/experiments/v057_slips.py collect --split dev|conf|second --dir <folder outside the checkout>
    python scripts/experiments/v057_slips.py measure --src <checkout> --name old|new [--share N] --dir <folder>
    python scripts/experiments/v057_slips.py sample --dir <folder>
    python scripts/experiments/v057_slips.py score --labels <file> --dir <folder>
"""
from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from v055_accents import HOME, _load, _use, changes, measure  # noqa: E402

DUMPS, TALK = "dumps-20261201/", ("1", "3", "5")
SPLITS = {
    "dev": [(name[2:], DUMPS + f"{name}-pages-articles.xml.bz2", ("0", *TALK)) for name in
            ("ptwikibooks-20261201", "ptwikiversity-20261201", "ptwikinews-latest", "ptwikivoyage-20261201")],
    "conf": [("articles", DUMPS + "ptwiki-20261201-pages-articles6.xml-p6524909p8024908.bz2", ("0",)),
             ("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", TALK)],
    "second": [("articles", DUMPS + "ptwiki-20261201-pages-articles4.xml-p1629225p2880804.bz2", ("0",)),
               ("talk", "content-20261201/ptwiki-2026-12-01-p220p4946062.xml.bz2", TALK)],
}
MANY = r"(?:\d[\d.,]*|uma?|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|\w+nta|vinte|cem|muit[oa]s?|pouc[oa]s?|algu(?:ns|mas)|vári[oa]s|tant[oa]s)"
CANDIDATE = re.compile(rf"\bdevido\s+(?:o|os|as)\s|\ba\s+(?:\w+\s+de\s+)?{MANY}\s+(?:mil(?:hões de)?\s+)?\w+\s+atrás\b|\ba\s+muitos?\s+(?:tempo|anos)\b"
                       r"|\b(?:os|as|dos|das|aos|às|pelos|pelas)\s+(?:mesm|própri|outr|primeir|últim|nov)[oa]\s|\b[oa]s\s+principal\s|\bexisti?[ea]?(?:u|rá)?\s+(?:dois|duas|três|quatro|cinco|muit|vári|algu|divers|inúmer|pouc)"
                       r"|(?:\b(?:uma vez|após|depois de)\s+\w+|[.;,(]\s+\w+(?:ad|íd|eit|ist)[oa]|^\w+(?:ad|íd|eit|ist)[oa])\s+(?:os|as)\s", re.I | re.M)
TAKE = 60                                                               # of each kind of suggestion and source


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    (source, name, spaces), found, root = job, [], None
    for event, page in ElementTree.iterparse(bz2.open(HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None:
            raw = page.findtext("{*}revision/{*}text") or ""
            if CANDIDATE.search(raw):
                pageid = page.find("{*}id").text
                found += [{"id": f"{source}:{pageid}:{k}", "text": p} for k, p in enumerate(_clean(raw).split("\n\n")) if len(p.split()) >= 6 and CANDIDATE.search(p)]
        root.clear()
    return found


def sample(folder: Path, take: int) -> list[dict]:
    texts, out, seen, taken = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}, [], set(), Counter()
    groups = changes(folder)
    new = _load(folder / "new.json")
    lost = [r for r in groups.pop("gone") if not any(d[1] < r[3] and r[2] < d[2] for d in new[r[0]])]
    print("only the old version says, with nothing in its place:", len(lost), [(r[0], r[1], texts[r[0]][r[2]:r[3]]) for r in lost[:20]])
    found = [r for rows in groups.values() for r in rows]
    print(Counter((r[0].split(":")[0], r[1], r[4]) for r in found).most_common())
    for row in sorted(found, key=lambda r: hashlib.sha256(f"v057:{r[0]}:{r[2]}".encode()).hexdigest()):
        source, page = row[0].split(":")[:2]
        text = texts[row[0]]
        around = text[row[2]:row[3] + 25]
        if taken[source, row[1]] < take and (page, row[1]) not in seen and around not in seen:
            seen |= {(page, row[1]), around}
            taken[source, row[1]] += 1
            out.append({"n": len(out) + 1, "id": row[0], "type": row[1], "action": row[4], "fix": row[5],
                        "text": f"{text[max(0, row[2] - 80):row[2]]}[[{text[row[2]:row[3]]}]]{text[row[3]:row[3] + 60]}".replace("\n", " ")})
    return out


def corrected(folder: Path, code: Path) -> None:
    """Every paragraph with a new correction, corrected: does the comparison take it for a change of meaning?"""
    _use(str(code.resolve()))
    from voznativa.compare import compare
    from voznativa.diagnose import diagnose, proofread
    texts, bad = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}, []
    ids = sorted({r[0] for r in changes(folder)["correction"]})
    for i in ids:
        mended = proofread(texts[i], diagnose(texts[i]), "PROOFREAD")["text"]
        bad += [i] if compare(texts[i], mended)["status"] == "fail" else []
    print("corrected paragraphs", len(ids), "that fail the comparison:", len(bad), bad[:10])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("collect", "measure", "sample", "score"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--split", choices=SPLITS, default="dev")
    ap.add_argument("--src", type=Path, default=HERE.parent.parent)
    ap.add_argument("--name", default="new")
    ap.add_argument("--share", type=int, default=1)
    ap.add_argument("--take", type=int, default=TAKE)
    ap.add_argument("--labels", type=Path)
    a = ap.parse_args(argv)
    a.dir.mkdir(parents=True, exist_ok=True)
    if a.command == "collect":
        with ProcessPoolExecutor(3) as pool:
            rows = [c for found in pool.map(_collect, SPLITS[a.split]) for c in found]
        (a.dir / "paragraphs.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        print(Counter(c["id"].split(":")[0] for c in rows))
    elif a.command == "measure":
        measure(a.dir, a.src, a.name, a.share)
    elif a.command == "sample":
        rows = sample(a.dir, a.take)
        (a.dir / "list.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
        print(len(rows), "to read")
        corrected(a.dir, a.src)
    else:
        wrong, by = set(json.loads(a.labels.read_text(encoding="utf-8"))["wrong"]), Counter()
        for r in _load(a.dir / "list.json"):
            by[r["type"], "read"] += 1
            by[r["type"], "wrong"] += r["n"] in wrong
        for kind in sorted({k for k, _ in by}):
            print(kind, by[kind, "wrong"], "wrong of", by[kind, "read"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
