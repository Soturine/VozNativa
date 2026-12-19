"""CP7: is Voice Drift's flag threshold calibrated, and does it see the author or only the genre?

Profiles are built the way ``profile.build`` builds ``style`` (window vectors summarized) - the only part
``drift.voice_distance`` reads - from each text's vectors computed once, so a leave-one-work-out run is fast.
Equality with ``profile.build`` is checked on the first fold.

Comparisons, prose items of at least ``MIN_WORDS`` words:

* **same author, unseen work** (leave one work out): any flag is a false alarm of "this is not the author's
  voice"; split by whether the held-out work's genre is one the profile saw;
* **other author, same genre** (novel vs novel): what drift adds beyond genre;
* **other family** (academic, legal, consumer, social, news): genre and author together.

Nothing is claimed about authorship or identity: drift is a review signal. Several passages of one work are
segments of one source, so the unit of independence is the work, and counts are reported per item and per
work. Reads the corpora outside the checkout and prints aggregates only::

    python scripts/experiments/v013_drift_calibration.py ~/.voznativa/fire-trial/items.jsonl \
        ~/.voznativa/fire-trial-literary/items.jsonl --out report.json
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from voznativa import drift, features, profile  # noqa: E402

MIN_WORDS = 120          # drift windows hold ~120 words; shorter items are not a fair test
THRESHOLDS = (drift.FLAG_AT, 3.0, 4.0, 5.0)


def key(title: str) -> str:
    return unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().casefold().strip()


def genre_of(row: dict) -> str:
    g = key(row["genre"])
    for name in ("romance", "conto", "cronica", "relato", "memorias", "poema", "discurso", "critica"):
        if g.startswith(name):
            return name
    return g


def wilson(k: int, n: int) -> list[float]:
    if not n:
        return [0.0, 1.0]
    p, z = k / n, 1.96
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)]


def rates(points: list[tuple[str, float]]) -> dict:
    """points: (work, distance). Flag rate per item, and the share of works with any flagged item."""
    out = {}
    works = {w for w, _ in points}
    for t in THRESHOLDS:
        k = sum(d >= t for _, d in points)
        kw = len({w for w, d in points if d >= t})
        out[str(t)] = {"items": len(points), "flagged": k, "rate": round(k / len(points), 3) if points else None,
                       "ci95": wilson(k, len(points)), "works": len(works), "works_flagged": kw}
    return out


def style(vectors: list[dict]) -> dict:
    return {"style": features.summarize(vectors)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("items", nargs="+")
    ap.add_argument("--out")
    args = ap.parse_args()
    rows = [json.loads(line) for f in args.items for line in Path(f).expanduser().open(encoding="utf-8")
            if line.strip()]
    rows = [r for r in rows if r["words"] >= MIN_WORDS]
    lit = [r for r in rows if r["family"] == "literario" and genre_of(r) not in ("poema",)]
    for r in rows:
        r["_vectors"] = [features.vector(w) for w in (features.windows(r["text"]) or [r["text"]])]

    by_author = defaultdict(lambda: defaultdict(list))
    for r in lit:
        by_author[r["source"]][key(r["work"])].append(r)

    checked = False
    same, causes = defaultdict(list), defaultdict(int)
    for author, works in by_author.items():
        if len(works) < 2:
            continue
        for work, held in works.items():
            rest = [r for w, rs in works.items() if w != work for r in rs]
            prof = style([v for r in rest for v in r["_vectors"]])
            if not checked:
                built = profile.build([{"text": r["text"]} for r in rest])["style"]
                assert built == prof["style"], "fast profile differs from profile.build"
                checked = True
            seen = {genre_of(r) for r in rest}
            for r in held:
                d = drift.voice_distance(r["text"], prof)
                tag = "seen_genre" if genre_of(r) in seen else "unseen_genre"
                same[f"{author}:{tag}"].append((work, d["max"]))
                same[tag].append((f"{author}/{work}", d["max"]))
                for name in d["flagged"]:
                    causes[name] += 1

    other_author, other_family = defaultdict(list), defaultdict(list)
    for author, works in by_author.items():
        mine = [r for rs in works.values() for r in rs]
        novels = [r for r in mine if genre_of(r) == "romance"]
        if novels:
            prof = style([v for r in novels for v in r["_vectors"]])
            for r in lit:
                if r["source"] != author and genre_of(r) == "romance":
                    other_author["romance_vs_romance"].append((f"{r['source']}/{key(r['work'])}",
                                                              drift.voice_distance(r["text"], prof)["max"]))
        prof = style([v for r in mine for v in r["_vectors"]])
        for r in rows:
            if r["family"] != "literario":
                other_family[r["family"]].append((r["id"], drift.voice_distance(r["text"], prof)["max"]))

    report = {
        "kind": "voznativa.drift_calibration", "flag_at": drift.FLAG_AT, "min_words": MIN_WORDS,
        "authors": {a: {"works": len(w), "items": sum(len(x) for x in w.values())} for a, w in by_author.items()},
        "fast_profile_equals_profile_build": checked,
        "same_author_unseen_work": {k: rates(v) for k, v in sorted(same.items())},
        "flag_causes_same_author_at_default": dict(sorted(causes.items(), key=lambda kv: -kv[1])),
        "other_author_same_genre": {k: rates(v) for k, v in other_author.items()},
        "other_family": {k: rates(v) for k, v in sorted(other_family.items())},
        "note": "public-domain literature (19th-early 20th c.); items of one work are not independent; "
                "a measurement of a review signal, not of authorship",
    }
    text = json.dumps(report, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
