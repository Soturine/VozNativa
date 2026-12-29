"""v0.94: slips of the fingers: "utliza", "tranporte", "orbigado", "precionado". Every one is a suggestion.

A word counts as a slip when no list has it, one single common word of today is one letter away, and it is not one of the real words that are that
close to another ("dérmica" and "térmica", "desalocada" and "deslocada"). Those come from counts (``scripts/experiments/v094_word_spread.py``): a real
word is in many pages of the Portuguese Wikipedia, or in several conversations of the forum; a slip is in few, beside a word that is in thousands.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from . import oldspelling

_WORD = re.compile(r"(?<![\w./\\@#$%&=_'’`<-])[a-zà-ü]{5,}(?![\w/\\@(_='’`>-]|\.\w|:\w)")
_LETTERS = "abcdefghijklmnopqrstuvwxyzáàâãéêíóôõúç"
# "Exibilo", "listalos": the pronoun lost its hyphen, and the word one letter away ("exibido") is another
_GLUED = re.compile(r"[aeiáêé]l[oa]s?$|[aeo]rse$|[aei]ndo(?:me|se|lhe)$")
# Spanish, English, Italian and French endings; and the last letters no word of Portuguese has
_FOREIGN = re.compile(r"(?:ci[oó]n|mient[oa]s?|iend[oa]|aciones|[aeiou]ble[s]?|tions?|ings?|ity|ness|ment|ould|ght|eux|ique|ette|zione|[bcdfgjkpqtvwxyh])$|[wk]|[^s]sh|th|ph|y|ñ|oo|ee|ck|uo|ue[bcdlnrstv]|ie[nrst][toa]")
_VOWELS = "aeiouáàâãéêíóôõú"
_SOUND_ALIKE = ({"s", "z", "x", "ç", "c"}, {"c", "k", "q"}, {"g", "j"}, {"m", "n"}, {"l", "u"})
_ROWS = ("qwertyuiop", "asdfghjklç", "zxcvbnm")


@lru_cache(maxsize=1)
def _real() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parent / "data" / "real_words_pt_br.json").read_text(encoding="utf-8"))["words"].split())


def _side_by_side(a: str, b: str) -> bool:
    """Keys beside each other in a row of the keyboard."""
    return any(a in row and b in row and abs(row.index(a) - row.index(b)) == 1 for row in _ROWS)


def _changes(word: str):
    """Each word one slip away, and the kind of the slip."""
    for i in range(len(word) + 1):
        a, b = word[:i], word[i:]
        if len(b) > 1 and b[0] != b[1]:
            yield a + b[1] + b[0] + b[2:], "swapped"
        if b:
            yield a + b[1:], "extra"
        for c in _LETTERS:
            yield a + c + b, "missing"
            if b and c != b[0]:
                alike = c in _VOWELS and b[0] in _VOWELS or any(c in g and b[0] in g for g in _SOUND_ALIKE) or _side_by_side(c, b[0])
                yield a + c + b[1:], "changed" if alike else "another"


@lru_cache(maxsize=65536)
def meant(word: str) -> str | None:
    """The common word that ``word`` is a slip of, or None."""
    if len(word) < 6 or word in _real() or oldspelling._is_known(word) or _GLUED.search(word) or _FOREIGN.search(word):
        return None
    known, plain, near = oldspelling._words(), oldspelling._folded(word), {}
    for other, how in _changes(word):
        kind, level = known.get(other, ("", 0))
        if kind == "current" and other not in near:
            if oldspelling._folded(other) == plain:
                return None                                     # only an accent is missing: another rule says it
            near[other] = (level, how)
    if len({oldspelling._folded(w) for w in near}) != 1:
        return None
    right = max(near, key=lambda w: (near[w][0], w != oldspelling._folded(w)))
    level, how = near[right]
    if level < 1 or how == "another" or how == "changed" and (len(word) < 7 or level < 2):
        return None
    return None if oldspelling._has_relative(word) else right


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, around = [], None
    for m in _WORD.finditer(text):
        right = meant(m[0])
        if not right:
            continue
        if around is None:
            around = [(w[0], w.start()) for w in oldspelling._TOKEN.finditer(text)]
        at = next((i for i, (_, start) in enumerate(around) if start == m.start()), None)
        beside = [] if at is None else [w for w, _ in around[max(0, at - 5):at] + around[at + 1:at + 6]]
        if at is None or oldspelling.in_another_language(beside):
            continue
        out.append(("typo", *m.span(), f"'{m[0]}': no word is written so; '{right}' is one letter away", right))
    return out
