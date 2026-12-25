#!/usr/bin/env python3
"""v0.27: does ``compare`` report a change inside a quotation whose marks do not pair inside one paragraph?

Three kinds, found by this script's own reading of the marks (the same for every version of the code):

* ``mixed``: one kind of mark opens and another closes, in the same paragraph (“assim", "assim”);
* ``nested``: straight marks inside straight marks ("a "b" c"), read by their neighbours (``PLAN_3.md``).
* ``cross``: it opens in a paragraph and closes in a later one. Each paragraph between may open again (“a / “b”).

Finding them needs a reading, and a mark somebody forgot looks like a quotation that goes on. So ``list`` writes what was
found, a person reads it and says what is not a quotation (``--not-quotations``, a JSON list of ``id:start``), before any
version of the code is measured on it.

``measure`` counts apart, as ``doubtful``, a crossing one of two paragraphs that both open (``v0.28/PLAN_3.md``): it may be
two speeches, the first without its closing mark.

``measure`` makes one change at a time, those of ``v026_quotes.py``, in every quotation of the two kinds. ``seen``: an
issue about a quotation, major or critical; ``any``: any major or critical issue. In a false one, nothing is counted as
due; it is only checked whether the code protects it whole (``false.joined``).

Controls, where no word of a quotation changed, so no issue may be about one:

* ``same``; ``repaired`` (the marks of a mixed one written as a pair); ``merged`` (the paragraphs of a crossing one
  joined, the marks that opened again left out);
* ``after``: the first plain word of the prose after the quotation, in its paragraph, taken out. It says whether prose
  got protected with the quotation.

``spans`` keeps every passage the measured code protects as a quotation, in every text, so two versions can be compared.
Output goes outside the checkout (it holds passages of the corpora).

    python scripts/experiments/v027_quotes.py list --out <file> --corpora fire-trial-news ...
    python scripts/experiments/v027_quotes.py measure --code <checkout> --not-quotations <file> --out <file> --corpora ...
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import v026_quotes as v026

PARAGRAPH = re.compile(r"(?:[^\n]|\n(?![ \t]*\n))+")
MARK = re.compile(r"[“”«»\"]")
PAIRS = ("“”", "«»", '""')
_CLOSES = re.compile(r"[,;:)!?]|\.(?!\.)")
REOPENED = re.compile(r"(\n[ \t]*\n\s*)[“«\"]")


def _role(text: str, i: int) -> str:
    """What a mark does: curly and angle ones say it, unless a comma or a full stop follows (turno“, diz); a straight
    one by its neighbours."""
    if _CLOSES.match(text, i + 1):
        return "close"
    if text[i] in "“«":
        return "open"
    if text[i] in "”»":
        return "close"
    before, after = text[i - 1] if i else " ", text[i + 1] if i + 1 < len(text) else " "
    if (before.isspace() or before in "([—–-") and not after.isspace():
        return "open"
    return "close" if not before.isspace() and not after.isalnum() else "unclear"


def broken(text: str) -> list[tuple[str, int, int]]:
    """``(kind, start, end)`` of the quotations whose marks do not pair inside a paragraph."""
    out, opened, crossed = [], None, False
    for p in PARAGRAPH.finditer(text):
        for m in MARK.finditer(p.group(0)):
            i = p.start() + m.start()
            role = _role(text, i)
            if role == "unclear":
                opened, crossed = None, False
            elif role == "open":
                if crossed and text[i] == text[opened] and not text[p.start():i].strip():
                    continue
                opened, crossed = i, False
            elif opened is not None:
                pairs = text[opened] + text[i] in PAIRS
                if crossed or not pairs:
                    out.append(("cross" if crossed else "mixed", opened, i + 1))
                opened, crossed = None, False
        crossed = opened is not None
    return out


def doubtful(quotation: str) -> bool:
    """“a / “b”: two paragraphs, and both open."""
    parts = re.split(r"\n[ \t]*\n", quotation)
    return len(parts) == 2 and parts[1].lstrip()[:1] == quotation[0]


def nested(text: str) -> list[tuple[str, int, int]]:
    """``(kind, start, end)`` of the quotations between straight marks that hold another one between straight marks."""
    out = []
    for p in PARAGRAPH.finditer(text):
        stack: list[list[int]] = []                                           # [where it opens, how many inside]
        found = []
        for m in re.finditer('"', p.group(0)):
            i = p.start() + m.start()
            role = _role(text, i)
            if role == "unclear":
                found = []
                break
            if role == "open":
                stack.append([i, 0])
            elif stack:
                start, inside = stack.pop()
                if inside:
                    found = [f for f in found if f[1] < start] + [("nested", start, i + 1)]
                if stack:
                    stack[-1][1] += 1
        out += found
    return out


def _altered(text: str, start: int, end: int) -> bool | None:
    """Whether PROOFREAD, as the command line delivers it, changes the quotation when a word of it is written twice."""
    from voznativa.compare import compare
    from voznativa.diagnose import diagnose, proofread
    m = v026._WORD.search(text, start + 2, end - 1)
    if not m:
        return None
    slip = text[:m.end()] + " " + m.group(0) + text[m.end():]
    quotation = slip[start:end + 1 + len(m.group(0))]
    fixed = proofread(slip, diagnose(slip), "PROOFREAD")
    return bool(fixed["applied"]) and compare(slip, fixed["text"])["status"] != "fail" and quotation not in fixed["text"]


def controls(text: str, kind: str, start: int, end: int) -> dict[str, str]:
    out = {"same": text}
    inner = text[start + 1:end - 1]
    if kind not in ("cross", "doubtful"):
        out["repaired"] = text[:start] + "“" + inner + "”" + text[end:]
    else:
        out["merged"] = text[:start + 1] + re.sub(r"\s*\n\s*", " ", REOPENED.sub(r"\1", inner)) + text[end - 1:]
    stop = re.search(r"\n[ \t]*\n|[“«\"]", text[end:])
    if after := v026._NOT_A_MONTH.search(text, end, end + stop.start() if stop else len(text)):
        out["after"] = text[:after.start()].rstrip(" ") + text[after.end():]
    return out


def _protected(text: str) -> list[list[int]]:
    from voznativa.spans import extract
    return [[s.start, s.end] for s in extract(text) if s.type == "quote"]


def measure(path: Path, false: set[str]) -> dict:
    counts, missed, alarms, after, spans = Counter(), [], [], {}, {}
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        text, name = item["text"], item["id"]
        spans[name] = _protected(text)
        for kind, start, end in broken(text) + nested(text):
            where = f"{name}:{start}"
            if where in false:
                counts["false.n"] += 1
                counts["false.doubtful"] += kind == "cross" and doubtful(text[start:end])
                counts["false.joined"] += [start, end] in spans[name]
                continue
            if kind == "cross" and doubtful(text[start:end]):
                kind = "doubtful"
            counts[f"{kind}.n"] += 1
            counts[f"{kind}.protected"] += [start, end] in spans[name]
            if (altered := _altered(text, start, end)) is not None:
                counts[f"{kind}.proofread.n"] += 1
                counts[f"{kind}.proofread.altered"] += altered
            for change, changed in v026.changes(text, start, end).items():
                status, issues = v026._issues(text, changed)
                heavy = [i for i in issues if i[1] in ("major", "critical")]
                seen = any(i[2] == "quote" for i in heavy)
                counts[f"{kind}.{change}.n"] += 1
                counts[f"{kind}.{change}.seen"] += seen
                counts[f"{kind}.{change}.any"] += bool(heavy)
                if not seen:
                    missed.append({"where": where, "kind": kind, "change": change, "status": status, "issues": issues[:6],
                                   "quotation": text[start:end]})
            for control, changed in controls(text, kind, start, end).items():
                status, issues = v026._issues(text, changed)
                about = [i for i in issues if i[2] == "quote"]
                counts[f"control.{kind}.{control}.n"] += 1
                counts[f"control.{kind}.{control}.quote_issue"] += bool(about)
                if about:
                    alarms.append({"where": where, "control": control, "status": status, "issues": about[:4]})
                if control == "after":
                    after[where] = [status, sorted(map(str, issues))]
    return {"counts": dict(sorted(counts.items())), "missed": missed, "alarms": alarms, "after": after, "spans": spans}


def found(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        out += [{"where": f"{item['id']}:{a}", "kind": kind, "before": item["text"][max(0, a - 80):a],
                 "quotation": item["text"][a:b], "after": item["text"][b:b + 80]} for kind, a, b in broken(item["text"]) + nested(item["text"])]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("list", "measure"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--corpora", nargs="+", required=True, help="folder names under ~/.voznativa")
    ap.add_argument("--code", default=str(ROOT), help="checkout whose code is measured (default: this one)")
    ap.add_argument("--not-quotations", help="JSON list of id:start that a person read as not a quotation")
    args = ap.parse_args(argv)
    code, out = Path(args.code).resolve(), Path(args.out).expanduser().resolve()
    if not (code / "voznativa" / "compare.py").is_file():
        raise SystemExit(f"--code is not a VozNativa checkout: {code}")
    if ROOT in out.parents:
        raise SystemExit("--out must be outside the checkout (it holds passages of the corpora)")
    sys.path.insert(0, str(code))
    items = {c: Path("~/.voznativa").expanduser() / c / "items.jsonl" for c in args.corpora}
    if args.what == "list":
        report = {c: found(p) for c, p in items.items()}
    else:
        false = set(json.loads(Path(args.not_quotations).read_text(encoding="utf-8"))) if args.not_quotations else set()
        report = {c: measure(p, false) for c, p in items.items()}
        import voznativa
        if code not in Path(voznativa.__file__).resolve().parents:
            raise SystemExit(f"measured {voznativa.__file__}, not {code}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
