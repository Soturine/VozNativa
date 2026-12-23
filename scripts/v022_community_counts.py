#!/usr/bin/env python3
"""C1 (v0.22): how often the forms of the community packs occur in the project's dated corpora.

Counts surface forms per stratum (news, science, speech, literature) in the texts already collected under
``~/.voznativa`` and writes counts only, never text. A count says a form circulates in a kind of text in a period; it does
not say the sense, so it raises no pack to an evidence level that would allow generation. ``--contexts`` prints the
matches to the terminal so a reader can check the sense; nothing of that is written.

    python scripts/v022_community_counts.py --out evals/v022/COMMUNITY_COUNTS.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = Path("~/.voznativa").expanduser()
STRATA = {"science": "fire-trial-science*", "news": "fire-trial-news*", "speech": "fire-trial-speech-*",
          "literature": "fire-trial-literary"}


def texts() -> dict[str, list[tuple[str, str]]]:
    out = defaultdict(list)
    for name, pattern in STRATA.items():
        for path in sorted(BASE.glob(pattern + "/items.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                it = json.loads(line)
                out[name].append((it["id"], it["text"]))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out")
    ap.add_argument("--contexts", help="pack id: print each match with its surroundings")
    args = ap.parse_args(argv)
    corpus = texts()
    words = {k: sum(len(t.split()) for _, t in v) for k, v in corpus.items()}
    report = {"kind": "voznativa.community_counts", "schema_version": 1, "sense_checked": False,
              "strata": {k: {"texts": len(v), "words": words[k]} for k, v in corpus.items()}, "packs": {}}
    for path in sorted((ROOT / "voznativa" / "data" / "community_packs").glob("*.yml")):
        pack = yaml.safe_load(path.read_text(encoding="utf-8"))
        rows = {}
        for item in pack["items"]:
            rx = re.compile(r"(?<![\w-])(?:" + "|".join(re.escape(f) for f in item["forms"]) + r")(?![\w-])", re.I)
            row = {}
            for name, items in corpus.items():
                hits = [(i, m) for i, t in items for m in rx.finditer(t)]
                row[name] = {"count": len(hits), "texts": len({i for i, _ in hits})}
                if args.contexts == pack["id"]:
                    lookup = dict(items)
                    for i, m in hits[:12]:
                        print(f"{item['term']} [{name} {i}] …{lookup[i][max(0, m.start() - 50):m.end() + 40]!r}")
            rows[item["term"]] = row
        report["packs"][pack["id"]] = rows
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for pid, rows in report["packs"].items():
        for term, row in rows.items():
            print(f"{pid:12} {term:28}", {k: v["count"] for k, v in row.items() if v["count"]})
    print(report["strata"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
