#!/usr/bin/env python3
"""v0.37: "narration switches from preterite to present". The warning took any word that looks like a verb for one ("durante",
"não"), and any present for a slip ("O município faz limite com..."). Does the new rule drop those and keep the real switches
("Em 1941 mudou-se para Lisboa. Em 1946 casa com...")?

Sources nobody opened for this warning, all from the Portuguese Wikipedia of 01/12/2026, by count of pages so that they repeat:

* ``articles``: the first ``PAGES`` articles of three parts of the dump;
* ``talk``: ``PAGES`` talk pages (namespaces 1, 3 and 5) after page 5,144,493, where the development scan stopped.

The first list was thrown away before any label: ``collect`` had run with the new code, so it held only what that code keeps. Now
the code is an argument, a code that already has the new rule is refused, and the pages are others (PLAN_2.md of the round). The second attempt reads the
pages after those of the first (PLAN_3.md).

``collect`` keeps the paragraphs the frozen code names. ``measure`` writes the whole diagnosis of one code. ``sample`` draws what
to read, mixed, with no mark of where each comes from: ``random`` (what the frozen code names), ``marked`` (the same, but only where
the named sentence opens with a date, "depois" or "ele/ela", because real switches are rare) and ``kept`` (what the new code still
names). ``score`` reads the labels.

    python scripts/experiments/v037_tense_switch.py collect --code <frozen checkout> --dir <folder outside the checkout>
    python scripts/experiments/v037_tense_switch.py measure --code <checkout> --name frozen|new --dir <folder>
    python scripts/experiments/v037_tense_switch.py sample --dir <folder>
    python scripts/experiments/v037_tense_switch.py score --labels <file> --dir <folder>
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
PART = "dumps-20261201/ptwiki-20261201-pages-articles{}.bz2"
PAGES = 40000
# (source, file, namespaces, only after this page, pages to skip after it: those already opened)
FILES = (("articles", PART.format("2.xml-p105696p513712"), ("0",), 0, PAGES), ("articles", PART.format("5.xml-p2880805p4380804"), ("0",), 0, PAGES),
         ("articles", PART.format("6.xml-p5024909p6524908"), ("0",), 5144493, PAGES),
         ("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", ("1", "3", "5"), 5144493, 2 * PAGES))
RULE = "tense_switch"
REGISTERS = {"unknown": None, "formal": {"register": {"value": "academic", "source": "explicit"}}}
MARKED = re.compile(r"^\W*(?:Ele|Ela|Eles|Elas)\b|^.{0,60}?\b(?:1\d{3}|20[0-2]\d|depois|seguinte|seguida|mais\s+tarde)\b", re.I | re.S)
TAKE = {"random": {"articles": 200, "talk": 100}, "marked": {"articles": 240, "talk": 0}, "kept": {"articles": 60, "talk": 20}}
PER_PAGE = 2


def _collect(job: tuple) -> list[dict]:
    from v030_doubled import _clean

    from voznativa.diagnose import _tense_mix
    (source, name, spaces, after, skip), found, root, pages = job, [], None, 0
    for event, page in ElementTree.iterparse(bz2.open(HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = int(page.find("{*}id").text)
        if pageid > after and page.find("{*}ns").text in spaces and page.find("{*}redirect") is None:
            pages += 1
            raw = "" if pages <= skip else (page.findtext("{*}revision/{*}text") or "")[:60000]
            for k, p in enumerate(_clean(raw).split("\n\n")):
                if 60 <= len(p) <= 3000 and _tense_mix(p, False):
                    found.append({"id": f"{source}:{pageid}:{k}", "text": p})
        root.clear()
        if pages == PAGES + skip:
            break
    assert pages == PAGES + skip, f"{name}: only {pages} pages"
    return found


def _use(code: str, frozen: bool = False) -> None:
    sys.path[:0] = [code, str(HERE.parent), str(HERE)]
    import voznativa
    if frozen:
        from voznativa import diagnose
        assert not hasattr(diagnose, "_tells_event"), "collect needs the frozen code"
    assert Path(code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__


def _measure(chunk: list[dict]) -> dict:
    from voznativa.diagnose import diagnose
    return {c["id"]: {r: [[d["type"], d["start"], d["end"], d["class"], d["action"]] for d in diagnose(c["text"], context)["diagnostics"]]
                      for r, context in REGISTERS.items()} for c in chunk}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _named(measured: dict) -> dict[str, list]:
    return {f"{i}:{d[1]}": d for i, m in measured.items() for d in m["unknown"] if d[0] == RULE}


def _sample(folder: Path) -> list[dict]:
    texts = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}
    old, new = (_named(_load(folder / f"{n}.json")) for n in ("frozen", "new"))
    order = sorted(old, key=lambda i: hashlib.sha256(f"v037:{i}".encode()).hexdigest())
    sentence = {i: texts[i.rsplit(":", 1)[0]][old[i][1]:old[i][2]] for i in order}
    pools = {"random": order, "marked": [i for i in order if MARKED.search(sentence[i])], "kept": [i for i in order if i in new]}
    said, pages, groups = {}, Counter(), {}
    for name, pool in pools.items():
        taken, groups[name] = Counter(), []
        for i in pool:
            source, page = i.split(":")[0], i.rsplit(":", 2)[0]
            words = sentence[i][:80]
            already = said.get(words) == i
            if taken[source] < TAKE[name][source] and (already or words not in said and pages[page] < PER_PAGE):
                said[words] = i
                pages[page] += not already
                taken[source] += 1
                groups[name].append(i)
    (folder / "groups.json").write_text(json.dumps(groups), encoding="utf-8")
    drawn = {i for g in groups.values() for i in g}
    return [{"id": i, "text": texts[i.rsplit(":", 1)[0]], "start": old[i][1], "end": old[i][2]} for i in order if i in drawn]


def _score(folder: Path, right: set[str]) -> None:
    old, new, groups = (_load(folder / f"{n}.json") for n in ("frozen", "new", "groups"))

    def rest(found):
        return [d for d in found if d[0] != RULE]
    print("paragraphs where anything else changed:", sum(rest(old[i][r]) != rest(new[i][r]) for i in old for r in REGISTERS))
    print("new warnings:", sum(len({tuple(d) for d in new[i][r] if d[0] == RULE} - {tuple(d) for d in old[i][r] if d[0] == RULE})
                               for i in old for r in REGISTERS))
    was, now = _named(old), _named(new)

    def of(x, y):
        return f"{x} of {y}" + (f" ({x / y:.1%})" if y else "")
    for source in ("articles", "talk", ""):
        mine = {g: [i for i in groups[g] if i.startswith(source)] for g in groups}
        false = [i for i in mine["random"] if i not in right]
        true = [i for i in {*mine["random"], *mine["marked"]} if i in right]
        print(source or "both", "| stay", of(sum(i.startswith(source) for i in now), sum(i.startswith(source) for i in was)),
              "| random: false gone", of(sum(i not in now for i in false), len(false)),
              "| random and marked: right kept", of(sum(i in now for i in true), len(true)),
              "| kept that were read: right", of(sum(i in right for i in mine["kept"]), len(mine["kept"])))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    parsers = {name: sub.add_parser(name) for name in ("collect", "measure", "sample", "score")}
    for p in parsers.values():
        p.add_argument("--dir", type=Path, required=True)
    parsers["collect"].add_argument("--code", required=True)
    parsers["measure"].add_argument("--code", required=True)
    parsers["measure"].add_argument("--name", choices=("frozen", "new"), required=True)
    parsers["score"].add_argument("--labels", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "score":
        _score(a.dir, set(_load(a.labels)["right_warnings"]))
        return 0
    if a.command == "collect":
        out = a.dir / "paragraphs.json"
        with ProcessPoolExecutor(len(FILES), initializer=_use, initargs=(a.code, True)) as pool:
            rows = [c for found in pool.map(_collect, FILES) for c in found]
        print(Counter(c["id"].split(":")[0] for c in rows))
    elif a.command == "measure":
        out, cases = a.dir / f"{a.name}.json", _load(a.dir / "paragraphs.json")
        with ProcessPoolExecutor(3, initializer=_use, initargs=(a.code,)) as pool:
            rows = {k: v for part in pool.map(_measure, [cases[i::60] for i in range(60)]) for k, v in part.items()}
        print(a.name, len(rows))
    else:
        out, rows = a.dir / "list.json", _sample(a.dir)
        print(Counter(c["id"].split(":")[0] for c in rows))
    out.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
