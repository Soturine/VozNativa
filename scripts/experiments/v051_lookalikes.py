#!/usr/bin/env python3
"""v0.51: is a word swapped for one that looks like it pointed out, how often does the alert come up in delivered texts, and what does it cost?

    python -X utf8 scripts/experiments/v051_lookalikes.py swap --tasks <dir>/tasks.json
    python -X utf8 scripts/experiments/v051_lookalikes.py speed --old <checkout> --new <checkout> --tasks <dir>/tasks.json
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]
# Beginnings of the pairs of ``compare._LOOKALIKES``, written here again so that the measure does not read the rule
SWAPS = (("ratific", "retific"), ("infring", "inflig"), ("iminen", "eminen"), ("emigra", "imigra"), ("mandato", "mandado"), ("absolv", "absorv"), ("prescrev", "proscrev"),
         ("prescri", "proscri"), ("tráfego", "tráfico"), ("descrimin", "discrimin"), ("sessão", "cessão"), ("sessões", "cessões"), ("cassou", "caçou"), ("cassação", "caça"),
         ("cassar", "caçar"), ("cassad", "caçad"), ("deferi", "diferi"), ("descrição", "discrição"), ("aprend", "apreend"), ("acend", "ascend"), ("delat", "dilat"))
TIMED = """
import json, sys, time
sys.path.insert(0, sys.argv[1])
from voznativa.compare import compare
rows = json.loads(open(sys.argv[2], encoding='utf-8').read())
compare(*rows[0], omission_allowed=True)
start = time.perf_counter()
for source, final in rows:
    compare(source, final, omission_allowed=True)
print(time.perf_counter() - start)
"""


def swap(tasks: list[Path]) -> None:
    from v051_moved_words import sessions
    from voznativa.compare import compare

    def told(a: str, b: str) -> bool:
        return any(i["code"] == "lookalike_swapped" for i in compare(a, b)["issues"])
    rows = sessions(tasks, False)
    texts = {t: k for k, s, f in rows for t in (s, f)}
    tried, missed = 0, []
    for text, key in texts.items():
        for a, b in (p for pair in SWAPS for p in (pair, pair[::-1])):
            if m := re.search(rf"\b{a}(?=\w*)", text, re.I):
                new = text[:m.start()] + (b.capitalize() if m.group(0)[0].isupper() else b) + text[m.end():]
                tried += 1
                if not told(text, new):
                    missed.append(f"{key}: {text[max(0, m.start() - 40):m.end() + 30]!r} -> {b}")
    real = [k for k, s, f in rows if told(s, f)]
    print(json.dumps({"swapped": tried, "missed": len(missed), "delivered": len(rows), "told": real}, ensure_ascii=False))
    print("\n".join(missed))


def speed(old: Path, new: Path, tasks: list[Path]) -> None:
    from v051_moved_words import sessions
    at = tasks[0].parent / "speed.json"
    at.write_text(json.dumps([[s, f] for _, s, f in sessions(tasks, True)], ensure_ascii=False), encoding="utf-8")
    took: dict[str, list[float]] = {"old": [], "new": []}
    for _ in range(5):
        for arm, src in (("old", old), ("new", new)):
            took[arm].append(float(subprocess.run([sys.executable, "-X", "utf8", "-c", TIMED, str(src.resolve()), str(at)], capture_output=True, text=True, check=True).stdout))
    print(json.dumps({k: [round(min(v), 2), [round(x, 2) for x in v]] for k, v in took.items()}), "ratio", round(min(took["new"]) / min(took["old"]), 3))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("swap", "speed"))
    ap.add_argument("--tasks", type=Path, nargs="+", required=True)
    ap.add_argument("--old", type=Path)
    ap.add_argument("--new", type=Path)
    args = ap.parse_args()
    swap(args.tasks) if args.command == "swap" else speed(args.old, args.new, args.tasks)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
