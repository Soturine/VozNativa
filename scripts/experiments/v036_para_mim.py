#!/usr/bin/env python3
"""v0.36: "para mim" before an infinitive. The warning says the standard asks for "eu" ("mandou o contrato para mim assinar"), but
most of what it names is right as it is ("é difícil para mim aceitar"). Does the new rule drop those and keep the slips?

Two sources nobody opened for this warning, both from the Portuguese Wikipedia of 01/12/2026:

* ``articles``: pages 2,880,805 to 5,024,908;
* ``talk``: the pages where readers and editors talk to each other (namespaces 1, 3 and 5), pages 220 to 4,946,062. They come from
  the MediaWiki Content File Exports, because the older dumps with these pages are being retired.

``collect`` keeps the paragraphs with the pattern. ``measure`` writes the whole diagnosis of one code. ``sample`` draws what to
read: a random part of what the frozen code names and a part of what the new one keeps, mixed, with no mark of which is which.
``score`` reads the labels. What is printed before the labels says nothing about the result.

    python scripts/experiments/v036_para_mim.py collect [--second] --dir <folder outside the checkout>
    python scripts/experiments/v036_para_mim.py measure --code <checkout> --name frozen|new --dir <folder>
    python scripts/experiments/v036_para_mim.py sample --dir <folder>
    python scripts/experiments/v036_para_mim.py score --labels <file> --dir <folder>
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
# the second attempt, when the first one failed: pages nobody opened for this warning either
SECOND = (("articles", "dumps-20261201/ptwiki-20261201-pages-articles4.xml-p1629225p2880804.bz2", ("0",)),
          ("articles", "dumps-20261201/ptwiki-20261201-pages-articles6.xml-p5024909p6524908.bz2", ("0",)),
          ("articles", "dumps-20261201/ptwiki-20261201-pages-articles6.xml-p6524909p8024908.bz2", ("0",)),
          ("articles", "dumps-20261201/ptwiki-20261201-pages-articles6.xml-p8024909p8032091.bz2", ("0",)),
          ("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", ("1", "3", "5")))
CANDIDATE = re.compile(r"\bpr?a(?:ra)?\s+mim\s+[^\W\d_]+r\b", re.I)
RULE = "para_mim_infinitive"
REGISTERS = {"unknown": None, "formal": {"register": {"value": "academic", "source": "explicit"}}}
RANDOM, KEPT, PER_PAGE = {"articles": 100, "talk": 200}, 60, 2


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
                found += [{"id": f"{source}:{pageid}:{k}", "text": p} for k, p in enumerate(_clean(raw).split("\n\n")) if CANDIDATE.search(p)]
        root.clear()                                                    # a file of millions of pages: keep none of them
    return found


def _use(code: str) -> None:
    sys.path.insert(0, code)
    import voznativa
    assert Path(code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__


def _measure(chunk: list[dict]) -> dict:
    from voznativa.diagnose import diagnose
    return {c["id"]: {r: [[d["type"], d["start"], d["end"], d["class"], d["action"]] for d in diagnose(c["text"], context)["diagnostics"]]
                      for r, context in REGISTERS.items()} for c in chunk}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _named(measured: dict) -> set[str]:
    return {f"{i}:{d[1]}" for i, m in measured.items() for d in m["unknown"] if d[0] == RULE}


def _sample(folder: Path) -> list[dict]:
    texts = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}
    old, new = (_named(_load(folder / f"{n}.json")) for n in ("frozen", "new"))
    order = sorted(old, key=lambda i: hashlib.sha256(f"v036:{i}".encode()).hexdigest())
    said, pages, groups = set(), Counter(), {"random": [], "kept": []}
    for name, pool in (("random", order), ("kept", [i for i in order if i in new])):
        taken = Counter()
        for i in pool:
            source, page, (ident, start) = i.split(":")[0], i.rsplit(":", 2)[0], i.rsplit(":", 1)
            words = texts[ident][max(0, int(start) - 40):int(start) + 60]
            already = i in groups["random"]
            if taken[source] < (RANDOM[source] if name == "random" else KEPT) and (already or words not in said and pages[page] < PER_PAGE):
                said.add(words)
                pages[page] += not already
                taken[source] += 1
                groups[name].append(i)
    (folder / "groups.json").write_text(json.dumps(groups), encoding="utf-8")
    drawn = {*groups["random"], *groups["kept"]}
    return [{"id": i, "text": texts[i.rsplit(":", 1)[0]], "start": int(i.rsplit(":", 1)[1])} for i in order if i in drawn]


def _score(folder: Path, right: set[str]) -> None:
    old, new, groups = (_load(folder / f"{n}.json") for n in ("frozen", "new", "groups"))
    others = lambda found: [d for d in found if d[0] != RULE]
    print("paragraphs where anything else changed:", sum(others(old[i][r]) != others(new[i][r]) for i in old for r in REGISTERS))
    print("new warnings:", sum(len({tuple(d) for d in new[i][r] if d[0] == RULE} - {tuple(d) for d in old[i][r] if d[0] == RULE})
                               for i in old for r in REGISTERS))
    was, now = _named(old), _named(new)
    of = lambda x, y: f"{x} of {y}" + (f" ({x / y:.1%})" if y else "")
    for source in ("articles", "talk", ""):
        named, kept = ([i for i in groups[g] if i.startswith(source)] for g in ("random", "kept"))
        false, true = [i for i in named if i not in right], [i for i in named if i in right]
        print(source or "both", "| stay", of(sum(i.startswith(source) for i in now), sum(i.startswith(source) for i in was)),
              "| random: false gone", of(sum(i not in now for i in false), len(false)), ", right kept", of(sum(i in now for i in true), len(true)),
              "| kept that were read: right", of(sum(i in right for i in kept), len(kept)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    parsers = {name: sub.add_parser(name) for name in ("collect", "measure", "sample", "score")}
    for p in parsers.values():
        p.add_argument("--dir", type=Path, required=True)
    parsers["collect"].add_argument("--second", action="store_true")
    parsers["measure"].add_argument("--code", required=True)
    parsers["measure"].add_argument("--name", choices=("frozen", "new"), required=True)
    parsers["score"].add_argument("--labels", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "score":
        _score(a.dir, set(_load(a.labels)["right_warnings"]))
        return 0
    if a.command == "collect":
        out = a.dir / "paragraphs.json"
        with ProcessPoolExecutor(5) as pool:
            rows = [c for found in pool.map(_collect, SECOND if a.second else FILES) for c in found]
        print(Counter(c["id"].split(":")[0] for c in rows))
    elif a.command == "measure":
        out, cases = a.dir / f"{a.name}.json", _load(a.dir / "paragraphs.json")
        with ProcessPoolExecutor(4, initializer=_use, initargs=(a.code,)) as pool:
            rows = {k: v for part in pool.map(_measure, [cases[i::32] for i in range(32)]) for k, v in part.items()}
        print(a.name, len(rows))
    else:
        out, rows = a.dir / "list.json", _sample(a.dir)
        print(Counter(c["id"].split(":")[0] for c in rows))
    out.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
