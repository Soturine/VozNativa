#!/usr/bin/env python3
"""v0.94: in how many pages of the Portuguese Wikipedia each word is. "Dérmica" is in many pages and "suficente" in few: that tells a rare word from a slip.

    python -X utf8 scripts/experiments/v094_word_spread.py count <dump.xml.bz2> <out.json>
"""
from __future__ import annotations

import bz2
import json
import re
import sys
from collections import Counter
from pathlib import Path

# running prose only: no templates, references, tables, links to files or other tags
NOISE = re.compile(r"\{\{[^{}]*\}\}|&lt;ref[^&]*?/&gt;|&lt;ref.*?&lt;/ref&gt;|&lt;!--.*?--&gt;|\[\[(?:Ficheiro|Imagem|File|Image|Categoria):[^\]]*\]\]|https?://\S+|''[^']*''|\"[^\"]*\"|&quot;.*?&quot;|\[\[[^\]|]*\|", re.S)
WORD = re.compile(r"(?<![\w./\\@#$%_'’-])[a-zà-ü]{5,}(?![\w/\\@(_='’-]|\.\w)")


def count(dump: Path, out: Path) -> None:
    pages, seen, text, inside, article = Counter(), 0, [], False, False
    with bz2.open(dump, "rt", encoding="utf-8", errors="replace") as lines:
        for line in lines:
            if "<ns>" in line:
                article = "<ns>0</ns>" in line
            if not inside:
                at = line.find("<text")
                if at < 0 or not article:
                    continue
                inside, line = True, line[line.find(">", at) + 1:]
            closes = "</text>" in line
            if line[:1] not in "|!{":                            # tables and infoboxes
                text.append(line.split("</text>")[0])
            if closes:
                body = "".join(text)
                inside, text = False, []
                if not body.startswith("#"):
                    pages.update(set(WORD.findall(NOISE.sub(" ", body))))
                    seen += 1
                    if seen % 100000 == 0:
                        pages = Counter({w: n for w, n in pages.items() if n > seen // 200000})
                        print(seen, len(pages), file=sys.stderr, flush=True)
    out.write_text(json.dumps({"dump": dump.name, "pages": seen, "words": {w: n for w, n in pages.items() if n > 1}}, ensure_ascii=False), encoding="utf-8")
    print(seen, "pages;", sum(n > 1 for n in pages.values()), "words in more than one")


if __name__ == "__main__":
    count(Path(sys.argv[2]), Path(sys.argv[3]))
