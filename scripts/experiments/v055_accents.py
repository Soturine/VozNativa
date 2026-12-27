#!/usr/bin/env python3
"""v0.55: "à" where no article fits ("à essa oficina", "superior à 20 kg", "à serem trocadas"), the accent of "comprá-la", and the
"os" of "a solda os une", which is no article. Are the new corrections right in text nobody opened for these rules?

Two sources, both from the Portuguese Wikipedia of 01/12/2026: articles, and the pages where readers and editors talk to each other.
``collect`` keeps the paragraphs with one of the patterns and ``measure`` diagnoses them with one version. ``sample`` draws what to read
among what only one version says, one per page. ``score`` reads the labels.

    python scripts/experiments/v055_accents.py collect [--second] --dir <folder outside the checkout>
    python scripts/experiments/v055_accents.py measure --src <checkout> --name old|new [--share N] --dir <folder>
    python scripts/experiments/v055_accents.py sample --dir <folder>
    python scripts/experiments/v055_accents.py score --labels <file> --dir <folder>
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
HOME = Path("~/.voznativa").expanduser()
FILES = (("articles", "dumps-20261201/ptwiki-20261201-pages-articles5.xml-p2880805p4380804.bz2", ("0",)),
         ("articles", "dumps-20261201/ptwiki-20261201-pages-articles5.xml-p4380805p5024908.bz2", ("0",)),
         ("talk", "content-20261201/ptwiki-2026-12-01-p220p4946062.xml.bz2", ("1", "3", "5")))
# for a second attempt, if the first one fails
SECOND = (("articles", "dumps-20261201/ptwiki-20261201-pages-articles6.xml-p5024909p6524908.bz2", ("0",)),
          ("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", ("1", "3", "5")))
CANDIDATE = re.compile(r"\bàs?\s+(?:\d|ess[ae]|est[ae]|iss|ist|el[ae]|quem|cada|qua[li]|algu|nenhum|ningu|cuj|uma?\b|tod|[^\W\d_]*[aei]rem\b)"
                       r"|\bà\s+[a-zà-ú]+s\b|[^\W\d_][ae]-l[ao]s?\b|\b[oa]s\s+[a-zà-ú]+(?:e|em|enho)\b", re.I)
GROUPS = {"correction": 75, "suggestion": 40, "gone": 40}                # of each source


def _collect(job: tuple) -> list[dict]:
    """Candidate paragraphs of one export."""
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
                found += [{"id": f"{source}:{pageid}:{k}", "text": p} for k, p in enumerate(_clean(raw).split("\n\n"))
                          if len(p.split()) >= 6 and CANDIDATE.search(p)]
        root.clear()                                                    # a file of millions of pages: keep none of them
    return found


def _use(code: str) -> None:
    sys.path.insert(0, code)
    import voznativa
    assert Path(code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__


def _measure(chunk: list[dict]) -> dict:
    from voznativa.diagnose import diagnose
    return {c["id"]: [[d["type"], d["start"], d["end"], d["action"], d.get("fix")] for d in diagnose(c["text"])["diagnostics"]] for c in chunk}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def measure(folder: Path, code: Path, name: str, share: int) -> None:
    """Every paragraph would take hours: one in ``share``, chosen by its page, is enough for the sample."""
    cases = [c for c in _load(folder / "paragraphs.json") if int(hashlib.sha256(c["id"].split(":")[1].encode()).hexdigest(), 16) % share == 0]
    with ProcessPoolExecutor(5, initializer=_use, initargs=(str(code.resolve()),)) as pool:
        rows = {k: v for part in pool.map(_measure, [cases[i::200] for i in range(200)]) for k, v in part.items()}
    (folder / f"{name}.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    print(name, len(rows), "paragraphs")


def changes(folder: Path) -> dict[str, list]:
    old, new = _load(folder / "old.json"), _load(folder / "new.json")
    groups = {g: [] for g in GROUPS}
    for i in new:
        said, says = {tuple(d[:3]) for d in old[i]}, {tuple(d[:3]) for d in new[i]}
        for d in new[i]:
            if tuple(d[:3]) not in said:
                groups["correction" if d[3] == "auto_fix" else "suggestion"].append((i, *d))
        groups["gone"] += [(i, *d) for d in old[i] if tuple(d[:3]) not in says]
    return groups


def sample(folder: Path) -> list[dict]:
    texts, out = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}, []
    for group, found in changes(folder).items():
        print(group, len(found), Counter((r[0].split(":")[0], r[1]) for r in found).most_common())
        pages, taken, words = set(), Counter(), set()
        for row in sorted(found, key=lambda r: hashlib.sha256(f"v055:{group}:{r[0]}:{r[2]}".encode()).hexdigest()):
            source, page = row[0].split(":")[:2]
            text = texts[row[0]]
            near = text[row[2]:row[3] + 25]
            if taken[source] < GROUPS[group] and page not in pages and near not in words:
                pages.add(page)
                words.add(near)
                taken[source] += 1
                out.append({"n": len(out) + 1, "group": group, "id": row[0], "type": row[1], "start": row[2], "fix": row[5],
                            "text": f"{text[max(0, row[2] - 90):row[2]]}[[{text[row[2]:row[3]]}]]{text[row[3]:row[3] + 80]}".replace("\n", " ")})
    return out


def corrected(folder: Path, code: Path) -> None:
    """The corrections drawn, applied: does the comparison take any of them for a change of meaning?"""
    _use(str(code.resolve()))
    from voznativa.compare import compare
    from voznativa.diagnose import diagnose, proofread
    texts, bad = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}, []
    ids = {r["id"] for r in _load(folder / "list.json") if r["group"] == "correction"}
    for i in sorted(ids):
        mended = proofread(texts[i], diagnose(texts[i]), "PROOFREAD")["text"]
        bad += [i] if compare(texts[i], mended)["status"] == "fail" else []
    print("corrected paragraphs", len(ids), "that fail the comparison:", len(bad), bad[:10])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("collect", "measure", "sample", "score"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--second", action="store_true")
    ap.add_argument("--src", type=Path, default=HERE.parents[1])
    ap.add_argument("--name", choices=("old", "new"))
    ap.add_argument("--share", type=int, default=1)
    ap.add_argument("--labels", type=Path)
    a = ap.parse_args(argv)
    a.dir.mkdir(parents=True, exist_ok=True)
    if a.command == "collect":
        with ProcessPoolExecutor(3) as pool:
            rows = [c for found in pool.map(_collect, SECOND if a.second else FILES) for c in found]
        (a.dir / "paragraphs.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        print(Counter(c["id"].split(":")[0] for c in rows))
    elif a.command == "measure":
        measure(a.dir, a.src, a.name, a.share)
    elif a.command == "sample":
        rows = sample(a.dir)
        (a.dir / "list.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
        print(len(rows), "to read")
        corrected(a.dir, a.src)
    else:
        wrong = set(_load(a.labels)["wrong"])
        for source in ("articles", "talk"):
            for group in GROUPS:
                read = [r for r in _load(a.dir / "list.json") if r["group"] == group and r["id"].startswith(source)]
                bad = [r["n"] for r in read if r["n"] in wrong]
                print(source, group, "read", len(read), "wrong", len(bad), bad)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
