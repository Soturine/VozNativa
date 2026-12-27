#!/usr/bin/env python3
"""v0.62: the pairs of the blind human review, from requests on articles no round used, answered with the Skill and without it.

    python -X utf8 scripts/experiments/v062_blind.py draw --evidence ../v012-integral-evidence --out <folder>
    (v042_skill_real_text.py run --arm cand ... ; run --arm none ...)
    python -X utf8 scripts/experiments/v062_blind.py pairs --out <folder>
    python -X utf8 scripts/human_review_package.py build --tasks <folder>/pairs.json --out <folder>/enviar

``pairs`` keeps the first text of each kind in which both arms wrote something different, shuffles the pairs and draws the side of each one. Nobody
picks a pair by reading it. ``pairs.json`` says which arm wrote what: it stays with the maintainer.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASKED = {
    "short": ("Resume este texto num parágrafo.", "Quais são os pontos principais? Responde em tópicos."),
    "mail": ("Escreve uma mensagem para o grupo do trabalho contando isto.", "Faz um e-mail curto para uma professora sobre este texto."),
    "clear": ("Reescreve este texto para ficar mais claro e gostoso de ler, sem mudar o que ele diz.", "Este texto está duro. Deixa mais natural."),
    "lay": ("Explica este texto para quem nunca ouviu falar do assunto.", "Conta isto em linguagem simples, para a minha avó."),
}

# People are asked to read forty of these: none about violence, by the words and before any session.
HARD_TO_READ = re.compile(r"estupr|sexual|assassin|matar|matou|morte|mort[oa]s?\b|morreu|tortur|abus|suic[ií]d|espanc|cad[áa]ver|massacr|bomb|tiro|execu[çt]|genoc|agred|agress|viol[êe]n|terroris|guerra", re.I)


def draw(evidence: Path, out: Path, each: int, seed: int) -> None:
    sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1])]
    import v028_build_conference_corpora as voices
    import v042_skill_real_text as real
    seen = " ".join(path.read_text(encoding="utf-8") for path in real.HOME.glob("fire-trial*/items.jsonl"))
    opened = {t["source"] for f in evidence.glob("v0*/tasks*.json") for t in json.loads(f.read_text(encoding="utf-8"))["tasks"] if "source" in t}
    articles = [x for x in voices._articles() if x["link"] not in seen and x["link"] not in opened]
    random.Random(seed).shuffle(articles)
    rows = []
    for article in articles:
        text = real._passage(voices._paragraphs(article["content"]["rendered"]), 90, 200)
        if text and not HARD_TO_READ.search(text):
            rows.append((article["link"], text))
        if len(rows) == each * len(ASKED):
            break
    kinds = [k for k in ASKED for _ in range(each)]
    tasks = [{"id": f"{kind}-blind-{n:03}", "kind": kind, "genre": "essay", "source": link, "request": ASKED[kind][n % 2], "text": text} for n, (kind, (link, text)) in enumerate(zip(kinds, rows))]
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(articles), "articles never used;", len(tasks), "requests")


def pairs(out: Path, each: int, seed: int) -> None:
    rng, kept, left = random.Random(seed), [], []
    for t in json.loads((out / "tasks.json").read_text(encoding="utf-8"))["tasks"]:
        texts = {arm: (json.loads((out / f"{t['id']}__{arm}.json").read_text(encoding="utf-8")).get("final_text") or "").strip() for arm in ("cand", "none")}
        why = "one arm wrote nothing" if not all(texts.values()) else "the same text" if len(set(texts.values())) == 1 else ""
        if why or sum(k["kind"] == t["kind"] for k in kept) == each:
            left.append((t["id"], why or "enough of this kind"))
            continue
        sides = [{"arm": arm, "text": text} for arm, text in texts.items()]
        rng.shuffle(sides)
        kept.append({"task": f"{t['id']}:{sides[0]['arm']}:{sides[1]['arm']}", "case": t["id"], "kind": t["kind"], "original": f"[Pedido: {t['request']}]\n\n{t['text']}", "a": sides[0], "b": sides[1]})
    rng.shuffle(kept)
    source = hashlib.sha256("".join(sorted(k["a"]["text"] + k["b"]["text"] for k in kept)).encode()).hexdigest()
    (out / "pairs.json").write_text(json.dumps({"kind": "voznativa.blind_tasks", "seed": seed, "focus": None, "tasks": kept, "source_run_sha256": source,
                                                "note": "arm names are stored for decoding; do not open this file while reviewing"}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(kept), "pairs;", sum(k["a"]["arm"] == "cand" for k in kept), "with the Skill on side A; left out:", left)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("draw", "pairs"))
    ap.add_argument("--evidence", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--each", type=int, default=9)
    ap.add_argument("--seed", type=int, default=62)
    a = ap.parse_args()
    draw(a.evidence, a.out, a.each + 1, a.seed) if a.what == "draw" else pairs(a.out, a.each, a.seed)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
