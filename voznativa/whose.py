"""v0.60: a name put where the source has another: "o ministro da Fazenda, Rui Prado", when the minister was Ana Couto.

Two people of the same text traded one for the other left every word of the source in place, and `compare` said nothing three times in
four. Three looks, all of them questions and never a failure:

* the office: who is "o prefeito de Vila Serena" in the source, and who is it here;
* the words around a name: the source says them of another name, in a sentence that does not have this one;
* two names of the same sentence, each with the words that were of the other.
"""
from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from typing import NamedTuple

from .ledger import content_stems
from .text import fold, sentences

_CAP = r"(?:[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\w'’-]*[^\W\d_][\w'’-]*)"
_RUN = re.compile(rf"{_CAP}(?:\s+(?:(?:d[aeo]s?|e|del|di|von|van)\s+)?{_CAP})*")
_SMALL = frozenset("de da do dos das e del di von van".split())
_NOT_A_NAME = frozenset(
    "o a os as um uma em no na nos nas de do da segundo para por ele ela eles elas ja mas e que se com ao aos nao quando como ainda pessoal ola oi aviso resumo prezados prezadas "
    "atenciosamente tambem entre esta este essa esse isso depois antes apos durante hoje ontem foi sao ha sobre vossa sua seu excelencia the in of and it is he she this that they we you i".split())
_OFFICE = (r"(?:(?:ex|vice|co|primeir[oa])-)?(?:ministr[oa]|president[ea]|deputad[oa]|senadora?|juíza?|governadora?|prefeit[oa]|secretári[oa]|diretora?|coordenadora?|conselheir[oa]|assessora?|chanceler|chefe|"
           r"porta-voz|embaixadora?|procuradora?|delegad[oa]|vereadora?|relatora?|líder|general|coronel|comandante|professora?|médic[oa]|economista|advogad[oa]|jornalista|pesquisadora?|repórter|"
           r"autora?|escritora?|cantora?|ator|atriz|técnic[oa]|treinadora?|motorista|gerente|filh[oa]|irmão?|irmã|mãe|pai|espos[oa]|marido|mulher|viúv[oa]|fundadora?|apresentadora?|papa|rei|rainha|"
           r"príncipe|cineasta|especialista|blogueir[oa]|ativista|desembargadora?|reitora?|pastora?|padre|bispo|candidat[oa])")
_OF_WHAT = (r"(?:\s+(?:geral|nacional|estadual|federal|municipal|interin[oa]|executiv[oa]|distrital|regional|brasileir[oa]|american[oa]|afastad[oa]|[a-zà-ú]{5,14}(?:[oa]|ês|esa|ense)))?"
            r"(?:\s+(?:d[aeo]s?|para|em|no|na)\s+[\w-]+(?:\s+(?:(?:d[aeo]s?|e|para|a|o)\s+)?[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\w-]+){0,5})?")
_BEFORE = re.compile(rf"(?<![\w-])(?P<office>{_OFFICE})(?P<what>{_OF_WHAT}),?\s+$", re.I)
_AFTER = re.compile(rf"^(?:\s*\([^)]{{1,20}}\))?,\s+(?:(?:o|a|um|uma|então|atual)\s+)?(?P<office>{_OFFICE})(?P<what>{_OF_WHAT})(?=[\s,.;)])", re.I)
_IS_AN_OFFICE = re.compile(rf"^{_OFFICE}$", re.I)
_A_BODY = re.compile(r"^(?:minister|secretaria|tribunal|suprem|policia|partido|institut|universidade|faculdade|fundacao|prefeitura|camara|senado|conselho|agencia|banco|comissao|procuradoria|defensoria|"
                     r"associacao|organizacao|federacao|governo|defesa|empresa|grupo|radio|tv|jornal|estados|corte|centro)")
_RULED_BY = {**dict.fromkeys("de do da dos das".split(), "de"), **dict.fromkeys("em no na nos nas".split(), "em"), **dict.fromkeys("ao à aos às".split(), "a"),
             **dict.fromkeys("por pelo pela pelos pelas".split(), "por"), "com": "com", "para": "para", "contra": "contra", "entre": "entre"}
_A_THING = re.compile(r"\b(?:governo|gestão|administração|área|conglomerado|grupo|empresa|companhia|programa|partido|banco|jornal|revista|lobby|emissora|hospital|escola|time|clube|projeto)$", re.I)
_WHOSE = re.compile(rf"\b(?:{_OFFICE}|amig[oa]|colega|sobrinh[oa]|prim[oa]|sogr[oa]|vizinh[oa]|sóci[oa]|aliad[oa])(?:\s+[\w-]+){{0,2}}\s+d[oae]\s+$", re.I)
_AFTER_A_PREPOSITION = re.compile(r"\b(?:em|segundo|conforme|n[oa]|à|ao|com|para|pel[oa]|d[oae])\s+(?:[oa]\s+)?$", re.I)


class _Name(NamedTuple):
    start: int
    end: int
    key: tuple[str, ...]
    sentence: int


class _Role(NamedTuple):
    office: str
    of_what: frozenset[str]
    name: _Name
    said: str


class _Text:
    def __init__(self, text: str):
        self.text, self.sentences = text, list(sentences(text))
        self.stems = [set(content_stems(s.text)) for s in self.sentences]
        self.plain = [" " + " ".join(re.findall(r"[^\W_]+", fold(s.text))) + " " for s in self.sentences]
        self.names = [name for n in range(len(self.sentences)) for name in self._names(n)]

    def said(self, name: _Name) -> str:
        return self.text[name.start:name.end]

    def _names(self, n: int):
        s = self.sentences[n]
        for m in _RUN.finditer(s.text):
            joined = re.search(r"\s+e\s+", m[0])                # "Rui Prado e Ana Couto" are two
            two = joined and len(m[0][:joined.start()].split()) > 1 and len(m[0][joined.end():].split()) > 1
            for start, end in ([(m.start(), m.start() + joined.start()), (m.start() + joined.end(), m.end())] if two else [(m.start(), m.end())]):
                office = False
                while (word := re.match(r"([\w'’-]+)\s+", s.text[start:end])) and (fold(word[1]) in _NOT_A_NAME or _IS_AN_OFFICE.match(word[1])):
                    if fold(word[1]) == "sao" and s.text[start + word.end()].isupper():
                        break                                   # "São Paulo"
                    office = office or bool(_IS_AN_OFFICE.match(word[1]))
                    start += word.end()
                words = re.findall(r"[\w'’-]+", s.text[start:end])
                if not words or office and words[0] in _SMALL or len(words) == 1 and (fold(words[0]) in _NOT_A_NAME or _IS_AN_OFFICE.match(words[0]) or not s.text[:start].strip(' "“*#-–—')):
                    continue                                    # "Ministro da Justiça" is no name, nor is the word that only opens the sentence
                key = tuple(fold(w) for w in words if len(w) > 1 and fold(w) not in _SMALL)
                if key:
                    yield _Name(s.start + start, s.start + end, key, n)

    def around(self, name: _Name, size: int) -> set[str]:
        s = self.sentences[name.sentence]
        before, after = self.text[s.start:name.start].split()[-size:], self.text[name.end:s.start + len(s.text)].split()[:size]
        return set(content_stems(" ".join(before))) | set(content_stems(" ".join(after)))

    def sort(self, name: _Name) -> str:
        """A person is only traded for a person: "PMDB" beside "Rui Prado" is his party."""
        said = self.said(name)
        if re.search(r"\d", said) or re.search(r"\[$", self.text[:name.start]):
            return ""                                           # "Covid-19", "Blog[EN]"
        if said.isupper() or _A_BODY.match(name.key[0]):
            return "body"
        whole = [n for n in self.names if len(n.key) > 1 and name.key[0] in n.key]
        return self.sort(whole[0]) if len(name.key) == 1 and whole else "one word" if len(name.key) == 1 else "whole name"

    def ruled_by(self, name: _Name) -> str:
        words = re.findall(r"[^\W\d_]+", self.text[max(0, name.start - 30):name.start])
        return _RULED_BY.get(words[-1].lower(), "") if words and self.text[name.start - 1:name.start].isspace() else ""

    def roles(self) -> list[_Role]:
        out, starts = [], {n.start for n in self.names}
        for name in self.names:
            if _A_BODY.match(name.key[0]):
                continue
            s = self.sentences[name.sentence]
            left, right = self.text[s.start:name.start], self.text[name.end:s.start + len(s.text)]
            if m := _BEFORE.search(left[-110:]):
                comma, at = m[0].rstrip().endswith(","), len(left) - len(left[-110:]) + m.start()
                owned = comma and _WHOSE.search(left[:at])                          # "o assessor do presidente, Rui Prado"
                inside = comma and any(s.start + at < n.start and n.end < name.start and self.sort(n) == "whole name" and not self.ruled_by(n) for n in self.names)
                owned = owned or not comma and _A_THING.search(m["what"].strip())       # "ministra do governo Rui Prado"
                if (comma or not _AFTER_A_PREPOSITION.search(left)) and not owned and not inside and not re.search(rf"\s{_OFFICE}\b", m["what"], re.I):
                    out.append(_Role(_office(m["office"]), frozenset(content_stems(m["what"] or "")), name, m[0].strip(" ,")))
            if (m := _AFTER.search(right)) and not _AFTER_A_PREPOSITION.search(left[-25:]):
                at = name.end + m.end()
                if not re.match(r"\s+[A-ZÀ-Ú]", self.text[at:at + 5]) and not any(at <= x <= at + 3 for x in starts if not _A_BODY.match(next(n for n in self.names if n.start == x).key[0])):
                    out.append(_Role(_office(m["office"]), frozenset(content_stems(m["what"] or "")), name, f"{m['office']}{m['what'] or ''}".strip()))
        return out


def _office(word: str) -> str:
    plain = fold(word)
    return plain if plain.endswith(("ista", "fe", "oz")) else re.sub(r"(or|iz)a$", r"\1", re.sub(r"[ao]$", "", plain))


def _same(one: tuple[str, ...], other: tuple[str, ...]) -> bool:
    """"Prado" and "Rui Prado", "STF" and "Supremo", "EUA" and "Estados Unidos", "Band" and "Bandeirantes"."""
    if set(one) & set(other):
        return (min(len(one), len(other)) == 1 or one[0] in other or other[0] in one      # Rui Prado and Ana Prado are two; "Monte" and "Mount" are not
                or SequenceMatcher(None, one[0], other[0], autojunk=False).ratio() >= .6)
    for short, long in ((one, other), (other, one)):
        if len(short) == 1 and 1 < len(short[0]) < 8:
            initials = "".join(w[0] for w in long)
            if len(initials) > 1 and short[0].startswith(initials) or len(short[0]) < 6 and short[0][0] == long[0][0]:
                return True
    return any(a[:4] == b[:4] and len(a) > 3 and len(b) > 3 for a in one for b in other)


def _offices(src: _Text, out: _Text):
    held = src.roles()
    whole = {w for n in src.names if len(n.key) > 1 for w in n.key}
    held = [r for r in held if len(r.name.key) > 1 or r.name.key[0] in whole]
    for role in out.roles():
        key, base = role.name.key, role.office.split("-")[-1]
        mine = [n for n in src.names if _same(key, n.key)]
        his = [r for r in held if _same(key, r.name.key) and r.office.split("-")[-1] == base]
        if not mine or any(not role.of_what or not r.of_what or role.of_what & r.of_what for r in his):
            continue                                            # "presidente da França" and "ex-presidente dos Estados Unidos" are two offices
        word = re.compile(rf"(?<!\w){re.escape(base)}\w{{0,2}}(?!\w)")
        if not his and any(word.search(fold(src.text[max(0, n.start - 70):n.start]) + " | " + fold(src.text[n.end:n.end + 70]))
               and not any(r.office.split("-")[-1] == base and r.name.sentence == n.sentence and not _same(r.name.key, key) for r in held) for n in mine):
            continue                                            # the source says it of this name too, in other words
        others = [r for r in held if r.office == role.office and not _same(r.name.key, key)]
        if role.of_what:
            others = [r for r in others if len(role.of_what & r.of_what) * 2 >= len(role.of_what)]
        if others and len({r.name.key[-1] for r in others}) == 1 and others[0].name.key[-1] not in re.findall(r"[^\W_]+", fold(role.said)):
            yield "office", role.name, others[0].name, role.said


def _elsewhere(src: _Text, out: _Text, weight, names: set[str]):
    held = [(n, src.around(n, 9) - names, src.ruled_by(n)) for n in src.names]
    whole = {n.key for n in src.names if len(n.key) > 1}
    family = {w for a in whole for b in whole if not _same(a, b) for w in set(a) & set(b)}        # "Castro", when there are two of them
    has = lambda n, key: any(_same(key, m.key) for m in src.names if m.sentence == n) or any(f" {w}" in src.plain[n] for w in key if len(w) > 3 and w not in family)
    seen = set()
    for name in out.names:
        words = out.around(name, 9) - names
        if name.key in seen or len(words) < 3 or not any(_same(name.key, m.key) for m in src.names):
            continue
        rule, beside = out.ruled_by(name), [m.key for m in out.names if m.sentence == name.sentence]
        near = [n for n in range(len(src.sentences)) if has(n, name.key)]
        beyond = 0 if set(name.key) & family else 1             # the next one may be "Ele disse", but not of two brothers
        mine = max((weight(words & set().union(*src.stems[max(0, n - beyond):n + 1 + beyond])) for n in near), default=0)
        other = max(((weight(words & theirs), len(words & theirs), -n, m) for n, (m, theirs, ruled) in enumerate(held)
                     if ruled == rule and m.sentence not in near and not any(_same(m.key, b) for b in beside)), default=None)
        if other and other[1] >= 3 and other[0] >= max(1.6 * mine, .45 * weight(words)):
            seen.add(name.key)
            yield "around", name, other[3], ""


def _in_one_sentence(src: _Text, out: _Text, weight, names: set[str]):
    held = [(n.key, src.around(n, 6) - names) for n in src.names]
    fits = lambda key, words: max((weight(words & theirs) for k, theirs in held if _same(k, key)), default=0)
    by = defaultdict(list)
    for name in out.names:
        by[name.sentence].append(name)
    for group in by.values():
        for n, one in enumerate(group):
            for other in group[n + 1:]:
                if _same(one.key, other.key):
                    continue
                ours, theirs = out.around(one, 5) - names, out.around(other, 5) - names
                ours, theirs = ours - theirs, theirs - ours
                if len(ours) < 2 or len(theirs) < 2:
                    continue
                crossed = fits(other.key, ours), fits(one.key, theirs)
                if min(crossed) >= 2.5 and sum(crossed) >= 2.2 * (fits(one.key, ours) + fits(other.key, theirs)):
                    yield "sentence", one, other, ""


def traded(source: str, candidate: str) -> list[dict]:
    """The names of ``candidate`` that stand where ``source`` has another: how it shows, the name here, the one there, the words of the office."""
    src, out = _Text(source), _Text(candidate)
    if not src.names or not out.names:
        return []
    often = Counter(stem for stems in src.stems for stem in stems)
    weight = lambda stems: sum(math.log(1 + len(src.stems) / max(1, often[stem])) for stem in stems)
    names = {stem for t in (src, out) for n in t.names for w in n.key for stem in content_stems(w)}
    found, told = [], set()
    for how, here, there, office in [*_offices(src, out), *_elsewhere(src, out, weight, names), *_in_one_sentence(src, out, weight, names)]:
        place = out if how == "sentence" else src
        pair = frozenset((here.key[-1], there.key[-1]))
        if pair in told or not out.sort(here) or out.sort(here) != place.sort(there):
            continue
        told.add(pair)
        found.append({"how": how, "name": out.said(here), "other": place.said(there), "office": office, "sentence": out.sentences[here.sentence].text,
                      "source_sentence": "" if how == "sentence" else src.sentences[there.sentence].text})
    return found
