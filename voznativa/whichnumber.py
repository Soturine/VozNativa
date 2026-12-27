"""v0.61: a number of the source put in the place of another: "um rapaz de 2 anos", when he is 21 and the 2 belongs to something else.

Every value is in the source, so nothing was invented; what is wrong is what the number counts. Each number of the text is laid beside
each number of the source of its kind (money, percentage, year, the day in "ontem (1)", plain), by the words around both, the near ones worth more. The alert is
for a number whose words are those of another value, and is always a question.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import NamedTuple

from .ledger import content_stems
from .text import sentences

_NUMBER = re.compile(r"(?<![\w.,/:°ºª#@-])(?P<money>(?:R|US|A)?\$\s?|€\s?|£\s?)?(?P<value>\d+(?:\.\d{3})*(?:,\d+)?|\d+\.\d+)(?P<percent>\s?%| por cento)?(?![\d/:°ºª]|[.,]\d|[A-Za-zÀ-ú-])")
_YEAR = re.compile(r"^(?:1[5-9]|20)\d\d$")
APART, BESIDE = 1.4, 2.2                                       # how many times better the words of another number have to fit; more when both are in one sentence
OTHER_SIDE = .4                                                # what a word is worth that stood on the other side of the number
_WORD = re.compile(r"[^\W\d_][\w'’-]*")
_ORDER = re.compile(r"^\s*(?:[-*•]\s*)?$")


_SPELLED = {w: str(n) for n, ws in enumerate(("zero", "um uma", "dois duas", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze")) for w in ws.split()}
_ONE = rf"(?:\d{{1,2}}|{'|'.join(_SPELLED)})"
_PAIR = re.compile(rf"(?<![\w.,/$])({_ONE})(?:\s?[x×–-]\s?|\s+(?:[a-zà-ú]+\s+)?a\s+)({_ONE})(?![\w%/]|[.,]\d)", re.I)
_SCORE = re.compile(r"(?<![\w.,/$-])(\d{1,2})(?:\s?[x×]\s?|\s+a\s+)(\d{1,2})(?=\s*(?:$|[.,;:)!?”\"]|\s(?:no|na|nos|nas|em|sobre|contra|para|e|com|diante)\b))")
_A_RANGE = re.compile(r"\b(?:de|entre|dos|das|desde|página|páginas|artigos|itens)\s+$", re.I)


class _Number(NamedTuple):
    start: int
    end: int
    value: str
    kind: str
    near: dict[str, float]                                      # the word, and how near: less than zero before the number
    counted: str                                                # what comes right after it: "anos", "mortes"
    sentence: int


def _value(text: str) -> str:
    text = re.sub(r"\.(?=\d{3}(?:\D|$))", "", text).replace(",", ".")
    return text.rstrip("0").rstrip(".") if "." in text else text.lstrip("0") or "0"


def _counted(after: str) -> str:
    m = re.match(r"\s+(?:(?:mil|milhões|milhão|bilhões|bilhão|trilhões|trilhão|nov[oa]s|outr[oa]s)\s+)*(?:de\s+)?([^\W\d_][\w-]*)", after)
    return (content_stems(m[1]) or [""])[0] if m else ""


def _close(one: str, other: str) -> bool:
    """30.53 and 30.5: one of them is the other, rounded."""
    a, b = sorted((one, other), key=len)
    return abs(float(a) - float(b)) <= .5 * 10 ** -len(a.partition(".")[2]) and "." in b


def _numbers(text: str) -> tuple[list[_Number], list[str]]:
    out, all_ = [], list(sentences(text))
    for n, s in enumerate(all_):
        words = [(m.start(), content_stems(m[0])) for m in _WORD.finditer(s.text)]
        words = [(at, stems[0]) for at, stems in words if stems]
        for m in _NUMBER.finditer(s.text):
            if _ORDER.match(s.text[:m.start()]) and re.match(r"[.)]\s", s.text[m.end():]):
                continue                                        # "1. " of a list
            before, after = [w for at, w in words if at < m.start()][::-1][:8], [w for at, w in words if at >= m.end("value")][:8]
            near: dict[str, float] = {}
            for way, side in ((-1, before), (1, after)):
                for d, w in enumerate(side):
                    near[w] = max(near.get(w, 0), way / (1 + d / 3), key=abs)
            kind = "money" if m["money"] else "percent" if m["percent"] else "year" if _YEAR.match(m["value"]) else "day" if s.text[m.start() - 1:m.start()] == "(" and s.text[m.end():m.end() + 1] == ")" else "plain"
            out.append(_Number(s.start + m.start(), s.start + m.end(), _value(m["value"]), kind, near, _counted(s.text[m.end():]), n))
    return out, [s.text for s in all_]


def misplaced(source: str, candidate: str) -> list[dict]:
    src, src_sentences = _numbers(source)
    out, out_sentences = _numbers(candidate)
    if not src or not out:
        return []
    often = Counter(w for s in src_sentences for w in set(content_stems(s)))
    worth = lambda w: math.log(1 + len(src_sentences) / max(1, often[w]))

    def fit(one: _Number, other: _Number) -> tuple[float, int]:
        both = one.near.keys() & other.near.keys()
        score = sum(worth(w) * min(abs(one.near[w]), abs(other.near[w])) * (1 if one.near[w] * other.near[w] > 0 else OTHER_SIDE) for w in both)
        if one.counted and other.counted:
            score *= 1.25 if one.counted == other.counted else .6
        return score, len(both)

    setting = lambda n: (n.kind, n.value, n.counted, frozenset(n.near.items()))
    there = {setting(b) for b in src if b.near}
    kept = {i for i, a in enumerate(out) if setting(a) in there}          # among the very words it has in the source: nothing can fit better
    if len(kept) == len(out):
        return []
    fits: dict[int, dict[int, tuple[float, int]]] = {}

    def of(i: int) -> dict[int, tuple[float, int]]:
        """How well the words around this number fit each number of the source. Asked of the few that moved: a long text has hundreds."""
        if i not in fits:
            fits[i] = {j: fit(out[i], b) for j, b in enumerate(src) if b.kind == out[i].kind}
        return fits[i]

    def settled(k: int) -> bool:
        """Is this number of the text beside the words the source has around it, more than beside those of any other?"""
        if k in kept:
            return True
        own = max((f[0] for j, f in of(k).items() if src[j].value == out[k].value), default=0)
        return own > 0 and own >= max((f[0] for j, f in of(k).items() if src[j].value != out[k].value), default=0)

    found, told = [], set()
    for i, a in enumerate(out):
        if i in kept:
            continue
        mine = [f[0] for j, f in of(i).items() if src[j].value == a.value]
        if not mine:
            continue                                            # it is not in the source: another rule says so
        if any(_close(a.value, b.value) for b in src if b.value != a.value and b.kind == a.kind):
            continue
        whole = sum(worth(w) * abs(v) for w, v in a.near.items())
        others = [(f, j) for j, f in of(i).items() if src[j].value != a.value]
        if not others or not whole:
            continue
        (best, shared), j = max(others)
        b = src[j]
        beside = any(c.sentence == b.sentence and c.value == a.value and c.kind == a.kind for c in src)      # then the same words are around both
        if shared < 3 or best < .45 * whole or best < (BESIDE if beside else APART) * max(mine):
            continue
        if any(c.value == b.value and c.kind == b.kind and settled(k) for k, c in enumerate(out) if k != i):
            continue                                            # that one is there too, and in its own place
        if (a.value, b.value) in told:
            continue
        told.add((a.value, b.value))
        found.append({"number": candidate[a.start:a.end].strip(), "other": source[b.start:b.end].strip(), "start": a.start, "end": a.end,
                      "sentence": out_sentences[a.sentence], "source_sentence": src_sentences[b.sentence]})
    return found


def scores(source: str, candidate: str) -> list[dict]:
    """"venceu por 3 a 2", when the source only has "3 a 1"."""
    plain = lambda w: _SPELLED.get(w.lower(), w.lstrip("0") or "0")
    there = {tuple(sorted((plain(m[1]), plain(m[2])))): m[0] for m in _PAIR.finditer(source)}
    if not there:
        return []
    out = []
    for s in sentences(candidate):
        for m in _SCORE.finditer(s.text):
            if tuple(sorted((plain(m[1]), plain(m[2])))) in there or _A_RANGE.search(s.text[:m.start()]):
                continue
            near = [said for pair, said in there.items() if {plain(m[1]), plain(m[2])} & set(pair)]
            if near:
                out.append({"number": m[0], "other": next((x for x in near if plain(_PAIR.match(x)[1]) == plain(m[1]) or plain(_PAIR.match(x)[2]) == plain(m[2])), near[0]), "start": s.start + m.start(), "end": s.start + m.end(), "sentence": s.text,
                            "source_sentence": ""})
                out[-1]["source_sentence"] = next((x.text for x in sentences(source) if out[-1]["other"] in x.text), "")
    return out
