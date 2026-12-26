#!/usr/bin/env python3
"""v0.41: does the Skill look words up (``atlas orthography``) before it corrects an old text, and does the text get better?

Real passages of old books, with two slips of one letter put in each. ``dev`` and ``conf`` never share a book (split of
``v040_old_spelling``); the requests differ too. The texts stay outside the checkout.

    python -X utf8 scripts/experiments/v041_skill_old_text.py draw --split dev --out <dir outside the checkout>
    python -X utf8 scripts/experiments/v041_skill_old_text.py run --src <checkout> --arm <name> --tasks <dir>/tasks.json --work <empty dir> --out <dir>
    python -X utf8 scripts/experiments/v041_skill_old_text.py score --tasks <dir>/tasks.json --out <dir>
"""
from __future__ import annotations

import argparse
import difflib
import json
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent)]
SEED = 41
REQUESTS = {
    "dev": ["Copiei este trecho de um livro antigo. Corrija só os erros de digitação.",
            "Revise este texto antigo antes de eu publicar no blog do museu.",
            "Conserta os enganos de quem digitou isto, mas deixa a grafia da época."],
    "conf": ["Vou reeditar este livro velho. Confere a ortografia deste trecho e arruma só o que for engano de digitação.",
             "Digitei isto de um jornal antigo e devo ter errado alguma tecla. Arruma para mim.",
             "Revisa este trecho antigo antes de eu mandar para a gráfica.",
             "Corrija os erros desta transcrição sem modernizar nada.",
             "Passa um pente-fino neste trecho de um livro antigo, por favor."]}
WORD = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*|\d+|[^\w\s]")


def with_slips(text: str, rng: random.Random, how_many: int = 2) -> tuple[str, list[list[str]]]:
    from v040_old_spelling import slip
    places = [m for m in re.finditer(r"(?<![’'\-\w])[a-zà-ú]{5,}(?![’'\-\w])", text) if len(re.findall(rf"\b{m.group(0)}\b", text)) == 1]
    made = []
    for m in sorted(rng.sample(places, how_many), key=lambda m: -m.start()):
        while (bad := slip(m.group(0), rng)) == m.group(0):
            pass
        text = text[:m.start()] + bad + text[m.end():]
        made.append([m.group(0), bad])
    return text, made[::-1]


def _sources(d) -> list[dict]:
    if isinstance(d, dict):
        d = d.get("tasks", []) + d.get("replaced", []) + d.get("not_old_portuguese", [])
    return [t for t in d if isinstance(t, dict) and "source" in t] if isinstance(d, list) else []


def draw(split: str, out: Path, size: int, seed: int, unlisted: bool, exclude: Path | None) -> None:
    from v040_old_spelling import books, wikisource
    rng, tasks = random.Random(seed), []
    pools = [list(books(split))] if split == "dev" else [list(books(split)), list(wikisource())]
    if unlisted:                       # only passages with a word the counts know nothing about, as published
        from voznativa.oldspelling import period_spelling
        pools = [[(k, good) for k, found in pool if (good := [p for p in found[:40] if period_spelling(p)["unlisted"]])] for pool in pools]
    if exclude:                        # documents of an earlier conference, its spares included
        seen = {t["source"] for f in exclude.glob("*.json") for t in _sources(json.loads(f.read_text(encoding="utf-8")))}
        pools = [[p for p in pool if p[0] not in seen] for pool in pools]
    for pool in pools:
        for key, found in rng.sample(pool, size // len(pools)):
            published = rng.choice(found)
            text, slips = with_slips(published, rng)
            n = len(tasks)
            tasks.append({"id": f"{split}-{n + 1:02}", "source": key, "request": REQUESTS[split][n % len(REQUESTS[split])],
                          "published": published, "text": text, "slips": slips})
    out.mkdir(parents=True, exist_ok=True)
    (out / "tasks.json").write_text(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(tasks), "tasks")


def run(src: Path, arm: str, tasks: Path, work: Path, out: Path, workers: int) -> None:
    from v0105_host_session import run as session

    def one(t: dict) -> str:
        target = out / f"{t['id']}__{arm}.json"
        if target.exists():                                   # never rerun a recorded session
            return f"{t['id']} kept"
        text = work / f"{t['id']}__{arm}.txt"
        text.write_text(t["text"], encoding="utf-8")
        try:
            row = session(SimpleNamespace(skill_src=str(src), text=str(text), request=t["request"], model="haiku", explicit=False, no_skill=False,
                                          workdir=str(work / f"{t['id']}__{arm}"), max_turns=30, timeout=600, max_budget_usd=None, stop_hook=None))
        except Exception as error:                            # host error, quota, timeout: kept, with the reason
            row = {"not_run": f"{type(error).__name__}: {str(error)[:200]}"}
        target.write_text(json.dumps(row, ensure_ascii=False, indent=1), encoding="utf-8")
        return f"{t['id']} {row.get('not_run') or row['seconds']}"
    for d in (work, out):
        d.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(workers) as pool:
        for line in pool.map(one, json.loads(tasks.read_text(encoding="utf-8"))["tasks"]):
            print(arm, line, flush=True)


def looked_up_first(record: dict) -> bool:
    """``atlas orthography`` ran without an error before the first thing written."""
    for t in record["tools"]:
        if t["tool"] in ("Bash", "PowerShell") and "atlas orthography" in t["input"] and t.get("error") is False:
            return True
        if t["tool"] in ("Write", "Edit") or (t["tool"] in ("Bash", "PowerShell") and re.search(r"sed -i|(?<!\d)>\s*[\"']?final|cp ", t["input"])):
            return False
    return False


def reading(task: dict, final: str) -> dict:
    """Against the passage as published: slips put right, and other words that are no longer as published."""
    a, b = WORD.findall(task["published"]), WORD.findall(final)
    changed, words = [], {good for good, _ in task["slips"]}
    for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            changed.append([" ".join(a[i:j]), " ".join(b[k:l])])
    left = [w for w in words if any(re.search(rf"\b{w}\b", x) for x, _ in changed)]
    return {"slips": len(words), "repaired": len(words) - len(left), "left": left,
            "other": [c for c in changed if not any(re.search(rf"\b{w}\b", c[0]) for w in words)]}


def score(tasks: Path, out: Path) -> None:
    by_id = {t["id"]: t for t in json.loads(tasks.read_text(encoding="utf-8"))["tasks"]}
    arms: dict[str, dict] = {}
    for p in sorted(out.glob("*__*.json")):
        key, arm = p.stem.split("__")
        r, t = json.loads(p.read_text(encoding="utf-8")), by_id.get(key)
        a = arms.setdefault(arm, {"sessions": 0, "not_run": 0, "skill": 0, "lookup": 0, "lookup_first": 0, "compare": 0, "slips": 0, "repaired": 0,
                                  "other_words": 0, "seconds": 0})
        if t is None:
            continue
        a["sessions"] += 1
        if r.get("not_run") or not r.get("final_text"):
            a["not_run"] += 1
            continue
        a["skill"] += r["skill_invoked"]
        a["lookup"] += any("atlas orthography" in c for c in r["cli_calls"])
        a["lookup_first"] += looked_up_first(r)
        a["compare"] += any(" compare " in c for c in r["cli_calls"])
        a["seconds"] += round(r["seconds"])
        if "published" in t:
            read = reading(t, r["final_text"])
            a["slips"] += read["slips"]
            a["repaired"] += read["repaired"]
            a["other_words"] += len(read["other"])
            print(key, arm, "lookup" if looked_up_first(r) else "-", "left:", read["left"], "other:", read["other"])
        else:
            from v014_live_campaign import score as checks
            print(key, arm, "lookup" if any("atlas orthography" in c for c in r["cli_calls"]) else "-", "failed checks:",
                  [k for k, ok in checks(t, r)["checks"].items() if not ok])
    (out / "summary.json").write_text(json.dumps(arms, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(arms, indent=1))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("draw", "run", "score"))
    ap.add_argument("--split", choices=("dev", "conf"))
    ap.add_argument("--size", type=int, default=6)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--unlisted", action="store_true")
    ap.add_argument("--exclude", type=Path, help="folder of an earlier draw")
    ap.add_argument("--src", type=Path)
    ap.add_argument("--arm")
    ap.add_argument("--tasks", type=Path)
    ap.add_argument("--work", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    if args.command == "draw":
        draw(args.split, args.out, args.size, args.seed, args.unlisted, args.exclude)
    elif args.command == "run":
        run(args.src, args.arm, args.tasks, args.work, args.out, args.workers)
    else:
        score(args.tasks, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
