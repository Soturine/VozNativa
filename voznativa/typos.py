"""v0.95: slips of the fingers: "utliza", "tranporte", "orbigado", "precionado". Every one is a suggestion.

A word counts as a slip when no list has it, one single common word of today is one letter away, and it is not one of the real words that are that
close to another ("dérmica" and "térmica", "desalocada" and "deslocada"). Those come from counts (``scripts/experiments/v094_word_spread.py``): a real
word is in many pages of the Portuguese Wikipedia, or in several conversations of the forum; a slip is in few, beside a word that is in thousands.

No list has every word of every trade, so that is not enough: "chancelamento" and "enfretamento" look the same from here, and only the second is a slip.
The rule speaks when the word shows a sign of its own: the accent is on the wrong letter, two letters changed places, three letters come in a sequence
that Portuguese words do not have ("tnecido"), or the word one letter away is among the most common of all (``scripts/experiments/v095_typo_signs.py``).
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from . import oldspelling, spelling

_WORD = re.compile(r"(?<![\w./\\@#$%&=+_'’`<\]-])[a-zà-ü]{5,}(?![\w/\\@(_=+'’`>-]|\.\w|:\w)")
_LETTERS = "abcdefghijklmnopqrstuvwxyz"
# "Exibilo", "listalos": the pronoun lost its hyphen, and the word one letter away ("exibido") is another
_GLUED = re.compile(r"[aeiáêé]l[oa]s?$|[aeo]rse$|[aei]ndo(?:me|se|lhe)$")
# Spanish, English, Italian and French endings; and the last letters no word of Portuguese has
_FOREIGN = re.compile(r"(?:ci[oó]n|mient[oa]s?|iend[oa]|aciones|[aeiou]ble[s]?|tions?|ings?|ity|ness|ment|ould|ght|eux|ique|ette|zione|[bcdfgjkpqtvwxyh])$|[wk]|[^s]sh|th|ph|y|ñ|oo|ee|ck|uo|ue[bcdlnrstv]|ie[nrst][toa]")
_VOWELS = "aeiou"
# Not words, and the word meant is two letters away: the nearest one would be another ("implentar": "implementar", not "implantar")
_UNSURE = frozenset("quinato quinatos crístico crística crísticos crísticas minahs freiado freiada implentar implentado implentada implentados implentadas implentando simplicada simplicado desabiltada desabiltado reposicoes contectar contectado deserealização parametos paramentos caractér reuniã contúdo contúdos".split())
_OF_THE_NOUN = re.compile(r"[áéíóúâêô][a-z]{1,2}ic[ao]s?$|[áéíóúâêô]g?ic[ao]s?$")    # "dicotômica" is of "dicotomia"
_PORTUGAL_CC = re.compile("c(?=[çt]|ci)")                                                # "direccionar", "sintáctica": Portugal before 2009
_ACCENTED = re.compile("[áàâãéêíóôõú]")
_RIGHT_SO = re.compile("(?:ámos|uí|ó|rà|í[ao]s?)$")              # "chegámos", in Portugal; "eu contribuí"; "encontró", "filosofía", in Spanish
_BRAZIL_OR_PORTUGAL = re.compile("[éêóô]")                      # "econômico" and "económico" are both right
_SOUND_ALIKE = ({"s", "z", "x", "ç", "c"}, {"c", "k", "q"}, {"g", "j"}, {"m", "n"}, {"l", "u"})
_ROWS = ("qwertyuiop", "asdfghjklç", "zxcvbnm")


_PREFIX = re.compile(r"(?:re|des|in|im|ir|pré|pre|pós|sub|super|inter|multi|auto|anti|trans|extra|ultra|semi|bio|micro|macro|hiper|neo|pseudo|foto|tele|eletro|geo|hidro|sobre|contra|entre|mal|bem|co)")
_BEGINNING = re.compile("(?:anti|auto|contra|micro|mini|multi|tele|inter|pré|pós|pró|recém|além)")
_FUTURE = re.compile(r"(?:rá|rás|rão|rei|remos|ria|riam|ríamos)$")


def _built(word: str) -> bool:
    """A word the lists lack and the language builds: "reaplicar", "corrigirá", "testavelmente"."""
    prefix = _PREFIX.match(word)
    rest = word[prefix.end():] if prefix else ""
    if len(rest) > 3 and (oldspelling.is_current(rest) or rest[:2] in ("rr", "ss") and oldspelling.is_current(rest[1:])):
        return True
    made = re.match(r"(.{4,}?)iz(?:ar?|ad[oa]s?|ando|ou|am|aram|em?|ação|ações|ador[ae]?s?|o)$", word)
    if made and any(made[1] + end in _by_plain() for end in ("io", "ia", "o", "a", "e", "al", "ico", "ismo")):
        return True                                             # "solidariza", of "solidário"
    if re.search(r"(?:ic|id|iv|os|ad)amente$", word) and word[:-5] in _by_plain():
        return True                                             # "cinicamente", of "cínica"
    if word[0] == "a" and re.search(r"(?:ic[oa]s?|al|ais|ad[oa]s?|idade|ista|mente)$", word) and oldspelling.is_current(word[1:]) and len(word) > 7:
        return True                                             # "atemporal", "apolitizada", "atipicidade"
    future = _FUTURE.search(word)
    return bool(future and oldspelling.is_current(word[:future.start()] + "r") or word.endswith("mente") and oldspelling.is_current(word[:-5]))


@lru_cache(maxsize=1)
def _real() -> frozenset:
    return frozenset(json.loads((Path(__file__).resolve().parent / "data" / "real_words_pt_br.json").read_text(encoding="utf-8"))["words"].split())


@lru_cache(maxsize=1)
def _signs() -> tuple[frozenset, frozenset]:
    data = json.loads((Path(__file__).resolve().parent / "data" / "typo_signs_pt_br.json").read_text(encoding="utf-8"))
    return frozenset(data["sequences"].split()), frozenset(oldspelling._folded(w).replace("ç", "c") for w in data["common"].split())


def _threes(word: str) -> set[str]:
    around = f"^{word}$"
    return {around[i:i + 3] for i in range(len(around) - 2)}


def _shows_it(bare: str, other: str, how: str) -> bool:
    """Whether the word itself says it is a slip. The first letter is seldom the wrong one: "oposicional" is not "posicional"."""
    sequences, common = _signs()
    return bare[0] == other[0] and (how == "swapped" or how != "changed" and other in common or bool(_threes(bare) - _threes(other) - sequences))


def _put_together(word: str) -> bool:
    """"Antigás", "préuso": a beginning that is written on its own accent, and a word."""
    beginning = _BEGINNING.match(word)
    return bool(beginning) and len(word) - beginning.end() > 2 and oldspelling.is_current(word[beginning.end():])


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
    if len(apart) != 1:
        return "swapped"                                        # or the accent alone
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


def _of_brazil(right: str) -> str:
    """"Autonôma" is "autônoma" here; the lists have "autónoma", of Portugal, too."""
    other = right.replace("ó", "ô").replace("é", "ê") if re.search("[óé][mn]", right) else right
    return other if other in _plain_twins(right) else right


def _misplaced(word: str) -> str | None:
    """"Dinámico", "algorítmo", "fácilmente": the letters are right, and the accent is on another one, or is one too many."""
    bare = oldspelling._folded(word).replace("ç", "c")
    twins = [(w, level) for w, level in _by_plain().get(bare, ()) if len(w) == len(word)]
    if word.endswith("râ") and oldspelling.is_current(word[:-1]):
        return word[:-1] + "á"                                  # "tornarâ"
    if not twins or _RIGHT_SO.search(word) or _put_together(word) or word.endswith(("rá", "rás", "rão")) and oldspelling.is_current(re.sub("(?:á|ás|ão)$", "", word)) or oldspelling.is_current(word) or word in spelling._MISSPELT or word in _real() or word in _UNSURE:
        return None
    right, level = max(twins, key=lambda t: (t[1], bool(re.search("[êô]", t[0]))))
    right = _of_brazil(right)
    same = _BRAZIL_OR_PORTUGAL.sub("e", word) == _BRAZIL_OR_PORTUGAL.sub("e", right)
    if re.search("[êô]", word) and not word.endswith("ôr") and not _ACCENTED.search(right):
        return None                                             # "espôsa", "contrôle": right before 1971, and quoted so
    return right if level > 0 and not same and all(x == y for x, y in zip(oldspelling._folded(word), oldspelling._folded(right))) and word.count("ç") == right.count("ç") else None


@lru_cache(maxsize=65536)
def meant(word: str) -> str | None:
    """The common word that ``word`` is a slip of, or None."""
    if 6 <= len(word) <= 30 and _ACCENTED.search(word):
        right = _misplaced(word)
        if right:
            return right
    if not 6 <= len(word) <= 30 or word in spelling._MISSPELT or word in _real() or word in _UNSURE or oldspelling._is_known(word) or _GLUED.search(word) or _FOREIGN.search(word) or _built(word) or _put_together(word):
        return None
    plain, near = oldspelling._folded(word), {}
    bare = plain.replace("ç", "c")
    for other in sorted(_by_plain().keys() & _one_away(bare) - {bare}):
        for right, level in _by_plain()[other]:
            near[right] = (level, _how(bare, other))
    if not near or word.startswith("prae"):
        return None                                             # "praeceptor", in Latin
    said = {w: how for w, how in near.items() if w[-1] == word[-1]} if word[-1] in "áéíóúâêô" else {}
    near = said or near                                         # "recberá": "receberá", and not "recebera"
    top = max(level for level, _ in near.values())
    best = [w for w in near if near[w][0] == top]
    if len({oldspelling._folded(w) for w in best}) != 1 or any(level > 0 and level >= top - 1 and oldspelling._folded(w) != oldspelling._folded(best[0]) for w, (level, _) in near.items()):
        return None                                             # "ciculo": "ciclo" or "círculo"
    right = max(best, key=lambda w: w != oldspelling._folded(w))
    level, how = near[right]
    if len(word) > 9 and len(near) == 1 and how in ("missing", "extra", "swapped"):
        level = max(level, 1)                                   # "resulmidamente"
    if len(word) > 8 and how == "changed" and level == 1:
        level = 2                                               # "comentátio"
    if level < 1 or how == "another" or how == "changed" and (len(word) < 7 or level < 2 or sum(x != y for x, y in zip(word, right)) != 1):
        return None                                             # a letter changed and an accent too is another word: "lincado", "lançado"
    if oldspelling._has_relative(word) or _OF_THE_NOUN.search(word) and right.rstrip("s").endswith("ia") or _PORTUGAL_CC.sub("", word) == right or right in ("i" + word, "a" + word) and len(word) > 9:
        return None                                             # "mutabilidade", "provisionamento": without the prefix it is a word too
    if not _shows_it(bare, oldspelling._folded(right).replace("ç", "c"), how) and not _glued(word):
        return None                                             # "patência", "chancelamento", "otológicos": it may well be a word
    return _of_brazil(spelling._accented().get(right) or right)          # "distibuido": "distribuído"


def _glued(word: str) -> str | None:
    """"Ocontrário", "aimagem": the article lost its space."""
    from .nounsgender import _gender
    if word[-1] == "à" and oldspelling.is_current(word[:-1]):
        return word[:-1] + " à"                                 # "relacionadasà"
    rest = word[1:]
    if re.match("com[^bmp]", word) and len(word) > 9 and oldspelling.is_current(word[3:]):
        return "com " + word[3:]                                # "comevolução"
    if word[0] not in "ao" or len(rest) < 5 or rest.endswith(("ização", "izações")) or not oldspelling.is_current(rest):
        return None
    hers = _gender(rest)
    if hers is None:
        hers = True if rest.endswith(("a", "ção", "são", "dade", "gem")) else False if rest.endswith(("o", "or", "ema")) and not rest.endswith("ão") else None
    return f"{word[0]} {rest}" if hers is not None and hers == (word[0] == "a") else None


def _a_piece(text: str, at: int, word: str) -> bool:
    """"R ealiza", "fonoaud iológico": what a PDF broke in two."""
    before = re.search(r"([^\W\d_]+)\s$", text[max(0, at - 30):at])
    return bool(before) and (len(before[1]) == 1 and before[1].lower() not in "aeoéàó" or oldspelling.is_current((before[1] + word).lower()) or oldspelling._folded(meant(word) or "").endswith(oldspelling._folded(word)) and before[1].islower() and len(before[1]) > 3 and not oldspelling._is_known(before[1]))


def holds(text: str, a: int, b: int, whole: int) -> bool:
    """In a text of ``whole`` letters or more, whether the word at ``a`` is a slip and not a term of its author: a slip is not made twice in the same way."""
    word = text[a:b]
    return len(text) < whole or oldspelling._folded(word) == oldspelling._folded(meant(word) or "") or len(re.findall(rf"(?<!\w){re.escape(word)}(?!\w)", text)) == 1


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
        if _a_piece(text, m.start(), m[0]) or re.match(r"\s+l[oa]s?(?![\w-])", text[m.end():]) and m[0][-1] in "áéêíô":
            continue
        apart = _glued(m[0])
        out.append(("typo", *m.span(), f"'{m[0]}': no word is written so; " + (f"'{apart}' lacks its space" if apart else f"'{right}' is one letter away"), apart or right))
    return out
