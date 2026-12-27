#!/usr/bin/env python3
"""v0.55: what VozNativa reads from a PDF beside the text of the same article on its page.

SciELO publishes the PDF and the page of each article. The page says what is a paragraph and what is a table, so nobody has to
label anything. ``collect`` keeps both, CC BY only, one request at a time, outside the repository; a manifest says which articles.
``measure`` reads the PDFs with the VozNativa found in ``--src`` and compares only letters, so a note number inside a sentence or a
space inside a word does not hide a paragraph. ``findings`` runs the formal rules of two versions over the text of the pages and prints
what only one of them says, to be read. ``pages`` collects the page alone.

    python scripts/experiments/v055_pdf_pairs.py collect [--pids <manifest or list>] --dir <folder outside the checkout> --take 40
    python scripts/experiments/v055_pdf_pairs.py measure --src . --dir <folder> --out <report.json>
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "scripts"))

from v013_build_science_corpus import _LICENSE, AGENT, META, get, pool  # noqa: E402

_LINK = re.compile(r'<meta name="citation_pdf_url" content="([^"]+lang=pt[^"]*)"')


def draw(take: int) -> list[str]:
    """Articles of 2024 that no manifest of the repository names, in an order fixed by the seed."""
    used = {pid for f in (ROOT / "evals").rglob("*.json") for pid in re.findall(r"S\d{4}-[\dX]{4}\d{13}", f.read_text(encoding="utf-8"))}
    return sorted(set(pool()) - used, key=lambda pid: hashlib.sha256(f"v055:{pid}".encode()).hexdigest())[:take]


def _pdf(url: str) -> bytes | None:
    request = urllib.request.Request(url.replace("http://", "https://", 1), headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            data = response.read(40_000_000)
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        return None
    finally:
        time.sleep(2)
    return data if data.startswith(b"%PDF") and b"%%EOF" in data[-2048:] else None      # a cut download is not an article


def collect(pids: list[str], folder: Path, take: int, with_pdf: bool = True) -> list[dict]:
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / "decisions.jsonl"
    done = {d["pid"]: d for d in map(json.loads, log.read_text(encoding="utf-8").splitlines())} if log.exists() else {}
    kept = []
    for pid in pids:
        if pid not in done:
            row = {"pid": pid, "skip": None}
            try:
                meta = get(META + "?" + urllib.parse.urlencode({"collection": "scl", "code": pid, "format": "json"}))
                links = meta.get("fulltexts") or {}
                page_url = (links.get("html") or {}).get("pt")
                if not page_url:
                    row["skip"] = "no_pt_text"
                else:
                    page, final = get(page_url.replace("http://", "https://", 1), as_json=False)
                    licences = {m.groups() for m in _LICENSE.finditer(page)}
                    link = _LINK.search(page) if with_pdf else None
                    ours = len(licences) == 1 and next(iter(licences))[0] == "by"
                    data = _pdf(html.unescape(link[1])) if link and ours else page.encode("utf-8") if ours and not with_pdf else b""
                    if not data:
                        row["skip"] = "license" if data == b"" else "no_pdf"
                    else:
                        if with_pdf:
                            (folder / f"{pid}.pdf").write_bytes(data)
                        (folder / f"{pid}.html").write_text(page, encoding="utf-8")
                        row |= {"doi": meta.get("doi"), "url": final, "license": f"CC-BY-{next(iter(licences))[1]}", "bytes": len(data),
                                "sha256": hashlib.sha256(data).hexdigest()}
            except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as error:
                row["skip"] = type(error).__name__
            done[pid] = row
            with log.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(pid, row["skip"] or "ok", flush=True)
        if not done[pid]["skip"]:
            kept.append(done[pid])
            if len(kept) == take:
                break
    return kept


class _Page(HTMLParser):
    """Paragraphs of the article's text and rows of its tables. A table is on the page twice; its rows are kept once."""
    VOID = {"br", "img", "hr", "input", "meta", "link", "col", "source", "wbr", "area", "base", "embed", "track", "param"}

    def __init__(self, page: str):
        super().__init__(convert_charrefs=True)
        self.stack, self.paragraphs, self.rows, self.buffer = [], [], [], None
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        named = dict(attrs)
        self.stack.append((tag, f"{named.get('class') or ''} {named.get('id') or ''}"))
        if tag == "p" and self._in("articletxt") and not self._in("modal", "ref-list", "refList", "footnote", "fn", "contrib")\
                and not any(t in ("td", "th") for t, _ in self.stack):
            self.buffer = []
        elif tag == "tr":
            self.rows.append([])
        elif tag in ("td", "th") and self.rows:
            self.rows[-1].append("")

    def _in(self, *names):
        return any(name.lower() in marks.lower().split() or len(name) > 5 and name.lower() in marks.lower()
                   for _, marks in self.stack for name in names)

    def handle_endtag(self, tag):
        if not any(t == tag for t, _ in self.stack):
            return
        while self.stack.pop()[0] != tag:
            pass
        if tag == "p" and self.buffer is not None:
            self.paragraphs.append(" ".join("".join(self.buffer).split()))
            self.buffer = None

    def handle_data(self, data):
        if self.buffer is not None:
            self.buffer.append(data)
        if self.rows and self.rows[-1] and any(t in ("td", "th") for t, _ in self.stack):
            self.rows[-1][-1] += data


def _letters(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKC", text).lower() if c.isalpha())


def _signs(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKC", text).lower() if c.isalnum())


def judge(page: str, ir: dict) -> dict:
    """What became of each paragraph and of each table row of the page in the text that VozNativa lets be edited."""
    seen = _Page(page)
    editable = [e["text"] for e in ir["elements"] if e["editable"]]
    mine, signs = [_letters(t) for t in editable], [_signs(t) for t in editable]
    everything = "|".join(mine)
    out, bad = Counter(), []
    wanted = list(dict.fromkeys(p for p in (_letters(x) for x in seen.paragraphs) if len(p) >= 150))
    for p in wanted:
        if any(p in m for m in mine):
            out["whole"] += 1
            continue
        head, tail = p[:40], p[-40:]
        kind = ("intruder" if any(head in m and tail in m for m in mine) else "cut" if head in everything and tail in everything
                else "damaged")
        out[kind] += 1
        bad.append((kind, p[:60]))
    locked = [_letters(p["text"]) for p in ir["protected"]]
    out["locked"] = sum(any(p[a:a + 60] in m for m in locked) for p in wanted for a in [len(p) // 2 - 30])
    aside = [a["text"] for a in ir.get("set_aside", []) if len(_letters(a["text"])) >= 25 and any(_letters(a["text"]) in p for p in wanted)]
    joined = [t for t, m in zip(editable, mine) if sum(p[:60] in m for p in wanted) > 1]
    rows = {_signs("".join(r)) for r in seen.rows if len(r) >= 3 and sum(any(c.isdigit() for c in x) for x in r) >= 2}
    rows = {r for r in rows if len(r) >= 12}
    leaked = [r for r in rows if any(r in s for s in signs)]
    words = Counter(w for p in seen.paragraphs for w in re.findall(r"[^\W\d_]+", p.lower()))
    split = []
    for t in editable:
        w = re.findall(r"[^\W\d_]+|[^\w\s]", t.lower())
        split += [f"{a} {b}" for a, b in zip(w, w[1:]) if a.isalpha() and b.isalpha() and not (words[a] and words[b]) and words[a + b]]
    return dict(paragraphs=len(wanted), **{k: out[k] for k in ("whole", "cut", "intruder", "damaged", "locked")}, aside=len(aside), joined=len(joined),
                rows=len(rows), rows_editable=len(leaked), split_words=len(split),
                detail=dict(bad=bad, joined=[t[:200] for t in joined], rows=leaked[:20], aside=aside, split=split[:20]))


def _use(src: str) -> None:
    """The package of ``src``, and no other: the tool that draws the articles has already loaded the one beside this script."""
    if sys.path[0] != src:
        for name in [n for n in sys.modules if n.split(".")[0] == "voznativa"]:
            del sys.modules[name]
        sys.path.insert(0, src)
    import voznativa
    if Path(voznativa.__file__).resolve().parents[1] != Path(src).resolve():
        raise SystemExit(f"measuring {voznativa.__file__}, not {src}")


def _one(job: tuple[str, str]) -> tuple[str, dict]:
    src, path = job
    _use(src)
    from voznativa import pdf
    started = time.perf_counter()
    try:
        ir = pdf.extract(path)
    except ValueError as error:
        return Path(path).stem, {"unreadable": str(error)}
    seconds = time.perf_counter() - started
    lost = 0
    if ir["source"].get("reader") == "pypdfium2":                       # every letter read is in the text or in one of the two lists
        read = sum(len(_letters(pdf.normalise(line.text))) for lines in pdf.pdf_layout.read(path)[0] for line in lines)
        lost = read - sum(len(_letters(t)) for t in [e["text"] for e in ir["elements"] if e["editable"]]
                          + [x["text"] for x in ir["protected"] + ir["set_aside"]])
    return Path(path).stem, judge(Path(path).with_suffix(".html").read_text(encoding="utf-8"), ir) | {"lost": lost, "seconds": round(seconds, 2)}


def measure(src: Path, folder: Path, workers: int) -> dict:
    pdfs = sorted(str(p) for p in folder.glob("*.pdf"))
    with ProcessPoolExecutor(workers) as pool:
        articles = dict(pool.map(_one, [(str(src.resolve()), p) for p in pdfs]))
    read = [a for a in articles.values() if "unreadable" not in a]
    names = [k for k in read[0] if k != "detail"]
    return {"src": src.name, "articles": len(articles), "unreadable": len(articles) - len(read),
            "total": {k: round(sum(a[k] for a in read), 2) for k in names},
            "by_article": articles}


def _found(job: tuple[str, str]) -> tuple[str, list, list, int]:
    src, path = job
    _use(src)
    from voznativa.compare import compare
    from voznativa.diagnose import diagnose, proofread
    text = "\n\n".join(p for p in _Page(Path(path).read_text(encoding="utf-8")).paragraphs if len(p) > 40)
    found = diagnose(text)
    rows = [(d["type"], d["action"], d["start"], d["end"], d["text"], d.get("fix"),
             " ".join(text[max(0, d["start"] - 60):d["end"] + 50].split())) for d in found["diagnostics"]]
    mended = proofread(text, found, "PROOFREAD")["text"]
    fails = [i["code"] for i in compare(text, mended)["issues"] if i["severity"] == "critical"] if mended != text else []
    return Path(path).stem, rows, fails, len(text.split())


def findings(old_src: Path, src: Path, folders: list[Path], workers: int) -> None:
    pages = sorted(str(p) for folder in folders for p in folder.glob("*.html"))
    sides = []
    for one in (old_src, src):                                          # a fresh pool: a worker keeps the first version it imports
        with ProcessPoolExecutor(workers) as pool:
            sides.append(list(pool.map(_found, [(str(one.resolve()), p) for p in pages], chunksize=2)))
    print(len(pages), "pages,", sum(r[3] for r in sides[0]), "words")
    for name, mine, other in (("only new", sides[1], sides[0]), ("only old", sides[0], sides[1])):
        for a, b in zip(mine, other):
            for row in a[1]:
                if row[:4] not in {x[:4] for x in b[1]}:
                    print(name, "|", " | ".join(map(str, (a[0], row[0], row[1], row[4], row[5], row[6]))))
    print("corrected texts that fail the comparison, old and new:", *(sum(bool(r[2]) for r in side) for side in sides),
          [(r[0], r[2]) for r in sides[1] if r[2]][:10])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("collect", "pages"):
        c = sub.add_parser(name)
        c.add_argument("--pids", type=Path, help="a manifest or a list; without it, articles no manifest names")
        c.add_argument("--dir", type=Path, required=True)
        c.add_argument("--take", type=int, default=40)
    m = sub.add_parser("measure")
    m.add_argument("--src", type=Path, default=ROOT)
    m.add_argument("--dir", type=Path, required=True)
    m.add_argument("--out", type=Path, required=True)
    m.add_argument("--workers", type=int, default=4)
    f = sub.add_parser("findings")
    f.add_argument("--src", type=Path, default=ROOT)
    f.add_argument("--old-src", type=Path, required=True)
    f.add_argument("--dir", type=Path, nargs="+", required=True)
    f.add_argument("--workers", type=int, default=4)
    args = ap.parse_args(argv)
    if args.command == "findings":
        findings(args.old_src, args.src, args.dir, args.workers)
        return 0
    if args.command == "measure":
        report = measure(args.src, args.dir, args.workers)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({k: report[k] for k in ("src", "articles", "unreadable", "total")}, ensure_ascii=False))
        return 0
    data = json.loads(args.pids.read_text(encoding="utf-8")) if args.pids else draw(20 * args.take)
    pids = [x["pid"] for x in data["items"]] if isinstance(data, dict) else data
    if ROOT in args.dir.resolve().parents:
        raise SystemExit("the articles stay outside the repository")
    print(len(collect(pids, args.dir, args.take, args.command == "collect")), "articles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
