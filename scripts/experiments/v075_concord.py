#!/usr/bin/env python3
"""v0.75: "sua pernas", "bastante coisas", "as milhares de pessoas", "embora ele é", "estou aqui a quatro anos", "infelismente".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v075_concord.py collect --split conf|second|forms --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v075_concord.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v075_concord.py sample|reach --dir <folder> [--take 50]
    python scripts/experiments/v075_concord.py score --labels <file> --dir <folder>

The draw and the counts are those of ``v070_hyphens.py``: the rules themselves choose the paragraphs, one paragraph in 300 comes along whatever they
say of it, and of each form at most three findings are read. Nobody reads the split "forms": each form offered there is put in place and compared.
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
    "owner_number": (r"\b(?:suas|seus|minhas|meus|nossas|nossos)(?=\s[a-zà-ú]{4,}s\b)", lambda m: m[0][:-1]),
    "bastante_plural": (r"\b(?:muitas|muitos)(?=\s(?:pessoas|coisas|livros|anos|artigos|jogos|filmes|problemas|detalhes|informações)\b)", lambda m: "bastante"),
    "thousand_gender": (r"\b(?:os|dos|nos|aos|pelos)(?=\s(?:milhares|milhões)\b)", lambda m: {"os": "as", "dos": "das", "nos": "nas", "aos": "às", "pelos": "pelas"}[m[0]]),
    "subjunctive": (r"(?<=\bembora )(?:seja|esteja|tenha|sejam|estejam|tenham|possa|possam|exista|existam)\b", lambda m: _INDICATIVE[m[0]]),
}
_INDICATIVE = {"seja": "é", "esteja": "está", "tenha": "tem", "sejam": "são", "estejam": "estão", "tenham": "têm", "possa": "pode", "possam": "podem", "exista": "existe", "existam": "existem"}
_PERCA = re.compile(r"\bperca\s+(?:de\s+tempo|total)\b", re.I)
# The words v0.75 added to the list of misspellings
_NEW_WORDS = re.compile(r"(?<![\w-])(?:abóbodas|advinhação|análize|análizes|aterrisagem|aterrisar|aterrisou|batisar|cabessalho|cabeçário|catalizador|catalizar|"
                        r"catequisar|caíu|contribuíu|coêrencia|degladiaram|desenteria|desinteria|espandir|esplanação|espressão|espressões|"
                        r"estravagância|execeção|explêndido|felismente|gratuíta|gratuítas|gratuíto|gratuítos|hipnotisar|homogênio|hífens|"
                        r"improvizado|improvizar|infelismente|infrige|infrigem|infrigindo|infrigir|infrigiu|intinerário|intinerários|intuíto|juíz|"
                        r"meretíssimo|micelânea|misógeno|obsecada|ombriedade|pisicologia|ploblema|pograma|pogramas|progama|progamas|raíz|"
                        r"reinvindica|reinvindicada|reinvindicadas|reinvindicado|reinvindicados|reinvindicam|reinvindicando|reinvindicaram|"
                        r"reinvindicava|reinvindicavam|reinvindicou|ruím|récorde|récordes|rúbrica|rúbricas|sargeta|saíu|seissentos|simplismente|"
                        r"subjulgado|subjulgados|subjulgar|subjulgou|supérfulo|visualisar|visualisação|vizualizado|vizualizar|vizualização|"
                        r"vizualizações|ítem|ítens)(?![\w-])", re.I)


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    from voznativa import concord
    from voznativa.text import sentences
    (source, name, spaces, part), found, root = job, [], None

    def chosen(text: str) -> bool:
        near = any(p.search(text) for p in (concord._OWN, concord._ENOUGH, concord._THOUSANDS, concord._SINCE, concord._OPENED))
        return bool(_NEW_WORDS.search(text) or _PERCA.search(text)) or near and any(concord.find(s.text) for s in sentences(text))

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
    """The draw of ``v070_hyphens.py``: of the misspelled words at most three findings each; of the other kinds every finding, up to ``take``."""
    out, of_form, of_kind = [], Counter(), Counter()
    for r in before._every(folder, 10 ** 6):
        form, source = r["text"].split("[[", 1)[1].split("]]")[0].lower(), r["id"].split(":")[0]
        if of_kind[source, r["type"]] < take and (r["type"] != "misspelling" or of_form[r["type"], form] < before._OF_EACH):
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
    import v075_concord as again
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
