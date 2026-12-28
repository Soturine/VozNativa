#!/usr/bin/env python3
"""v0.68: "bom censo", "a medida que", "devem haver", "falta dois dias", "dois pão".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v068_nearwords.py collect --split conf|second|forms|forms2 --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v068_nearwords.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v068_nearwords.py sample|reach --dir <folder> [--take 40]
    python scripts/experiments/v068_nearwords.py score --labels <file> --dir <folder>

The sampling and the counts are those of ``v064_slips.py``. The rules themselves choose the paragraphs, since only what they say is read;
one paragraph in 300 comes along whatever they say of it, for the old findings.
Nobody reads the splits "forms" and "forms2": each form the rules offer there is put in place and compared. ``--skip`` takes the folders of the earlier rounds, in either
of the two ways they number a page: a page that any of them drew is left out.
"""
from __future__ import annotations

import bz2
import json
import sys
import zlib
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v064_slips as base  # noqa: E402

_FILES = [("articles", base.DUMPS + "ptwiki-20261201-pages-articles4.xml-p1629225p2880804.bz2", ("0",)), ("articles", base.DUMPS + "ptwiki-20261201-pages-articles6.xml-p5024909p6524908.bz2", ("0",)),
          ("talk", "content-20261201/ptwiki-2026-12-01-p220p4946062.xml.bz2", base.TALK)]
_UNREAD = [("articles", f"{base.DUMPS}ptwiki-20261201-pages-articles{name}.bz2", ("0",), None) for name in ("2.xml-p105696p513712", "3.xml-p513713p1629224", "5.xml-p2880805p4380804", "5.xml-p4380805p5024908")]
_UNREAD_2 = [("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", base.TALK, None), *(("articles", f"{base.DUMPS}ptwiki-20261201-pages-articles{name}.bz2", ("0",), None) for name in ("6.xml-p6524909p8024908", "1.xml-p1p105695"))]
_UNREAD_3 = [("debate", f"content-20261201/ptwiki-2026-12-01-{name}.xml.bz2", ("2", "4", "11", "13", "15", "119"), None) for name in ("p220p4946062", "p4946064p8031690")]
_SISTERS = [(name[2:], f"content-20261201/{name}.xml.bz2", tuple(map(str, range(0, 2700))), None) for name in ("ptwikibooks-2026-12-01-p2p131832", "ptwikisource-2026-12-01-p4p260166", "ptwiktionary-2026-12-01-p2p708655",
                                                                                                        "ptwikiversity-2026-12-01-p2p35429", "ptwikiquote-2026-12-01-p1p44457", "ptwikivoyage-2026-12-01-p1p13492")]
_PLANT = {
    "near_word": (r"\b(?:bom senso|risco iminente|perigo iminente|em xeque|despercebid[oa]s?|espectador(?:es)?|sessões de cinema)\b",
                  lambda m: m[0].replace("senso", "censo").replace("iminente", "eminente").replace("xeque", "cheque").replace("desper", "desaper").replace("espect", "expect").replace("sessões", "seções")),
    "connective": (r"\b(?:à medida que|às vezes|haja vista|às pressas|na medida em que)\b", lambda m: {"à medida que": "a medida que", "às vezes": "as vezes", "haja vista": "haja visto", "às pressas": "as pressas", "na medida em que": "na medida que"}[m[0]]),
    "haver_modal": (r"\b(?:deve|pode|vai|devia|podia|poderia|deveria)(?=\s+haver\s)", lambda m: {"deve": "devem", "pode": "podem", "vai": "vão"}.get(m[0]) or m[0] + "m"),
    "verb_first": (r"\b(?:faltam|existiam|surgiram|ocorreram|restam|existiram|aconteceram)(?=\s+(?:os|as|dois|duas|três|muit[oa]s|vári[oa]s|alguns|algumas)\s)",
                   lambda m: {"faltam": "falta", "existiam": "existia", "surgiram": "surgiu", "ocorreram": "ocorreu", "restam": "resta", "existiram": "existiu", "aconteceram": "aconteceu"}[m[0]]),
    "number_noun": (r"\b(?:dois|duas|três|seis|dez|vários|várias|muitos|muitas)\s(?:anos|dias|filhos|pessoas|vezes|livros|jogos|semanas|horas|cidades|casas)\b", lambda m: m[0][:-2] if m[0].endswith("vezes") else m[0][:-1]),
}


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import nearwords
    from voznativa.text import sentences
    (source, name, spaces, half), found, root = job, [], None
    for event, page in ElementTree.iterparse(bz2.open(base.HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = page.find("{*}id").text
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None and half in (None, int(pageid) % 2):
            for k, p in enumerate(_clean(page.findtext("{*}revision/{*}text") or "").split("\n\n")):
                if len(p.split()) >= 6 and (zlib.crc32(f"{pageid}:{k}".encode()) % 300 == 0 or any(nearwords.find(s.text) for s in sentences(p))):
                    found.append({"id": f"{source}:{pageid}:{k}", "text": p})
        root.clear()                                                    # a file of millions of pages: keep none of them
    return found


def pages(folder: Path) -> set[str]:
    """The numbers of the pages a round drew: 'articles:123:4' in some, '123:4' in others. A page has one number, whatever its kind."""
    return {str(p["id"]).split(":")[-2] for p in json.loads((folder / "paragraphs.json").read_text(encoding="utf-8")) if ":" in str(p.get("id", ""))}


def main() -> int:
    skip = []
    while "--skip" in sys.argv:
        i = sys.argv.index("--skip")
        skip.append(Path(sys.argv[i + 1]))
        del sys.argv[i:i + 2]
    base.SPLITS.clear()
    base.SPLITS.update({"conf": [(*f, 0) for f in _FILES], "second": [(*f, 1) for f in _FILES], "forms": _UNREAD, "forms2": _UNREAD_2, "forms3": _UNREAD_3, "forms4": _SISTERS})
    base.PLANT = _PLANT
    if "--split" not in sys.argv:
        sys.argv += ["--split", "conf"]
    if "collect" not in sys.argv:
        return base.main()
    import v068_nearwords as again
    base._collect = again._collect
    done, folder = base.main(), Path(sys.argv[sys.argv.index("--dir") + 1])
    seen = set().union(*map(pages, skip))
    rows = json.loads((folder / "paragraphs.json").read_text(encoding="utf-8"))
    kept = [p for p in rows if p["id"].split(":")[1] not in seen]
    if "forms4" in sys.argv:                                            # page numbers of other wikis: what counts is the text
        old = {p["text"] for f in skip for p in json.loads((f / "paragraphs.json").read_text(encoding="utf-8"))}
        kept = [p for p in rows if p["text"] not in old]
    print(len(rows), "paragraphs;", len(kept), "after leaving out the pages of earlier rounds")
    (folder / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    return done


if __name__ == "__main__":
    raise SystemExit(main())
