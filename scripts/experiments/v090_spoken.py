#!/usr/bin/env python3
"""v0.90: "referente a linha", "o código em baixo", "um projeto aonde uso", "haviam erros", "existe outras formas". Are the suggestions right?

    python scripts/experiments/v090_spoken.py articles --dump <pages-articles file, bz2> --dir <folder> [--skip <paragraphs.json> ...]
    python scripts/experiments/v090_spoken.py measure --src <checkout> --name old|new --part kept|conf|articles --dir <folder>
    python scripts/experiments/v090_spoken.py sample --part kept|conf|articles --dir <folder> [--take 40]

``kept`` is the last part of the forum texts of ``v088_hurried.py``, and ``articles`` a draw like that of ``v089_accents.py`` from another file.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import v088_hurried as forum  # noqa: E402
import v089_accents as before  # noqa: E402

KINDS = ("singular_crase", "lost_crase", "connective", "word_division", "onde_aonde", "existential_haver", "verb_first", "e_is", "misspelling")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("articles", "measure", "sample"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--dump", type=Path)
    ap.add_argument("--skip", type=Path, nargs="*", default=[])
    ap.add_argument("--src", default=".")
    ap.add_argument("--name", choices=("old", "new"), default="new")
    ap.add_argument("--part", choices=("kept", "conf", "articles"), default="kept")
    ap.add_argument("--take", type=int, default=40)
    a = ap.parse_args()
    if a.step == "articles":
        before.articles(a.dir, a.dump, a.skip)
    elif a.step == "measure":
        forum.NEW = KINDS                                       # whose forms compare reads
        forum.measure(a.dir, a.src, a.name, a.part)
    else:
        before.sample(a.dir, a.part, a.take)
