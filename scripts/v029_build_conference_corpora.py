#!/usr/bin/env python3
"""v0.29: collection rules of the conference sets, frozen before any of their texts is read. Same sources, form and seed as
``v028_build_conference_corpora.py``; only what that round did not use:

* ``cross-voices-2``: the next 100 articles of the same shuffled pool of Global Voices em Português (ids ``xh-0001``...);
* ``cross-source-2``: 100 passages of Wikisource works, without the pages of ``cross-source`` and ``source-random`` (ids
  ``xv-0001``...).

The third set of the conference is ``source-random``, collected in v0.28 by its own rule and never read.

    python scripts/v029_build_conference_corpora.py cross-voices-2|cross-source-2
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import v028_build_conference_corpora as v028

MANIFESTS = ROOT / "evals" / "v029"
RULE = "scripts/v029_build_conference_corpora.py"


def build_cross_voices_2() -> dict:
    """The builder of v0.28 with the first 100 of its pool left out, under other names."""
    shuffle, path, manifest = random.Random, v028.last._path, v028.last._manifest

    class Rest(random.Random):
        def shuffle(self, x):
            super().shuffle(x)
            del x[:v028.PASSAGES]

    def renamed(_, body):
        for i in body["items"]:
            i["id"] = i["id"].replace("xg-", "xh-")
        body["selection"]["rule"] = RULE + " cross-voices-2"
        manifest("CROSS_VOICES_2", body)

    def write(out, items):
        for i in items:
            i["id"] = i["id"].replace("xg-", "xh-")
        first_write(path("cross-voices-2"), items)

    first_write = v028.first._write
    articles = v028._articles()                                           # read where v0.28 kept them
    v028._articles, v028.first._write, v028.last._manifest, v028.random.Random = lambda: articles, write, renamed, Rest
    try:
        return v028.build_cross_voices()
    finally:
        v028.first._write, v028.last._manifest, v028.random.Random = first_write, manifest, shuffle


def build_cross_source_2() -> dict:
    used = v028._used_source("evals/v028/CROSS_SOURCE_MANIFEST.json", "evals/v028/SOURCE_RANDOM_MANIFEST.json")
    pool = [i for i in v028._with_the_form("ptwikisource") if i not in used]
    v028.RULE = RULE
    return v028._source("cross-source-2", "CROSS_SOURCE_2", "xv", pool, v028.PASSAGES, v028.PER_WORK, v028.v027._around,
                        "targeted_holdout")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    builders = {"cross-voices-2": build_cross_voices_2, "cross-source-2": build_cross_source_2}
    ap.add_argument("corpus", choices=builders)
    args = ap.parse_args()
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    v028.first.MANIFESTS = v028.last.MANIFESTS = MANIFESTS
    print(args.corpus, json.dumps(builders[args.corpus]()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
