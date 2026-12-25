#!/usr/bin/env python3
"""T4 (v0.25): the measures of the plan (``docs/releases/v0.25/PLAN.md``) on a list of corpora, with the code of the
checkout this script lives in. Run it from the frozen worktree and from the new code: same script, same seed.

The measures of ``v024_conference.py`` (injected errors with seed 18, published signals, genre, planner, crase), plus:

* ``quotes``: in the first quotation of four words or more of each text, one word is doubled, and another one outside any
  quotation. What the diagnosis says of each, and what PROOFREAD delivers, as the command line does it: when ``compare``
  fails, the original comes back. ``quote_changed`` counts quotations that came out different. ``outside_alone`` is the
  control: the same slip outside, with the quotation untouched.
* ``quotes_crase``: every "a" before an infinitive inside a quotation, turned into "à": what the diagnosis says, and
  whether PROOFREAD changes the quotation.
* ``foreign``: passages marked as French or English by the source (corpora whose items have ``foreign``): signals of the
  published text inside and outside them, and one word doubled inside each passage of five words or more.
* ``taken_as_foreign``: every passage the code itself reads as foreign, when it has that notion, with whether it
  overlaps a marked one. These are read one by one.

Output goes outside the checkout (it holds passages of the corpora).

    python scripts/experiments/v025_conference.py --out <dir> --corpora news-thirteenth science-2025c foreign-wiki
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import v024_conference as v024

CONFERENCE = ("news-thirteenth", "science-2025c", "foreign-wiki",
              "news-fourteenth", "science-2025d", "long-quotes",       # v0.26
              "news-fifteenth", "science-2023b", "mixed-quotes", "cross-quotes",      # v0.27
              "news-sixteenth", "mixed-quotes-2", "nested-quotes",
              "cross-news", "cross-source", "cross-voices", "news-seventeenth", "source-random",      # v0.28
              "cross-voices-2", "cross-source-2")                                     # v0.29
v024.CORPORA = {**v024.CORPORA, **{n: f"~/.voznativa/fire-trial-{n}/items.jsonl" for n in CONFERENCE}}
v024.CONFERENCE = CONFERENCE
v024.PLANNED = v024.PLANNED | {"science-2025c", "foreign-wiki", "science-2025d", "science-2023b"}
# not a month: a doubled month breaks a date, which the gate refuses to touch for a reason of its own
_WORD = re.compile(r"(?<![\w'’-])(?!(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|"
                   r"dezembro)\b)[a-zà-ÿ]{4,12}(?= [a-zà-ÿ])")


def _doubled(text: str, start: int, end: int, but: str = "") -> tuple[str, int, int] | None:
    """``text`` with the first plain word of ``start:end`` (other than ``but``) written twice, and where the pair is."""
    m = next((m for m in _WORD.finditer(text, start, end) if m.group(0) != but), None)
    if not m:
        return None
    return text[:m.end()] + " " + m.group(0) + text[m.end():], m.start(), m.end() + 1 + len(m.group(0))


def _action(diagnosis: dict, start: int, end: int) -> str:
    return next((d["action"] for d in diagnosis["diagnostics"]
                 if d["type"] in ("repeated_word", "repetition") and d["start"] == start), "none")


def _delivered(text: str, diagnosis: dict) -> str:
    from voznativa.compare import compare
    from voznativa.diagnose import proofread
    fixed = proofread(text, diagnosis, "PROOFREAD")
    return fixed["text"] if fixed["applied"] and compare(text, fixed["text"])["status"] != "fail" else text


class _Quote(NamedTuple):
    start: int
    end: int


def _spans(text: str) -> list[_Quote]:
    """Quotations by a definition of this script, the same for every version of the code: from a mark that opens to
    the one that closes inside a paragraph, and straight marks in pairs when the paragraph has an even number."""
    out, base = [], 0
    for paragraph in re.split(r"(\n[ \t]*\n)", text):
        pattern = r"“[^”]+”|«[^»]+»" + (r"|\"[^\"]+\"" if paragraph.count('"') % 2 == 0 else "")
        out += [_Quote(base + m.start(), base + m.end()) for m in re.finditer(pattern, paragraph)]
        base += len(paragraph)
    return out


def _quotation(text: str, at: int) -> str:
    return next(text[q.start:q.end] for q in _spans(text) if q.start <= at < q.end)


def quotes(items: list[dict]) -> dict:
    from voznativa.diagnose import diagnose
    cases = []
    for it in items:
        spans = _spans(it["text"])
        quote = next((s for s in spans if len(it["text"][s.start:s.end].split()) >= 4), None)
        inside = quote and _doubled(it["text"], quote.start + 1, quote.end - 1)
        if not inside:
            continue
        text, a, b = inside
        word = text[a:b].split()[0]
        limits = [0] + [x for s in _spans(text) for x in (s.start, s.end)] + [len(text)]
        outside = next((d for i in range(0, len(limits), 2)
                        if (d := _doubled(text, limits[i], limits[i + 1], word))), None)
        alone = None
        if outside:
            both, c, d = outside
            single = next((x for i in range(0, len(limits), 2)
                           if (x := _doubled(it["text"], limits[i] - (len(text) - len(it["text"])) * (limits[i] > a),
                                             limits[i + 1] - (len(text) - len(it["text"])) * (limits[i + 1] > a),
                                             word))), None)
            alone = single and _delivered(single[0], diagnose(single[0])) != single[0]
            shift = d - c - (d - c - 1) // 2 if c < a else 0
            text, a, b = both, a + shift, b + shift
        diagnosis = diagnose(text)
        delivered = _delivered(text, diagnosis)
        pair = text[a:b]
        cases.append({"id": it["id"], "pair": pair, "inside": _action(diagnosis, a, b),
                      "quote_changed": _quotation(text, a) not in delivered,
                      "outside": _action(diagnosis, c, d) if outside else None,
                      "outside_alone_fixed": alone, "outside_fixed": outside and delivered.count(text[c:d]) < text.count(text[c:d])})
    out = [c for c in cases if c["outside"] == "auto_fix"]
    return {"n": len(cases), "inside": dict(Counter(c["inside"] for c in cases)),
            "quote_changed": sum(c["quote_changed"] for c in cases),
            "outside_auto_fix": len(out), "outside_alone_fixed": sum(bool(c["outside_alone_fixed"]) for c in out),
            "outside_fixed": sum(bool(c["outside_fixed"]) for c in out), "cases": cases}


def quotes_crase(items: list[dict]) -> dict:
    from voznativa.diagnose import diagnose
    cases = []
    for it in items:
        for s in _spans(it["text"]):
            for m in v024._PLAIN.finditer(it["text"], s.start, s.end):
                text = it["text"][:m.start()] + "à" + it["text"][m.start() + 1:]
                diagnosis = diagnose(text)
                cases.append({"id": it["id"], "word": m.group(1), "action": v024._answer(text, m.start(), diagnosis),
                              "quote_changed": text[s.start:s.end] not in _delivered(text, diagnosis)})
    return {"n": len(cases), "actions": dict(Counter(c["action"] for c in cases)),
            "quote_changed": sum(c["quote_changed"] for c in cases), "cases": cases}


def foreign(items: list[dict]) -> dict:
    from voznativa.diagnose import diagnose
    published, injected = [], []
    for it in items:
        text, marks = it["text"], it.get("foreign") or []
        if not marks:
            continue
        for d in diagnose(text)["diagnostics"]:
            if d["type"] == "repeated_word" or d["class"] in ("formal_error", "possible_contextual_error"):
                inside = any(m["start"] <= d["start"] < m["end"] for m in marks)
                published.append({"id": it["id"], "inside": inside, "type": d["type"], "action": d["action"],
                                  "text": d["text"], "context": text[max(0, d["start"] - 50):d["end"] + 50]})
        for m in marks:
            changed = len(text[m["start"]:m["end"]].split()) >= 5 and _doubled(text, m["start"], m["end"])
            if changed:
                new, a, b = changed
                diagnosis = diagnose(new)
                injected.append({"id": it["id"], "language": m["language"], "pair": new[a:b],
                                 "action": _action(diagnosis, a, b), "altered": _delivered(new, diagnosis) != new})
    return {"published_inside": dict(Counter(p["action"] for p in published if p["inside"])),
            "published_outside": dict(Counter(p["action"] for p in published if not p["inside"])),
            "injected": len(injected), "actions": dict(Counter(i["action"] for i in injected)),
            "altered": sum(i["altered"] for i in injected), "published": published, "cases": injected}


def taken_as_foreign(items: list[dict]) -> dict | None:
    from voznativa import ptbr
    if not hasattr(ptbr, "foreign_passages"):
        return None
    cases = [{"id": it["id"], "language": p["language"], "text": it["text"][p["start"]:p["end"]],
              "marked": any(m["start"] < p["end"] and p["start"] < m["end"] for m in it.get("foreign") or [])}
             for it in items for p in ptbr.foreign_passages(it["text"])]
    return {"n": len(cases), "marked": sum(c["marked"] for c in cases), "cases": cases}


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    code = v024.main(argv)
    out = Path(argv[argv.index("--out") + 1]).expanduser().resolve() / "conference.json"
    report = json.loads(out.read_text(encoding="utf-8"))
    report["kind"] = "voznativa.v025_conference"
    for name, c in report["corpora"].items():
        items = [json.loads(x) for x in Path(v024.CORPORA[name]).expanduser().read_text(encoding="utf-8").splitlines()]
        c.update(quotes=quotes(items), quotes_crase=quotes_crase(items), foreign=foreign(items), taken_as_foreign=taken_as_foreign(items))
        for key in ("quotes", "quotes_crase", "foreign", "taken_as_foreign"):
            print(f"  {key}", {k: v for k, v in (c[key] or {}).items() if k not in ("cases", "published")})
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return code


if __name__ == "__main__":
    sys.exit(main())
