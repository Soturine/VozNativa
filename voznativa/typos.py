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

from . import oldspelling, spelling

_WORD = re.compile(r"(?<![\w./\\@#$%&=_'’`<-])[a-zà-ü]{5,}(?![\w/\\@(_='’`>-]|\.\w|:\w)")
_LETTERS = "abcdefghijklmnopqrstuvwxyz"
# "Exibilo", "listalos": the pronoun lost its hyphen, and the word one letter away ("exibido") is another
_GLUED = re.compile(r"[aeiáêé]l[oa]s?$|[aeo]rse$|[aei]ndo(?:me|se|lhe)$")
# Spanish, English, Italian and French endings; and the last letters no word of Portuguese has
_FOREIGN = re.compile(r"(?:ci[oó]n|mient[oa]s?|iend[oa]|aciones|[aeiou]ble[s]?|tions?|ings?|ity|ness|ment|ould|ght|eux|ique|ette|zione|[bcdfgjkpqtvwxyh])$|[wk]|[^s]sh|th|ph|y|ñ|oo|ee|ck|uo|ue[bcdlnrstv]|ie[nrst][toa]")
_VOWELS = "aeiou"
_SOUND_ALIKE = ({"s", "z", "x", "ç", "c"}, {"c", "k", "q"}, {"g", "j"}, {"m", "n"}, {"l", "u"})
_ROWS = ("qwertyuiop", "asdfghjklç", "zxcvbnm")


_PREFIX = re.compile(r"(?:re|des|in|im|ir|pré|pre|pós|sub|super|inter|multi|auto|anti|trans|extra|ultra|semi|bio|micro|macro|hiper|neo|pseudo|foto|tele|eletro|geo|hidro|sobre|contra|entre|mal|bem|co)")
_FUTURE = re.compile(r"(?:rá|rás|rão|rei|remos|ria|riam|ríamos)$")


def _built(word: str) -> bool:
    """A word the lists lack and the language builds: "reaplicar", "corrigirá", "testavelmente"."""
    prefix = _PREFIX.match(word)
    rest = word[prefix.end():] if prefix else ""
    if len(rest) > 3 and (oldspelling.is_current(rest) or rest[:2] in ("rr", "ss") and oldspelling.is_current(rest[1:])):
        return True
    future = _FUTURE.search(word)
    return bool(future and oldspelling.is_current(word[:future.start()] + "r") or word.endswith("mente") and oldspelling.is_current(word[:-5]))


@lru_cache(maxsize=1)
def _real() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parent / "data" / "real_words_pt_br.json").read_text(encoding="utf-8"))["words"].split())


def _side_by_side(a: str, b: str) -> bool:
    """Keys beside each other in a row of the keyboard."""
    return any(a in row and b in row and abs(row.index(a) - row.index(b)) == 1 for row in _ROWS)


def _one_away(word: str) -> set[str]:
    """Each string one slip away from ``word``."""
    cuts = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    return {a + b[1:] for a, b in cuts if b} | {a + b[1] + b[0] + b[2:] for a, b in cuts if len(b) > 1} | {a + c + rest for a, b in cuts for c in _LETTERS for rest in (b, b[1:])}


def _how(word: str, other: str) -> str:
    """What the slip was."""
    if len(other) != len(word):
        return "missing" if len(other) > len(word) else "extra"
    apart = [(x, y) for x, y in zip(word, other) if x != y]
    if len(apart) == 2:
        return "swapped"
    x, y = apart[0]
    alike = x in _VOWELS and y in _VOWELS or any(x in g and y in g for g in _SOUND_ALIKE) or _side_by_side(x, y)
    return "changed" if alike else "another"


@lru_cache(maxsize=1)
def _by_plain() -> dict[str, list[tuple[str, int]]]:
    """Each word of today without accents and cedillas -> the words it can be, and how common they are."""
    out: dict[str, list[tuple[str, int]]] = {}
    for word, (kind, level) in oldspelling._words().items():
        if kind == "current" and len(word) > 4:
            out.setdefault(word.translate(oldspelling._PLAIN), []).append((word, level))
    return out


def _plain_twins(word: str) -> list[str]:
    return [w for w, _ in _by_plain().get(word.translate(oldspelling._PLAIN), ())]


@lru_cache(maxsize=65536)
def meant(word: str) -> str | None:
    """The common word that ``word`` is a slip of, or None."""
    if not 6 <= len(word) <= 30 or word in spelling._MISSPELT or word in _real() or oldspelling._is_known(word) or _GLUED.search(word) or _FOREIGN.search(word) or _built(word):
        return None
    plain, near = oldspelling._folded(word), {}
    bare = plain.replace("ç", "c")
    for other in sorted(_by_plain().keys() & _one_away(bare) - {bare}):
        for right, level in _by_plain()[other]:
            near[right] = (level, _how(bare, other))
    if any(oldspelling._folded(w).replace("ç", "c") == plain.replace("ç", "c") for w in _plain_twins(word)):
        return None                                             # only an accent is missing: another rule says it
    if not near:
        return None
    top = max(level for level, _ in near.values())
    best = [w for w in near if near[w][0] == top]
    if len({oldspelling._folded(w) for w in best}) != 1 or any(level > 0 and level >= top - 1 and oldspelling._folded(w) != oldspelling._folded(best[0]) for w, (level, _) in near.items()):
        return None                                             # "ciculo": "ciclo" or "círculo"
    right = max(best, key=lambda w: w != oldspelling._folded(w))
    level, how = near[right]
    if level < 1 or how == "another" or how == "changed" and (len(word) < 7 or level < 2 or sum(x != y for x, y in zip(word, right)) != 1):
        return None                                             # a letter changed and an accent too is another word: "lincado", "lançado"
    if oldspelling._has_relative(word):
        return None
    return spelling._accented().get(right) or right                      # "distibuido": "distribuído"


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
