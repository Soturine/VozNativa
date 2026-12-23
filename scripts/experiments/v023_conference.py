#!/usr/bin/env python3
"""T6 (v0.23): the measures of the plan (``docs/releases/v0.23/PLAN.md``) on a list of corpora, with the code of
the checkout this script lives in. Run it from the frozen worktree and from the new code: same script, same seed.

The measures of ``v022_conference.py`` (injected errors with seed 18, signals in the published text, inferred genre,
planner sentences of the scientific corpora), plus two direct ones for the cases of this round:

* ``names``: every capitalised word followed by the same word in lower case ("Gallus gallus"): how many the diagnosis
  signals, and how many ``proofread`` cuts;
* ``glued``: every pair of numbers glued by "x" ("1x0"): changing the first number has to be flagged, and writing the
  pair with spaces must not be.

Output goes outside the checkout (it holds passages of the corpora).

    python scripts/experiments/v023_conference.py --out <dir> --corpora news-tenth science-2015 football species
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

CORPORA = {"fire-trial": "~/.voznativa/fire-trial/items.jsonl", "news": "~/.voznativa/fire-trial-news/items.jsonl",
           "literary": "~/.voznativa/fire-trial-literary/items.jsonl",
           "science": "~/.voznativa/fire-trial-science/items.jsonl",
           "news-fresh": "~/.voznativa/fire-trial-news-fresh/items.jsonl",
           "science-2023": "~/.voznativa/fire-trial-science-2023/items.jsonl",
           "news-third": "~/.voznativa/fire-trial-news-third/items.jsonl",
           "science-2022": "~/.voznativa/fire-trial-science-2022/items.jsonl",
           "news-fourth": "~/.voznativa/fire-trial-news-fourth/items.jsonl",
           "science-2021": "~/.voznativa/fire-trial-science-2021/items.jsonl",
           "news-fifth": "~/.voznativa/fire-trial-news-fifth/items.jsonl",
           "science-2020": "~/.voznativa/fire-trial-science-2020/items.jsonl",
           "news-sixth": "~/.voznativa/fire-trial-news-sixth/items.jsonl",
           "science-2019": "~/.voznativa/fire-trial-science-2019/items.jsonl",
           "news-seventh": "~/.voznativa/fire-trial-news-seventh/items.jsonl",
           "science-2018": "~/.voznativa/fire-trial-science-2018/items.jsonl",
           "history": "~/.voznativa/fire-trial-history/items.jsonl",
           "news-eighth": "~/.voznativa/fire-trial-news-eighth/items.jsonl",
           "science-2017": "~/.voznativa/fire-trial-science-2017/items.jsonl",
           "news-ninth": "~/.voznativa/fire-trial-news-ninth/items.jsonl",
           "science-2016": "~/.voznativa/fire-trial-science-2016/items.jsonl",
           "speech-2024": "~/.voznativa/fire-trial-speech-2024/items.jsonl",
           "speech-2023": "~/.voznativa/fire-trial-speech-2023/items.jsonl",
           "news-tenth": "~/.voznativa/fire-trial-news-tenth/items.jsonl",
           "science-2015": "~/.voznativa/fire-trial-science-2015/items.jsonl",
           "football": "~/.voznativa/fire-trial-football/items.jsonl",
           "species": "~/.voznativa/fire-trial-species/items.jsonl"}
_NAME = re.compile(r"(?<![\w-])([A-ZÀ-Ý][a-zà-ÿ]{3,})[ \t]+(?=([a-zà-ÿ]{4,})\b)")
_GLUED = re.compile(r"(?<![\w.,])(\d{1,4})[xX×](\d{1,4})(?![\w])")
# corpora whose planner sentences are extracted (the historical stratum too, as in the v0.20 C1 measure)
SCIENTIFIC = {"science", "science-2023", "science-2022", "science-2021", "science-2020", "science-2019", "science-2018",
              "science-2017", "science-2016", "science-2015", "species", "history", "speech-2024", "speech-2023"}
CONFERENCE = {"news-tenth", "science-2015", "football", "species"}


def genres(path: str) -> dict:
    from voznativa.router import route
    counts = Counter()
    for line in Path(path).expanduser().read_text(encoding="utf-8").splitlines():
        r = route(json.loads(line)["text"])
        g = r.get("genre")
        counts[g.get("value") if isinstance(g, dict) else g] += 1
    return dict(counts.most_common())


def _texts(path: str):
    for line in Path(path).expanduser().read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        yield row["id"], row["text"]


def names(path: str) -> dict:
    from voznativa.diagnose import diagnose, proofread
    out = {"pairs": 0, "signalled": 0, "cut": 0, "cases": []}
    for ident, text in _texts(path):
        pairs = [m for m in _NAME.finditer(text) if m.group(1).lower() == m.group(2)]
        if not pairs:
            continue
        diagnosis = diagnose(text)
        signalled = {d["start"]: d["action"] for d in diagnosis["diagnostics"] if d["type"] == "repeated_word"}
        cut = {a["start"] for a in proofread(text, diagnosis, "PROOFREAD")["applied"]}
        for m in pairs:
            out["pairs"] += 1
            out["signalled"] += m.start() in signalled
            out["cut"] += m.start() in cut
            out["cases"].append({"id": ident, "action": signalled.get(m.start()), "cut": m.start() in cut,
                                 "context": text[max(0, m.start() - 40):m.end() + 40]})
    return out


def glued(path: str) -> dict:
    from voznativa.compare import compare
    out = {"pairs": 0, "change_caught": 0, "spacing_clean": 0, "cases": []}
    for ident, text in _texts(path):
        for m in list(_GLUED.finditer(text))[:5]:
            changed = text[:m.start(1)] + str(int(m.group(1)) + 7) + text[m.end(1):]
            spaced = f"{text[:m.start()]}{m.group(1)} x {m.group(2)}{text[m.end():]}"
            caught = compare(text, changed)["status"] != "no_deterministic_issues"
            clean = compare(text, spaced)["status"] == "no_deterministic_issues"
            out["pairs"] += 1
            out["change_caught"] += caught
            out["spacing_clean"] += clean
            if not (caught and clean):
                out["cases"].append({"id": ident, "caught": caught, "clean": clean,
                                     "context": text[max(0, m.start() - 40):m.end() + 40]})
    return out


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
    report["kind"] = "voznativa.v023_conference"
    report["code"] = {"root": str(ROOT), "version": voznativa.__version__}
    for name in args.corpora:
        c = report["corpora"][name]
        c["role"] = "conference" if name in CONFERENCE else "development"
        c["genres"] = genres(CORPORA[name])
        c["names"], c["glued"] = names(CORPORA[name]), glued(CORPORA[name])
        if name in SCIENTIFIC:
            f3.CORPORA = CORPORA
            c["planner"] = f3.extract(name, out)
    (out / "conference.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, c in report["corpora"].items():
        print(name, c["role"], "texts:", c["texts"], "published-text signals:", len(c["published_signals"]),
              "genres:", c["genres"], "planner:", {k: v for k, v in c.get("planner", {}).items() if k != "by_reason"})
        for key in ("names", "glued"):
            print(f"  {key}", {k: v for k, v in c[key].items() if k != "cases"})
        for kind, t in c["types"].items():
            print(f"  {kind:24} {t['caught']}/{t['n']}  {t['wilson']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
