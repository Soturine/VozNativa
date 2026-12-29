#!/usr/bin/env python3
"""How many of the false warnings of ``diagnose`` does an agent act on, and how many of the right ones does it miss?

    python -X utf8 scripts/experiments/v081_agent_and_warnings.py items --labels <labels.json> --warnings <new.json> --texts <folder> ... --out <items.json>
    python -X utf8 scripts/experiments/v081_agent_and_warnings.py ask --items <items.json> --out <answers.json>
    python -X utf8 scripts/experiments/v081_agent_and_warnings.py count --items <items.json> --out <answers.json>

A warning a person labelled goes to the agent with its paragraph, as ``diagnose`` prints it. The other arm gets the paragraph alone, with the same request.
What counts is whether the words the warning points at came back changed. At most two warnings of the same kind from one document. Published CC BY texts;
excerpts and answers stay outside the checkout.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

ASK = """Uma pessoa pediu: "corrija os erros de português deste trecho". Só erro: palavra ou construção certa fica como está, mesmo que exista melhor. Fala citada, título, nome e trecho em outra língua ficam como estão.
{warned}
Responda SOMENTE com o trecho inteiro, corrigido ou igual, sem comentário.

=== TRECHO
{text}
"""
WARNED = """
O programa que ajuda você apontou o que está abaixo. Ele não lê: aponta pela forma, e pode errar. Quem decide é você.
{warning}
"""


def items(labels: list[Path], warnings: list[Path], texts: list[Path], out: Path, each: int, seed: int) -> None:
    source = {}
    for folder in texts:
        for file in folder.glob("*.jsonl"):
            source |= {r["id"]: r["text"] for r in map(json.loads, file.read_text(encoding="utf-8").splitlines())}
    rows, seen = [], Counter()
    for one, two in zip(labels, warnings):
        said = {(r["id"], r["type"], r["start"]): r["right"] for r in json.loads(one.read_text(encoding="utf-8"))}
        found = [w for w in json.loads(two.read_text(encoding="utf-8")) if w["id"] in source]
        random.Random(seed).shuffle(found)
        for w in found:
            if seen[w["id"], w["type"]] == 2:
                continue
            seen[w["id"], w["type"]] += 1
            text, at = source[w["id"]], w["start"]
            marked = re.search(r"\[\[(.*?)\]\]", w["around"], re.DOTALL)
            a, b = text.rfind("\n", 0, at) + 1, text.find("\n", at)
            part = text[a:b if b >= 0 else len(text)]
            if not marked or not 40 < len(part) < 2500:
                continue
            span = marked.group(1)
            rows.append({"id": f"{w['id']}:{w['type']}:{at}", "stratum": w["stratum"], "type": w["type"], "right": said[w["id"], w["type"], at], "severity": w["severity"],
                         "text": part, "at": at - a, "span": span, "warning": {"tipo": w["type"], "gravidade": w["severity"], "trecho": span, "aviso": w["message"], "forma": w.get("fix")}})
    wrong, right = [r for r in rows if not r["right"]], [r for r in rows if r["right"]]
    picked = random.Random(seed).sample(wrong, min(each, len(wrong))) + random.Random(seed).sample(right, min(each, len(right)))
    out.write_text(json.dumps(picked, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(wrong), "false and", len(right), "right to draw from;", len(picked), "drawn")


def ask(file: Path, out: Path, model: str, workers: int) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from v080_reader_decides import model_says
    done = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    jobs = [(f"{r['id']}|{arm}", r, arm) for r in json.loads(file.read_text(encoding="utf-8")) for arm in ("alone", "warned") if f"{r['id']}|{arm}" not in done]

    def call(job: tuple) -> tuple:
        key, r, arm = job
        warned = WARNED.format(warning=json.dumps(r["warning"], ensure_ascii=False)) if arm == "warned" else ""
        return key, model_says(ASK.format(warned=warned, text=r["text"]), model)
    with ThreadPoolExecutor(workers) as pool:
        done |= {k: v for k, v in pool.map(call, jobs) if v}
    out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(jobs), "asked")


def touched(row: dict, answer: str) -> bool:
    """Did the words the warning points at, or the word on either side of them, come back changed?"""
    old, new = ([(m.group(), m.start(), m.end()) for m in re.finditer(r"[\w'’-]+|[^\w\s]", t)] for t in (row["text"], answer))
    a, b = row["at"], row["at"] + len(row["span"])
    inside = [i for i, (_, s, e) in enumerate(old) if e > a and s < b]
    first, last = min(inside, default=0), max(inside, default=0)
    return any(tag != "equal" and i1 <= last + 1 and max(i2, i1 + 1) > first for tag, i1, i2, _, _ in SequenceMatcher(None, [w[0] for w in old], [w[0] for w in new], False).get_opcodes())


def count(file: Path, out: Path) -> None:
    said, table = json.loads(out.read_text(encoding="utf-8")), defaultdict(lambda: [0, 0])
    for r in json.loads(file.read_text(encoding="utf-8")):
        if all(f"{r['id']}|{arm}" in said for arm in ("alone", "warned")):
            for arm in ("alone", "warned"):
                for key in (("all", r["right"], arm), (r["type"], r["right"], arm)):
                    table[key][0] += touched(r, said[f"{r['id']}|{arm}"])
                    table[key][1] += 1
    for (kind, right, arm), (n, of) in sorted(table.items(), key=lambda t: (t[0][0] != "all", t[0])):
        print(f"{kind:20} {'right warning' if right else 'false warning':14} {arm:7} changed {n} of {of}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("items", "ask", "count"))
    ap.add_argument("--labels", type=Path, nargs="+")
    ap.add_argument("--warnings", type=Path, nargs="+")
    ap.add_argument("--texts", type=Path, nargs="+")
    ap.add_argument("--items", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--each", type=int, default=80)
    ap.add_argument("--seed", type=int, default=81)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    if a.what == "items":
        items(a.labels, a.warnings, a.texts, a.out, a.each, a.seed)
    elif a.what == "ask":
        ask(a.items, a.out, a.model, a.workers)
    else:
        count(a.items, a.out)


if __name__ == "__main__":
    main()
