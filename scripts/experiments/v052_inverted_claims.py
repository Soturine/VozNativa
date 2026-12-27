#!/usr/bin/env python3
"""v0.52: the criteria of docs/releases/v0.52/PLAN.md, read from the reports ``v051_moved_words.py run`` wrote for the two versions.

    python -X utf8 scripts/experiments/v052_inverted_claims.py --dir <conference> --old-src <checkout> --new-src <checkout>
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
RULE = ("claim_denied", "denial_dropped")


def rows(path: Path) -> dict:
    return {r["id"]: r for r in json.loads(path.read_text(encoding="utf-8"))["rows"]}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--old-src", type=Path)
    ap.add_argument("--new-src", type=Path)
    args = ap.parse_args()
    old, new = rows(args.dir / "old.jsonl"), rows(args.dir / "new.jsonl")
    kinds: dict[str, list[int]] = {}
    lost, only_new = [], []
    for key, a in old.items():
        b = new[key]
        lost += [key] if set(a["failures"]) - set(b["failures"]) else []
        only_new += [key] if b["status"] == "fail" != a["status"] else []
        for (kind, x), (_, y) in zip(a["altered"], b["altered"], strict=True):
            lost += [f"{key}:{kind}"] if set(x["failures"]) - set(y["failures"]) else []
            if a["status"] != "fail":
                k = kinds.setdefault(kind, [0, 0, 0])
                k[0], k[1], k[2] = k[0] + 1, k[1] + (x["status"] == "fail"), k[2] + (y["status"] == "fail")
    print("shortened texts", len(old), "failing", sum(r["status"] == "fail" for r in old.values()), "->", sum(r["status"] == "fail" for r in new.values()))
    for kind, (n, x, y) in kinds.items():
        print(f"  {kind}: {n} in texts the old one passes; failing {x} ({x / n:.0%}) -> {y} ({y / n:.1%})")
    print("4. failures lost:", len(lost), lost[:5])
    a, b = rows(args.dir / "old-na.jsonl"), rows(args.dir / "new-na.jsonl")
    print("5. without a requested cut:", len(a), "texts,", sum(len(r["altered"]) for r in a.values()), "alterations, equal:", a == b)
    from v051_moved_words import sessions
    texts = {k: (s, f) for k, s, f in sessions([args.dir / "tasks.json"], True)}
    print("3. failing only in the new one:", len(only_new), f"({len(only_new) / len(old):.1%})")
    if args.new_src:
        sys.path.insert(0, str(args.new_src.resolve()))
        from voznativa.compare import compare
        for key in new:
            for i in compare(*texts[key], omission_allowed=True)["issues"]:
                if i["code"] in RULE:
                    print("  ", "NEW " if key in only_new else "both", key.rsplit("/", 1)[-1], i["code"], "\n      source:", i["source_sentence"], "\n      text:  ", i["candidate_sentence"])
        from v051_lookalikes import speed
        speed(args.old_src, args.new_src, [args.dir / "tasks.json"])
        subprocess.run(["git", "diff", "--stat", "HEAD", "--", "voznativa"], cwd=args.new_src, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
