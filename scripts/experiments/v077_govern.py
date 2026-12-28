#!/usr/bin/env python3
"""v0.77: "não sei porque ele saiu", "a cidade que eu moro", "os mesmo critérios", "pode vim", "a atriz, cuja foi premiada", "saiu a pouco tempo".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v077_govern.py collect --split conf|second|forms --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v077_govern.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v077_govern.py sample|reach --dir <folder> [--take 50]
    python scripts/experiments/v077_govern.py score --labels <file> --dir <folder>

The draw and the counts are those of ``v070_hyphens.py``: the rules themselves choose the paragraphs, and one paragraph in 300 comes along whatever they
say of it. Nobody reads the split "forms": each form offered there is put in place and compared.
``--skip`` takes the folders of the earlier rounds: a page that any of them drew is left out.
"""
from __future__ import annotations

import bz2
import json
import re
import sys
import zlib
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v064_slips as base  # noqa: E402
import v070_hyphens as before  # noqa: E402
from v068_nearwords import pages  # noqa: E402

_FILES = [*(("articles", f"{base.DUMPS}ptwiki-20261201-pages-articles{name}.bz2", ("0",)) for name in ("2.xml-p105696p513712", "3.xml-p513713p1629224", "4.xml-p1629225p2880804", "5.xml-p2880805p4380804", "6.xml-p5024909p6524908", "6.xml-p6524909p8024908")),
          *(("talk", f"content-20261201/ptwiki-2026-12-01-{name}.xml.bz2", base.TALK) for name in ("p220p4946062", "p4946064p8031690"))]
_PLANT = {
    "why_form": (r"(?:(?<=não sei )|(?<=se sabe )|(?<=\bsaber )|(?<=não entendo )|(?<=\bentender )|(?<=não entendi ))por que\b", lambda m: "porque"),
    "relative_preposition": (r"(?:(?<=\bcidade )|(?<=\bempresa )|(?<=\bescola )|(?<=\blugar )|(?<=\bcasa ))em que(?= (?:eu |ele |ela |nós )?(?:mor|nasc|trabalh|estud|viv)\w+)|(?<=\w)\sde que(?= (?:dispomos|precisamos|disponho|participei|participamos|necessitamos)\b)", lambda m: " que" if m[0][0] == " " else "que"),
    "same_plural": (r"(?<=\b[oa]s )(?:mesm[oa]s|própri[oa]s)(?=\s[a-zà-ú]{4,}s\b)", lambda m: m[0][:-1]),
    "ha_time": (r"\bhá(?=\s(?:muito|pouco|algum|bastante)\stempo\b)", lambda m: "a"),
    "vir_form": (r"(?:(?<=\b(?:pode|deve|quer) )|(?<=\bvai )|(?<=\bpodem ))vir\b", lambda m: "vim"),
}


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import govern
    from voznativa.text import sentences
    (source, name, spaces, part), found, root = job, [], None

    rules = (govern._WHY_ASKED, govern._THE_WHY, govern._IN_IT, govern._OF_IT, govern._ON_IT, govern._BELONGS, govern._COME, govern._SAME, govern._SAME_ALONE, govern._WHOSE, govern._SENT, govern._AGO)

    def chosen(text: str) -> bool:
        return any(p.search(text) for p in rules) and any(govern.find(s.text) for s in sentences(text))

    for event, page in ElementTree.iterparse(bz2.open(base.HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = page.find("{*}id").text
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None and int(pageid) % 3 == part:
            for k, p in enumerate(_clean(page.findtext("{*}revision/{*}text") or "").split("\n\n")):
                if len(p.split()) >= 6 and (zlib.crc32(f"{pageid}:{k}".encode()) % 300 == 0 or chosen(p)):
                    found.append({"id": f"{source}:{pageid}:{k}", "text": p})
        root.clear()                                                    # a file of millions of pages: keep none of them
    return found


def _sample(folder: Path, take: int) -> list[dict]:
    """The draw of ``v070_hyphens.py``: of each kind and source every finding, one a page, up to ``take``."""
    out, of_kind = [], Counter()
    for r in before._every(folder, 10 ** 6):
        source = r["id"].split(":")[0]
        if of_kind[source, r["type"]] < take:
            of_kind[source, r["type"]] += 1
            out.append({**r, "n": len(out) + 1})
    return out


def main() -> int:
    skip = []
    while "--skip" in sys.argv:
        i = sys.argv.index("--skip")
        skip.append(Path(sys.argv[i + 1]))
        del sys.argv[i:i + 2]
    base.SPLITS.clear()
    base.SPLITS.update({name: [(*f, part) for f in _FILES] for part, name in enumerate(("conf", "second", "forms"))})
    base.PLANT, base.sample = _PLANT, _sample
    if "--split" not in sys.argv:
        sys.argv += ["--split", "conf"]
    if "collect" not in sys.argv:
        return base.main()
    import v077_govern as again
    base._collect = again._collect
    done, folder = base.main(), Path(sys.argv[sys.argv.index("--dir") + 1])
    seen = set().union(*map(pages, skip))
    rows = json.loads((folder / "paragraphs.json").read_text(encoding="utf-8"))
    kept = [p for p in rows if p["id"].split(":")[1] not in seen]
    print(len(rows), "paragraphs;", len(kept), "after leaving out the pages of earlier rounds")
    (folder / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    return done


if __name__ == "__main__":
    raise SystemExit(main())
