#!/usr/bin/env python3
"""v0.60: articles of Global Voices no round used, that name two people or more, with a summary and a message asked of each.

    python -X utf8 scripts/experiments/v060_draw.py --evidence ../v012-integral-evidence --out <folder> --texts 100
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--evidence", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--texts", type=int, default=100)
    ap.add_argument("--seed", type=int, default=60)
    ap.add_argument("--numbers", type=int, default=0, help="articles with this many different numbers, whoever they name (v0.63)")
    a = ap.parse_args()
    sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1])]
    import v028_build_conference_corpora as voices
    import v042_skill_real_text as real
    from v056_other_language import ASKED_AGAIN
    from v060_names import NAME, _kind
    from voznativa.text import fold
    items = [line for path in real.HOME.glob("fire-trial*/items.jsonl") for line in path.read_text(encoding="utf-8").splitlines() if "globalvoices" in line]
    seen = " ".join(json.dumps(json.loads(line), ensure_ascii=False) for line in items)
    opened = {t["source"] for f in a.evidence.glob("v0*/tasks*.json") for t in json.loads(f.read_text(encoding="utf-8"))["tasks"] if "source" in t}
    articles = [x for x in voices._articles() if x["link"] not in seen and x["link"] not in opened]
    random.Random(a.seed).shuffle(articles)
    rows = []
    for article in articles:
        text = real._passage(voices._paragraphs(article["content"]["rendered"]), 110, 300)
        if text and a.numbers:
            if len(set(re.findall(r"\d+(?:[.,]\d+)*", text))) >= a.numbers:
                rows.append((article["link"], text))
        elif text and len({m[0].split()[0] for m in NAME.finditer(text) if _kind(m[0], fold) == "person"}) >= 2:
            rows.append((article["link"], text))
        if len(rows) == a.texts:
            break
    print(len(articles), "articles never used;", len(rows), "drawn")
    tasks = [{"id": f"{kind}-{'numbers' if a.numbers else 'people'}-{n:03}", "kind": kind, "genre": "essay", "source": link, "request": asked[n % len(asked)], "text": text}
             for n, (link, text) in enumerate(rows) for kind, asked in ASKED_AGAIN.items()]
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "tasks.json").write_text(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(tasks), "tasks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
