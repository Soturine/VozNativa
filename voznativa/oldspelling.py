"""Old spelling by evidence (v0.40): which forms were in use in old books, and which are the same word as a form of today.

The two lists are counted from published text (``scripts/experiments/v040_period_words.py``), never written by hand, and hold word
forms only. Nothing here corrects a text: ``respelled`` tells ``compare`` that two spellings are one word, and ``period_spelling``
tells the agent which words of an old text nobody seems to have written that way.
"""
from __future__ import annotations

import difflib
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

_TOKEN = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
_VOWELS = "aeiouáéíóúâêôãõ"
_LETTERS = "abcdefghijklmnopqrstuvwxyzáàâãéêíóôõúç"
# the past of today is "-ram"; "-rão" was both that past and the future, so changing one into the other may change the time
_PAST_OR_FUTURE = re.compile(r"[aei]r(?:ão|aõ)$")
_ENDING = re.compile(r"(?:[aeo]?s|[aeoiu]|[ae]?m|[aei]?r|vam?|ram?|rão|rem|ndo|d[ao]s?|ou|ei|mos|te|sse|ssem|iam?|ão|aõ|ões|l|[ae]is)?$")
_BASIS = ("word counts of 313 old books in Portuguese (most of them of the 19th century, more from Portugal than from Brazil) and of today's "
          "prose; a rare word, a name or another language may be missing, so 'not_found' is a suspicion to check, "
          "never an error; the counts say nothing about 'unlisted' words, and most of them are right")


@lru_cache(maxsize=1)
def _words() -> dict[str, tuple[str, int]]:
    """Word -> (``period``, ``rare`` or ``current``; how common, from 0 to 3)."""
    data = json.loads((Path(__file__).resolve().parent / "data" / "period_words_pt_br.json").read_text(encoding="utf-8"))
    return {w: (name, n) for name in ("period", "rare", "current") for n in range(4) for w in data[f"{name}{n}"].split()}


# order matters: a silent consonant is dropped after the digraphs, and vowels are the last
_CONSONANTS = tuple((re.compile(p), r) for p, r in (
    (r"['’\-]", ""), (r"ph", "f"), (r"th", "t"), (r"rh", "r"), (r"[cp](?=[tç]|c[ei])", ""), (r"([bcdfglmnpt])\1", r"\1")))
_SOUNDS = tuple((re.compile(p), r) for p, r in (
    (r"y", "i"), (r"coe", "que"), (r"ch", "k"), (r"qu(?=[eiao])", "k"), (r"gu(?=[ei])", "g"),
    (r"s?ç", "s"), (r"[sx]?c(?=[ei])", "s"), (r"c", "k"), (r"h", ""), (r"g(?=[ei])|j", "j"), (r"(?<=[aeiou])x(?=[^aeiou])", "s"),
    (r"[kp](?=[ts])", ""), (r"[mg](?=n)", ""), (r"b(?=d)", ""), (r"[sz]", "s"), (r"w", "v"), (r"(?:ao|am|om)$", "am"), (r"n$", "m"),
    (r"m(?=[^aeioum])", "n"), (r"eia", "ea"), (r"o[ui]", "o"), (r"(?:aens|aes)$", "ais"), (r"(?:oens|oes)$", "ois"), (r"e", "i"), (r"o", "u"),
    (r"(.)\1+", r"\1")))


def _folded(word: str) -> str:
    from .text import fold
    return fold(word.lower().replace("ç", "\0")).replace("\0", "ç")


def is_current(word: str) -> bool:
    """Whether today's prose has the word."""
    return _words().get(word.lower(), ("",))[0] == "current"


def was_written_so(word: str) -> bool:
    """Whether the word, as it is, was the usual one in the old books ("historia", "policia")."""
    return _words().get(word.lower(), ("",))[0] == "period"


@lru_cache(maxsize=65536)
def _bare(word: str) -> str:
    """Without accents, etymological digraphs, silent and doubled consonants: 'acção' and 'ação', 'Theodora' and 'Teodora'."""
    w = _folded(word)
    for pattern, new in _CONSONANTS:
        w = pattern.sub(new, w)
    return w


@lru_cache(maxsize=65536)
def key(word: str) -> str:
    """One key for the spellings a word has had: 'machina' and 'máquina', 'animaes' and 'animais', 'n'uma' and 'numa'."""
    w = _bare(word)
    for pattern, new in _SOUNDS:
        w = pattern.sub(new, w)
    return w


def same_word(old: str, new: str) -> bool:
    """Whether ``new`` is the word ``old`` in a later spelling. A word still in use ("cem", "esta") is the same one only when its
    consonants are all that changed ("acção", "ação"): by the sound alone "cem" would be "sem", and by the accent "esta" would be "está"."""
    if old.lower() == new.lower() or key(old) != key(new):
        return False
    if _PAST_OR_FUTURE.search(old.lower()) and new.lower().endswith("ram"):
        return False
    if _words().get(old.lower(), ("",))[0] != "current":
        return True
    return _bare(old) == _bare(new) and _folded(old) != _folded(new)


# v0.33 T3: spelling older than the reforms. In such text "haver" is often to get or to have ("tudo o que houveram na viagem") and
# nothing in the sentence settles it. Lower case only: names keep old spellings. One form near the verb is enough.
_V, _L = "aeiouáéíóúâêôãõ", "[a-zà-ú]"
_OLD_SPELLING = re.compile(
    rf"(?<![^\W\d_])[^\W\d_]*[ſũẽĩ]|(?<![^\W_])(?:hum(?:as?|s)?|huns|hia|hiam|hir|he|ahi|alli|hontem|cousas?|dous|emfim|comtudo|egrejas?|"
    rf"paes?|mãi|mui|foy|muyt[oa]s?|reys?|reyn[oa]s?|porêm|quasi|réos?|ceos?|tractad[oa]s?|sah[ie]{_L}*|cahi{_L}*|(?:puz|quiz)[eé][rs]{_L}*|"
    rf"(?:for|er|tinh|havi|vinh|fizer|podi|dizi)ão|{_L}{{2,}}avão|{_L}{{2,}}aes|{_L}{{2,}}oens|"
    rf"(?:{_L}*[{_V}](?!mm[eu]nt)(?:cc(?![eêiíãõ])|bb|dd|ff|gg|ll|mm|nn|pp|tt)[lr]?[{_V}]{_L}*?|{_L}*(?:th|ph)[lr]?[{_V}y]{_L}*?|"
    rf"{_L}*mpt{_L}*?|(?:{_L}*[eio])?script{_L}*?|sc(?:ien|en){_L}*?)"
    rf"(?:(?<=[{_V}])s?|[aeo]s?|[aei]r|[aeiou]m|ão|ões|al|aes|ou|[ei]u))(?![^\W_])")
_NOT_OLD = frozenset("connosco commerce collage pizza villa ville cappella allegro opera staff office offline buffet all software hippie hobbies "
                     "the then there these those other another others brother mother father they them that this with thesis theme three "
                     "thriller through throne rappers rapper blogger grille belle nouvelle elle offshore account accounts "
                     "smartphone smartphones iphone iphones phone phones reggae commodities".split())
_OLD_NEAR = 1500                                                                # characters on each side of the verb


def _old_spelling_near(text: str, at: int) -> str | None:
    """A spelling older than the reforms close to ``at``, or None. Close, so that one old quotation does not mark a whole thesis."""
    start, end = text.rfind(" ", 0, max(0, at - _OLD_NEAR)) + 1, text.find(" ", at + _OLD_NEAR)
    return next((m.group(0) for m in _OLD_SPELLING.finditer(text[start:end if end > 0 else len(text)])
                 if m.group(0) not in _NOT_OLD), None)


def old_book_near(text: str, at: int) -> bool:
    """v0.89: the same, by the words the old books really have: "jsfiddle", "delphi" and "middleware" only look like them."""
    start, end = text.rfind(" ", 0, max(0, at - _OLD_NEAR)) + 1, text.find(" ", at + _OLD_NEAR)
    return any(m.group(0) not in _NOT_OLD and _words().get(m.group(0), ("",))[0] == "period" for m in _OLD_SPELLING.finditer(text[start:end if end > 0 else len(text)]))


def has_old_spelling(text: str) -> bool:
    """Whether a lower-case word of ``text`` is an old spelling by its form ("pharmacia", "hontem") and by the count. A text of today
    typed without accents ("voce tambem") is not old: accents alone say nothing."""
    return any(w.group(0) not in _NOT_OLD and w.group(0) not in ("hum", "he") and _words().get(w.group(0), ("",))[0] == "period"
               for w in _OLD_SPELLING.finditer(text))


def _neighbours(word: str):
    for i in range(len(word) + 1):
        a, b = word[:i], word[i:]
        if b:
            yield a + b[1:]
        if len(b) > 1:
            yield a + b[1] + b[0] + b[2:]
        for c in _LETTERS:
            if b:
                yield a + c + b[1:]
            yield a + c + b


def _inflection(a: str, b: str) -> bool:
    """Whether two words differ only in the ending of a noun or a verb: a rare form of a known word, not a slip."""
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return n >= 3 and n >= len(a) - 3 and bool(_ENDING.fullmatch(a[n:]) and _ENDING.fullmatch(b[n:]))


def _near(word: str) -> list[str]:
    """Common words one letter away from a word nobody seems to have written, the most common first."""
    known, found = _words(), {}
    for x in _neighbours(word):
        level = known.get(x, ("", 0))[1]
        if level > (len(word) < 6) and x != word and _folded(x) != _folded(word) and not _inflection(word, x) and (level > 1 or key(x) != key(word)):
            found[x] = level
    return sorted(found, key=lambda x: (-found[x], x))


@lru_cache(maxsize=1)
def _unaccented() -> frozenset:
    """``_folded`` of every word, the accented ones in one go: a fifth of the time."""
    accented = "\n".join(w for w in _words() if not w.isascii()).lower().replace("ç", "\0")
    plain = re.sub("[\u0300-\u036f]+", "", unicodedata.normalize("NFKD", accented)).replace("\0", "ç")
    return frozenset(filter(str.isascii, _words())).union(plain.split("\n"))


def _is_known(word: str) -> bool:
    """Whether the counts have the word, as it is, with other accents, or in the letters of before the 19th century ("palauras", "ſeruo"),
    which they barely cover."""
    if word in _words() or _folded(word) in _unaccented() or re.search("[ſẽĩũỹʼ]", word):
        return True
    known = _words()
    return any(w in known for w in (re.sub("aõ$", "ão", word), re.sub(f"u(?=r?[{_VOWELS}])", "v", word), re.sub(f"^v(?=[^{_VOWELS}])", "u", word),
                                    re.sub("(?<=[aeiou])i(?=[aeou])", "j", word)))


def period_spelling(text: str) -> dict:
    """For an old text: ``in_use``, the old spellings of it that books of the time have; ``not_found``, words that neither they nor
    today's prose have, one letter away from a common one; ``unlisted``, words the counts do not have and nothing can be said about."""
    known, in_use, not_found, unlisted = _words(), [], [], []
    for m in re.finditer(r"(?<![’'\-\w])[^\W\d_]+(?![’'\-\w])", text):
        w = m.group(0)
        if not w.islower() or w in in_use or w in unlisted or any(w == s["word"] for s in not_found):
            continue
        if known.get(w, known.get(re.sub("aõ$", "ão", w), ("",)))[0] == "period":
            in_use.append(w)
        elif len(w) >= 4 and not _is_known(w):
            if near := _near(w):
                not_found.append({"word": w, "near": near[:3]})
            else:
                unlisted.append(w)
    return {"not_found": not_found, "unlisted": unlisted, "in_use": in_use, "basis": _BASIS}


def respelled(original: str, candidate: str, keep: list[tuple[int, int]] = ()) -> tuple[str, list[tuple[str, str]], list[tuple[int, int, int]]]:
    """``original`` with the words the candidate only spells in a newer way spelled as there; the pairs; and the pieces
    ``(start in the result, start in the original, length in the original)`` that lead an offset back. ``keep``: spans never touched."""
    a, b = list(_TOKEN.finditer(original)), list(_TOKEN.finditer(candidate))
    aw, bw = [m.group(0) for m in a], [m.group(0) for m in b]
    new: dict[int, str] = {}
    left_a: list[int] = []
    left_b: list[int] = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, aw, bw, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        free = list(range(k, m))
        for x in range(i, j):
            y = next((y for y in free if same_word(aw[x], bw[y])), None)
            if y is None:
                left_a.append(x)
            else:
                new[x] = bw[y]
                free.remove(y)
        left_b += free
    by_key: dict[str, list[int]] = {}
    for y in left_b:
        by_key.setdefault(key(bw[y]), []).append(y)
    for x in left_a:                                                    # a word that also moved
        y = next((y for y in by_key.get(key(aw[x]), ()) if same_word(aw[x], bw[y])), None)
        if y is not None:
            new[x] = bw[y]
            by_key[key(aw[x])].remove(y)
    pieces = [(*a[x].span(), new[x]) for x in sorted(new)]
    return _with(original, pieces, keep)


def _with(original: str, pieces: list[tuple[int, int, str]], keep) -> tuple[str, list[tuple[str, str]], list[tuple[int, int, int]]]:
    """``original`` with each piece ``(start, end, new text)`` in its place, the pairs, and the way back."""
    out, at, size, back, pairs = [], 0, 0, [], []
    for start, end, new in pieces:
        if any(s < end and start < e for s, e in keep):
            continue
        out += [original[at:start], new]
        size += start - at
        back.append((size, start, end - start))
        size += len(new)
        at = end
        pairs.append((original[start:end], new))
    return "".join(out) + original[at:], pairs, back


# words that nobody doubles on purpose ("muito muito", "não não" and "que que" of speech are not here)
_NEVER_DOUBLED = frozenset("a o as os de da do das dos em na no nas nos ao aos à às e um uma com por para pelo pela pelos pelas".split())


# "os caso", "as causa": after one of these a noun without its "s" is a slip, and nothing else reads that way
_PLURAL_BEFORE = frozenset("os as dos das nos nas aos às pelos pelas uns umas esses essas estes estas seus suas alguns algumas muitos muitas".split())
_PLAIN = str.maketrans("áàâãéêíóôõúüç", "aaaaeeiooouuc")
# words of a sentence in English, Spanish, French or Italian that Portuguese does not have
_NOT_PORTUGUESE = frozenset("the of to is are was were and for with from will this that which their they have has not el los las del y una muy pero es son "
                            "le les des du est et dans pour avec une il di della che gli sono".split())


@lru_cache(maxsize=1)
def _by_beginning() -> dict[str, list[tuple[str, str]]]:
    """The known words by their first four letters, without accents and cedillas and as they are."""
    out: dict[str, list[tuple[str, str]]] = {}
    for w in _words():
        plain = w.translate(_PLAIN)
        out.setdefault(plain[:4], []).append((plain, w))
    return out


def _has_relative(word: str) -> bool:
    """Whether a known word is ``word`` without accents and cedillas, or has its stem and another ending of a noun or a verb."""
    folded = _folded(word).replace("ç", "c")
    stems = {folded[:n] for n in range(max(4, len(word) - 5), len(word) + 1) if _ENDING.fullmatch(word[n:])}
    return any(plain == folded or any(plain.startswith(stem) and _ENDING.fullmatch(w[len(stem):]) for stem in stems)     # "opcao" is "opção"
               for plain, w in _by_beginning().get(folded[:4], ()))


@lru_cache(maxsize=65536)
def slip_of(word: str) -> str | None:
    """The word of today that ``word`` is with two letters side by side swapped ("infomrou"), when nobody seems to have written
    ``word`` or another form of it ("acusasse" is of "acusar", not a slip of "causasse"); None if a second word is one letter away.

    A letter missing, added or changed is not enough: the counts lack many real words, and "remição" would be "remoção"."""
    if len(word) < 5 or not word.islower():
        return None
    known = _words()
    if not any(known.get(word[:i] + word[i + 1] + word[i] + word[i + 2:], ("",))[0] == "current" for i in range(len(word) - 1)):
        return None
    near = {x for x in _neighbours(word) if known.get(x, ("",))[0] == "current"}
    return near.pop() if len(near) == 1 and not _is_known(word) and not _has_relative(word) else None


def _in_another_language(around: list[str]) -> bool:
    """Whether the words beside one are of a sentence that is not in Portuguese: one of its small words, or half of them unknown."""
    lower = [w for w in around if w.islower()]
    return any(w in _NOT_PORTUGUESE for w in lower) or 2 * sum(len(w) > 3 and not _is_known(w) for w in lower) >= max(len(lower), 3)


in_another_language = _in_another_language


def mended(original: str, candidate: str, keep=lambda: ()) -> tuple[str, list[tuple[str, str]], list[tuple[int, int, int]]]:
    """Like ``respelled``, for a text of today: the slips the candidate put right, and no other change. A slip is a small word written
    twice in a row, a noun without the "s" its article asks for ("as causa"), a common misspelling ("oje"), or a word that does not exist, with two letters swapped, and the candidate has them in order (``slip_of``).
    ``keep`` gives the spans never touched, and is only asked when there is a slip."""
    a, b = list(_TOKEN.finditer(original)), list(_TOKEN.finditer(candidate))
    aw, bw = [m.group(0) for m in a], [m.group(0) for m in b]
    from .spelling import _MISSPELT
    pieces = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, aw, bw, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        free = list(range(k, m))
        for x in range(i, j):
            plural = x > 0 and aw[x - 1].lower() in _PLURAL_BEFORE and original[a[x - 1].end():a[x].start()] == " " and aw[x].islower()
            y = next((y for y in free if bw[y].lower() == _MISSPELT.get(aw[x].lower()) or bw[y] == slip_of(aw[x]) and not _in_another_language(aw[max(0, x - 4):x] + aw[x + 1:x + 5]) or plural and bw[y] == aw[x] + "s" and y and bw[y - 1] == aw[x - 1]), None)
            if y is not None:
                pieces.append((*a[x].span(), bw[y]))
                free.remove(y)
                continue
            for first, second in ((x - 1, x), (x, x + 1)):
                if 0 <= first and second < len(a) and aw[first].lower() == aw[second] and aw[second] in _NEVER_DOUBLED \
                        and re.fullmatch(r"[ \t]+", original[a[first].end():a[second].start()]):
                    pieces.append((a[first].start(), a[second].end(), aw[first]))
                    break
    return _with(original, sorted(set(pieces)), keep()) if pieces else (original, [], [])
