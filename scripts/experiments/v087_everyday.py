#!/usr/bin/env python3
"""v0.87: "a cidade tornou se famosa", "não existe provas", "ontem a noite", "as bases foram feita", "em 1991 eles foi", "o vilarejo esta em festa".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v087_everyday.py collect --split conf|second|forms --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v087_everyday.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v087_everyday.py sample --dir <folder> [--take 50]
    python scripts/experiments/v087_everyday.py score --labels <file> --dir <folder>

The draw is that of ``v077_govern.py``: the rules choose the paragraphs, and one paragraph in 300 comes along whatever they say of it.
"""
from __future__ import annotations

import bz2
import json
import sys
import zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v064_slips as base  # noqa: E402
import v070_hyphens as before  # noqa: E402
from v068_nearwords import pages  # noqa: E402

_FILES = [*(("articles", f"{base.DUMPS}ptwiki-20261201-pages-articles{name}.bz2", ("0",)) for name in ("2.xml-p105696p513712", "3.xml-p513713p1629224", "4.xml-p1629225p2880804", "5.xml-p2880805p4380804", "6.xml-p5024909p6524908", "6.xml-p6524909p8024908")),
          *(("talk", f"content-20261201/ptwiki-2026-12-01-{name}.xml.bz2", base.TALK) for name in ("p220p4946062", "p4946064p8031690"))]
_PLANT = {}


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import everyday
    from voznativa.text import sentences
    (source, name, spaces, part), found, root = job, [], None

    def chosen(text: str) -> bool:
        return any(everyday.find(s.text) for s in sentences(text))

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
    import v087_everyday as again
    base._collect = again._collect
    base.ProcessPoolExecutor = lambda _: ProcessPoolExecutor(8)              # eight files, one process each
    done, folder = base.main(), Path(sys.argv[sys.argv.index("--dir") + 1])
    seen = set().union(*map(pages, skip))
    rows = json.loads((folder / "paragraphs.json").read_text(encoding="utf-8"))
    kept = [p for p in rows if p["id"].split(":")[1] not in seen]
    print(len(rows), "paragraphs;", len(kept), "after leaving out the pages of earlier rounds")
    (folder / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    return done


if __name__ == "__main__":
    raise SystemExit(main())
