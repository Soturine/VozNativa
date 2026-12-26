#!/usr/bin/env python3
"""v0.40 (O1): when only the spelling of an old text is updated, does ``compare`` say so, and say nothing else?

Passages in old spelling, updated by a small model ("atualize só a ortografia"). ``dev`` and ``conf`` never share a book:

* ``dev``: books of Project Gutenberg whose hash is even;
* ``conf``: the other books, and Wikisource pages.

    python -X utf8 scripts/experiments/v040_old_spelling.py collect --split dev --out <dir outside the checkout>
    python -X utf8 scripts/experiments/v040_old_spelling.py rewrite --out <dir>                          # `claude -p`, haiku
    python -X utf8 scripts/experiments/v040_old_spelling.py words --out <dir>                            # the changed words, to read
    python -X utf8 scripts/experiments/v040_old_spelling.py plant --out <dir>                            # errors put in on purpose
    python -X utf8 scripts/experiments/v040_old_spelling.py measure --code <checkout> --name <n> --out <dir> [--pairs planted-old]
    python -X utf8 scripts/experiments/v040_old_spelling.py slips --code <checkout> --split conf --out <dir>              # O2
"""
from __future__ import annotations

import argparse
import bz2
import csv
import difflib
import hashlib
import json
import random
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
HOME = Path("~/.voznativa").expanduser()
WIKISOURCE = "ptwikisource-latest-pages-articles.xml.bz2"
SEED, PER_SOURCE = 40, 60
# chosen by a rough look of the spelling, on purpose not by the pattern of the product
OLD = re.compile(r"\b\w*(?:ph|th|[aeiou](?:ll|nn|ff|pp|tt|cc|mm)[aeiou]|ct[aeio]|gn[aeio])\w*\b|\b(?:hontem|elle|ella|he|hum|huma|cousa|dous)\b", re.I)
ASK = ("Atualize para a ortografia de hoje do português cada trecho numerado abaixo. Mude só a grafia das palavras: não troque palavra, ordem, "
       "pontuação nem conteúdo. Responda só com um objeto JSON que leva cada número ao trecho com a grafia atualizada.\n\n")


def even(key: str) -> bool:
    return hashlib.sha256(key.encode()).digest()[0] % 2 == 0


def fits(p: str) -> bool:
    return (25 <= len(p.split()) <= 110 and p[-1] in ".!?" and re.match(r"[A-ZÀ-Ú—«“\"]", p) is not None
            and not re.search(r"[{}\[\]|<>=_*]|http|\d{4,}\s*\d{4,}", p) and len(OLD.findall(p)) >= 3)


def books(split: str):
    with (HOME / "gutenberg-pt/pg_catalog.csv").open(encoding="utf-8") as f:
        ids = sorted(int(r["Text#"]) for r in csv.DictReader(f) if r["Language"] == "pt" and r["Type"] == "Text")
    for i in ids:
        path = HOME / f"gutenberg-pt/txt/{i}.txt"
        if even(f"pg:{i}") == (split == "dev") and path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
            found = [q for q in (" ".join(p.split()) for p in text.split("\n\n")[20:-60]) if q and fits(q)]
            if found:
                yield f"pg:{i}", found


def wikisource():
    from v039_values import _text
    for _, page in ElementTree.iterparse(bz2.open(HOME / "dumps-20261201" / WIKISOURCE)):
        if page.tag.endswith("}page"):
            if page.find("{*}ns").text in ("0", "106", "104") and page.find("{*}redirect") is None:
                found = [q for q in _text(page.find("{*}revision/{*}text").text or "") if fits(q)]
                if found:
                    yield f"ws:{page.find('{*}id').text}", found
            page.clear()


def collect(split: str, out: Path) -> None:
    sys.path[:0] = [str(HERE)]
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for source in ([books(split)] if split == "dev" else [books(split), wikisource()]):
        rng = random.Random(SEED)
        group = [{"id": key, "text": rng.choice(found)} for key, found in source]
        rng.shuffle(group)
        print(len(group), "documents with a passage", flush=True)
        rows += group[:PER_SOURCE]
    (out / "to-rewrite.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(Counter(r["id"].split(":")[0] for r in rows))


def rewrite(out: Path) -> None:
    rows, done = json.loads((out / "to-rewrite.json").read_text(encoding="utf-8")), {}

    def ask(batch):
        prompt = ASK + "\n\n".join(f"{n}. {rows[n]['text']}" for n in batch)
        ran = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "claude_cost_provider.py"), "haiku"], input=prompt.encode("utf-8"),
                             capture_output=True, timeout=600)
        answer = ran.stdout.decode("utf-8")
        try:
            return {int(k): v for k, v in json.loads(answer[answer.index("{"):answer.rindex("}") + 1]).items()}
        except ValueError:
            print("lost", batch, ran.stderr.decode("utf-8", "replace")[:200], flush=True)
            return {}
    with ThreadPoolExecutor(5) as pool:
        for got in pool.map(ask, [range(i, min(i + 6, len(rows))) for i in range(0, len(rows), 6)]):
            done.update(got)
    pairs = [{"id": rows[n]["id"], "original": rows[n]["text"], "changed": t} for n, t in sorted(done.items()) if isinstance(t, str)]
    (out / "pairs.json").write_text(json.dumps(pairs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(pairs), "pairs")


TOKEN = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*|\d+|[^\w\s]")


def changed_words(original: str, changed: str) -> list[tuple[str, str]]:
    """What a word became, by position; ('a b', 'ab') when the number of words is not the same."""
    a, b, out = TOKEN.findall(original), TOKEN.findall(changed), []
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "replace" and j - i == m - k:
            out += list(zip(a[i:j], b[k:m]))
        elif op != "equal":
            out.append((" ".join(a[i:j]), " ".join(b[k:m])))
    return out


def words(out: Path) -> None:
    """The list to read, in an order of its own and with nothing the code says."""
    pairs = json.loads((out / "pairs.json").read_text(encoding="utf-8"))
    seen = sorted({w for p in pairs for w in changed_words(p["original"], p["changed"])},
                  key=lambda w: hashlib.sha256("|".join(w).encode()).hexdigest())
    (out / "words.json").write_text(json.dumps(seen, ensure_ascii=False), encoding="utf-8")
    print(len(seen), "different pairs")


# one error of each kind per text at most, put in the same words of the original and of the updated text
PLANTS = {
    "number": (r"\b(?:dois|dous|tres|três|quatro|cinco|seis|sete|oito|nove|dez|doze|vinte|trinta|cem|mil)\b", lambda m: "onze"),
    "digits": (r"\b\d{1,4}\b", lambda m: str(int(m.group(0)) + 7)),
    "negation": (r"\b(?:não|naõ) ", lambda m: ""),
    "name": (r"(?<=[a-zà-ú,] )(?:Pedro|João|José|Maria|Antonio|Antônio|António|Francisco|Lisboa|Portugal|Paris|Roma|Coimbra|Porto|França|Hespanha|Espanha|"
             r"Brazil|Brasil|Manuel|Manoel|Luiz|Luís|Carlos)\b", lambda m: "Gualberto"),
    "date": (r"\b(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b", lambda m: "maio" if m.group(0) != "maio" else "abril"),
    "clause": (r"(?<=\w),? (?:e|que|mas|porque) [^.,;:!?]{25,90}(?=[.;!?])", lambda m: ""),
}


def plant(out: Path) -> None:
    pairs = json.loads((out / "pairs.json").read_text(encoding="utf-8"))
    old, new = [], []
    for p in pairs:
        for kind, (pattern, change) in PLANTS.items():
            a, b = re.search(pattern, p["original"], re.I), re.search(pattern, p["changed"], re.I)
            if a and b:
                old.append({"id": p["id"], "kind": kind, "original": p["original"], "changed": p["original"][:a.start()] + change(a) + p["original"][a.end():]})
                new.append({"id": p["id"], "kind": kind, "original": p["original"], "changed": p["changed"][:b.start()] + change(b) + p["changed"][b.end():]})
    (out / "planted-old.json").write_text(json.dumps(old, ensure_ascii=False), encoding="utf-8")
    (out / "planted-new.json").write_text(json.dumps(new, ensure_ascii=False), encoding="utf-8")
    print(dict(Counter(o["kind"] for o in old)))


def slip(word: str, rng: random.Random) -> str:
    i, c, kind = rng.randrange(1, len(word)), rng.choice("abcdefghilmnoprstuv"), rng.randrange(4)
    return (word[:i] + word[i + 1:] if kind == 0 else word[:i] + word[i - 1] + word[i:] if kind == 1 else
            word[:i - 1] + word[i] + word[i - 1] + word[i + 1:] if kind == 2 else word[:i] + c + word[i + 1:])


def slips(out: Path, code: str, split: str, draw: int) -> None:
    """O2: suspicions in text as published, and slips of one letter put in one word of twenty."""
    sys.path[:0] = [code, str(HERE)]
    from voznativa.oldspelling import period_spelling
    rng, report = random.Random(SEED), {}
    texts = {"books": [rng.choice(found) for _, found in books(split)]}
    if split == "conf":
        pages = [rng.choice(found) for _, found in wikisource()]
        rng.shuffle(pages)
        texts["wikisource"] = pages[:300]
        if draw == 2:                                                           # other passages of the same books, other pages
            first = set(texts["books"])
            left = [[t for t in found if t not in first] for _, found in books(split)]
            texts = {"books": [rng.choice(found) for found in left if found], "wikisource": pages[300:600]}
    for source, rows in texts.items():
        n = planted = hit = right = 0
        said, missed = [], []
        for t in rows:
            n += len(re.findall(r"[^\W\d_]+", t))
            before = {s["word"] for s in period_spelling(t)["not_found"]}
            said += sorted(before)
            for m in re.finditer(r"(?<![’'\-\w])[a-zà-ú]{5,}(?![’'\-\w])", t):
                if rng.random() < .05 and (bad := slip(m.group(0), rng)) != m.group(0):
                    planted += 1
                    near = next((s["near"] for s in period_spelling(t[:m.start()] + bad + t[m.end():])["not_found"] if s["word"] == bad), None)
                    hit += near is not None
                    right += near is not None and m.group(0) in near
                    if near is None:
                        missed.append((m.group(0), bad))
        report[source] = {"texts": len(rows), "words": n, "suspicions": len(said), "per_thousand": round(1000 * len(said) / n, 2),
                          "planted": planted, "found": hit, "right_word_near": right, "said": said, "missed": missed}
        print(source, {k: v for k, v in report[source].items() if k not in ("said", "missed")}, flush=True)
    (out / f"slips-{split}-{draw}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")


def score(out: Path, labels: Path) -> None:
    """The criteria of PLAN.md for O1 (1 to 4) and the old spellings O2 accuses (8)."""
    def load(name):
        return json.loads((out / f"{name}.json").read_text(encoding="utf-8"))
    read = json.loads(labels.read_text(encoding="utf-8"))
    other, unsure, skip = ({tuple(w) for w in read[k]} for k in ("other", "doubt", "not_counted"))

    def alerts(r):
        return Counter(f"{i['code']}:{i.get('type')}" for i in r["issues"] if i["severity"] != "info" and i["code"] != "spelling_modernized")

    def bare(w):
        return w.strip("’'").replace("’", "'").lower()
    rows, c, same_said, same_all, wrong = list(zip(load("pairs"), load("frozen"), load("new"))), Counter(), 0, 0, []
    for p, old, new in rows:
        ws = changed_words(p["original"], p["changed"])
        said = {tuple(bare(w) for w in q) for i in new["issues"] if i["code"] == "spelling_modernized" for q in i.get("pairs") or []}
        named = [(a, b) for a, b in said]
        kind = "other" if any(w in other for w in ws) else "doubt" if any(w in unsure for w in ws) else "spelling"
        if alerts(old):
            c[kind, "alert before"] += 1
            left = alerts(new)
            c[kind, "only the question" if not left and said else "still alerts" if left else "silent"] += 1
            if left or not said:
                print(kind, p["id"], dict(left), "said" if said else "not said")
        for w in dict.fromkeys(ws):
            if w in other or w in unsure or w in skip or w[0].lower() == w[1].lower():
                continue
            pieces = {bare(x) for x in re.split(r"-", w[0])} | {bare(w[0])}
            same_all += 1
            if any(a in pieces for a, _ in said):
                same_said += 1
            else:
                c["missed", w] += 1
        real = {tuple(bare(x) for x in w) for w in ws if w in other}
        wrong += [n for n in named if n in real]
        c["named"] += len(named)
    print({k: v for k, v in c.items() if k[0] != "missed"})
    print(f"3. updates in the question: {same_said} of {same_all}; named pairs that are another word: {len(wrong)} of {c['named']} {wrong}")
    print("missed:", [w for k, w in (x for x in c if x[0] == "missed")])
    base, got = {p["id"]: n for p, _, n in rows}, Counter()
    for a, b, x, y in zip(load("planted-old"), load("planted-new"), load("p-old"), load("p-new")):
        if alerts(x):
            ok = bool(alerts(y) - alerts(base[a["id"]]))
            got[a["kind"], ok] += 1
            if not ok:
                print("planted, not named:", a["kind"], a["id"], dict(alerts(x)), dict(alerts(y)))
    print("4. planted:", sum(v for (_, ok), v in got.items() if ok), "of", sum(got.values()), dict(got))


def _start(code):
    sys.path[:0] = [code]


def _compare(pair):
    from voznativa.compare import compare
    r = compare(*pair)
    return {"status": r["status"], "issues": r["issues"]}


def measure(out: Path, code: str, name: str, pairs_file: str) -> None:
    pairs = json.loads((out / f"{pairs_file}.json").read_text(encoding="utf-8"))
    with ProcessPoolExecutor(5, initializer=_start, initargs=(code,)) as pool:
        got = list(pool.map(_compare, [(p["original"], p["changed"]) for p in pairs], chunksize=8))
    (out / f"{name}.json").write_text(json.dumps(got, ensure_ascii=False, indent=1), encoding="utf-8")
    print(name, dict(Counter(g["status"] for g in got)),
          dict(Counter(f"{i['code']}/{i['severity']}" for g in got for i in g["issues"]).most_common(30)))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("collect", "rewrite", "words", "plant", "measure", "score", "slips"))
    ap.add_argument("--split", choices=("dev", "conf"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--labels", type=Path)
    ap.add_argument("--code")
    ap.add_argument("--draw", type=int, default=1, choices=(1, 2))
    ap.add_argument("--name")
    ap.add_argument("--pairs", default="pairs")
    a = ap.parse_args()
    if a.command == "collect":
        collect(a.split, a.out)
    elif a.command == "rewrite":
        rewrite(a.out)
    elif a.command in ("words", "plant"):
        {"words": words, "plant": plant}[a.command](a.out)
    elif a.command == "score":
        score(a.out, a.labels)
    elif a.command == "slips":
        slips(a.out, a.code, a.split, a.draw)
    else:
        measure(a.out, a.code, a.name, a.pairs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
