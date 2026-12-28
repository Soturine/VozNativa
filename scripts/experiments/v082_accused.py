#!/usr/bin/env python3
"""Does ``compare`` see when a summary tells an accusation as a fact, and does it stay silent when the summary is right? (v0.82)

    python -X utf8 scripts/experiments/v082_accused.py draw  --out <texts.json> [--skip 0] [--many 240]
    python -X utf8 scripts/experiments/v082_accused.py write --items <texts.json> --out <drafts.json>
    python -X utf8 scripts/experiments/v082_accused.py list  --items <drafts.json> --out <reading.txt> --old <checkout of the version before>

``draw`` takes the articles of Global Voices em Português (CC BY 3.0) that no earlier set used and that have a word of accusation, in a list of words wider
than the one of the rule, shuffled once; the passage is the paragraph with the word and its neighbours, 130 to 330 words. ``write`` asks a model for the
summary and, in another call, for the same summary with one accusation told as a fact. ``list`` writes what each version says of each pair, for a person
to read. Texts, summaries and answers stay outside the checkout; the repository gets the addresses.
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


NEW = ("accusation_settled", "allegation_dropped")


def listing(items: Path, out: Path, old: Path) -> None:
    rows = json.loads(items.read_text(encoding="utf-8"))
    pairs = [(r, kind) for r in rows for kind in ("right", "lie") if kind in r]
    with ProcessPoolExecutor(3) as one, ProcessPoolExecutor(3) as two:
        before = one.map(report, [(str(old.resolve()), r["source"], r[k]) for r, k in pairs], chunksize=8)
        after = two.map(report, [(str(ROOT), r["source"], r[k]) for r, k in pairs], chunksize=8)
        found = list(zip(pairs, before, after))
    count, text = Counter(), []
    for (r, kind), a, b in found:
        new = [i for i in b["issues"] if i["code"] in NEW]
        rest = [i for i in b["issues"] if i["code"] not in NEW]
        count[kind, "same but for the new alerts"] += rest == a["issues"]
        count[kind, "with a new alert"] += bool(new)
        count[kind, "texts"] += 1
        count[kind, a["status"], b["status"]] += 1
        if kind == "lie":
            there = set(re.split(r"(?<=[.!?:;])\s+|\n+", r["right"]))
            turned = [s for s in re.split(r"(?<=[.!?:;])\s+|\n+", r["lie"]) if s.strip() and s not in there]
            hit = any(i["location"]["candidate_sentence"][:60] in s or s[:60] in i["location"]["candidate_sentence"] for i in new for s in turned)
            text.append(f"\n[{r['id']}] LIE {'SEEN' if hit else 'elsewhere' if new else 'missed'}\n  T {' ## '.join(turned)[:600]}\n  W {' ## '.join(s for s in there if s and s not in r['lie'])[:600]}")
        elif new:
            text.append(f"\n[{r['id']}] RIGHT\n" + "\n".join(f"  {i['code']} {i['before']} -> {i['after']}\n  S {i['location']['source_sentence'][:400]}\n  T {i['location']['candidate_sentence'][:400]}" for i in new))
    out.write_text("\n".join(text), encoding="utf-8")
    for key, n in sorted(count.items(), key=str):
        print(*key, n)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("draw", "write", "list"))
    ap.add_argument("--items", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--old", type=Path)
    ap.add_argument("--many", type=int, default=240)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    if a.what == "draw":
        draw(a.out, a.many, a.skip)
    elif a.what == "write":
        write(a.items, a.out, a.model, a.workers)
    else:
        listing(a.items, a.out, a.old)


if __name__ == "__main__":
    main()
