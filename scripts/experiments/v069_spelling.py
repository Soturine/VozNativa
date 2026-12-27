#!/usr/bin/env python3
"""v0.69 (first tried in v0.67): "a policia chegou", "voce", "votacao", "excessão", "atravez": words without their accent, and common misspellings.
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v069_spelling.py collect --split conf|second --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v069_spelling.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v069_spelling.py sample|reach --dir <folder> [--take 100]
    python scripts/experiments/v069_spelling.py score --labels <file> --dir <folder>

The sampling and the counts are those of ``v064_slips.py``. The paragraphs kept are those with a word of the two lists, whatever the rules
say of it. Articles 2880805 to 4380804 and 6524909 to 8024908 of the Wikipedia of 01/12/2026, and the talk pages of its first half.
``--skip`` takes the folders of the earlier rounds: a page that any of them drew is left out.
"""
from __future__ import annotations

import bz2
import json
import random
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v064_slips as base  # noqa: E402

_FILES = [("articles", base.DUMPS + "ptwiki-20261201-pages-articles5.xml-p2880805p4380804.bz2", ("0",)), ("articles", base.DUMPS + "ptwiki-20261201-pages-articles6.xml-p6524909p8024908.bz2", ("0",)),
          ("talk", "content-20261201/ptwiki-2026-12-01-p220p4946062.xml.bz2", base.TALK)]
_WORDS = re.compile(r"[a-zà-ú]+")
_ACCENTED = r"\b(?:você|não|também|até|então|polícia|história|número|página|família|público|políticas?|vários|várias|último|última|próximo|difícil|possível|país(?=es)|[a-z]{3,}(?:ção|ções|ência|ância|ável|ível))\b"
_RIGHT = {"exceção": "excessão", "através": "atravez", "opinião": "opnião", "excelente": "exelente", "consciência": "conciência", "análise": "análize", "discussão": "discução", "surpresa": "surpreza", "viagens": "viajens",
          "privilégio": "previlégio", "obsessão": "obssessão", "necessário": "nescessário", "estender": "extender", "crescimento": "crecimento", "nascimento": "nacimento", "assunto": "asunto", "exemplo": "ezemplo", "paralisação": "paralização"}


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa.spelling import _all_forms
    forms = _all_forms()
    (source, name, spaces, half), found, root = job, [], None
    for event, page in ElementTree.iterparse(bz2.open(base.HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = page.find("{*}id").text
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None and int(pageid) % 2 == half:
            raw = page.findtext("{*}revision/{*}text") or ""
            if not forms.isdisjoint(_WORDS.findall(raw)):
                found += [{"id": f"{source}:{pageid}:{k}", "text": p} for k, p in enumerate(_clean(raw).split("\n\n")) if len(p.split()) >= 6 and not forms.isdisjoint(_WORDS.findall(p))]
        root.clear()                                                    # a file of millions of pages: keep none of them
    return found


def main() -> int:
    skip = []
    while "--skip" in sys.argv:
        i = sys.argv.index("--skip")
        skip.append(Path(sys.argv[i + 1]))
        del sys.argv[i:i + 2]
    sys.path.insert(0, str(HERE.parent.parent))
    from voznativa.oldspelling import _PLAIN
    base.SPLITS.clear()
    base.SPLITS.update({"conf": [(*f, 1) for f in _FILES], "second": [(*f, 0) for f in _FILES]})
    base.PLANT = {"missing_accent": (_ACCENTED, lambda m: m[0].translate(_PLAIN)), "misspelling": (rf"\b(?:{'|'.join(_RIGHT)})\b", lambda m: _RIGHT[m[0]])}
    if "--split" not in sys.argv:
        sys.argv += ["--split", "conf"]
    if "collect" not in sys.argv:
        return base.main()
    import v069_spelling as again
    base._collect = again._collect
    done, folder = base.main(), Path(sys.argv[sys.argv.index("--dir") + 1])
    seen = set().union(*({str(p["id"]).split(":")[-2] for p in json.loads((s / "paragraphs.json").read_text(encoding="utf-8")) if ":" in str(p["id"])} for s in skip))
    rows = json.loads((folder / "paragraphs.json").read_text(encoding="utf-8"))
    kept = [p for p in rows if p["id"].split(":")[1] not in seen]        # some rounds wrote "123:4" and others "articles:123:4"
    print(len(rows), "paragraphs;", len(kept), "after leaving out the pages of earlier rounds")
    if len(kept) > 30000:                                                # enough to draw from; measuring them all would take hours
        kept = sorted(random.Random(67).sample(kept, 30000), key=lambda p: p["id"])
    (folder / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    return done


if __name__ == "__main__":
    raise SystemExit(main())
