#!/usr/bin/env python3
"""v0.35: two decisions of the maintainer. A word written twice is always suggested, never fixed alone; and "Tem" at the start of a
sentence is named only when what follows shows it means "há". Do they do that, and nothing else, on pages nobody opened for them?

* ``articles``: the Portuguese Wikipedia of 01/12/2026, pages 2,880,805 to 4,380,804 and 5,024,909 to 8,032,091;
* ``talk``: the project pages (namespace 4) of Wikinews, Wikibooks, Wikiquote, Wikisource, Wikiversity and Wikivoyage.

``collect`` keeps the paragraphs with either pattern. ``measure`` writes the whole diagnosis of one code, with the register not
declared and declared formal. ``sample`` draws the "ter" warnings to read: a random part of what the frozen code names, and a part
of what the new one keeps, mixed in the order of a hash and with no mark of which is which. ``score`` reads the labels.

    python scripts/experiments/v035_suggest_only.py collect --dir <folder outside the checkout>
    python scripts/experiments/v035_suggest_only.py measure --code <checkout> --name frozen|new --dir <folder>
    python scripts/experiments/v035_suggest_only.py sample --dir <folder>
    python scripts/experiments/v035_suggest_only.py score --labels <file> --dir <folder>

The second conference (PLAN_2.md) is for the doubled word alone, on what nobody opened for it: the articles and project pages of
the first part of the Wikipedia, and half of the books of Project Gutenberg, chosen by a hash. It reads no list.

    python scripts/experiments/v035_suggest_only.py collect --second --dir <another folder>
    python scripts/experiments/v035_suggest_only.py compare --dir <another folder>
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
DUMP_DIR = Path("~/.voznativa/dumps-20261201").expanduser()
WIKIPEDIA = "ptwiki-20261201-pages-articles{}.bz2"
DUMPS = {**{WIKIPEDIA.format(p): ("0", "articles") for p in
            ("5.xml-p2880805p4380804", "6.xml-p5024909p6524908", "6.xml-p6524909p8024908", "6.xml-p8024909p8032091")},
         **{f"pt{site}-pages-articles.xml.bz2": ("4", "talk") for site in
            ("wikinews-latest", "wikibooks-20261201", "wikiquote-20261201", "wikisource-latest", "wikiversity-20261201",
             "wikivoyage-20261201")}}
DOUBLED = re.compile(r"(?<![\w-])([^\W\d_]{1,24})[ \t]+\1\b", re.I)
TER = re.compile(r"\b(?:Tem|Tinha|Teve)\s+[^\W\d_]")
REGISTERS = {"unknown": None, "formal": {"register": {"value": "academic", "source": "explicit"}}}
RANDOM, KEPT, PER_PAGE = 150, 60, 2


def _collect(name: str) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    (space, source), found = DUMPS[name], []
    for _, page in ElementTree.iterparse(bz2.open(DUMP_DIR / name)):
        if not page.tag.endswith("}page"):
            continue
        if page.find("{*}ns").text == space and page.find("{*}redirect") is None:
            raw = page.find("{*}revision/{*}text").text or ""
            if DOUBLED.search(raw) or TER.search(raw):
                pageid = page.find("{*}id").text
                found += [{"id": f"{source}:{name.split('-')[0]}:{pageid}:{k}", "text": p}
                          for k, p in enumerate(_clean(raw).split("\n\n")) if DOUBLED.search(p) or TER.search(p)]
        page.clear()
    return found


def _collect_first_part(space: str) -> list[dict]:
    name = WIKIPEDIA.format("1.xml-p1p105695")
    DUMPS[name] = (space, {"0": "articles", "4": "talk"}[space])
    return [c for c in _collect(name) if DOUBLED.search(c["text"])]


def _collect_books(_: str) -> list[dict]:
    found = []
    for path in sorted(Path("~/.voznativa/gutenberg-pt/txt").expanduser().glob("*.txt")):
        if hashlib.sha256(f"v034:gutenberg:{path.stem}".encode()).digest()[0] % 2 == 0:              # the other half was read in v0.34
            continue
        text = path.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
        body = re.search(r"\*\*\* ?START OF[^\n]*\n(.*?)\n\*\*\* ?END OF", text, re.S)
        for k, p in enumerate(re.split(r"\n{2,}", body.group(1)) if body else []):
            p = " ".join(p.split())                                                               # the lines of a book are cut at 72
            if DOUBLED.search(p):
                found.append({"id": f"books:gutenberg:{path.stem}:{k}", "text": p})
    return found


def _compare(folder: Path) -> None:
    """The criteria of PLAN_2.md: what changed around a doubled word, and that nothing changed anywhere else."""
    old, new, n = _load(folder / "frozen.json"), _load(folder / "new.json"), Counter()
    for i in old:
        for register in REGISTERS:
            a, b = old[i][register], new[i][register]
            held = [tuple(d[1:3]) for d in b["found"] if d[0] == "repeated_word"]
            on = lambda start, end: any(start < y and x < end for x, y in held)
            n["paragraphs, in the two registers"] += 1
            n["doubled words fixed alone, before"] += sum(d[0] == "repeated_word" and d[4] == "auto_fix" for d in a["found"])
            n["1. doubled words fixed alone, after"] += sum(d[0] == "repeated_word" and d[4] == "auto_fix" for d in b["found"])
            n["1. applied by PROOFREAD, after"] += sum(f[0] == "repeated_word" for f in b["applied"])
            places = [{tuple(d[:3]) for d in m["found"] if d[0] == "repeated_word"} for m in (a, b)]
            n["2. no longer named, or newly named"] += len(places[0] ^ places[1])
            n["3. automatic fixes that touch a doubled word, after"] += sum(d[4] == "auto_fix" and on(d[1], d[2]) for d in b["found"])
            withheld = [d for d in a["found"] if d[0] != "repeated_word" and d[4] == "auto_fix" and on(d[1], d[2])]
            n["other fixes withheld because they touch one"] += len(withheld)
            keep = lambda m: [d for d in m["found"] if d[0] not in ("repeated_word", "ter_existential") and not on(d[1], d[2])]
            n["4. paragraphs where anything else is named otherwise"] += keep(a) != keep(b)
            still = [[f for f in m["applied"] if f[0] != "repeated_word" and not on(f[1], f[1] + 1)] for m in (a, b)]
            n["4. paragraphs where another fix changed"] += still[0] != still[1]
            n["other fixes made in both"] += len(still[1])
    for what, count in n.items():
        print(f"{what}: {count}")


def _use(code: str) -> None:
    sys.path.insert(0, code)
    import voznativa
    assert Path(code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__


def _measure(chunk: list[dict]) -> dict:
    from voznativa.diagnose import diagnose, proofread
    out = {}
    for c in chunk:
        out[c["id"]] = {}
        for register, context in REGISTERS.items():
            found = diagnose(c["text"], context)
            out[c["id"]][register] = {
                "found": [[d["type"], d["start"], d["end"], d["class"], d["action"], d.get("fix")] for d in found["diagnostics"]],
                "applied": [[f["type"], f["start"], f["after"]] for f in proofread(c["text"], found, "PROOFREAD")["applied"]]}
    return out


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _ter(measured: dict) -> set[str]:
    return {f"{i}:{d[1]}" for i, m in measured.items() for d in m["unknown"]["found"] if d[0] == "ter_existential"}


def _sample(folder: Path) -> list[dict]:
    texts, old, new = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}, *(_ter(_load(folder / f"{n}.json")) for n in ("frozen", "new"))
    order = sorted(old, key=lambda i: hashlib.sha256(f"v035:{i}".encode()).hexdigest())
    random, kept, said, pages, taken = [], [], set(), Counter(), Counter()
    for group, limit, pool in ((random, RANDOM, order), (kept, KEPT, [i for i in order if i in new])):
        taken.clear()
        for i in pool:
            source, page, (ident, start) = i.split(":")[0], i.rsplit(":", 2)[0], i.rsplit(":", 1)
            words = texts[ident][max(0, int(start) - 40):int(start) + 60]
            if taken[source] < limit and (i in random or words not in said and pages[page] < PER_PAGE):
                said.add(words)
                pages[page] += i not in random
                taken[source] += 1
                group.append(i)
    (folder / "groups.json").write_text(json.dumps({"random": random, "kept": kept}), encoding="utf-8")
    return [{"id": i, "text": texts[i.rsplit(":", 1)[0]], "start": int(i.rsplit(":", 1)[1])} for i in order if i in {*random, *kept}]


def _score(folder: Path, right: set[str]) -> None:
    old, new, groups = (_load(folder / f"{n}.json") for n in ("frozen", "new", "groups"))
    n = Counter()
    for i in old:
        for register in REGISTERS:
            a, b = old[i][register], new[i][register]
            n[register, "auto-fix of a doubled word, before"] += sum(d[0] == "repeated_word" and d[4] == "auto_fix" for d in a["found"])
            n[register, "auto-fix of a doubled word, after"] += sum(d[0] == "repeated_word" and d[4] == "auto_fix" for d in b["found"])
            n[register, "applied by PROOFREAD, after"] += sum(f[0] == "repeated_word" for f in b["applied"])
            places = [{tuple(d[:3]) for d in m["found"] if d[0] == "repeated_word"} for m in (a, b)]
            n[register, "doubled words named, before"] += len(places[0])
            n[register, "no longer named"] += len(places[0] - places[1])
            n[register, "newly named"] += len(places[1] - places[0])
            rest = [[d for d in m["found"] if d[0] not in ("repeated_word", "ter_existential")] for m in (a, b)]
            fixes = [[f for f in m["applied"] if f[0] != "repeated_word"] for m in (a, b)]
            n[register, "paragraphs where anything else changed"] += rest[0] != rest[1] or fixes[0] != fixes[1]
            ter = [{d[1] for d in m["found"] if d[0] == "ter_existential"} for m in (a, b)]
            n[register, "new 'ter' warnings"] += len(ter[1] - ter[0])
    for (register, what), count in n.items():
        print(f"{register:8} {what}: {count}")
    was, now = _ter(old), _ter(new)
    of = lambda x, y: f"{x} of {y}" + (f" ({x / y:.1%})" if y else "")
    for source in ("articles", "talk", ""):
        named, kept = ([i for i in groups[g] if i.startswith(source)] for g in ("random", "kept"))
        false, true = [i for i in named if i not in right], [i for i in named if i in right]
        print(source or "both", "| all warnings:", of(sum(i.startswith(source) for i in now), sum(i.startswith(source) for i in was)), "stay",
              "| random: false gone", of(sum(i not in now for i in false), len(false)), ", right kept", of(sum(i in now for i in true), len(true)),
              "| kept: right", of(sum(i in right for i in kept), len(kept)))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    parsers = {name: sub.add_parser(name) for name in ("collect", "measure", "sample", "score", "compare")}
    parsers["collect"].add_argument("--second", action="store_true")
    for p in parsers.values():
        p.add_argument("--dir", type=Path, required=True)
    parsers["measure"].add_argument("--code", required=True)
    parsers["measure"].add_argument("--name", choices=("frozen", "new"), required=True)
    parsers["score"].add_argument("--labels", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "score":
        _score(a.dir, set(_load(a.labels)["right_warnings"]))
        return 0
    if a.command == "compare":
        _compare(a.dir)
        return 0
    if a.command == "collect":
        out = a.dir / "paragraphs.json"
        with ProcessPoolExecutor(5) as pool:
            jobs = ([pool.submit(_collect_first_part, s) for s in "04"] + [pool.submit(_collect_books, "")] if a.second
                    else [pool.submit(_collect, name) for name in DUMPS])
            rows = [c for job in jobs for c in job.result()]
        print(Counter(c["id"].split(":")[0] for c in rows))
    elif a.command == "measure":
        out, cases = a.dir / f"{a.name}.json", _load(a.dir / "paragraphs.json")
        with ProcessPoolExecutor(3, initializer=_use, initargs=(a.code,)) as pool:
            rows = {k: v for part in pool.map(_measure, [cases[i::96] for i in range(96)]) for k, v in part.items()}
        print(a.name, len(rows))                              # the counts are for `score`, after the labels
    else:
        out, rows = a.dir / "list.json", _sample(a.dir)
        print(Counter(c["id"].split(":")[0] for c in rows))
    out.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
