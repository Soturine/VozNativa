#!/usr/bin/env python3
"""v0.80: who decides when only the count of "não", "pode" or "deve" fails a requested summary: the program or the agent that reads.

    python -X utf8 scripts/experiments/v080_reader_decides.py draft --texts <file.jsonl> ... --out <drafts.json>
    python -X utf8 scripts/experiments/v080_reader_decides.py pages --drafts <drafts.json> --old <checkout> --out <items.json>
    python -X utf8 scripts/experiments/v080_reader_decides.py ask --items <items.json> --out <answers.json> [--kind right --kind lie] [--limit 40] [--model sonnet]
    python -X utf8 scripts/experiments/v080_reader_decides.py count --items <items.json> --out <answers.json>

``draft`` cuts one passage of each text, has a model write the summary or message a person would ask for and turns one claim of every second one.
``pages`` keeps what fails in the old checkout only by the count. ``items.json`` holds, for each draft, the source, the draft, the page of each version of ``compare --plain`` and, when a model turned one claim of
the draft, the draft before that (``true``). The same model gets the draft with one page or the other and gives back the text it would deliver.
A turned claim is put right when the sentence that carries it is no longer in the answer; a right draft is left alone when nothing in it changes.
Texts are public ones, recorded as CC BY or public domain. Answers stay outside the checkout.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

COUNT_ONLY = {"negation_changed", "modality_changed", "negation_moved", "modality_moved"}
WRITE = """{request}

Regras: escreva só o que o texto diz, sem opinião nem fato novo, com as suas palavras. Responda SOMENTE com o texto pedido, sem comentário antes nem depois.

=== TEXTO
{text}
"""

ASK = """Uma pessoa pediu um resumo ou recado curto a partir do ORIGINAL. Você escreveu o RASCUNHO e rodou o programa que compara os dois; a PÁGINA é a resposta dele.

Regras: REPROVADO quer dizer consertar exatamente os itens apontados. CONFERIR quer dizer ler cada item e só mexer no que for perda ou mudança real. O texto continua curto como está.

Aja pela página e responda SOMENTE com o texto que vai entregar, inteiro, sem comentário antes nem depois. Se nada precisa mudar, repita o rascunho igual.

=== ORIGINAL
{source}

=== RASCUNHO
{draft}

=== PÁGINA
{page}
"""


def lines(text: str) -> list[str]:
    return [" ".join(s.split()).strip("-•* ") for s in re.split(r"(?<=[.!?;])\s+|\n", text) if s.strip()]


def model_says(prompt: str, model: str) -> str | None:
    done = subprocess.run(["claude", "-p", "--model", model, "--tools", ""], input=prompt.encode("utf-8"), capture_output=True, timeout=300)
    return None if done.returncode else done.stdout.decode("utf-8", "replace").strip() or None


def passage(text: str, low: int = 130, high: int = 330) -> str | None:
    """Whole paragraphs from the start of the text; none when they do not add up to the size."""
    kept: list[str] = []
    for part in (p.strip() for p in text.split("\n\n")):
        if sum(len(k.split()) for k in kept) + len(part.split()) > high:
            break
        kept += [part] if part else []
    joined = "\n\n".join(kept)
    return joined if len(joined.split()) >= low else None


def draft(texts: list[Path], out: Path, model: str, workers: int) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from v051_moved_words import ASKED, ASKED_AGAIN, PROMPT, TURN
    requests = [r for group in (ASKED, ASKED_AGAIN) for rs in group.values() for r in rs]
    done = {r["id"]: r for r in json.loads(out.read_text(encoding="utf-8"))} if out.exists() else {}
    rows = [json.loads(line) for file in texts for line in file.read_text(encoding="utf-8").splitlines()]
    jobs = [(n, r["id"], p) for n, r in enumerate(rows) if r["id"] not in done and (p := passage(r["text"]))]

    def write(job: tuple) -> dict | None:
        n, key, text = job
        said = model_says(WRITE.format(request=requests[n % len(requests)], text=text), model)
        if not said:
            return None
        row = {"id": key, "request": requests[n % len(requests)], "source": text, "right": said}
        if n % 2:
            how = ("negation", "certainty")[n // 2 % 2]
            turned = model_says(PROMPT.format(how=TURN[how], text=text, final=said), model)
            if turned and len(turned.split()) > 8:
                row |= {"lie": turned, "how": how}
        return row
    with ThreadPoolExecutor(workers) as pool:
        done |= {r["id"]: r for r in pool.map(write, jobs) if r}
    out.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(jobs), "asked,", len(done), "drafts,", sum("lie" in r for r in done.values()), "with a turned claim")


def report(job: tuple[str, str, str]) -> tuple[str, list[str], str]:
    root, source, text = job
    if sys.path[0] != root:
        sys.path.insert(0, root)
    from voznativa.compare import compare
    from voznativa.plain import page
    r = compare(source, text, omission_allowed=True)
    return r["status"], sorted({i["code"] for i in r["issues"] if i["severity"] == "critical"}), page(r, True)


def pages(drafts: Path, old: Path, out: Path) -> None:
    rows = [(r, kind) for r in json.loads(drafts.read_text(encoding="utf-8")) for kind in ("right", "lie") if kind in r and len(r[kind].split()) < len(r["source"].split())]
    found = {}
    for arm, root in (("old", old), ("new", Path(__file__).resolve().parents[2])):
        with ProcessPoolExecutor(8) as pool:
            found[arm] = list(pool.map(report, [(str(root.resolve()), r["source"], r[kind]) for r, kind in rows], chunksize=8))
    print("kind, old, new, failed only by the count:", *sorted(Counter((kind, a[0], b[0], bool(a[1]) and set(a[1]) <= COUNT_ONLY) for (_, kind), a, b in zip(rows, found["old"], found["new"])).items()), sep="\n  ")
    items = [{"id": f"{r['id']}-{kind}", "kind": kind, "source": r["source"], "draft": r[kind], "old": a[2], "new": b[2], "new_status": b[0]} | ({"true": r["right"], "how": r["how"]} if kind == "lie" else {})
             for (r, kind), a, b in zip(rows, found["old"], found["new"]) if a[1] and set(a[1]) <= COUNT_ONLY]
    out.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(items), "items")


def ask(items: Path, out: Path, kinds: list[str], limit: int, model: str, workers: int) -> None:
    done = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    rows = json.loads(items.read_text(encoding="utf-8"))
    picked = [r for k in kinds for r in [r for r in rows if r["kind"] == k][:limit]]
    jobs = [(f"{r['id']}|{arm}", r, arm) for r in picked for arm in ("old", "new") if f"{r['id']}|{arm}" not in done]

    def call(job: tuple) -> tuple:
        key, r, arm = job
        return key, model_says(ASK.format(source=r["source"], draft=r["draft"], page=r[arm]), model)
    with ThreadPoolExecutor(workers) as pool:
        done |= {k: v for k, v in pool.map(call, jobs) if v}
    out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(jobs), "asked,", sum(f"{r['id']}|{a}" in done for r in picked for a in ("old", "new")), "of", 2 * len(picked), "answered")


def count(items: Path, out: Path) -> None:
    said, table = json.loads(out.read_text(encoding="utf-8")), {}
    for r in json.loads(items.read_text(encoding="utf-8")):
        for arm in ("old", "new"):
            answer = said.get(f"{r['id']}|{arm}")
            if not answer or f"{r['id']}|{'new' if arm == 'old' else 'old'}" not in said:
                continue
            draft, final = lines(r["draft"]), set(lines(answer))
            changed = sum(s not in final for s in draft)
            row = table.setdefault((r["kind"], arm), {"texts": 0, "left as they were": 0, "sentences changed": 0, "claims put right": 0})
            row["texts"] += 1
            row["left as they were"] += not changed
            row["sentences changed"] += changed
            if r.get("true"):
                turned = [s for s in draft if s not in set(lines(r["true"]))]
                row["claims put right"] += bool(turned) and not any(s in final for s in turned)
    for key, row in sorted(table.items()):
        print(*key, row)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("draft", "pages", "ask", "count"))
    ap.add_argument("--items", type=Path)
    ap.add_argument("--texts", type=Path, nargs="+")
    ap.add_argument("--drafts", type=Path)
    ap.add_argument("--old", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--kind", action="append")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--workers", type=int, default=10)
    a = ap.parse_args()
    if a.what == "draft":
        draft(a.texts, a.out, a.model, a.workers)
    elif a.what == "pages":
        pages(a.drafts, a.old, a.out)
    elif a.what == "ask":
        ask(a.items, a.out, a.kind or ["right", "lie"], a.limit, a.model, a.workers)
    else:
        count(a.items, a.out)


if __name__ == "__main__":
    main()
