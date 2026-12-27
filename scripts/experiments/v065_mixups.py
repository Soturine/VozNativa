#!/usr/bin/env python3
"""v0.65: "o projeto esta sendo feito", "mais ele não veio", "não e verdade", "tem haver com", "trás resultados", "foram realizado".
Are the new suggestions right in text nobody opened for these rules, and how many slips do they see?

    python scripts/experiments/v065_mixups.py collect --split dev|conf|second|third --dir <folder outside the checkout> [--skip <folder> ...]
    python scripts/experiments/v065_mixups.py measure --src <checkout> --name old|new --dir <folder>
    python scripts/experiments/v065_mixups.py sample|reach --dir <folder>
    python scripts/experiments/v065_mixups.py score --labels <file> --dir <folder>

The work is that of ``v064_slips.py``, with other patterns and other pages: articles 6524909 to 8024908 of the Wikipedia of 01/12/2026, and
talk pages from which no paragraph was drawn before (``--skip`` takes the folders of the earlier rounds).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import v064_slips as base  # noqa: E402

_CANDIDATE = re.compile(r"\besta\s+(?:sendo|\w+[aei]ndo|\w+(?:[ai]d|feit|escrit)[oa]|em|n[ao]s?|bem|cert[oa]|corret[oa]|errad[oa]|claro)\b|(?:,\s+|[.!?]\s)mais\s+(?:não|eu|ele|ela|isso|isto|você|também|nunca|é|foi|tem|há|o\s+que)\b"
                        r"|\bnão\s+e\s+(?:um|uma|o|a|muito|verdade|possível|necessári[oa]|correto)\b|\bt(?:em|êm|inha|er|eria)\s+(?:\w+\s+)?haver\b|\w\s+trás\s+(?:o|a|os|as|um|uma|mais|muit|informa|resultad)|\b(?:por|para|pra)\s+traz\b"
                        r"|\bderr?epente\b|\bc[on]mcerteza\b|\bconcerteza\b|\bapartir\b|\bafim\s+de\b|\bencima\s+d|\binterviu\b"
                        r"|\b(?:foram|serão|eram|sejam|estão|são)\s+\w{3,}(?:[ai]d|feit)[oa]\b|\b(?:foi|será|é)\s+\w+(?:[ai]d|feit)[oa]\s+(?:os|as|dois|duas|três|vári[oa]s|algu(?:ns|mas)|muit[oa]s)\s"
                        r"|\b(?:[oa]s|ess[ea]s|est[ea]s|algu(?:ns|mas)|muit[oa]s|eles|elas|vocês)\s+(?:[a-zà-ú-]+s\s+)?(?:está|foi|será|pode|deve|vai|possui|apresenta|faz|precisa|fica|estava|tinha|passou|recebe)\b"
                        r"|\b[a-zà-ú-]+s\s+d[aeo]s?\s+[\w-]+\s+(?:tem|vem|contém|mantém|obtém)\b|(?:^|[.!?]\s)[A-ZÀ-Ú][a-zà-ú]+s\s+(?:tem|vem|contém)\b", re.I | re.M)
_LATER = [("articles", base.DUMPS + "ptwiki-20261201-pages-articles6.xml-p6524909p8024908.bz2", ("0",)), base.LATER[1]]
# For the third measure, of the forms alone: nobody reads these
_THIRD = [("articles", base.DUMPS + f"ptwiki-20261201-pages-articles{n}.bz2", ("0",)) for n in ("2.xml-p105696p513712", "3.xml-p513713p1629224", "4.xml-p1629225p2880804")] + [("project", base.LATER[1][1], ("4",))]
_PLANT = {"esta_estar": (r"(?<!\w)está(?=\s+(?:sendo|\w+[aei]ndo|\w+[ai]do|em|n[ao])\b)", "esta"),
          "mais_mas": (r"(?<=, )mas(?=\s+(?:não|eu|ele|ela|isso|também|há)\b)", "mais"), "e_is": (r"(?<=não )é(?=\s+(?:um|uma|o|a|muito|verdade|possível)\b)", "e"),
          "a_ver": (r"\ba ver(?=\s+com\b)", "haver"), "tras_traz": (r"\btraz(?=\s+(?:o|a|os|as|um|uma|informações|mais)\b)", "trás"),
          "fixed_expression": (r"\ba (?:fim|partir)(?=\s+d)", lambda m: m[0].replace(" ", "")),
          "verb_agreement": (r"\b(?:estão|podem|devem|possuem|apresentam|precisam|foram)\b", lambda m: {"estão": "está", "foram": "foi", "possuem": "possui"}.get(m[0], m[0][:-1])),
          "plural_accent": base.PLANT["plural_accent"]}


def _collect(job: tuple) -> list[dict]:
    """In a process of its own the module is imported again, so the patterns are set here."""
    base.CANDIDATE, base.LATER = _CANDIDATE, _LATER
    return base._collect(job)


def main() -> int:
    skip = []
    while "--skip" in sys.argv:
        i = sys.argv.index("--skip")
        skip.append(Path(sys.argv[i + 1]))
        del sys.argv[i:i + 2]
    base.CANDIDATE = _CANDIDATE
    base.PLANT = _PLANT
    base.SPLITS = {"dev": base.SPLITS["dev"], "conf": [(*f, 0) for f in _LATER], "second": [(*f, 1) for f in _LATER], "third": _THIRD}
    if "collect" in sys.argv:
        import v065_mixups as again
        base._collect = again._collect
    done = base.main()
    if skip:
        folder = Path(sys.argv[sys.argv.index("--dir") + 1])
        seen = {":".join(p["id"].split(":")[:2]) for s in skip for p in json.loads((s / "paragraphs.json").read_text(encoding="utf-8")) if p["id"].startswith("talk")}
        rows = json.loads((folder / "paragraphs.json").read_text(encoding="utf-8"))
        kept = [p for p in rows if ":".join(p["id"].split(":")[:2]) not in seen]
        (folder / "paragraphs.json").write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")
        print(len(rows), "paragraphs;", len(kept), "after leaving out the pages of earlier rounds")
    return done


if __name__ == "__main__":
    raise SystemExit(main())
