#!/usr/bin/env python3
"""v0.72: "casos onde", "foi eu que", "o filme que eu gosto", "meia escura", "mal educado", "prefiro chá do que café".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v072_usage.py collect --split conf|second|forms --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v072_usage.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v072_usage.py sample|reach --dir <folder> [--take 50]
    python scripts/experiments/v072_usage.py score --labels <file> --dir <folder>

The draw and the counts are those of ``v070_hyphens.py``: the rules themselves choose the paragraphs, one paragraph in 300 comes along whatever they
say of it, and of each form at most three findings are read. Nobody reads the split "forms": each form offered there is put in place and compared.
``--skip`` takes the folders of the earlier rounds: a page that any of them drew is left out.
"""
from __future__ import annotations

import bz2
import json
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
    "time_where": (r"\b(?:casos?|situações|situação|momentos?|épocas?|períodos?)\sem que\b", lambda m: m[0].replace("em que", "onde")),
    "it_was_me": (r"\bfui(?=\seu\s(?:que|quem)\b)", lambda m: "foi"),
    "missing_de": (r"\bde que(?=\s(?:eu|ele|ela|você|eles|elas)\s(?:mais\s|não\s)?gost)", lambda m: "que"),
    "half_adverb": (r"(?<=está\s)meio(?=\s[a-zà-ú]+a\b)|(?<=ficou\s)meio(?=\s[a-zà-ú]+a\b)|(?<=é\s)meio(?=\s[a-zà-ú]+a\b)", lambda m: "meia"),
    "written_apart": (r"\b(?:mal-(?:educad|humorad|intencionad|assombrad|entendid)[oa]s?|malsucedid[oa]s?)\b", lambda m: m[0].replace("-", " ").replace("mals", "mal s")),
}


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import forms, hyphens, usage
    from voznativa.text import sentences
    (source, name, spaces, part), found, root = job, [], None

    def chosen(text: str) -> bool:
        low = text.lower()
        for s in sentences(text) if any(w in low for w in (" onde", "foi eu", "é eu", " nós ", " gost", " meia ", "mal ", " prefer", " prefir")) else ():
            if usage.find(s.text) or any(s.text[a:b].lower().startswith("mal ") for _, a, b, *_ in hyphens.find(s.text)) or " do que" in s.text and any(k == "verb_government" for k, *_ in forms.find(s.text)):
                return True
        return False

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
    """The draw of ``v070_hyphens.py``, but "casos onde" and "época onde" are two forms, though the mark is on "onde" in both;
    of the kinds whose mark is always the same small word every finding is read, up to ``take``."""
    out, of_form, of_kind = [], Counter(), Counter()
    for r in before._every(folder, 10 ** 6):
        ahead, rest = r["text"].split("[[", 1)
        form, source = rest.split("]]")[0].lower(), r["id"].split(":")[0]
        if r["type"] == "time_where":
            form = " ".join([*ahead.lower().split()[-1:], form])
        if of_kind[source, r["type"]] < take and (r["type"] in ("it_was_me", "missing_de", "half_adverb") or of_form[r["type"], form] < before._OF_EACH):
            of_form[r["type"], form] += 1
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
    import v072_usage as again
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
