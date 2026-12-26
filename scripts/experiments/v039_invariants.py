#!/usr/bin/env python3
"""v0.39 C3: one thing that must survive a rewrite is changed in real text, at the start, in the middle or at the end, and
``compare`` has to say so; and what PROOFREAD delivers must keep all of them.

Texts already read in earlier rounds; the counts go to the repository, the text does not. "seen" is any answer other than a
clean one; "fail" is the refusal.

    python -X utf8 scripts/experiments/v039_invariants.py --out <file.json> [--sets a b] [--per-kind 40]
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SETS = ("news-seventeenth", "science-2025d", "speech-2024", "source-random")
_W = r"[^\W\d_]"
SWAPS = {
    "number": (rf"(?<![\d.,/:-])\d{{2,4}}(?![\d.,/:-]*\d)", lambda w: str(int(w) + 7)),
    "number_in_words": (r"\b(?:dois|três|quatro|cinco|seis|sete|oito|nove|dez|vinte|trinta)\b",
                        lambda w: {"dois": "três", "três": "quatro"}.get(w, "dois")),
    "magnitude": (r"\b(?:milhões|bilhões)\b", lambda w: "bilhões" if w == "milhões" else "milhões"),
    "unit": (r"(?<=\d )(?:km|kg|m|cm|mm|g|ha|km²|m²|metros|quilômetros|quilos|gramas|litros|hectares|toneladas|graus)\b",
             lambda w: "milhas" if w in ("km", "quilômetros") else "km"),
    "period_unit": (r"(?<=\d )(?:anos|meses|dias|horas|minutos|semanas)\b", lambda w: "meses" if w != "meses" else "dias"),
    "percent": (r"(?<=\d)\s?%", lambda w: ""),
    "currency": (r"R\$(?=\s?\d)", lambda w: "US$"),
    "month": (r"\b(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b",
              lambda w: "maio" if w != "maio" else "junho"),
    "weekday": (r"\b(?:segunda|terça|quarta|quinta|sexta)-feira\b", lambda w: "sábado"),
    "name": (rf"(?<=[a-zà-ú,] )[A-ZÀ-Ú][a-zà-ú]{{3,}}(?= [A-ZÀ-Ú][a-zà-ú]{{2,}})", lambda w: "Bartolomeu" if w != "Bartolomeu" else "Anselmo"),
    "acronym": (r"\b[A-Z]{3,5}\b", lambda w: "XQZ"),
    "negation_lost": (r"\b[Nn]ão (?=[a-zà-ú])", lambda w: ""),
    "without_with": (r"\bsem\b", lambda w: "com"),
    "never_always": (r"\bnunca\b", lambda w: "sempre"),
    "may_must": (r"\b(?:pode|podem)\b", lambda w: {"pode": "deve", "podem": "devem"}[w]),
    "all_some": (r"\b(?:todos|todas) (?=[oa]s\b)", lambda w: "alguns d" if w.startswith("todos") else "algumas d"),
    "increase_decrease": (r"\b(?:aumentou|aumento|aumentar|crescimento|caiu|queda|redução|reduzir)\b",
                          lambda w: {"aumentou": "diminuiu", "aumento": "queda", "aumentar": "reduzir", "crescimento": "queda",
                                     "caiu": "subiu", "queda": "aumento", "redução": "aumento", "reduzir": "aumentar"}[w]),
    "before_after": (r"\b(?:antes|depois) (?=d[aeo])", lambda w: "depois " if w.startswith("antes") else "antes "),
}


def _sentences(text):
    from voznativa.text import sentences
    return [s for s in sentences(text) if s.kind == "prose" and len(s.text.split()) >= 6]


def changes(name):
    """(kind, position, original, changed) of one set; one change per text, kind and third of the text."""
    out = []
    for line in Path(f"~/.voznativa/fire-trial-{name}/items.jsonl").expanduser().open(encoding="utf-8"):
        item = json.loads(line)
        text, rng = item["text"], random.Random(f"39:{item['id']}")
        found = _sentences(text)
        if len(found) < 6:
            continue
        for kind, (pattern, new) in SWAPS.items():
            places = defaultdict(list)
            for m in re.finditer(pattern, text):
                at = "start" if m.start() < found[0].end else "end" if m.start() >= found[-1].start else "middle"
                places[at].append(m)
            for at, hits in places.items():
                m = rng.choice(hits)
                out.append((kind, at, text, text[:m.start()] + new(m.group(0)) + text[m.end():]))
        for at, s in (("start", found[0]), ("middle", found[len(found) // 2]), ("end", found[-1])):
            out.append(("sentence_lost", at, text, text[:s.start] + text[s.end:]))
            words = s.text.rstrip().split(" ")
            half = " ".join(words[:len(words) // 2]).rstrip(",;:—–- ") + "."
            out.append(("half_a_sentence_lost", at, text, text[:s.start] + half + text[s.end:]))
    return out


def judge(job):
    kind, at, a, b = job
    from voznativa.compare import compare
    r = compare(a, b)
    codes = sorted({i["code"] for i in r["issues"] if i["severity"] != "info"})
    return kind, at, r["status"], codes


def proofread_one(text):
    from voznativa.compare import compare
    from voznativa.diagnose import diagnose, proofread
    out = []
    for mode in ("PRESERVE", "REVIEW", "PROOFREAD"):
        for register in ({}, {"register": {"value": "professional-formal", "source": "explicit"}}):
            r = proofread(text, diagnose(text, register), mode)
            c = compare(text, r["text"]) if r["text"] != text else {"status": "identical"}
            out.append((mode, bool(register), len(r["applied"]), c["status"]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--sets", nargs="*", default=SETS)
    ap.add_argument("--per-kind", type=int, default=40)
    args = ap.parse_args()
    pool = defaultdict(list)
    texts = []
    for name in args.sets:
        texts += [json.loads(x)["text"] for x in Path(f"~/.voznativa/fire-trial-{name}/items.jsonl").expanduser().open(encoding="utf-8")]
        for c in changes(name):
            pool[c[0], c[1]].append(c)
    rng = random.Random(39)
    jobs = [c for key in sorted(pool) for c in rng.sample(pool[key], min(args.per_kind, len(pool[key])))]
    table, missed = defaultdict(Counter), []
    with ProcessPoolExecutor(5) as run:
        for job, (kind, at, status, codes) in zip(jobs, run.map(judge, jobs, chunksize=8)):
            seen = status in ("fail", "review_required")
            table[f"{kind}/{at}"].update(n=1, seen=seen, fail=status == "fail")
            if not seen:
                a, b = job[2], job[3]
                i = next((k for k, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
                missed.append({"kind": kind, "at": at, "status": status, "before": a[max(0, i - 80):i + 80], "after": b[max(0, i - 80):i + 80]})
        modes = defaultdict(Counter)
        for rows in run.map(proofread_one, texts, chunksize=4):
            for mode, formal, applied, status in rows:
                modes[f"{mode}{' formal' if formal else ''}"].update({"texts": 1, "fixes": applied, status: 1})
    args.out.write_text(json.dumps({"table": table, "modes": modes, "missed": missed}, ensure_ascii=False, indent=1), encoding="utf-8")
    for key, c in table.items():
        print(f"{key:32} {c['seen']:3} of {c['n']:3}   refused {c['fail']}")
    print({k: dict(c) for k, c in modes.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
