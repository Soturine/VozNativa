"""v0.82: who is accused has not been found guilty.

``Source(sentences)`` reads the original once. ``called_guilty`` tells whether a sentence of the candidate gives a verdict, or the name of a criminal,
to somebody the original only accuses. ``open_claims`` lists the sentences of the original that are a suspicion, an accusation or somebody's version
and of which the candidate says something: a reader decides whether it tells them as facts, since the words alone do not (the first conference of v0.82
found 29 of 197, and a right summary drops a "segundo" almost as often as a wrong one).
"""
from __future__ import annotations

import re
from functools import lru_cache

from .text import STOPWORDS, fold

_PERSON = re.compile(r"\b(?:(?:acusad|suspeit|investigad|indiciad|denunciad)(?:o|a|os|as)|reus?|re)\b")
_OPEN = re.compile(r"\b(?:supost|alega|pretens|presum|suspeit|acus|denunci|indici|investig|apont|rumor|boato|culp|desconfi|provave|possivelmente|possibilidade|talvez|parece|"
                   r"(?:teri|estari|seri|haveri|poderi)am?\b|tid[oa]s? (?:como|por)\b|reus?\b)")
_GUILTY = re.compile(r"\b(?P<word>culpad[oa]s?|condenad[oa]s?|condenou|condenaram|condenacao)\b")
_SETTLED = re.compile(r"\b(?:culpad|condena|sentenc|confess|cumpr\w* pena|(?:pegou|recebeu|levou) (?:\w+ ){1,4}(?:prisao|cadeia|reclusao|detencao))")
_NOT_YET = re.compile(r"\b(?:nao|nem|se|caso|pode|podem|podera|poderao|poderia|poderiam|seja|sejam|for|forem|fosse|risco|pedido|pede|pediu|pedem|quer|considera\w*|inocente\w*)\b")
_CALLED = re.compile(r"\b(?P<word>(?:criminos|bandid|assassin|golpist|estuprador|traficant|ladr|fraudador|homicid|agressor|sequestrador|corrupt[oa]s?\b)\w*)")
_WORD = re.compile(r"\w+")
_ENDING = re.compile(r"(?<=\w{3})(?:a[rs]|[ei]r|ou|eu|iu|[aei]ram|[ai]d[oa]s?|[aei]ndo|avam?|iam?|[aeo]s?)$")
_STOP = frozenset(fold(w) for w in STOPWORDS)
LISTED = 6


@lru_cache(maxsize=512)
def _flat(sentence: str) -> str:
    return " ".join(fold(sentence).split())


@lru_cache(maxsize=4096)
def _root(word: str) -> str:
    """"desviar", "desviou", "desvio" -> "desvi"; "pagar", "pagou", "pago" -> "pag"."""
    return _ENDING.sub("", word)[:5]


def _roots(flat: str) -> frozenset[str]:
    return frozenset(_root(w) for w in _WORD.findall(flat) if len(w) > 2 and w not in _STOP)


def open_claims(source: list[str], candidate: str) -> list[dict]:
    """The sentences of the original that tell something open and share two words or more with the candidate, in their order, each with the
    word that says so."""
    marked = [(s, f, m) for s in source if (m := _OPEN.search(f := _flat(s)))]
    if not marked:
        return []
    there, out = _roots(_flat(candidate)), []
    for s, f, m in marked:
        if len(_roots(f) & there) > 1:
            s = " ".join(s.split())
            out.append({"sentence": s, "word": re.match(r"\w*", s[m.start():]).group() if len(s) == len(f) else ""})
    return out[:LISTED]


class Source:
    """What the original says of people who are accused."""

    def __init__(self, sentences: list[str]) -> None:
        self.flat = [_flat(s) for s in sentences]
        self.open = any(_PERSON.search(s) for s in self.flat)
        if self.open:
            self.settled = any(_SETTLED.search(s) for s in self.flat)
            self.roots = [_roots(s) for s in self.flat]
            self.all = frozenset().union(*self.roots)

    def called_guilty(self, sentence: str, near: set[int]) -> tuple[str, int, str, str] | None:
        """(severity, sentence of the original, its word, the word of the candidate). ``near`` holds the sentences of the original that this
        one may come from. Silent when the original condemns that person, or when the verdict is only possible, asked for or denied."""
        flat = _flat(sentence)
        verdict, called = _GUILTY.search(flat), _CALLED.search(flat)
        if verdict and _NOT_YET.search(flat[max(0, verdict.start() - 60):verdict.start()]):
            return None
        if not verdict and (not called or _root(called["word"]) in self.all or _OPEN.search(flat)):
            return None
        roots = _roots(flat)
        rows = [(len(roots & self.roots[i]), -i, m.group()) for i in near if (m := _PERSON.search(self.flat[i])) and not _SETTLED.search(self.flat[i])]
        if not rows:
            return None
        shared, i, word = max(rows)
        if not verdict:
            return "major", -i, word, called["word"]
        # the original condemns somebody somewhere: only the same sentence, almost word by word, says that the word is wrong here
        if _PERSON.search(flat) or self.settled and 3 * shared < 2 * len(roots):
            return None
        return "major" if self.settled else "critical", -i, word, verdict["word"]
