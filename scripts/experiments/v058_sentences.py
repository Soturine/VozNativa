#!/usr/bin/env python3
"""v0.58: is the point after an initial ("E. coli", "D. João") the end of a sentence, and did the words really trade sides?

    python -X utf8 scripts/experiments/v058_sentences.py collect --out <folder>
    python -X utf8 scripts/experiments/v058_sentences.py points --old-src <checkout> --src <checkout> --articles <folder of pages> --out <folder>
    python -X utf8 scripts/experiments/v058_sentences.py sides --old-src <checkout> --src <checkout> --tasks <dir>/tasks.json ... --out <folder>

``points`` cuts the paragraphs with both versions and draws the points only the old one takes for an end, to be read. ``sides`` compares
texts that real sessions delivered: which lose the alert "the same words traded sides", and whether planted exchanges are still seen.
"""
from __future__ import annotations

import argparse
import bz2
import json
import random
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
DUMP = Path("~/.voznativa/dumps-20261201/ptwiki-20261201-pages-articles1.xml-p1p105695.bz2").expanduser()
INITIAL = re.compile(r"(?:^|[\s(])(?:[^\W\d_]|c|ca|al)\.\s")
CODE = "role_or_order_swapped"
SUBJECT = re.compile(r"\b([OoAa]s?) ([a-zà-ú]{4,}) ([a-zà-ú]{3,}(?:ou|am|eu|iu|uiu|ava|ia|a|e|em|êm)) ([oa]s?) ([a-zà-ú]{4,})\b(?=[.,;]| (?:de|da|do|em|no|na|por|para|com|e)\b)")
ORDER = re.compile(r"\b([a-zà-ú]{4,}) (antes|depois) (d[aeo]s?) ([a-zà-ú]{4,})\b")


def collect(out: Path, second: bool, take: int = 8000) -> None:
    sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1])]
    from v030_doubled import _clean
    found, root = [], None
    for event, page in ElementTree.iterparse(bz2.open(DUMP), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        if page.find("{*}ns").text == "0" and page.find("{*}redirect") is None:
            raw = page.findtext("{*}revision/{*}text") or ""
            if INITIAL.search(raw):
                pageid = page.find("{*}id").text
                found += [{"id": f"{pageid}:{k}", "text": p} for k, p in enumerate(_clean(raw).split("\n\n")) if len(p.split()) >= 12 and INITIAL.search(p)]
        root.clear()
    out.mkdir(parents=True, exist_ok=True)
    kept = random.Random(58).sample(found, min(take, len(found)))
    if second:                                                  # the first ones were read: others, from other pages
        read = {c["id"].split(":")[0] for c in kept}
        kept = random.Random(582).sample([c for c in found if c["id"].split(":")[0] not in read], take)
    (out / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    print(len(found), "paragraphs with an initial;", len(kept), "kept")


def _use(src: str) -> None:
    sys.path[:] = [src] + [p for p in sys.path if not (Path(p or ".") / "voznativa").is_dir()]
    import voznativa
    assert Path(voznativa.__file__).resolve().parents[1] == Path(src), voznativa.__file__


def _starts(job: tuple[str, str]) -> list[int]:
    from voznativa.text import sentences
    return [s.start for s in sentences(job[1])]


def _both(function, jobs: list, sources: tuple[Path, Path], workers: int) -> list[list]:
    sides = []
    for src in sources:                                         # a fresh pool: a worker keeps the first version it imports
        begun = time.perf_counter()
        with ProcessPoolExecutor(workers, initializer=_use, initargs=(str(src.resolve()),)) as pool:
            sides.append(list(pool.map(function, jobs, chunksize=20)))
        print(src.resolve().name, round(time.perf_counter() - begun, 1), "s")
    return sides


def points(sources: tuple[Path, Path], articles: Path | None, out: Path, workers: int) -> None:
    sys.path[:0] = [str(HERE)]
    from v055_pdf_pairs import _Page
    texts = [("wiki:" + c["id"], c["text"]) for c in json.loads((out / "paragraphs.json").read_text(encoding="utf-8"))]
    texts += [] if articles is None else [(f"science:{path.stem}:{k}", p) for path in sorted(articles.glob("*.html"))
              for k, p in enumerate(_Page(path.read_text(encoding="utf-8")).paragraphs) if len(p.split()) > 11]
    old, new = _both(_starts, texts, sources, workers)
    joined, added, left = [], 0, Counter()
    for (key, text), a, b in zip(texts, old, new):
        added += len(set(b) - set(a))
        joined += [(key, " ".join(text[max(0, at - 60):at].split()) + " ¶ " + " ".join(text[at:at + 45].split())) for at in set(a) - set(b)]
        for name, cuts in (("old", a), ("new", b)):
            left[key.split(":")[0], name] += sum(bool(re.search(r"(?:^|[\s(])[^\W\d_]\.\s+$", text[max(0, at - 6):at])) for at in cuts)
    print(len(texts), "paragraphs;", len(joined), "points no longer an end:", Counter(k.split(":")[0] for k, _ in joined), "; new ends:", added)
    print("ends right after a single letter:", dict(left))
    drawn = []
    for source in ("wiki", "science"):
        rows, pages = sorted(r for r in joined if r[0].startswith(source)), set()
        random.Random(58).shuffle(rows)
        for key, shown in rows:
            page = key.split(":")[1]
            if page not in pages or source == "science":
                pages.add(page)
                drawn.append((key, shown))
            if sum(k.startswith(source) for k, _ in drawn) == (75 if articles else 150):
                break
    (out / "points.txt").write_text("\n".join(f"{n} | {s}" for n, (_, s) in enumerate(drawn, 1)), encoding="utf-8")
    print(len(drawn), "to read")


def exchanged(text: str) -> list[tuple[str, str, str]]:
    out = []
    for m in SUBJECT.finditer(text):
        first, one, verb, second, other = m.groups()
        if one != other:
            out.append(("who", text[:m.start()] + " ".join((second.capitalize() if first[0].isupper() else second, other, verb, first.lower(), one)) + text[m.end():], m[0]))
    return out + [("when", text[:m.start()] + f"{m[4]} {m[2]} {m[3]} {m[1]}" + text[m.end():], m[0]) for m in ORDER.finditer(text)]


def _said(job: tuple) -> tuple:
    from voznativa.compare import compare
    source, text, cut = job
    r = compare(source, text, omission_allowed=cut)
    return r["status"], [i for i in r["issues"] if i["code"] == CODE], sorted({f"{i['code']}:{i['severity']}:{i.get('message', '')[:120]}" for i in r["issues"]})


def sides(sources: tuple[Path, Path], tasks: list[Path], out: Path, workers: int) -> None:
    sys.path[:0] = [str(HERE)]
    from v051_moved_words import sessions
    pairs = [(k, s, t, True) for k, s, t in sessions(tasks, True)]
    jobs, about = [(s, t, cut) for _, s, t, cut in pairs], [("text", n, k) for n, (k, *_) in enumerate(pairs)]
    for n, (key, source, text, cut) in enumerate(pairs):
        for kind, other, words in exchanged(text)[:3]:
            jobs.append((source, other, cut))
            about.append((kind + ", in the text", n, words))
    whole: dict[str, int] = {}
    for key, source, _, _ in pairs:
        if source not in whole:
            whole[source] = len(jobs)
            jobs.append((source, source, False))
            about.append(("source", len(jobs) - 1, key))
            for kind, other, words in exchanged(source)[:4]:
                jobs.append((source, other, False))
                about.append((kind + ", in a copy", whole[source], words))
    old, new = _both(_said, jobs, sources, workers)
    count, gone = Counter(), []
    for n, (kind, base, words) in enumerate(about):
        if kind in ("text", "source"):
            if kind == "text":
                count["texts"] += 1
                count["texts with the alert, old"] += bool(old[n][1])
                count["texts with the alert, new"] += bool(new[n][1])
                count["another status: fail in one only"] += (old[n][0] == "fail") != (new[n][0] == "fail")
                gone += [(words, i) for i in old[n][1] if i["location"] not in [j["location"] for j in new[n][1]]]
                count["alert only in the new"] += bool(new[n][1]) and not old[n][1]
            continue
        a, b = old[n][2] != old[base][2], new[n][2] != new[base][2]
        count[kind, "planted"] += 1
        count[kind, "seen by the old"] += a
        count[kind, "seen by the old and the new"] += a and b
        if a and not b:
            print("no longer seen:", kind, "|", words)
    for k, v in count.items():
        print(k, v)
    random.Random(58).shuffle(gone)
    lines = [f"{n} | {i['message'][30:75]} | {i.get('moved')}\n   O: {i['location']['source_sentence']}\n   T: {i['location']['candidate_sentence']}" for n, (_, i) in enumerate(gone[:100], 1)]
    (out / "sides.txt").write_text("\n".join(lines), encoding="utf-8")
    print(len(gone), "alerts gone;", len(lines), "to read")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("what", choices=("collect", "points", "sides"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--second", action="store_true", help="paragraphs of pages the first draw did not take")
    ap.add_argument("--src", type=Path, default=HERE.parents[1])
    ap.add_argument("--old-src", type=Path)
    ap.add_argument("--articles", type=Path)
    ap.add_argument("--tasks", type=Path, nargs="*")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.what == "collect":
        collect(a.out, a.second)
    elif a.what == "points":
        points((a.old_src, a.src), a.articles, a.out, a.workers)
    else:
        sides((a.old_src, a.src), a.tasks, a.out, a.workers)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
