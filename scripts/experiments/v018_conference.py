#!/usr/bin/env python3
"""K5 (v0.18): the measures of the plan (``docs/releases/v0.18/PLAN.md``) on a list of corpora, with the code of
the checkout this script lives in. Run it from the frozen worktree and from the new code: same script, same seed.

For each corpus:

* the I-18 injectors (``v013_injected_errors``, seed 18, at most 40 per type) and the diagnosis signals in the
  published text;
* the genre ``route`` infers (as the offline campaign does: no hint);
* for the scientific corpora, the sentences the planner would edit unprompted (``v015_planner_reading.extract``),
  for a reading with the F3 rubric of v0.15.
* every ``nominal_chain`` and ``formulaic_triad`` finding of the detector, with the routed genre, in
  ``patterns-<corpus>.jsonl`` (K4).

Output goes outside the checkout (it holds passages of the corpora).

    python scripts/experiments/v018_conference.py --out <dir> --corpora news-fifth science-2020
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
sys.path.insert(0, str(ROOT))

import v013_injected_errors as i18  # noqa: E402
import v015_planner_reading as f3  # noqa: E402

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
           "science-2020": "~/.voznativa/fire-trial-science-2020/items.jsonl"}
SCIENTIFIC = {"science", "science-2023", "science-2022", "science-2021", "science-2020"}
CONFERENCE = {"news-fifth", "science-2020"}
WATCHED = ("nominal_chain", "formulaic_triad")


def genres(path: str) -> dict:
    from voznativa.router import route
    counts = Counter()
    for line in Path(path).expanduser().read_text(encoding="utf-8").splitlines():
        r = route(json.loads(line)["text"])
        g = r.get("genre")
        counts[g.get("value") if isinstance(g, dict) else g] += 1
    return dict(counts.most_common())


def watched(path: str, out: Path, name: str) -> dict:
    from voznativa.patterns import detect
    from voznativa.router import route
    from voznativa.text import canonical, sentences
    rows = []
    for line in Path(path).expanduser().read_text(encoding="utf-8").splitlines():
        it = json.loads(line)
        g = route(it["text"]).get("genre")
        genre = g.get("value") if isinstance(g, dict) else g
        text = canonical(it["text"])
        full = {s.index: s.text for s in sentences(text)}
        for f in detect(text, genre or "unknown")["findings"]:
            if f["id"] in WATCHED:
                rows.append({"id": it["id"], "pattern": f["id"], "genre": genre, "sentence": f["sentence"], "match": f["text"],
                             "text": full.get(f["sentence"])})
    with (out / f"patterns-{name}.jsonl").open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    return dict(Counter(r["pattern"] for r in rows))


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
    report["kind"] = "voznativa.v018_conference"
    report["code"] = {"root": str(ROOT), "version": voznativa.__version__}
    for name in args.corpora:
        c = report["corpora"][name]
        c["role"] = "conference" if name in CONFERENCE else "development"
        c["genres"] = genres(CORPORA[name])
        c["watched_patterns"] = watched(CORPORA[name], out, name)
        if name in SCIENTIFIC:
            f3.CORPORA = CORPORA
            c["planner"] = f3.extract(name, out)
    (out / "conference.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    for name, c in report["corpora"].items():
        print(name, c["role"], "texts:", c["texts"], "published-text signals:", len(c["published_signals"]),
              "genres:", c["genres"], "planner:", {k: v for k, v in c.get("planner", {}).items() if k != "by_reason"})
        for kind, t in c["types"].items():
            print(f"  {kind:24} {t['caught']}/{t['n']}  {t['wilson']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
