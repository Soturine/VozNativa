#!/usr/bin/env python3
"""Literary extension of the fire-trial corpus (integral round, CP5/CP7): eight more Brazilian authors of
public-domain prose and verse, so the corpus is no longer one literary author.

Reads the Project Gutenberg plain-text files registered in ``voznativa/data/corpora/gutenberg-ptbr-dominio-publico.yml``
(downloaded under that entry, kept outside the repository) and writes:

* ``<out>/items.jsonl`` — the passages (outside the repository; never committed);
* ``evals/v013/LITERARY_MANIFEST.json`` — ids, author, work, genre, length band, word count, sha256 and rights, no
  text.

Only the text between Gutenberg's own START and END markers is used (the licence header and footer are not the
author's text). Passages are whole paragraphs taken at evenly spaced positions of each work, so the selection is
deterministic and spread over the book; verse is taken by stanza groups. Several passages of one work are
segments of one source, never independent samples.

    python scripts/v013_build_literary_corpus.py --raw ~/.voznativa/corpora/gutenberg-ptbr-dominio-publico \
        --out ~/.voznativa/fire-trial-literary
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v0105_build_corpus import _paragraphs, item  # noqa: E402

# ebook -> (author, death year, work, genre); the year decides the public domain in Brazil (Lei 9.610/1998,
# art. 41: 70 years from 1 January after the author's death)
WORKS = {
    68635: ("taunay", 1899, "Innocencia", "romance"),
    62896: ("taunay", 1899, "Ao Entardecer", "conto"),
    33611: ("taunay", 1899, "Scenas de viagem", "relato de viagem"),
    67594: ("julia-lopes", 1934, "A Intrusa", "romance"),
    69229: ("julia-lopes", 1934, "A fallencia", "romance"),
    69239: ("julia-lopes", 1934, "Era uma vez...", "conto infantil"),
    67535: ("lima-barreto", 1922, "Triste Fim de Polycarpo Quaresma", "romance"),
    68541: ("raul-pompeia", 1895, "O Atheneu", "romance"),
    69187: ("aluisio-azevedo", 1913, "O Cortiço", "romance"),
    74475: ("bernardo-guimaraes", 1884, "A escrava Isaura", "romance"),
    74854: ("goncalves-dias", 1864, "Cantos", "poema (estrofes)"),
    76030: ("joaquim-nabuco", 1910, "Minha formação", "memórias"),
}
PER_WORK = 10            # passages per work, evenly spaced
TARGETS = (60, 180, 400, 900)   # word targets cycled over the passages: curto, medio, medio, longo


def body(raw: str) -> str:
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    start = re.search(r"^\*\*\* START OF TH.*$", text, re.M)
    end = re.search(r"^\*\*\* END OF TH.*$", text, re.M)
    if not (start and end):
        raise ValueError("Gutenberg START/END markers not found")
    return text[start.end():end.start()]


def passages(text: str, verse: bool) -> list[tuple[int, str]]:
    paras = _paragraphs(text)
    if verse:
        paras = [p for p in paras if p.count("\n") >= 2]
    if len(paras) < PER_WORK * 3:
        raise ValueError(f"too few paragraphs ({len(paras)})")
    # skip the front matter and the last pages (dedications, indexes, errata)
    lo, hi = len(paras) // 20, len(paras) - len(paras) // 20
    out = []
    for k in range(PER_WORK):
        start = lo + (hi - lo) * k // PER_WORK
        target = TARGETS[k % len(TARGETS)]
        chunk, words = [], 0
        for p in paras[start:hi]:
            chunk.append(p)
            words += len(p.split())
            if words >= target:
                break
        out.append((start, "\n\n".join(chunk)))
    return out


def build(raw_dir: Path) -> list[dict]:
    out = []
    for ebook, (author, died, work, genre) in sorted(WORKS.items()):
        path = raw_dir / f"pg{ebook}.txt"
        text = body(path.read_text(encoding="utf-8"))
        for start, chunk in passages(text, genre.startswith("poema")):
            row = item(author, "literario", genre, chunk, "public_domain", f"gutenberg:{ebook} @{start}", work)
            row.update(author_died=died, ebook=ebook)
            out.append(row)
    for n, row in enumerate(out, 1):
        row["id"] = f"lit-{n:04d}"
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    rows = build(args.raw.expanduser())
    out = args.out.expanduser()
    out.mkdir(parents=True, exist_ok=True)
    with (out / "items.jsonl").open("w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    raw_hashes = {f"pg{e}.txt": hashlib.sha256((args.raw.expanduser() / f"pg{e}.txt").read_bytes()).hexdigest()
                  for e in sorted(WORKS)}
    manifest = {
        "kind": "voznativa.corpus_manifest", "schema_version": 1, "corpus": "fire-trial-literary",
        "registry": "gutenberg-ptbr-dominio-publico", "raw_sha256": raw_hashes,
        "note": "texts outside the repository; passages of one work are segments of one source",
        "items": [{k: r[k] for k in ("id", "source", "family", "genre", "work", "ref", "words", "band", "sha256",
                                     "rights", "author_died")} for r in rows],
    }
    target = ROOT / "evals" / "v013" / "LITERARY_MANIFEST.json"
    target.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"items": len(rows), "authors": len({r["source"] for r in rows}),
                      "works": len({r["work"] for r in rows}),
                      "bands": {b: sum(r["band"] == b for r in rows) for b in ("curto", "medio", "longo")}}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
