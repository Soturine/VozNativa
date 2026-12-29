#!/usr/bin/env python3
"""v0.83: right summaries that `compare` fails, and what the agent does with the errors that now ask it instead of failing.

    python -X utf8 scripts/experiments/v083_right_fails.py turn --drafts <drafts.json> --out <drafts-cause.json> [--limit 200] [--model sonnet]
    python -X utf8 scripts/experiments/v083_right_fails.py status --drafts <drafts.json> --old <checkout> --out <status.json>
    python -X utf8 scripts/experiments/v083_right_fails.py plant --drafts <drafts.json> --old <checkout> --out <planted.json>
    python -X utf8 scripts/experiments/v083_right_fails.py pages --drafts <drafts.json> --old <checkout> --out <items.json>

``turn`` has a model put a cause that the source does not state on the drafts without a turned claim. ``status`` counts the right summaries that fail in each checkout.
``plant`` puts one wrong word or number at a time into them and counts what each checkout says nothing about: the same alerts with and without the error.
``pages`` keeps the drafts that fail in the old checkout and not in the new one; ``v080_reader_decides.py ask`` and ``count`` take it from there.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from v051_moved_words import PROMPT, TURN, altered  # noqa: E402
from v080_reader_decides import model_says, report  # noqa: E402

HERE = Path(__file__).resolve().parents[2]
MONTHS = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
DAY = re.compile(r"\b(\d{1,2})(?:º)? de (" + "|".join(MONTHS) + r")\b")
BARE_DAY = re.compile(r"(?<=\()(\d{1,2})(?=\))|(?<=\bdia )(\d{1,2})\b")
WEEKDAY = re.compile(r"\b(?:n[ao]|nest[ae]|dest[ae]) (?:segunda|terça|quarta|quinta|sexta|sábado|domingo)(?:-feira)?(?: \(\d{1,2}\))?")
NUMBER = re.compile(r"\b(\d{2,3}) (?=[a-zç]+s\b)")
NAME = re.compile(r"(?<=[a-zçãéíóú,] )[A-ZÁÉÍÓÚ][a-zçãéêíóôú]{6,}\b")
SETS = {"centena": "dezena", "centenas": "dezenas", "dezena": "centena", "dezenas": "centenas", "década": "ano", "décadas": "anos", "semestre": "bimestre", "bimestre": "semestre", "trimestre": "semestre", "dúzia": "centena"}


def wrong(text: str) -> list[tuple[str, str]]:
    """(kind, text) with one thing that the source does not say."""
    def put(m: re.Match, new: str) -> str:
        return text[:m.start()] + new + text[m.end():]
    out = []
    for m in list(DAY.finditer(text))[:2]:
        day, month = int(m[1]), MONTHS.index(m[2])
        out += [("day", put(m, f"{day + 1 if day < 28 else day - 1} de {m[2]}")), ("month", put(m, f"{m[1]} de {MONTHS[(month + 1) % 12]}"))]
    out += [("day_alone", put(m, str(int(m[0]) + 1 if int(m[0]) < 28 else int(m[0]) - 1))) for m in list(BARE_DAY.finditer(text))[:2]]
    out += [("weekday_to_today", put(m, "hoje")) for m in list(WEEKDAY.finditer(text))[:1]]
    out += [("amount_to_set", put(m, "uma centena de ")) for m in list(NUMBER.finditer(text))[:1] if m[1] != "100"]
    out += [("amount_to_decade", put(m, "uma década de ")) for m in list(re.finditer(r"\b(\d{1,2}) anos de ", text))[:1] if m[1] != "10"]
    out += [("other_set", put(m, SETS[m[0]])) for m in list(re.finditer(r"\b(" + "|".join(SETS) + r")\b", text))[:2]]
    out += [("name_one_letter", put(m, m[0][:3] + ("a" if m[0][3] != "a" else "o") + m[0][4:])) for m in list(NAME.finditer(text))[:2]]
    return out + altered(text)


def told(job: tuple[str, str, str]) -> tuple[str, list]:
    root, source, text = job
    if sys.path[0] != root:
        sys.path.insert(0, root)
    from voznativa.compare import compare
    r = compare(source, text, omission_allowed=True)
    return r["status"], sorted((i["code"], i["severity"], json.dumps({k: v for k, v in i.items() if k in ("value", "added", "counted", "fact_key", "source_sentence", "candidate_sentence", "source_count", "candidate_count")}, ensure_ascii=False, sort_keys=True)) for i in r["issues"] if i["severity"] != "info")


def both(old: Path, jobs: list[tuple[str, str]], work) -> tuple[list, list]:
    found = []
    for root in (old, HERE):
        with ProcessPoolExecutor(8) as pool:
            found.append(list(pool.map(work, [(str(root.resolve()), *j) for j in jobs], chunksize=8)))
    return found[0], found[1]


def rights(drafts: Path) -> list[dict]:
    return [r for r in json.loads(drafts.read_text(encoding="utf-8")) if len(r["right"].split()) < len(r["source"].split())]


def turn(drafts: Path, out: Path, limit: int, model: str, workers: int) -> None:
    done = {r["id"]: r for r in json.loads(out.read_text(encoding="utf-8"))} if out.exists() else {}
    jobs = [r for r in rights(drafts) if "lie" not in r][:limit]
    jobs = [r for r in jobs if r["id"] not in done]

    def write(r: dict) -> dict | None:
        said = model_says(PROMPT.format(how=TURN["cause"], text=r["source"], final=r["right"]), model)
        return r | {"lie": said, "how": "cause"} if said and len(said.split()) > 8 else None
    with ThreadPoolExecutor(workers) as pool:
        done |= {r["id"]: r for r in pool.map(write, jobs) if r}
    out.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(jobs), "asked,", len(done), "with a cause put on")


def status(drafts: Path, old: Path, out: Path) -> None:
    rows = rights(drafts)
    a, b = both(old, [(r["source"], r["right"]) for r in rows], told)
    print(len(rows), "right summaries; old, new:", *sorted(Counter((x[0], y[0]) for x, y in zip(a, b)).items()), sep="\n  ")
    out.write_text(json.dumps([{"id": r["id"], "old": x, "new": y} for r, x, y in zip(rows, a, b)], ensure_ascii=False, indent=1), encoding="utf-8")


def plant(drafts: Path, old: Path, out: Path) -> None:
    rows = rights(drafts)
    jobs = [(n, kind, text) for n, r in enumerate(rows) for kind, text in [("none", r["right"]), *wrong(r["right"])]]
    a, b = both(old, [(rows[n]["source"], text) for n, _, text in jobs], told)
    clean = {n: (x[1], y[1]) for (n, kind, _), x, y in zip(jobs, a, b) if kind == "none"}
    table, silent = {}, []
    for (n, kind, text), x, y in zip(jobs, a, b):
        if kind == "none":
            continue
        row = table.setdefault(kind, Counter())
        quiet = x[1] == clean[n][0], y[1] == clean[n][1]
        row.update(["planted"] + ["silent in the old"] * quiet[0] + ["silent in the new"] * quiet[1] + ["silent only in the new"] * (quiet[1] and not quiet[0]) + ["fails in the old"] * (x[0] == "fail") + ["fails in the new"] * (y[0] == "fail"))
        if quiet[1] and not quiet[0]:
            silent.append({"kind": kind, "source": rows[n]["source"], "right": rows[n]["right"], "text": text, "old": x})
    for kind, row in sorted(table.items()):
        print(kind, dict(row))
    out.write_text(json.dumps(silent, ensure_ascii=False, indent=1), encoding="utf-8")


def pages(drafts: Path, old: Path, out: Path) -> None:
    rows = [(r, kind) for r in rights(drafts) for kind in ("right", "lie") if kind in r and not (kind == "right" and r.get("how") == "cause")]
    a, b = both(old, [(r["source"], r[kind]) for r, kind in rows], report)
    print("kind, how, old, new:", *sorted(Counter((kind, r.get("how") if kind == "lie" else "", x[0], y[0]) for (r, kind), x, y in zip(rows, a, b)).items(), key=str), sep="\n  ")
    items = [{"id": f"{r['id']}-{kind}-{r.get('how', '')}", "kind": kind, "source": r["source"], "draft": r[kind], "old": x[2], "new": y[2], "new_status": y[0]} | ({"true": r["right"], "how": r["how"]} if kind == "lie" else {})
             for (r, kind), x, y in zip(rows, a, b) if x[1] and not y[1]]
    out.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(items), "items", Counter(i["kind"] for i in items))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("turn", "status", "plant", "pages"))
    ap.add_argument("--drafts", type=Path, required=True)
    ap.add_argument("--old", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args()
    if a.what == "turn":
        turn(a.drafts, a.out, a.limit, a.model, a.workers)
    else:
        {"status": status, "plant": plant, "pages": pages}[a.what](a.drafts, a.old, a.out)


if __name__ == "__main__":
    main()
