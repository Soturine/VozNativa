#!/usr/bin/env python3
"""T4 (v0.24): the measures of the plan (``docs/releases/v0.24/PLAN.md``) on a list of corpora, with the code of
the checkout this script lives in. Run it from the frozen worktree and from the new code: same script, same seed.

The measures of ``v023_conference.py`` (injected errors with seed 18, signals in the published text, inferred genre,
planner sentences of the scientific and speech corpora), plus two direct ones for the case of this round:

* ``crase_published``: every "à" before a lower-case word in -ar, -er or -ir of the published text: whether the
  diagnosis signals it, and whether ``proofread`` removes the accent;
* ``crase_injected``: every "a" before such a word, turned into "à" in its own sentence: signalled or not, and
  auto-fixed or not. The injected errors of seed 18 only try "partir", "pé" and pronouns, never an infinitive. Some
  cases are not errors ("a mulher" may become "à mulher"), so the counts serve to compare two versions of the code and
  the cases that change are read.

Output goes outside the checkout (it holds passages of the corpora).

    python scripts/experiments/v024_conference.py --out <dir> --corpora news-twelfth science-2025b crase-science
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
sys.path.insert(0, str(ROOT))

import v013_injected_errors as i18
import v015_planner_reading as f3
import v023_conference as v023

FIRST = ("news-eleventh", "science-2025", "crase-news", "crase-speech")     # development after the first conference
CONFERENCE = ("news-twelfth", "science-2025b", "crase-science")               # PLAN_2.md
CORPORA = {**v023.CORPORA, **{name: f"~/.voznativa/fire-trial-{name}/items.jsonl" for name in FIRST + CONFERENCE}}
PLANNED = v023.SCIENTIFIC | {"science-2025", "crase-speech", "science-2025b", "crase-science"}
_WORD = r"[a-zà-ÿ]+(?:ar|er|ir)\b"
_PUBLISHED = re.compile(r"\bà\s+(" + _WORD + ")")
_PLAIN = re.compile(r"(?<![\w-])a (" + _WORD + ")")


def _answer(text: str, start: int, diagnosis: dict) -> str:
    """``auto_fix``, ``suggest`` or ``none`` for the crase at ``start``."""
    for d in diagnosis["diagnostics"]:
        if d["type"] == "crase" and d["start"] == start:
            return d["action"]
    return "none"


def crase_published(path: str) -> dict:
    from voznativa.diagnose import diagnose
    cases = []
    for ident, text in v023._texts(path):
        found = list(_PUBLISHED.finditer(text))
        diagnosis = diagnose(text) if found else None
        for m in found:
            cases.append({"id": ident, "word": m.group(1), "action": _answer(text, m.start(), diagnosis),
                          "context": text[max(0, m.start() - 60):m.end() + 40]})
    return {"n": len(cases), **Counter(c["action"] for c in cases), "cases": cases}


def crase_injected(path: str) -> dict:
    from voznativa.diagnose import diagnose
    cases = []
    for ident, text in v023._texts(path):
        for m in _PLAIN.finditer(text):
            start = max(text.rfind(mark, 0, m.start()) for mark in ".!?\n") + 1
            end = min([e for e in (text.find(mark, m.end()) for mark in ".!?\n") if e >= 0] or [len(text)])
            sentence, at = text[start:end + 1], m.start() - start
            changed = sentence[:at] + "à" + sentence[at + 1:]
            cases.append({"id": ident, "at": m.start(), "word": m.group(1),
                          "action": _answer(changed, at, diagnose(changed)),
                          "context": sentence[max(0, at - 40):at + len(m.group(0)) + 40]})
    return {"n": len(cases), **Counter(c["action"] for c in cases), "cases": cases}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--corpora", nargs="+", choices=tuple(CORPORA), required=True)
    args = ap.parse_args(argv)
    out = Path(args.out).expanduser().resolve()
    if ROOT in out.parents or out == ROOT:
        raise SystemExit("--out must be outside the checkout (it holds passages of the corpora)")
    out.mkdir(parents=True, exist_ok=True)
    import voznativa
    i18.CORPORA = {name: CORPORA[name] for name in args.corpora}
    report = i18.run(out)
    (out / "i18.json").unlink()
    report["kind"] = "voznativa.v024_conference"
    report["code"] = {"root": str(ROOT), "version": voznativa.__version__}
    for name in args.corpora:
        c = report["corpora"][name]
        c["role"] = "conference" if name in CONFERENCE else "development"
        c["genres"] = v023.genres(CORPORA[name])
        c["crase_published"] = crase_published(CORPORA[name])
        c["crase_injected"] = crase_injected(CORPORA[name])
        if name in PLANNED:
            f3.CORPORA = CORPORA
            c["planner"] = f3.extract(name, out)
    (out / "conference.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, c in report["corpora"].items():
        print(name, c["role"], "texts:", c["texts"], "published-text signals:", len(c["published_signals"]),
              "genres:", c["genres"], "planner:", {k: v for k, v in c.get("planner", {}).items() if k != "by_reason"})
        for key in ("crase_published", "crase_injected"):
            print(f"  {key}", {k: v for k, v in c[key].items() if k != "cases"})
        for kind, t in c["types"].items():
            print(f"  {kind:24} {t['caught']}/{t['n']}  {t['wilson']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
