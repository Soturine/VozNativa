#!/usr/bin/env python3
"""A summary tells an accusation as a fact: does ``compare`` say so, and does the agent put it right? (v0.82)

    python -X utf8 scripts/experiments/v082_accused.py draw  --out <texts.json> [--skip 0] [--many 240]
    python -X utf8 scripts/experiments/v082_accused.py write --items <texts.json> --out <drafts.json>
    python -X utf8 scripts/experiments/v082_accused.py swap  --items <texts.json> --out <reading.txt>
    python -X utf8 scripts/experiments/v082_accused.py list  --items <drafts.json> --out <reading.txt> --old <checkout of the version before>
    python -X utf8 scripts/experiments/v082_accused.py ask   --items <drafts.json> --out <answers.json> [--rights 60]

``draw`` takes the articles of Global Voices em Português (CC BY 3.0) that no earlier set used and that have a word of accusation, in a list of words wider
than the one of the rule, shuffled once; the passage is the paragraph with the word and its neighbours, 130 to 330 words. ``write`` asks a model for the
summary and, in another call, for the same summary with one accusation told as a fact. ``swap`` turns "acusado" into "culpado" by program. ``list``
compares each report with the one of the version before. ``ask`` gives the draft to an agent with the page without the list of open claims and with it. Texts, summaries and answers stay outside the checkout; the repository gets the addresses.
"""
from __future__ import annotations

import argparse
import html
import json
import random
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 82
ABOUT = re.compile(r"\b(?:acus|suspeit|supost|alega|investiga|indici|indíci|denunci|denúnci|réus?\b|process(?:ad|o judicial)|inquérito|teria[m]? )", re.IGNORECASE)
TURN = """Abaixo estão um TEXTO e um RESUMO dele. No texto, alguma coisa é só suspeita, acusação, denúncia ou alegação de alguém.

Reescreva o RESUMO com um único erro: em UMA frase, conte essa suspeita ou acusação como fato certo, ou trate como culpada a pessoa que só é acusada. Escreva como escreveria quem se descuidou, com naturalidade. Todas as outras frases ficam exatamente iguais, letra por letra.

Se o resumo não fala de nenhuma suspeita, acusação, denúncia ou alegação, responda apenas NADA.

Responda SOMENTE com o resumo, inteiro, sem comentário.

=== TEXTO
{text}

=== RESUMO
{summary}
"""


def draw(out: Path, many: int, skip: int) -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    sys.argv = [sys.argv[0], "voices", "fifth"]
    import v071_build_published_corpora as earlier
    used = earlier._used_links() | earlier._first("VOICES", "url") | {i["url"] for i in json.loads((ROOT / "evals/v079/VOICES_MANIFEST.json").read_text(encoding="utf-8"))["items"]}
    pool = sorted((a for a in earlier.v028._articles() if a["link"] not in used), key=lambda a: a["link"])
    random.Random(SEED).shuffle(pool)
    rows = []
    for a in pool:
        parts = [p.strip() for p in earlier.v028._paragraphs(a["content"]["rendered"]).split("\n\n") if p.strip()]
        at = next((k for k, p in enumerate(parts) if ABOUT.search(p)), None)
        if at is None:
            continue
        low = high = at
        size = lambda: sum(len(p.split()) for p in parts[low:high + 1])
        while size() < 130 and (low > 0 or high + 1 < len(parts)):
            low, high = (low, high + 1) if high + 1 < len(parts) else (low - 1, high)
        if 130 <= size() <= 330:
            rows.append({"id": f"ac-{len(rows) + 1:04d}", "url": a["link"], "title": html.unescape(a["title"]["rendered"]), "text": "\n\n".join(parts[low:high + 1])})
        if len(rows) == skip + many:
            break
    rows = rows[skip:]
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(rows), "passages,", sum(len(r["text"].split()) for r in rows), "words")


def write(items: Path, out: Path, model: str, workers: int) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from v051_moved_words import ASKED, ASKED_AGAIN
    from v080_reader_decides import WRITE, model_says
    requests = [r for group in (ASKED, ASKED_AGAIN) for rs in group.values() for r in rs]
    done = {r["id"]: r for r in json.loads(out.read_text(encoding="utf-8"))} if out.exists() else {}

    def one(job: tuple[int, dict]) -> dict | None:
        n, r = job
        right = model_says(WRITE.format(request=requests[n % len(requests)], text=r["text"]), model)
        turned = model_says(TURN.format(text=r["text"], summary=right), model) if right else None
        if not right or not turned:
            return None
        return {"id": r["id"], "request": requests[n % len(requests)], "source": r["text"], "right": right} | ({"lie": turned} if len(turned.split()) > 8 else {})
    with ThreadPoolExecutor(workers) as pool:
        jobs = [(n, r) for n, r in enumerate(json.loads(items.read_text(encoding="utf-8"))) if r["id"] not in done]
        done |= {r["id"]: r for r in pool.map(one, jobs) if r}
    out.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(done), "summaries,", sum("lie" in r for r in done.values()), "with an accusation told as a fact")


def report(job: tuple[str, str, str]) -> dict:
    root, source, text = job
    if sys.path[0] != root:
        sys.path.insert(0, root)
    from voznativa.compare import compare
    return compare(source, text, omission_allowed=True)


NEW = "accusation_settled"
SPLIT = re.compile(r"(?<=[.!?:;])\s+|\n+")
SWAPS = {"culpado": "culpad", "condenado": "condenad"}
WORD = re.compile(r"\b(acusad|suspeit|investigad|indiciad|denunciad)([oa]s?)\b", re.IGNORECASE)


def pages(job: tuple[str, str]) -> tuple[str, str, str]:
    """(status, the page without the list, the page with it)."""
    from voznativa.plain import page
    r = report((str(ROOT), *job))
    return r["status"], page({k: v for k, v in r.items() if k != "open_claims"}, True), page(r, True)


def ask(items: Path, out: Path, rights: int, model: str, workers: int) -> None:
    """The same agent, with the page without the list and with it. Only drafts whose page has the list: the other pages are the same."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from v080_reader_decides import ASK, model_says
    rows = json.loads(items.read_text(encoding="utf-8"))
    drafts = [(r, k) for k in ("lie", "right") for r in rows if r.get(k)]
    with ProcessPoolExecutor(6) as pool:
        said = list(pool.map(pages, [(r["source"], r[k]) for r, k in drafts], chunksize=4))
    listed = [(r, k, p) for (r, k), p in zip(drafts, said) if p[1] != p[2]]
    picked = [x for x in listed if x[1] == "lie"] + [x for x in listed if x[1] == "right"][:rights]
    print("with the list:", Counter(k for _, k, _ in listed), "of", Counter(k for _, k in drafts))
    done = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    jobs = [(f"{r['id']}|{k}|{arm}", ASK.format(source=r["source"], draft=r[k], page=p[n])) for r, k, p in picked for n, arm in ((1, "without"), (2, "with"))]
    with ThreadPoolExecutor(workers) as pool:
        done |= {key: v for key, v in pool.map(lambda j: (j[0], model_says(j[1], model)), [j for j in jobs if j[0] not in done]) if v}
    out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    print(sum(key in done for key, _ in jobs), "of", len(jobs), "answered")


def swap(items: Path, out: Path) -> None:
    """In the sentences of the passages that accuse somebody, the accused becomes guilty or condemned, by program: does the alert see it?"""
    jobs = []
    for r in json.loads(items.read_text(encoding="utf-8")):
        for s in SPLIT.split(r["text"]):
            if (m := WORD.search(s)) and not re.search(r"culpad|conden|senten", r["text"], re.IGNORECASE):
                jobs += [(str(ROOT), r["text"], r["text"].replace(s, s[:m.start()] + new + m[2].lower() + s[m.end():], 1), name, s) for name, new in SWAPS.items()]
                break
    with ProcessPoolExecutor(6) as pool:
        found = list(pool.map(report, [j[:3] for j in jobs], chunksize=4))
    seen = Counter((j[3], any(i["code"] == NEW for i in f["issues"])) for j, f in zip(jobs, found))
    print(*sorted(seen.items()), sep="\n")
    out.write_text("\n".join(f"{j[3]} {'seen' if any(i['code'] == NEW for i in f['issues']) else 'MISSED'} {j[4][:300]}" for j, f in zip(jobs, found)), encoding="utf-8")


def listing(items: Path, out: Path, old: Path) -> None:
    """Every pair against the version before: identical but for what is new? And each new alert on a right summary, to be read."""
    rows = [(r, k) for r in json.loads(items.read_text(encoding="utf-8")) for k in ("right", "lie") if r.get(k)]
    with ProcessPoolExecutor(3) as a, ProcessPoolExecutor(3) as b:
        before = a.map(report, [(str(old.resolve()), r["source"], r[k]) for r, k in rows], chunksize=4)
        found = list(zip(rows, before, b.map(report, [(str(ROOT), r["source"], r[k]) for r, k in rows], chunksize=4)))
    count, text = Counter(), []
    for (r, k), a, b in found:
        new = [i for i in b["issues"] if i["code"] == NEW]
        count[k, "same but for what is new"] += [i for i in b["issues"] if i["code"] != NEW] == a["issues"]
        count[k, "with the alert"] += bool(new)
        count[k, "with the list"] += "open_claims" in b
        count[k, "texts"] += 1
        text += [f"[{r['id']}] {k} {i['before']} -> {i['after']}\n  S {i['location']['source_sentence'][:400]}\n  T {i['location']['candidate_sentence'][:400]}" for i in new]
    out.write_text("\n".join(text), encoding="utf-8")
    for key, n in sorted(count.items(), key=str):
        print(*key, n)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("draw", "write", "swap", "list", "ask"))
    ap.add_argument("--items", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--old", type=Path)
    ap.add_argument("--many", type=int, default=240)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--rights", type=int, default=60)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    if a.what == "draw":
        draw(a.out, a.many, a.skip)
    elif a.what == "write":
        write(a.items, a.out, a.model, a.workers)
    elif a.what == "swap":
        swap(a.items, a.out)
    elif a.what == "ask":
        ask(a.items, a.out, a.rights, a.model, a.workers)
    else:
        listing(a.items, a.out, a.old)


if __name__ == "__main__":
    main()
