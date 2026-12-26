#!/usr/bin/env python3
"""v0.39: collection rules of the conference sets, frozen before any of their texts is read. Same sources, form and seed as
``v028_build_conference_corpora.py`` and ``v029_build_conference_corpora.py``; only what those rounds did not use:

* ``cross-voices-3``: the third 100 articles of the same shuffled pool of Global Voices em Português (ids ``xi-0001``...);
* ``cross-source-3``: 100 passages of Wikisource works, without the pages of the earlier sets (ids ``xz-0001``...);
* ``source-random-2``: the start of 120 Wikisource works drawn at random, without those pages (ids ``ss-0001``...).

    python scripts/v039_build_conference_corpora.py cross-voices-3|cross-source-3|source-random-2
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

MANIFESTS = ROOT / "evals" / "v039"
RULE = "scripts/v039_build_conference_corpora.py"
USED = ("evals/v028/CROSS_SOURCE_MANIFEST.json", "evals/v028/SOURCE_RANDOM_MANIFEST.json", "evals/v029/CROSS_SOURCE_2_MANIFEST.json")


def build_cross_voices_3() -> dict:
    """The builder of v0.28 with the first 200 of its pool left out, under other names."""
    path, manifest, write_items = v028.last._path, v028.last._manifest, v028.first._write
    articles = v028._articles()                                           # read where v0.28 kept them

    class Rest(random.Random):
        def shuffle(self, x):
            super().shuffle(x)
            del x[:2 * v028.PASSAGES]

    def rename(items):
        for i in items:
            i["id"] = i["id"].replace("xg-", "xi-")

    def renamed(_, body):
        rename(body["items"])
        body["selection"]["rule"] = RULE + " cross-voices-3"
        manifest("CROSS_VOICES_3", body)

    def write(_, items):
        rename(items)
        write_items(path("cross-voices-3"), items)

    v028._articles, v028.first._write, v028.last._manifest, v028.random.Random = lambda: articles, write, renamed, Rest
    return v028.build_cross_voices()


def build_cross_source_3() -> dict:
    used = v028._used_source(*USED)
    pool = [i for i in v028._with_the_form("ptwikisource") if i not in used]
    return v028._source("cross-source-3", "CROSS_SOURCE_3", "xz", pool, v028.PASSAGES, v028.PER_WORK, v028.v027._around, "targeted_holdout")


def build_source_random_2() -> dict:
    manifest = MANIFESTS / "CROSS_SOURCE_3_MANIFEST.json"
    used = v028._used_source(*USED, str(manifest.relative_to(ROOT)))
    pool = sorted(i for i, _, source in v028._pages("ptwikisource") if len(source) > 300 and i not in used)
    return v028._source("source-random-2", "SOURCE_RANDOM_2", "ss", pool, v028.RANDOM, 1, v028._start, "fresh_holdout")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    builders = {"cross-voices-3": build_cross_voices_3, "cross-source-3": build_cross_source_3, "source-random-2": build_source_random_2}
    ap.add_argument("corpus", choices=builders)
    args = ap.parse_args()
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    v028.first.MANIFESTS = v028.last.MANIFESTS = MANIFESTS
    v028.RULE = RULE
    print(args.corpus, json.dumps(builders[args.corpus]()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
