#!/usr/bin/env python3
"""Every warning of ``diagnose`` on the published texts of ``scripts/v071_build_published_corpora.py``, for a person to read (v0.71).

    python scripts/experiments/v071_published.py <out.json> [--root <another checkout>] [--workers 4] [--second | --third | --fourth | --fifth | --sixth | --seventh | --eighth | --ninth | --tenth | --eleventh | --twelfth | --thirteenth]

The output has excerpts of the texts: it stays outside the repository.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TEXTS = Path("~/.voznativa/published-v071").expanduser()
FOLDERS = {"published-v100": "thirteenth", "published-v098": "twelfth", "published-v095-second": "eleventh", "published-v095": "tenth", "published-v093-second": "ninth", "published-v093": "eighth", "published-v091-second": "seventh", "published-v091": "sixth", "published-v079": "fifth", "published-v076-second": "fourth", "published-v076": "third", "published-v071-second": "second"}


def _one(job: tuple[str, str, str, str]) -> list[dict]:
    root, stratum, name, text = job
    if sys.path[0] != root:
        sys.path.insert(0, root)
    from voznativa.diagnose import diagnose
    out = []
    for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]:
        around = text[max(0, d["start"] - 160):d["start"]] + "[[" + text[d["start"]:d["end"]][:240] + "]]" + text[d["end"]:d["end"] + 120]
        out.append({"stratum": stratum, "id": name, "type": d["type"], "severity": d["severity"], "action": d["action"], "fix": d.get("fix"), "message": d["message"][:160],
                    "start": d["start"], "around": " ".join(around.split())})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--second", action="store_true", help="the texts of the second conference")
    ap.add_argument("--third", action="store_true", help="the texts of v0.76")
    ap.add_argument("--fourth", action="store_true", help="the texts of its second reading")
    ap.add_argument("--fifth", action="store_true", help="the texts of the second reading of v0.79")
    ap.add_argument("--sixth", action="store_true", help="the texts of v0.91")
    ap.add_argument("--seventh", action="store_true", help="the texts of its second reading")
    ap.add_argument("--eighth", action="store_true", help="the articles of v0.93")
    ap.add_argument("--ninth", action="store_true", help="the articles of its second reading")
    ap.add_argument("--tenth", action="store_true", help="the articles of Global Voices of v0.95")
    ap.add_argument("--eleventh", action="store_true", help="the scientific articles of its second reading")
    ap.add_argument("--twelfth", action="store_true", help="the scientific articles of v0.98")
    ap.add_argument("--thirteenth", action="store_true", help="the scientific articles of v0.100")
    args = ap.parse_args()
    folder = TEXTS.with_name(next((name for name in FOLDERS if getattr(args, FOLDERS[name])), TEXTS.name))
    jobs, words = [], Counter()
    for path in sorted(folder.glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            jobs.append((str(args.root.resolve()), path.stem, row["id"], row["text"]))
            words[path.stem] += len(row["text"].split())
    with ProcessPoolExecutor(args.workers) as pool:
        found = [d for group in pool.map(_one, jobs, chunksize=4) for d in group]
    args.out.write_text(json.dumps(found, ensure_ascii=False, indent=0), encoding="utf-8")
    total = sum(words.values())
    print(json.dumps({"texts": len(jobs), "words": dict(words), "warnings": len(found), "per_10000_words": round(len(found) / total * 10000, 2),
                      "by_stratum": dict(Counter(d["stratum"] for d in found)), "by_type": dict(Counter(d["type"] for d in found).most_common())}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
