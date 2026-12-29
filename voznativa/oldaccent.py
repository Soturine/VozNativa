"""v0.94: the accents and the dieresis that the agreement of 2009 took out: "idéia", "vôo", "crêem", "freqüência", "heróico", "pára". Every one is a suggestion."""
from __future__ import annotations

import re

from . import oldspelling
from .slips import _cased

# "papéis", "herói" and "anéis" keep theirs: the accent went only from the last syllable but one
_SHAPES = re.compile(r"(?<![\w./@#&=%-])(?P<at>[A-Za-zà-ü]*?(?:[eé]i|ói)[ao]s?|[A-Za-zà-ü]*?ói[cd][aeo]s?|[A-Za-zà-ü]+êem|[A-Za-zà-ü]*ôos?|[A-Za-zà-ü]*[gq]ü[eéêií][a-zà-ü]*|p[áÁ]ra|p[êÊ]los?|p[óÓ]los?|p[êÊ]ras?)(?![\w@/=-]|\.\w)", re.I)
_PLAIN = str.maketrans("éóêôüáÉÓÊÔÜÁ", "eoeouaEOEOUA")
_PAIRS = frozenset("para pelo pelos polo polos pera peras".split())
_NEITHER = frozenset("deia deias".split())

_SPANISH = re.compile(r"(?<![\w-])(?:el|los|las|la|una|en|con|su|sus|y|del|al)(?![\w-])", re.I)


def _today(word: str) -> str | None:
    low = word.lower()
    if "ü" in low:
        fix = low.replace("ü", "u")
    elif low.endswith(("êem", "ôo", "ôos")):
        fix = low.replace("êem", "eem").replace("ôo", "oo")
    else:
        fix = re.sub(r"[éó](?=i)", lambda m: m[0].translate(_PLAIN), low) if "éi" in low or "ói" in low else low.translate(_PLAIN)
    if fix == low or fix in _NEITHER:
        return None
    return fix if fix in _PAIRS or oldspelling.is_current(fix) else None


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, form of today) of each in a sentence."""
    out = []
    if len(_SPANISH.findall(text)) > 1:
        return out                                              # "el pingüino bilingüe vive en la isla"
    for m in _SHAPES.finditer(text):
        word = m["at"]
        if not re.search("[éóêôüá]", word, re.I) or word[1:] != word[1:].lower() or word[:1].isupper() and text[:m.start()].strip(" \"'“‘(-–—"):
            continue
        fix = _today(word)
        around = [w for w in oldspelling._TOKEN.findall(text[max(0, m.start() - 40):m.start()])[-3:] + oldspelling._TOKEN.findall(text[m.end():m.end() + 40])[:3]]
        if word.lower() == "vêem" and re.match(r"\s+(?:d[aeo]s?|dess[ea]s?|dest[ea]s?|sendo|[a-zà-ü]+[aei]ndo)(?![\w-])", text[m.end():]):
            out.append(("old_accent", *m.span("at"), f"'{word}' is of 'ver'; who comes from a place, or has been doing something, 'vêm'", _cased("vêm", word)))
            continue
        if fix and not oldspelling.in_another_language(around):
            out.append(("old_accent", *m.span("at"), f"'{word}' was right until the agreement of 2009; today it is '{fix}'", _cased(fix, word)))
    return out
