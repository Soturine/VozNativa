#!/usr/bin/env python3
"""v0.38, second attempt: which words make a plural in -s, and in which gender, counted from use.

Counts, in the Portuguese Wikipedia of 01/12/2026, every word in -s right after a plural determiner ("as ajudas", never "os ajudas"),
and every verb written with an object pronoun ("ajudá-los"). Only pages already opened for this warning, or for an earlier one, are
read: the pages of the second conference come after them in the same files and are never reached.

``count`` writes the raw counts; ``build`` writes ``plurals_pt_br.json`` in the same folder: words without accents and with single
consonants, seen at least ``LEAST`` times. The rule that read it failed its conference and left the package
(docs/releases/v0.38/AUDIT.md; code in ``cf7188b``); this file only repeats the counts. ``verbs`` are the forms of the verbs seen with a
pronoun, and ``verb_after_os`` and ``verb_after_as`` the nouns that are more often that verb ("a filha as ajuda").

    python scripts/experiments/v038_plurals.py count --dir <folder outside the checkout>
    python scripts/experiments/v038_plurals.py build --dir <folder>
"""
from __future__ import annotations

import argparse
import bz2
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE.parent), str(HERE)]
LEAST = 3
HALVES = 2
# forms that the infinitive does not give
_IRREGULAR = ("tenha mantenha detenha obtenha contenha retenha ponha exponha imponha proponha veja faça diga traga siga persiga prossiga sirva vista "
              "fira cubra descobre descubra dá vê lê crê há vá dê seja esteja possa caiba queira saiba haja tem vem quer pode deve faz diz traz "
              "distribui inclui exclui substitui constitui atribui possui destrói constrói trouxe manteve deteve obteve reteve conteve teve "
              "houve pôde soube coube").split()
_WITH_PRONOUN = re.compile(r"\b([a-zà-ÿ]+[áêéíôã])-l[oa]s?\b")
_INFINITIVE = {"á": "ar", "ã": "ar", "ê": "er", "é": "er", "í": "ir", "ô": "or"}


def _count(job: tuple[int, int]) -> tuple[Counter, Counter]:
    from v030_doubled import _clean
    from v038_plural import FILES, HOME, PAGES, SPACES

    from voznativa.diagnose import _PLURAL_DETERMINERS, _SENTENCE_START_ONLY
    (source, name, after, _), half = FILES["first"][job[0]], job[1]
    last = (3 if source == "articles" else 2) * PAGES
    plural = re.compile(rf"\b({'|'.join(sorted(_PLURAL_DETERMINERS | _SENTENCE_START_ONLY))})\s+([a-zà-ÿ]{{3,}}s)\b", re.I)
    verbs, nouns, pages, root = Counter(), Counter(), 0, None
    for event, page in ElementTree.iterparse(bz2.open(HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        if int(page.find("{*}id").text) > after and page.find("{*}ns").text in SPACES[source] and page.find("{*}redirect") is None:
            pages += 1
            if pages % HALVES == half:
                text = _clean((page.findtext("{*}revision/{*}text") or "")[:60000])
                verbs.update(m[1][:-1] + _INFINITIVE[m[1][-1]] for m in _WITH_PRONOUN.finditer(text))
                nouns.update((m[1].lower(), m[2]) for m in plural.finditer(text) if m[2].islower())
        root.clear()
        if pages == last:
            return verbs, nouns
    raise AssertionError(f"{name}: only {pages} pages")


def _forms(verb: str) -> tuple[str, ...]:
    """The forms that a pronoun comes before and that look like a noun: "ajuda", "ajude" and "ajudo"."""
    stem = verb[:-2]
    if verb.endswith("ar"):
        return stem + "a", re.sub("c$", "qu", re.sub("g$", "gu", stem)).replace("ç", "c") + "e", stem + "o"
    return stem + "e", re.sub("c$", "ç", re.sub("g$", "j", stem)) + "a", stem + "o"


def _plain(word: str) -> str:
    """No accents, single consonants, and the old spellings of the same sounds."""
    from voznativa.text import fold
    word = fold(word).replace("ph", "f").replace("th", "t").replace("y", "i")
    return re.sub(r"ae(s?)$", r"ai\1", re.sub(r"([bcdfglmnprst])\1", r"\1", word))


def _genders(det: str) -> tuple[str, ...]:
    """The gender a plural determiner says; "tais" and "quaisquer" say none."""
    return (("masculine",) if det.endswith(("os", "us")) else ("feminine",) if det.endswith(("as", "às")) else ("masculine", "feminine"))


def _build(folder: Path) -> dict:
    raw = json.loads((folder / "counts.json").read_text(encoding="utf-8"))
    genders = {"masculine": Counter(), "feminine": Counter()}
    for det, word, n in raw["plurals"]:
        for gender in _genders(det):
            genders[gender][_plain(word)] += n
    verbs = Counter({_plain(form) + "s": LEAST for form in _IRREGULAR})
    for verb, n in raw["verbs"]:
        for form in _forms(verb):
            verbs[_plain(form) + "s"] += n
    return {"kind": "voznativa.plurals", "source": "ptwiki 20261201, word counts only", "schema_version": 1, "least": LEAST,
            "evidence": {"level": "counted", "basis": "word counts in published text, not reviewed by a person", "use": "diagnose: plural_agreement"},
            **{g: " ".join(sorted(w for w, n in seen.items() if n >= LEAST)) for g, seen in genders.items()},
            **{f"verb_after_{det}": " ".join(sorted(w[:-1] for w, n in genders[g].items() if LEAST <= n <= verbs[w] and not w.endswith("os")))
               for det, g in (("os", "masculine"), ("as", "feminine"))},
            "verbs": " ".join(sorted(w[:-1] for w in verbs))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("count", "build"))
    ap.add_argument("--dir", type=Path, required=True)
    a = ap.parse_args(argv)
    if a.command == "build":
        data = _build(a.dir)
        out = a.dir / "plurals_pt_br.json"
        out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        print({g: len(data[g].split()) for g in ("masculine", "feminine", "verbs")}, out.stat().st_size)
        return 0
    verbs, nouns = Counter(), Counter()
    with ProcessPoolExecutor(6) as pool:
        for v, n in pool.map(_count, [(k, half) for k in range(3) for half in range(HALVES)]):
            verbs += v
            nouns += n
    (a.dir / "counts.json").write_text(json.dumps({"verbs": sorted(verbs.items()), "plurals": sorted((d, w, n) for (d, w), n in nouns.items())},
                                                  ensure_ascii=False), encoding="utf-8")
    print(len(verbs), sum(verbs.values()), len(nouns), sum(nouns.values()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
