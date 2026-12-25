#!/usr/bin/env python3
"""v0.39: how often does ``compare`` ask about a quotation when only the prose around it changed?

In every paragraph one word is taken out, one text at a time, and both versions compare. ``listed``: the word is inside a passage that
``v027_quotes.py list`` finds (a person says which of those are no quotation, with ``--not-quotations``: ``forgotten``); ``quoted``:
inside another quotation; ``prose``: anywhere else. ``diff`` shows, case by case, what the new version adds, and that it takes nothing
away. Output goes outside the checkout (it holds passages of the corpora).

    python scripts/experiments/v039_prose.py measure --code <checkout> --not-quotations <file> --out <file> --corpora fire-trial-news ...
    python scripts/experiments/v039_prose.py diff <frozen file> <new file>
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import v025_conference as v025
import v027_quotes as v027

PER_TEXT = 12


def measure(path: Path, forgotten: set[str]) -> dict:
    from voznativa.compare import compare
    cases = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        text, name = item["text"], item["id"]
        passages = [(a, b, "forgotten" if f"{name}:{a}" in forgotten else "listed") for _, a, b in v027.broken(text) + v027.nested(text)]
        passages += [(q.start, q.end, "quoted") for q in v025._spans(text)]
        paragraphs = list(v027.PARAGRAPH.finditer(text))
        for p in paragraphs[::max(1, -(-len(paragraphs) // PER_TEXT))]:                 # spread over a long text
            m = v027.v026._WORD.search(text, *p.span())
            if not m:
                continue
            where = next((w for a, b, w in passages if a <= m.start() < b), "prose")
            report = compare(text, text[:m.start()].rstrip(" ") + text[m.end():])
            cases[f"{name}:{m.start()}"] = [where, report["status"], [[i["code"], i["severity"], i.get("type")] for i in report["issues"]],
                                            text[max(0, m.start() - 60):m.end() + 60]]
    return cases


def diff(frozen: dict, new: dict) -> None:
    total = Counter()
    for corpus, a in frozen.items():
        b, n = new[corpus], Counter()
        assert a.keys() == b.keys()
        for key, (where, status, issues, context) in a.items():
            asked = [i for i in b[key][2] if i[0].startswith("maybe_quotation")]
            n[where + ".n"] += 1
            n[where + ".asked"] += bool(asked)
            n[where + ".to_review"] += status != b[key][1]
            n["other_change"] += [i for i in b[key][2] if i not in asked] != issues
            if asked and where == "prose":
                print("PROSE", key, status, "->", b[key][1], repr(context))
        total += n
        print(corpus, dict(sorted(n.items())))
    print("TOTAL", dict(sorted(total.items())), "other_change", total["other_change"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    m = sub.add_parser("measure")
    m.add_argument("--code", required=True)
    m.add_argument("--not-quotations", required=True)
    m.add_argument("--out", required=True)
    m.add_argument("--corpora", nargs="+", required=True, help="folder names under ~/.voznativa")
    d = sub.add_parser("diff")
    d.add_argument("files", nargs=2)
    args = ap.parse_args(argv)
    if args.what == "diff":
        diff(*(json.loads(Path(f).read_text(encoding="utf-8")) for f in args.files))
        return 0
    code, out = Path(args.code).resolve(), Path(args.out).expanduser().resolve()
    if ROOT in out.parents:
        raise SystemExit("--out must be outside the checkout (it holds passages of the corpora)")
    sys.path.insert(0, str(code))
    import voznativa
    if code not in Path(voznativa.__file__).resolve().parents:
        raise SystemExit(f"measured {voznativa.__file__}, not {code}")
    forgotten = set(json.loads(Path(args.not_quotations).read_text(encoding="utf-8")))
    report = {c: measure(Path("~/.voznativa").expanduser() / c / "items.jsonl", forgotten) for c in args.corpora}
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
