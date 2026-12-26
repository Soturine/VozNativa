#!/usr/bin/env python3
"""v0.43: the Skill asked to correct real texts with known slips, and the commands the host refuses.

Four slips of different kinds (``KINDS`` of v039_tools_benchmark) are put by program into news and blog texts recorded as CC BY or public
domain. The sessions run with ``v042_skill_real_text.py run``; ``count`` says which slips are left and which other places changed.

    python -X utf8 scripts/experiments/v043_skill_proofread.py draw --split dev --each 16 --seed 1 --out <dir outside the checkout>
    python -X utf8 scripts/experiments/v042_skill_real_text.py run --src <checkout> --arm new --tasks <dir>/tasks.json --work <empty dir> --out <dir>
    python -X utf8 scripts/experiments/v043_skill_proofread.py count --arms old new --tasks <dir>/tasks.json --out <dir>
"""
from __future__ import annotations

import argparse
import difflib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent)]
from v039_tools_benchmark import KINDS
from v042_skill_real_text import pool

SLIPS = 4
FOREIGN = re.compile(r"\b(?:the|and|of|is|are|with|that|los|las|del|les|des|et)\b|[^\x00-\u024f\u2010-\u2030\u20ac]", re.I)
REQUESTS = {
    "dev": ("Corrige os erros de português deste texto.", "Revisa isto antes de eu publicar.", "Tem erro de português aqui? Arruma para mim.",
            "Passa um pente-fino na gramática deste texto."),
    "conf": ("Faz a revisão ortográfica e gramatical disto.", "Corrige este texto, só o que estiver errado.", "Vê se escrevi tudo certo e conserta o que precisar.",
             "Preciso que você revise o português deste texto."),
    "conf4": ("Conserta os erros deste texto para mim.", "Dá uma olhada no português disto e corrige.", "Este texto vai para o site amanhã. Tira os erros.",
              "Pode corrigir a ortografia e a concordância aqui?"),
    "conf5": ("Tira os erros de digitação e de gramática daqui.", "Confere o português disto antes de eu mandar.",
              "Me ajuda a corrigir este texto?", "Vou imprimir isto. Corrige o que estiver errado."),
    "dev5": ("Revisa a ortografia disto para mim.", "Tem coisa errada neste texto, acerta.", "Passa o corretor nisto, mas com atenção.",
             "Corrige o português antes de eu publicar isto."),
    "dev6": ("Dá uma corrigida nisto, por favor.", "Procura os erros deste texto e conserta.", "Revisão rápida aqui: só o que estiver errado.",
             "Escrevi correndo. Vê o que ficou errado e arruma."),
    "dev7": ("Corrige os erros de gramática deste texto.", "Vou publicar isto hoje, confere o português.", "Acho que tem erro de concordância aqui, conserta.",
             "Lê isto e tira os erros de escrita."),
}


def plant(text: str, rng: random.Random) -> tuple[str, list[dict]]:
    """Slips of different kinds, never two in the same sentence; each with the words that surround it."""
    kinds, done = rng.sample(sorted(KINDS), len(KINDS)), []
    spans = [(m.start(), m.end()) for m in re.finditer(r"[^.!?\n]+[.!?]*", text) if len(m.group(0).split()) > 5]
    rng.shuffle(spans)
    for kind in kinds:
        for a, b in spans:
            hit = len(done) < SLIPS and not re.search(r'["“”«»]', text[a:b]) and KINDS[kind](text[a:b])
            if hit and text[a + hit[0]:a + hit[1]] != hit[2]:
                done.append({"kind": kind, "start": a + hit[0], "end": a + hit[1], "right": text[a + hit[0]:a + hit[1]], "wrong": hit[2]})
                spans.remove((a, b))
                break
    for d in sorted(done, key=lambda d: -d["start"]):
        text = text[:d["start"]] + d["wrong"] + text[d["end"]:]
    return text, sorted(done, key=lambda d: d["start"])


def draw(split: str, each: int, seed: int, out: Path, exclude: list[Path]) -> None:
    rng, tasks = random.Random(seed), []
    used = {t["source"] for f in exclude for t in json.loads(f.read_text(encoding="utf-8"))["tasks"]}
    rows = [r for source in ("news", "essay") for r in pool(source, split.rstrip("4567"), 90, 220) if r[0] not in used and not FOREIGN.search(r[1])]
    rng.shuffle(rows)
    for key, text in rows:
        wrong, slips = plant(text, rng)
        if len(slips) == SLIPS:
            n = len(tasks)
            tasks.append({"id": f"slip-{n + 1:02}", "kind": "slip", "source": key, "request": REQUESTS[split][n % 4], "text": wrong, "published": text, "slips": slips})
        if len(tasks) == each:
            break
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(tasks), "tasks")


def tokens(text: str) -> list[str]:
    return re.findall(r"\w+|[^\w\s]", text.replace("“", '"').replace("”", '"').replace("’", "'"))


def changed(a: str, b: str) -> list[tuple[str, str]]:
    a, b = tokens(a), tokens(b)
    return [(" ".join(a[i:j]), " ".join(b[k:n])) for op, i, j, k, n in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if op != "equal"]


def count(tasks: Path, out: Path, arms: list[str]) -> None:
    """A slip is left when its sentence in the result still has the wrong form; every other difference from the published text is another place."""
    total = {}
    for t in json.loads(tasks.read_text(encoding="utf-8"))["tasks"]:
        for arm in arms:
            r = json.loads((out / f"{t['id']}__{arm}.json").read_text(encoding="utf-8"))
            final = r.get("final_text") or t["text"]
            left, moved = [], changed(t["published"], final)
            for s in t["slips"]:
                a, b = max(0, s["start"] - 25), s["end"] + 25
                before = tokens(t["published"][:s["start"]])
                shift = sum(len(tokens(x["wrong"])) - len(tokens(x["right"])) for x in t["slips"] if x["start"] < s["start"])
                src = tokens(t["text"])
                i, n = len(before) + shift, len(tokens(s["wrong"]))
                keep = set()
                for block in difflib.SequenceMatcher(None, src, tokens(final), False).get_matching_blocks():
                    keep |= set(range(block.a, block.a + block.size))
                wide = range(max(0, i - 1), min(len(src), i + n + 1))          # the slip and one word on each side, all untouched
                if all(k in keep for k in wide):
                    left.append(s)
            k = total.setdefault(arm, {"slips": 0, "left": 0, "other": 0, "refused": 0, "skill": 0, "compare": 0, "seconds": 0, "sessions": 0, "left_kinds": {}})
            wrong = {(" ".join(tokens(s["right"])), " ".join(tokens(s["wrong"]))) for s in left}
            other = [m for m in moved if m not in wrong]
            k["sessions"] += 1
            k["slips"] += len(t["slips"])
            k["left"] += len(left)
            k["other"] += len(other)
            k["refused"] += bool(r.get("cli_denied"))
            k["skill"] += bool(r.get("skill_invoked"))
            k["compare"] += any(" compare " in c for c in r.get("cli_calls", []))
            k["seconds"] += r.get("seconds", 0)
            for s in left:
                k["left_kinds"][s["kind"]] = k["left_kinds"].get(s["kind"], 0) + 1
            print(json.dumps({"task": t["id"], "arm": arm, "left": [(s["kind"], t["text"][max(0, s["start"] - 30):s["end"] + 30]) for s in left], "other": other}, ensure_ascii=False))
    (out / f"count-{'-'.join(arms)}.json").write_text(json.dumps(total, indent=1), encoding="utf-8")
    print(json.dumps(total))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("draw", "count"))
    ap.add_argument("--split", choices=tuple(REQUESTS))
    ap.add_argument("--each", type=int, default=16)
    ap.add_argument("--seed", type=int, default=43)
    ap.add_argument("--exclude", type=Path, nargs="*", default=[])
    ap.add_argument("--arms", nargs="*", default=[])
    ap.add_argument("--tasks", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.command == "draw":
        draw(args.split, args.each, args.seed, args.out, args.exclude)
    else:
        count(args.tasks, args.out, args.arms)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
