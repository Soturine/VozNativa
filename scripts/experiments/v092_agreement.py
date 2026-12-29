#!/usr/bin/env python3
"""v0.92: "as casas bonita", "ficaram feliz", "a reunião foi adiado", "os professor". How many does diagnose see, and are the ones it sees right?

    python scripts/experiments/v092_agreement.py plant --texts <paragraphs.json> --half dev|conf --out <planted.json>
    python scripts/experiments/v092_agreement.py seen  --texts <planted.json> --src <checkout>
    python scripts/experiments/v092_agreement.py said  --texts <paragraphs.json> --src <checkout> --out <said.json>

``plant`` takes sentences of right text and puts one slip in each, by the shape of the words and not by the lists of ``voznativa/agreement.py``.
``seen`` counts the planted slips that ``diagnose`` points at. ``said`` keeps what the new rules say in real text, for somebody to read.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DET = r"(?:os|as|dos|das|nos|nas|aos|às|pelos|pelas|seus|suas|esses|essas|estes|estas|alguns|algumas|muitos|muitas|vários|várias|outros|outras)"
SHAPES = {
    "adjective": re.compile(rf"(?<![\w-]){DET}\s+[a-zà-ú]{{4,}}s\s+(?P<at>[a-zà-ú]{{4,}}s)(?=[.;:!?]|\s+(?:de|d[oa]s?|em|n[oa]s?|para|por|pel[oa]s?|com|que|foram|são|estão)\b)"),
    "after_verb": re.compile(r"(?<![\w-])(?:são|eram|foram|estão|estavam|ficaram)\s+(?:muito\s+|mais\s+)?(?P<at>[a-zà-ú]{4,}s)(?=[.;:!?]|\s+(?:de|d[oa]s?|em|n[oa]s?|para|por|pel[oa]s?|com|que)\b)"),
    "gender": re.compile(r"(?:^|(?<=[.!?] ))(?:O|A)\s+[a-zà-ú]{4,}\s+(?:é|era|foi|está|estava|ficou)\s+(?P<at>[a-zà-ú]{3,}[ai]d[oa])(?![\w-])"),
    "noun_in_r": re.compile(rf"(?<![\w-]){DET}\s+(?P<at>[a-zà-ú]{{2,}}(?:r|z)es)(?![\w-])"),
    "counted": re.compile(r"(?<![\w-])(?:os|as|dos|das|nos|nas|suas|seus|outros|outras)\s+(?:dois|duas|três|quatro|cinco)\s+(?P<at>[a-zà-ú]{4,}s)(?![\w-])"),
}


def _singular(word: str, known) -> str | None:
    ends = (("ões", "ão"), ("res", "r"), ("zes", "z"), ("ais", "al"), ("eis", "el"), ("éis", "el"), ("ns", "m"), ("s", ""))
    for end, one in ends:
        if word.endswith(end) and known(word[:-len(end)] + one):
            return word[:-len(end)] + one
    return None


def plant(texts: Path, half: str, out: Path) -> None:
    sys.path.insert(0, str(ROOT))
    from voznativa.oldspelling import is_current
    from voznativa.text import sentences
    rows, seen = [], set()
    paragraphs = [p["text"] for p in json.loads(texts.read_text(encoding="utf-8"))]
    cut = len(paragraphs) // 2
    for text in paragraphs[:cut] if half == "dev" else paragraphs[cut:]:
        for s in sentences(text):
            if s.kind != "prose" or not 30 < len(s.text) < 400 or s.text in seen:
                continue
            seen.add(s.text)
            for kind, shape in SHAPES.items():
                m = shape.search(s.text)
                if not m:
                    continue
                word = m["at"]
                if kind == "gender":
                    slip = word[:-1] + ("o" if word[-1] == "a" else "a")
                else:
                    slip = _singular(word, is_current)
                    if kind in ("adjective", "after_verb") and slip and slip[-1] in "oa" and not all(is_current(slip[:-1] + e) for e in ("o", "a", "os", "as")):
                        slip = None                             # a noun or a verb, not an adjective
                if slip and is_current(slip):
                    rows.append({"kind": kind, "text": s.text[:m.start("at")] + slip + s.text[m.end("at"):], "start": m.start("at"), "end": m.start("at") + len(slip), "right": word})
    random.Random(92).shuffle(rows)
    kept, count = [], Counter()
    for r in rows:
        if count[r["kind"]] < 400:
            count[r["kind"]] += 1
            kept.append(r)
    out.write_text(json.dumps(kept, ensure_ascii=False, indent=0), encoding="utf-8")
    print(dict(count))


def _found(job: tuple[str, str]) -> list[dict]:
    src, text = job
    if sys.path[0] != src:
        sys.path.insert(0, src)
    from voznativa.diagnose import diagnose
    return [{k: d.get(k) for k in ("type", "start", "end", "fix", "action")} for d in diagnose(text)["diagnostics"] if d["action"] != "preserve"]


def seen(texts: Path, src: Path) -> None:
    rows = json.loads(texts.read_text(encoding="utf-8"))
    with ProcessPoolExecutor(8) as pool:
        found = list(pool.map(_found, [(str(src.resolve()), r["text"]) for r in rows], chunksize=20))
    total, hit, form = Counter(), Counter(), Counter()
    for r, f in zip(rows, found):
        at = [d for d in f if d["start"] < r["end"] and r["start"] < d["end"]]
        total[r["kind"]] += 1
        hit[r["kind"]] += bool(at)
        form[r["kind"]] += any(d["fix"] and d["fix"].split()[-1].lower() == r["right"].lower() for d in at)
    print({k: f"{hit[k]} of {total[k]}, right form {form[k]}" for k in total}, sum(hit.values()), "of", sum(total.values()))


def said(texts: Path, src: Path, out: Path) -> None:
    sys.path.insert(0, str(src.resolve()))
    from voznativa import agreement
    from voznativa.text import sentences
    wanted = []
    for p in json.loads(texts.read_text(encoding="utf-8")):
        if any(agreement.find(s.text) for s in sentences(p["text"]) if s.kind == "prose"):
            wanted.append(p)
    rows = []
    with ProcessPoolExecutor(8) as pool:
        for p, found in zip(wanted, pool.map(_found, [(str(src.resolve()), p["text"]) for p in wanted], chunksize=20)):
            new = {(s.start + a, s.start + b) for s in sentences(p["text"]) if s.kind == "prose" for _, a, b, _, _ in agreement.find(s.text)}
            rows += [{"id": p["id"], **d, "around": p["text"][max(0, d["start"] - 110):d["start"]] + "[[" + p["text"][d["start"]:d["end"]] + "]]" + p["text"][d["end"]:d["end"] + 70]} for d in found if (d["start"], d["end"]) in new]
    random.Random(92).shuffle(rows)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(rows), Counter(r["type"] for r in rows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("plant", "seen", "said"))
    ap.add_argument("--texts", type=Path, required=True)
    ap.add_argument("--half", choices=("dev", "conf"), default="dev")
    ap.add_argument("--src", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.step == "plant":
        plant(a.texts, a.half, a.out)
    elif a.step == "seen":
        seen(a.texts, a.src)
    else:
        said(a.texts, a.src, a.out)
