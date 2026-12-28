"""v0.82: who is accused has not been found guilty, and a "suposto crime" is not yet a crime.

``Source(sentences)`` reads the original once. ``told_as_fact`` answers for one sentence of the candidate: which suspicion of the original does it
tell as a fact, and which accused person does it call guilty? It says nothing when the original itself tells the same thing as a fact, when the
mark of doubt is still beside the claim, or when another mark took its place ("suposto desvio" -> "segundo a polícia, houve desvio").
"""
from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache

from .text import STOPWORDS, fold

# "suposto esquema de propina", "alegada fraude"
_SUPPOSED = r"(?:supost|alegad|pretens|presumid)(?:o|a|os|as)|presumive(?:l|is)"
_SUPPOSEDLY = r"supostamente|alegadamente|pretensamente"
# "é acusado de desviar", "réu por fraude", "suspeita de corrupção"
_ACCUSED = r"(?:acusad|suspeit|investigad|indiciad|denunciad)(?:o|a|os|as)|reus?|re"
_ACCUSATION = r"suspeitas?|acusac(?:ao|oes)|denuncias?|indicios?|alegac(?:ao|oes)"
_CLAIM = re.compile(rf"\b(?P<supposed>{_SUPPOSED}) (?!(?:que|de|d[oa]s?|n[oa]s?|em|por|pel[oa]s?|para|como|ser|ter)\b)(?=\w)|\b(?P<supposedly>{_SUPPOSEDLY}),? (?=\w)|"
                    # who accuses comes first in "acusado pelo Ministério Público de receber"; "por sua filha" is who, and not what for
                    rf"\b(?P<accused>{_ACCUSED})(?: pel[oa]s? (?:\w+ ){{1,6}}?de| pel[oa]s? crimes? de| por(?! (?:su[oa]s?|seus?|um|uma|ess[ea]s?|est[ea]s?|el[ea]s?)\b)| d[eoa]s?)(?: crimes? de)?"
                    r"(?! (?:casos|crimes?)\b)(?: (?:ter|terem|haver|haverem))? (?=\w)|"
                    rf"\b(?P<accusation>{_ACCUSATION}) de(?: crimes? de)?(?! (?:casos|crimes?)\b)(?: (?:ter|terem|haver|haverem))? (?=\w)")
_STAGE = re.compile(rf"\b(?:{_ACCUSED}|{_ACCUSATION}|{_SUPPOSED}|{_SUPPOSEDLY})\b")
_PERSON = re.compile(rf"\b(?:{_ACCUSED})\b")
# Beside the claim, one of these keeps it open; anywhere in the sentence, one that the original did not have there took the place of the lost one.
_OPEN = r"supost|alega|pretens|presum|suspeit|acus|investig|indici|denunci|apura|teria|teriam|poderia|poderiam|possive|provave|hipotese|em tese|inquerito|reus?\b|re\b|julgad|processad"
_BESIDE = re.compile(rf"\b(?:{_OPEN})")
_DOUBT = re.compile(rf"\b(?:{_OPEN}|apont|atribu|segundo|conforme|de acordo|pode|podem|diz|disse|dizem|afirm|declar|relat|julgament|process|respond|neg(?:a|ou|am|aram)\b|versao|se\b|caso\b|"
                    r"acredita|para (?:a|o) (?:policia|ministerio|promotor|acusacao)|nao\b)")
_GUILTY = re.compile(r"\b(?P<word>culpad[oa]s?|condenad[oa]s?|condenou|condenaram|condenacao)\b")
_SETTLED = re.compile(r"\b(?:culpad|condena|sentenc|confess|cumpr\w* pena|(?:pegou|recebeu|levou) (?:\w+ ){1,4}(?:prisao|cadeia|reclusao|detencao))")
_NOT_YET = re.compile(r"\b(?:nao|nem|se|caso|pode|podem|podera|poderao|poderia|poderiam|seja|sejam|for|forem|fosse|risco|pedido|pede|pediu|pedem|quer|considera\w*|inocente\w*)\b")
_CALLED = re.compile(r"\b(?P<word>(?:criminos|bandid|assassin|golpist|estuprador|traficant|ladr|fraudador|homicid|agressor|sequestrador|corrupt[oa]s?\b)\w*)")
_WORD = re.compile(r"\w+")
_ENDING = re.compile(r"(?<=\w{3})(?:a[rs]|[ei]r|ou|eu|iu|[aei]ram|[ai]d[oa]s?|[aei]ndo|avam?|iam?|[aeo]s?)$")
_STOP = frozenset(fold(w) for w in STOPWORDS)
_LIGHT = frozenset("ser estar ter haver fazer cometer praticar envolvimento participar participacao integrar crime crimes caso casos pratica".split())


@lru_cache(maxsize=512)
def _flat(sentence: str) -> str:
    return " ".join(fold(sentence).split())


@lru_cache(maxsize=4096)
def _root(word: str) -> str:
    """"desviar", "desviou", "desvio" -> "desvi"; "pagar", "pagou", "pago" -> "pag"."""
    return _ENDING.sub("", word)[:5]


def _roots(flat: str) -> frozenset[str]:
    return frozenset(_root(w) for w in _WORD.findall(flat) if len(w) > 2 and w not in _STOP)


def _claim(text: str, noun: bool) -> list[str]:
    """The roots of the first words of a claim, up to where its clause ends; ``noun`` when the first one is what is supposed."""
    out = []
    for k, w in enumerate(_WORD.findall(re.split(r"[,.;:!?()\"“”»—]| - ", text, maxsplit=1)[0])):
        if noun and not k or len(w) > 2 and w not in _STOP and w not in _LIGHT:
            out.append(_root(w))
        if len(out) == (2 if noun else 4):
            break
    return out


def _holds(roots: frozenset[str], claim: list[str]) -> bool:
    """Whether a sentence tells the claim: its first word, and one more when it has more."""
    return claim[0] in roots and (len(claim) == 1 or any(c in roots for c in claim[1:]))


class Source:
    """What the original tells as a suspicion, and what it tells as settled."""

    def __init__(self, sentences: list[str]) -> None:
        self.flat = [_flat(s) for s in sentences]
        self.open = any(_STAGE.search(s) for s in self.flat)
        self.claims: list[tuple[int, str, list[str]]] = []    # sentence, the word of doubt, the roots of the claim
        if not self.open:
            return
        self.settled = any(_SETTLED.search(s) for s in self.flat)
        self.roots = [_roots(s) for s in self.flat]
        self.all = frozenset().union(*self.roots)
        bare = [r for s, r in zip(self.flat, self.roots) if not _DOUBT.search(s)]
        for i, s in enumerate(self.flat):
            for m in _CLAIM.finditer(s):
                claim = _claim(s[m.end():], m.lastgroup == "supposed")
                if claim and not any(_holds(b, claim) for b in bare):
                    self.claims.append((i, m.group(m.lastgroup), claim))

    def _still_open(self, i: int, doubt: str, flat: str, claim: list[str]) -> bool:
        """Whether the sentence keeps the word of doubt or another beside the claim, or has one that sentence ``i`` of the original had not."""
        words = _WORD.findall(flat)
        if any(_root(w) == _root(doubt) for w in words):
            return True
        at = next((k for k, w in enumerate(words) if _root(w) == claim[0]), 0)
        if _BESIDE.search(" ".join(words[max(0, at - 9):at + 5])):
            return True
        return bool(Counter(m.group()[:5] for m in _DOUBT.finditer(flat)) - Counter(m.group()[:5] for m in _DOUBT.finditer(self.flat[i])))

    def _accused_in(self, near: set[int], roots: frozenset[str]) -> tuple[int, str] | None:
        """The sentence of the original that tells of an accused person and shares the most words, when nothing in it is settled."""
        rows = [(len(roots & self.roots[i]), -i, m.group()) for i in near if (m := _PERSON.search(self.flat[i])) and not _SETTLED.search(self.flat[i])]
        return (-max(rows)[1], max(rows)[2]) if rows else None

    def told_as_fact(self, sentence: str, near: set[int]) -> list[tuple[str, str, int, str, str]]:
        """(code, severity, sentence of the original, its word, the word of the candidate). ``near`` holds the sentences of the original that this
        one may come from."""
        flat = _flat(sentence)
        roots = _roots(flat)
        verdict, called = _GUILTY.search(flat), _CALLED.search(flat)
        if verdict and not _NOT_YET.search(flat[max(0, verdict.start() - 60):verdict.start()]):
            accused = self._accused_in(near, roots)
            # the original condemns somebody somewhere: only the same sentence, almost word by word, says that the word is wrong here
            if accused and not _PERSON.search(flat) and (not self.settled or 3 * len(roots & self.roots[accused[0]]) >= 2 * len(roots)):
                return [("accusation_settled", "major" if self.settled else "critical", *accused, verdict["word"])]
            return []
        if called and _root(called["word"]) not in self.all and not _BESIDE.search(flat):
            accused = self._accused_in(near, roots)
            if accused:
                return [("accusation_settled", "major", *accused, called["word"])]
        return [("allegation_dropped", "major", i, doubt, claim[0]) for i, doubt, claim in self.claims
                if i in near and _holds(roots, claim) and not self._still_open(i, doubt, flat, claim)][:1]
