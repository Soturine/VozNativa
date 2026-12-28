#!/usr/bin/env python3
"""v0.70: "segunda feira", "auto-estima", "não encontrei-o", "proporam", "eles quer", "vende-se ovos", "o dono, chegou".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v070_hyphens.py collect --split conf|second|third --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v070_hyphens.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v070_hyphens.py sample|reach --dir <folder> [--take 40]
    python scripts/experiments/v070_hyphens.py score --labels <file> --dir <folder>

The counts are those of ``v064_slips.py``. The rules themselves choose the paragraphs, since only what they say is read; one paragraph in 300
comes along whatever they say of it, for the old findings. A page with "boa fé" in it is as common as all the others together: of each form,
at most three findings are read. ``--skip`` takes the folders of the earlier rounds: a page that any of them drew is left out.
"""
from __future__ import annotations

import bz2
import json
import random
import sys
import zlib
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v064_slips as base  # noqa: E402
from v068_nearwords import pages  # noqa: E402

_FILES = [("articles", base.DUMPS + "ptwiki-20261201-pages-articles2.xml-p105696p513712.bz2", ("0",)), ("articles", base.DUMPS + "ptwiki-20261201-pages-articles3.xml-p513713p1629224.bz2", ("0",)),
          ("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", base.TALK)]
_OF_EACH, _ENOUGH = 3, 30000
_PLANT = {
    "written_apart": (r"\b(?:(?:segunda|terça|quarta|quinta|sexta)-feira|recém-[a-z]+|vice-[a-z]+|pré-[a-z]+|matéria-prima|norte-american[oa]s?|bem-vind[oa]s?|curta-metragem)\b", lambda m: m[0].replace("-", " ")),
    "old_hyphen": (r"\b(?:autoestima|infraestrutura|coautora?|semifinal|autobiografia|cofundador|autorretrato|antissocial|socioeconômic[oa]s?|dia a dia|mão de obra)\b",
                   lambda m: {"autoestima": "auto-estima", "infraestrutura": "infra-estrutura", "coautor": "co-autor", "coautora": "co-autora", "semifinal": "semi-final", "autobiografia": "auto-biografia", "cofundador": "co-fundador",
                              "autorretrato": "auto-retrato", "antissocial": "anti-social", "dia a dia": "dia-a-dia", "mão de obra": "mão-de-obra"}.get(m[0]) or m[0].replace("socio", "sócio-")),
    "pronoun_place": (r"(?<=\bque\s)se\s[a-z]+(?:ou|eu|iu|a|am)\b|(?<=\bnão\s)se\s[a-z]+(?:ou|eu|iu|a|am)\b", lambda m: "-".join(reversed(m[0].split()))),
    "verb_form": (r"\b(?:manteve|deteve|obteve|propuseram|mantiveram|obtiveram|freou|intervieram)\b", lambda m: {"manteve": "manteu", "deteve": "deteu", "obteve": "obteu", "propuseram": "proporam", "mantiveram": "manteram",
                                                                                                         "obtiveram": "obteram", "freou": "freiou", "intervieram": "interviram"}[m[0]]),
    "subject_comma": (r"(?<=[.!?]\s)(?:O|A|Os|As)\s[a-zà-ú]+(?:\sd[aeo]s?\s[a-zà-ú]+)?(?=\s(?:é|são|foi|foram|tem|pode|deve)\s[a-zà-ú\s]+\.)", lambda m: m[0] + ","),
}


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import commas, hyphens, placement
    from voznativa.text import sentences
    (source, name, spaces, part), found, root = job, [], None
    for event, page in ElementTree.iterparse(bz2.open(base.HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = page.find("{*}id").text
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None and part in (3, int(pageid) % 3):
            for k, p in enumerate(_clean(page.findtext("{*}revision/{*}text") or "").split("\n\n")):
                if len(p.split()) >= 6 and (zlib.crc32(f"{pageid}:{k}".encode()) % 300 == 0 or any(rule.find(s.text) for s in sentences(p) for rule in (hyphens, placement, commas))):
                    found.append({"id": f"{source}:{pageid}:{k}", "text": p})
        root.clear()                                                    # a file of millions of pages: keep none of them
    return found


def _sample(folder: Path, take: int) -> list[dict]:
    """The draw of ``v064_slips``, with at most three findings of a form."""
    out, of_form, of_kind = [], Counter(), Counter()
    for r in _every(folder, 10 ** 6):
        form, source = r["text"].split("[[")[1].split("]]")[0].lower(), r["id"].split(":")[0]
        if of_kind[source, r["type"]] < take and (form == "," or of_form[r["type"], form] < _OF_EACH):
            of_form[r["type"], form] += 1
            of_kind[source, r["type"]] += 1
            out.append({**r, "n": len(out) + 1})
    return out


_every = base.sample


def main() -> int:
    skip, whole = [], "--all" in sys.argv
    if whole:
        sys.argv.remove("--all")
    while "--skip" in sys.argv:
        i = sys.argv.index("--skip")
        skip.append(Path(sys.argv[i + 1]))
        del sys.argv[i:i + 2]
    base.SPLITS.clear()
    base.SPLITS.update({name: [(*f, part) for f in _FILES] for part, name in enumerate(("conf", "second", "third"))})
    base.SPLITS["forms"] = [("debate", f"content-20261201/ptwiki-2026-12-01-{name}.xml.bz2", ("2", "4", "11", "13", "15", "119"), 3) for name in ("p220p4946062", "p4946064p8031690")] + [
        (name[2:], f"content-20261201/{name}.xml.bz2", tuple(map(str, range(0, 2700))), 3) for name in ("ptwikibooks-2026-12-01-p2p131832", "ptwiktionary-2026-12-01-p2p708655", "ptwikiversity-2026-12-01-p2p35429",
                                                                                                        "ptwikiquote-2026-12-01-p1p44457", "ptwikivoyage-2026-12-01-p1p13492")]
    base.SPLITS["forms3"] = [("article", f"dumps-20261201/ptwiki-20261201-pages-articles{name}.bz2", ("0",), 0) for name in (
        "4.xml-p1629225p2880804", "5.xml-p2880805p4380804", "5.xml-p4380805p5024908", "6.xml-p5024909p6524908", "6.xml-p6524909p8024908")] + [
        ("talk", "content-20261201/ptwiki-2026-12-01-p220p4946062.xml.bz2", ("1", "3", "5"), 0)]
    base.SPLITS["forms4"] = [(*f[:3], 1) for f in base.SPLITS["forms3"]]
    base.PLANT, base.sample = _PLANT, _sample
    if "--split" not in sys.argv:
        sys.argv += ["--split", "conf"]
    if "collect" not in sys.argv:
        return base.main()
    import v070_hyphens as again
    base._collect = again._collect
    done, folder = base.main(), Path(sys.argv[sys.argv.index("--dir") + 1])
    seen = set().union(*map(pages, skip))
    rows = json.loads((folder / "paragraphs.json").read_text(encoding="utf-8"))
    kept = [p for p in rows if p["id"].split(":")[1] not in seen]
    if "forms" in sys.argv or "forms3" in sys.argv or "forms4" in sys.argv:                                             # page numbers of other wikis: what counts is the text
        old = {p["text"] for f in skip for p in json.loads((f / "paragraphs.json").read_text(encoding="utf-8"))}
        kept = [p for p in rows if p["text"] not in old]
    print(len(rows), "paragraphs;", len(kept), "after leaving out the pages of earlier rounds")
    kept = [p for p in kept if len(p["text"]) <= 20000]                 # a page of 1.8 million letters with no line break takes hours of ``compare``
    if len(kept) > _ENOUGH and not whole:                                             # enough to draw from; measuring them all would take hours
        kept = sorted(random.Random(70).sample(kept, _ENOUGH), key=lambda p: p["id"])
    (folder / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
    return done


if __name__ == "__main__":
    raise SystemExit(main())
