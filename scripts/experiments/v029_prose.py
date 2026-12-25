#!/usr/bin/env python3
"""v0.29: what does it cost that PROOFREAD holds back inside a passage that may be a quotation?

In every paragraph, one word of the prose is written twice, one text at a time, and the diagnosis says whether PROOFREAD
fixes it by itself (``compare`` is the same in both versions). ``where``: ``listed`` when the word is inside a passage ``v027_quotes.py list`` finds, ``quoted`` when
it is inside another quotation, ``prose`` otherwise. ``published``: the formal errors of the text as it is, with the action.
Two versions are compared case by case (``diff``). Output goes outside the checkout (it holds passages of the corpora).

    python scripts/experiments/v029_prose.py measure --code <checkout> --out <file> --corpora fire-trial-news ...
    python scripts/experiments/v029_prose.py diff <frozen file> <new file>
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


def measure(path: Path) -> dict:
    from voznativa.diagnose import diagnose
    cases, published = {}, {}
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        text, name = item["text"], item["id"]
        listed = [(a, b) for _, a, b in v027.broken(text) + v027.nested(text)]
        quoted = [(q.start, q.end) for q in v025._spans(text)]
        for p in v027.PARAGRAPH.finditer(text):
            m = v027.v026._WORD.search(text, *p.span())
            if not m:
                continue
            slip = text[:m.end()] + " " + m.group(0) + text[m.end():]
            done = v025._action(diagnose(slip), m.start(), m.end() + 1 + len(m.group(0))) == "auto_fix"
            where = next((w for w, spans in (("listed", listed), ("quoted", quoted)) if any(a <= m.start() < b for a, b in spans)),
                         "prose")
            cases[f"{name}:{m.start()}"] = [where, done,
                                            text[max(0, m.start() - 40):m.end() + 40]]
        for d in diagnose(text)["diagnostics"]:
            if d["type"] == "repeated_word" or d["class"] in ("formal_error", "possible_contextual_error"):
                published[f"{name}:{d['start']}:{d['type']}"] = [d["action"], text[max(0, d["start"] - 60):d["end"] + 60]]
    return {"cases": cases, "published": published}


def diff(frozen: dict, new: dict) -> None:
    for corpus, a in frozen.items():
        b, n = new[corpus], Counter()
        assert a["cases"].keys() == b["cases"].keys()
        for key, (where, done, context) in a["cases"].items():
            n[where + ".n"] += 1
            n[where + ".frozen"] += done
            n[where + ".new"] += b["cases"][key][1]
            if done != b["cases"][key][1] and where == "prose":
                print("PROSE", key, done, "->", b["cases"][key][1], repr(context))
        for key in sorted(a["published"].keys() | b["published"].keys()):
            x, y = a["published"].get(key, ["-"]), b["published"].get(key, ["-"])
            if x[0] != y[0]:
                print("PUBLISHED", key, x[0], "->", y[0], repr((y + x)[1] if len(y) > 1 else x[1]))
        print(corpus, dict(sorted(n.items())))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    m = sub.add_parser("measure")
    m.add_argument("--code", required=True)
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
    report = {c: measure(Path("~/.voznativa").expanduser() / c / "items.jsonl") for c in args.corpora}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
