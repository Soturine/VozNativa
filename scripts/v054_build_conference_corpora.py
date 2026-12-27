#!/usr/bin/env python3
"""News for the conferences from v0.54 on: the next ``TARGET`` pages of the walk of ``scripts/v024_build_conference_corpora.py``, after the last
one of ``news-eighteenth`` and in no earlier manifest (ids ``n19-0001``...). The script prints only counts: no text is read before
the plan that uses it is committed. Text goes to ``~/.voznativa/fire-trial-news-nineteenth/items.jsonl``; the repository gets the manifest.

    python scripts/v054_build_conference_corpora.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import v024_build_conference_corpora as first
import v025_build_conference_corpora as last

MANIFESTS = ROOT / "evals" / "v054"
TARGET = 480


def main() -> int:
    used = []
    for path in sorted((ROOT / "evals").glob("v0*/*_MANIFEST.json")) + [ROOT / "evals" / "v013" / "NEWS_MANIFEST.json"]:
        manifest = json.loads(path.read_text(encoding="utf-8"))
        items = manifest.get("items") or []
        if path.parent != MANIFESTS and manifest.get("source") == "wikinoticias" and items and all("pageid" in i for i in items):
            used.append(path.relative_to(ROOT).as_posix())
    start = first._items("evals/v052/NEWS_EIGHTEENTH_MANIFEST.json")[-1]["pageid"]
    MANIFESTS.mkdir(parents=True, exist_ok=True)
    first.MANIFESTS = MANIFESTS
    print(json.dumps(first.build_news(target=TARGET, out=last._path("news-nineteenth"), prefix="n19", name="NEWS_NINETEENTH", after=start,
                                      rule="scripts/v054_build_conference_corpora.py", used_paths=tuple(dict.fromkeys(used)))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
