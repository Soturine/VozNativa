#!/usr/bin/env python3
"""v0.38: "plural determiner with a singular word". The warning also took a pronoun before a verb ("Ada os flagra"), "aos poucos",
a subject ("outros exigem") and words that make no plural in -s ("os sámi") for the slip. Does the new rule drop those and keep the
real ones ("nos termos de um de seus livro")?

Sources, all from the Portuguese Wikipedia of 01/12/2026, by count of pages so that they repeat. ``dev`` was read while the rule was
written; ``first`` and ``second`` are for one conference each and nobody opened them for this warning.

``collect`` keeps the paragraphs the frozen code names; a code that already has the new rule is refused. ``measure`` writes the whole
diagnosis of one code. ``sample`` draws ``random`` (what the frozen code names) and ``kept`` (what the new code still names), joins
them and only then shuffles, so that the place in the list says nothing of the group. ``score`` reads the labels.

    python scripts/experiments/v038_plural.py collect --code <frozen checkout> --pages dev|first|second --dir <folder outside the checkout>
    python scripts/experiments/v038_plural.py measure --code <checkout> --name frozen|new --dir <folder>
    python scripts/experiments/v038_plural.py sample --dir <folder>
    python scripts/experiments/v038_plural.py score --labels <file> --dir <folder>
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
TALK = "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2"
PAGES = 25000
SPACES = {"articles": ("0",), "talk": ("1", "3", "5")}
# (source, file, only after this page, pages to skip after it)
FILES = {"dev": (("articles", PART.format("3.xml-p513713p1629224"), 0, 0), ("articles", PART.format("4.xml-p1629225p2880804"), 0, 0),
                 ("talk", TALK, 5144493, 0), ("talk", TALK, 5144493, PAGES)),
         "first": (("articles", PART.format("3.xml-p513713p1629224"), 0, 2 * PAGES),
                   ("articles", PART.format("4.xml-p1629225p2880804"), 0, 2 * PAGES),
                   ("talk", TALK, 5144493, 5 * PAGES), ("talk", TALK, 5144493, 6 * PAGES)),
         "second": (("articles", PART.format("3.xml-p513713p1629224"), 0, 3 * PAGES),
                    ("articles", PART.format("4.xml-p1629225p2880804"), 0, 3 * PAGES),
                    ("talk", TALK, 5144493, 7 * PAGES), ("talk", TALK, 5144493, 8 * PAGES))}
RULE = "plural_agreement"
REGISTERS = {"unknown": None, "formal": {"register": {"value": "academic", "source": "explicit"}}}
TAKE = {"random": {"articles": 260, "talk": 160}, "kept": {"articles": 80, "talk": 60}}
PER_PAGE = 2


def _collect(job: tuple) -> list[dict]:
    from v030_doubled import _clean

    from voznativa.diagnose import _PLURAL_DETERMINERS, _SENTENCE_START_ONLY, diagnose
    (source, name, after, skip), found, root, pages = job, [], None, 0
    # a cheap look before the whole diagnosis: some plural determiner with a word that does not end in s, x or z after it
    maybe = re.compile(rf"\b(?:{'|'.join(_PLURAL_DETERMINERS | _SENTENCE_START_ONLY)})\s+(?!(?:que|de|e|da|do|em|a|o)\b)"
                       r"[^\W\d_]*[^\W\d_sxz]\b", re.I)
    for event, page in ElementTree.iterparse(bz2.open(HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = int(page.find("{*}id").text)
        if pageid > after and page.find("{*}ns").text in SPACES[source] and page.find("{*}redirect") is None:
            pages += 1
            raw = "" if pages <= skip else (page.findtext("{*}revision/{*}text") or "")[:60000]
            for k, p in enumerate(_clean(raw).split("\n\n")):
                if 60 <= len(p) <= 3000 and maybe.search(p) and any(d["type"] == RULE for d in diagnose(p, None)["diagnostics"]):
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
        assert not hasattr(diagnose, "_not_a_slip"), "collect needs the frozen code"
    assert Path(code).resolve() in Path(voznativa.__file__).resolve().parents, voznativa.__file__


def _measure(chunk: list[dict]) -> dict:
    from voznativa.diagnose import diagnose
    return {c["id"]: {r: [[d["type"], d["start"], d["end"], d["class"], d["action"]] for d in diagnose(c["text"], context)["diagnostics"]]
                      for r, context in REGISTERS.items()} for c in chunk}


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _named(measured: dict) -> dict[str, list]:
    return {f"{i}:{d[1]}": d for i, m in measured.items() for d in m["unknown"] if d[0] == RULE}


def _by_hash(ids, salt: str) -> list[str]:
    return sorted(ids, key=lambda i: hashlib.sha256(f"{salt}:{i}".encode()).hexdigest())


def _sample(folder: Path) -> list[dict]:
    texts = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}
    old, new = (_named(_load(folder / f"{n}.json")) for n in ("frozen", "new"))
    order = _by_hash(old, "v038")
    said, pages, groups = {}, Counter(), {}
    for name, pool in {"random": order, "kept": [i for i in order if i in new]}.items():
        taken, groups[name] = Counter(), []
        for i in pool:
            source, page = i.split(":")[0], i.rsplit(":", 2)[0]
            around = texts[i.rsplit(":", 1)[0]][max(0, old[i][1] - 25):old[i][2] + 25]     # a template repeats on many pages
            already = said.get(around) == i
            if taken[source] < TAKE[name][source] and (already or around not in said and pages[page] < PER_PAGE):
                said[around] = i
                pages[page] += not already
                taken[source] += 1
                groups[name].append(i)
    (folder / "groups.json").write_text(json.dumps(groups), encoding="utf-8")
    return [{"id": i, "text": texts[i.rsplit(":", 1)[0]], "start": old[i][1], "end": old[i][2]}
            for i in _by_hash({i for g in groups.values() for i in g}, "v038 list")]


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
        false, true = ([i for i in mine["random"] if (i in right) is r] for r in (False, True))
        print(source or "both", "| stay", of(sum(i.startswith(source) for i in now), sum(i.startswith(source) for i in was)),
              "| random: false gone", of(sum(i not in now for i in false), len(false)),
              "| random: right kept", of(sum(i in now for i in true), len(true)),
              "| kept that were read: right", of(sum(i in right for i in mine["kept"]), len(mine["kept"])))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    parsers = {name: sub.add_parser(name) for name in ("collect", "measure", "sample", "score")}
    for p in parsers.values():
        p.add_argument("--dir", type=Path, required=True)
    parsers["collect"].add_argument("--code", required=True)
    parsers["collect"].add_argument("--pages", choices=tuple(FILES), required=True)
    parsers["measure"].add_argument("--code", required=True)
    parsers["measure"].add_argument("--name", choices=("frozen", "new"), required=True)
    parsers["score"].add_argument("--labels", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "score":
        _score(a.dir, set(_load(a.labels)["right_warnings"]))
        return 0
    if a.command == "collect":
        out, files = a.dir / "paragraphs.json", FILES[a.pages]
        with ProcessPoolExecutor(len(files), initializer=_use, initargs=(a.code, True)) as pool:
            rows = [c for found in pool.map(_collect, files) for c in found]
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
