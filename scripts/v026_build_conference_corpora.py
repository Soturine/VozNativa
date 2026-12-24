#!/usr/bin/env python3
"""Thirteenth conference set for the v0.26 round (T1): text no measure of this project has read.

Selection, fixed before reading any text:

* ``news-fourteenth``: the next 120 Wikinotícias pages after ``news-thirteenth``, same pool, shuffle and criteria of
  ``scripts/v024_build_conference_corpora.py`` (ids ``n14-0001``...).
* ``long-quotes``: the next pages of the same walk after ``news-fourteenth`` whose cut text has a quotation of more than
  300 characters, by the definition of ``scripts/experiments/v026_quotes.py``. First 60 (ids ``lq-0001``...).
* ``science-2025d``: the last articles of the 2025 walk that v0.24 accepted, stored and never used, up to 120. Nothing
  is downloaded (ids ``s14-0001``...).

``long-quotes`` is chosen by form, so it says whether a rule works, never how often the case occurs. It stays a set
chosen by the developer, not an independent holdout. Text goes to ``~/.voznativa/fire-trial-<corpus>/items.jsonl``; the
repository gets only manifests in ``evals/v026/``.

    python scripts/v026_build_conference_corpora.py news|long|science
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))

import v024_build_conference_corpora as first
import v025_build_conference_corpora as last
from v026_quotes import LIMIT, quotations

MANIFESTS = ROOT / "evals" / "v026"
USED_NEWS = last.USED_NEWS + ("evals/v025/NEWS_THIRTEENTH_MANIFEST.json",)
first.MANIFESTS = last.MANIFESTS = MANIFESTS


class _LongQuotation:
    """Stands for the pattern ``build_news`` asks of a page."""

    @staticmethod
    def search(text: str) -> bool:
        return any(b - a - 2 > LIMIT for a, b in quotations(text))


def build_news() -> dict:
    return first.build_news(out=last._path("news-fourteenth"), prefix="n14", name="NEWS_FOURTEENTH", used_paths=USED_NEWS)


def build_long() -> dict:
    return first.build_news(target=60, out=last._path("long-quotes"), prefix="lq", name="LONG_QUOTES",
                            role="targeted_holdout", form=_LongQuotation,
                            used_paths=USED_NEWS + ("evals/v026/NEWS_FOURTEENTH_MANIFEST.json",))


def build_science() -> dict:
    last.USED_SCIENCE = last.USED_SCIENCE + ("evals/v025/SCIENCE_2025C_MANIFEST.json",)
    return last.build_science("science-2025d", "s14", "SCIENCE_2025D", "scripts/v026_build_conference_corpora.py science")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("corpus", choices=("news", "long", "science"))
    args = ap.parse_args()
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    print(args.corpus, json.dumps({"news": build_news, "long": build_long, "science": build_science}[args.corpus]()),
          flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
