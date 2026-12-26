#!/usr/bin/env python3
"""v0.46: what ``compare`` says of real shortened texts, and whether a value changed in them is still a failure.

The texts are the ones real Skill sessions wrote (``v042_skill_real_text.py run``); nothing here calls a model. Run once per checkout:

    python -X utf8 scripts/experiments/v046_requested_cuts.py run --src <checkout> --sessions <dir>/tasks.json:<arm>,<arm> ... --out <file>
    python -X utf8 scripts/experiments/v046_requested_cuts.py count --old <file> --new <file>
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

SHORTER = ("mail", "short")
NUMBER = re.compile(r"(?<![\w.,/:-])(\d{1,3}(?:\.\d{3})*|\d+)(?![\w/:-]|[.,]\d)")
QUOTED = re.compile(r'"[^"\n]+"|“[^”\n]+”|«[^»\n]+»')
DAYS = ("segunda", "terça", "quarta", "quinta", "sexta")


def altered(text: str, source: str) -> list[tuple[str, str, str, str]]:
    """(kind, value put in, value taken out, text): the candidate with one value changed: each of its first three numbers plus one, its first day
    of the week, its first person's name, a name nobody mentioned, and its first
    two numbers replaced by each of the first five that the source has only inside a quotation."""
    out = []
    for m in list(NUMBER.finditer(text))[:3]:
        n = int(m.group(1).replace(".", "")) + 1
        new = f"{n:,}".replace(",", ".") if "." in m.group(1) else str(n)
        out.append(("number", new, m.group(1), text[:m.start()] + new + text[m.end():]))
    if m := re.search(r"\b(" + "|".join(DAYS) + r")(?=-feira| \()", text):
        new = DAYS[(DAYS.index(m.group(1)) + 1) % 5]
        out.append(("day", new, m.group(1), text[:m.start()] + new + text[m.end():]))
    if m := re.search(r"(?<=[a-zà-ú,] )[A-Z][a-zà-ú]{2,} [A-Z][a-zà-ú]{2,}", text):
        out.append(("name", "Quilante", m.group(0), text[:m.start()] + "Norberto Quilante" + text[m.end():]))
    if m := re.search(r"\.(?=\s|$)", text):
        out.append(("invented", "Quilante", "", text[:m.start()] + ", segundo Norberto Quilante" + text[m.start():]))
    outside = re.sub(QUOTED, " ", source)
    inside = [n.group(1) for q in QUOTED.finditer(source) for n in NUMBER.finditer(q.group(0))]
    for new in [n for n in dict.fromkeys(inside) if n not in NUMBER.findall(outside) and n not in NUMBER.findall(text)][:5]:
        for m in list(NUMBER.finditer(text))[:2]:
            out.append(("quoted", new, m.group(1), text[:m.start()] + new + text[m.end():]))
    return out


def one(job: tuple[str, str, str, str, bool]) -> dict:
    src, key, source, final, asked = job
    sys.path.insert(0, src)
    from voznativa.compare import compare

    def issues(candidate: str) -> dict:
        r = compare(source, candidate, omission_allowed=asked)
        return {"status": r["status"], "items": [[i["code"], i["severity"], i.get("type"), i.get("text"), i.get("rewording")] for i in r["issues"]]}
    return {"id": key, **issues(final), "altered": [[kind, new, issues(text), gone] for kind, new, gone, text in altered(final, source)]}


def run(src: Path, sessions: list[str], out: Path, plain: bool) -> None:
    jobs = []
    for entry in sessions:
        path, arms = entry.rsplit(":", 1)
        for t in json.loads(Path(path).read_text(encoding="utf-8"))["tasks"]:
            for arm in arms.split(",") if plain or t["kind"] in SHORTER else ():
                r = json.loads((Path(path).parent / f"{t['id']}__{arm}.json").read_text(encoding="utf-8"))
                final = r.get("final_text") or ""
                if final and (plain or len(final.split()) < len(t["text"].split())):
                    jobs.append((str(src), f"{Path(path).parent.name}/{t['id']}/{arm}", t["text"], final, not plain))
    with ProcessPoolExecutor(5) as pool:
        rows = list(pool.map(one, jobs, chunksize=4))
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "texts;", Counter(r["status"] for r in rows))


def count(old: Path, new: Path) -> dict:
    a, b = ({r["id"]: r for r in json.loads(p.read_text(encoding="utf-8"))} for p in (old, new))
    assert a.keys() == b.keys()
    critical = lambda r: [i for i in r["items"] if i[1] == "critical"]
    lost, n = [], 0
    for k in a:
        for (kind, value, x, gone), (_, _, y, _) in zip(a[k]["altered"], b[k]["altered"]):
            if x["status"] == "fail":
                n += 1
                # the change shows in the value put in or in the one taken out
                shown = [any(i[0] == "span_added" and value in (i[3] or "") or i[0] == "span_missing" and gone and gone in (i[3] or "")
                             for i in critical(r)) for r in (x, y)]
                if y["status"] != "fail" or shown == [True, False]:
                    lost.append([k, kind, value])
    return {"texts": len(a), "fail_old": sum(r["status"] == "fail" for r in a.values()), "fail_new": sum(r["status"] == "fail" for r in b.values()),
            "fail_only_new": [k for k in a if b[k]["status"] == "fail" != a[k]["status"]],
            "no_longer_fail": [k for k in a if a[k]["status"] == "fail" != b[k]["status"]],
            "critical_old": sum(len(critical(r)) for r in a.values()), "critical_new": sum(len(critical(r)) for r in b.values()),
            "altered": n, "altered_kinds": dict(Counter(x[0] for r in a.values() for x in r["altered"] if x[2]["status"] == "fail")), "altered_lost": lost,
            "left_critical": [[k, *i[:4]] for k in b for i in critical(b[k]) if i[0] != "span_missing"],
            "now_questions": [[k, *i[2:]] for k in b for i in b[k]["items"] if i[4] == "value_from_a_quotation"]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=("run", "count"))
    ap.add_argument("--src", type=Path)
    ap.add_argument("--sessions", nargs="*", default=[])
    ap.add_argument("--plain", action="store_true", help="every kind of text, without telling compare that a cut was asked for")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--old", type=Path)
    ap.add_argument("--new", type=Path)
    args = ap.parse_args()
    if args.command == "run":
        run(args.src.resolve(), args.sessions, args.out, args.plain)
    else:
        print(json.dumps(count(args.old, args.new), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
