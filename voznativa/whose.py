"""v0.62: a person put where the source has another: "o ministro da Fazenda, Rui Prado", when the minister was Ana Couto.

Two people of the same text traded one for the other left every word of the source in place, and `compare` said nothing three times in
four. Three looks, all of them questions and never a failure:

* the office: who is "o prefeito de Vila Serena" in the source, and who is it here;
* the words around a name: the source says them of another name, in a sentence that does not have this one;
* two names of the same sentence, each with the words that were of the other.

Only of people, and only when the source shows they are (``person``): a common first name, an office, an age or a verb of saying beside
them. The rule of v0.60 asked of any capital letter, and was wrong in one new text of fifty: a place and a person read as one name, a
heading, a prize.
"""
from __future__ import annotations

import math
import re
from bisect import bisect_left
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import cached_property, lru_cache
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
_OF_MANY = ("deputad", "senador", "vereador", "professor")
_IS_AN_OFFICE = re.compile(rf"^{_OFFICE}$", re.I)
_A_BODY = re.compile(r"^(?:minister|secretaria|tribunal|suprem|policia|partido|institut|universidade|faculdade|fundacao|prefeitura|camara|senado|conselho|agencia|banco|comissao|procuradoria|defensoria|"
                     r"associacao|organizacao|federacao|governo|defesa|empresa|grupo|radio|tv|jornal|estados|corte|centro)")
_RULED_BY = {**dict.fromkeys("de do da dos das".split(), "de"), **dict.fromkeys("em no na nos nas".split(), "em"), **dict.fromkeys("ao à aos às".split(), "a"),
             **dict.fromkeys("por pelo pela pelos pelas".split(), "por"), "com": "com", "para": "para", "contra": "contra", "entre": "entre"}
_A_THING = re.compile(r"\b(?:governo|gestão|administração|área|conglomerado|grupo|empresa|companhia|programa|partido|banco|jornal|revista|lobby|emissora|hospital|escola|time|clube|projeto)$", re.I)
_WHOSE = re.compile(rf"\b(?:{_OFFICE}|amig[oa]|colega|sobrinh[oa]|prim[oa]|sogr[oa]|vizinh[oa]|sóci[oa]|aliad[oa])(?:\s+[\w-]+){{0,2}}\s+d[oae]\s+$", re.I)
_AFTER_A_PREPOSITION = re.compile(r"\b(?:em|segundo|conforme|n[oa]|à|ao|com|para|pel[oa]|d[oae])\s+(?:[oa]\s+)?$", re.I)


_FIRST = frozenset(
    "ademir adriana adriano aécio afonso agnaldo airton alan alana alberto alceu aldo alejandro alessandra alessandro alex alexandra alexandre alfredo alice aline aloizio amanda amir ana anderson andré andrea "
    "andréia andrew angela ângela angelo anita anna antónio antonio antônio aparecida ariel arlindo armando arnaldo arthur artur augusto barack barbara bárbara beatriz benedito benjamin bernardo bill boris brenda bruna bruno "
    "caetano caio camila carla carlos carmen cármen carolina caroline cassandra catarina cecília celia célia celso cesar césar charles chico christian ciro clara clarice claudia cláudia claudio cláudio cristiane "
    "cristiano cristina cristóvão dalton daniel daniela danilo dario darcy david davi débora delfim denise diana diego dilma diogo dirceu djalma donald douglas edgar edinson edmilson edson eduarda eduardo elaine elena "
    "eliane elias elisa elizabeth elon emerson emma emmanuel enrique érica erika ernesto esther eugênio eunice evandro evo fabiana fabiano fábio fabrício fátima felipe fernanda fernando fidel flávia flávio francisca "
    "francisco franklin frederico gabriel gabriela george geraldo gerson gilberto gilmar gilson giovanna giuseppe gisele gleisi glória graça graciliano guilherme gustavo heitor helder helena hélio henrique "
    "herbert hillary hugo humberto ibrahim igor inês irene íris isabel isabela isadora isaac itamar ivan ivo jacques jaime jair james janaína jandira jane jaques javier jean jeferson jessica jéssica jesus joana joão joaquim joe "
    "john jonas jonathan jorge josé josefa joseph joyce juan julia júlia julian juliana juliano júlio julio karen karina karl kátia kelly kevin laís lara larissa laura leandro leila leonardo leonel leonor "
    "letícia lígia lilian linda lindbergh lívia lorena louis lourdes lourenço luana lucas lúcia luciana luciano lucio lúcio luís luisa luísa luiz luiza lula lydia magda maísa manuel manuela mara marcela marcelo márcia marcia márcio "
    "marco marcos margaret margarida maria mariana mariano marielle marília marina mário mario marisa mark marlene marta martin martín mary mateus matheus maurício mauro max mayara mercedes michael michel michelle miguel "
    "milton mirella miriam moacir mohamed mohammed mônica monica muhammad murilo nadia nádia natália natasha nathalia nelson neusa nicolas nicolás nicole nilton norma octavio odair olga olívia omar orlando oscar osmar osvaldo "
    "oswaldo otávio pablo pamela patricia patrícia paul paula paulo pedro peter priscila rachel rafael rafaela raimundo ramiro ramon raquel raul raúl rebeca regina reinaldo renan renata renato ricardo rita robert roberta roberto robson "
    "rodolfo rodrigo rogério romário romero romeu ronaldo rosa rosana rosângela roseana rosemary rubens rui ruth ruy salvador samuel sandra sandro sara sarah saulo sebastião sergio sérgio severino silvana silvia sílvia silvio sílvio "
    "simon simone sofia solange sônia soraya stella stephen steve sueli susan susana suzana tainá talita tarcísio tatiana teresa tereza thaís thiago tiago thomas tomás ulisses valdemar valdir valentina valéria vanessa vera "
    "verônica vicente victor vinícius virgínia vítor vitor vitória viviane vladimir wagner walter wanda washington wellington wesley william willian wilson xavier yara yasmin yuri zélia zilda".split())
_FIRST = frozenset(fold(w) for w in _FIRST)
_PLACE = re.compile(r"(?:Estados Unidos|EUA|Reino Unido|Arábia Saudita|Coreia do (?:Sul|Norte)|África do Sul|São Paulo|Rio de Janeiro|Minas Gerais|Rio Grande do (?:Sul|Norte)|Santa Catarina|Mato Grosso(?: do Sul)?|Espírito Santo|"
                    r"Distrito Federal|Nova (?:York|Iorque|Zelândia)|Hong Kong|El Salvador|Costa Rica|Porto Alegre|Belo Horizonte|Brasil|Argentina|Chile|Peru|Bolívia|Paraguai|Uruguai|Colômbia|Equador|Venezuela|México|Cuba|Portugal|"
                    r"Espanha|França|Itália|Alemanha|Rússia|Ucrânia|China|Japão|Índia|Irã|Iraque|Israel|Egito|Síria|Turquia|Angola|Moçambique|Bahia|Ceará|Pernambuco|Paraná|Pará|Amazonas|Goiás|Maranhão|Piauí|Sergipe|Alagoas|Acre)\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ])")
_SAYS = r"(?:diss?e|diz|afirm(?:a|ou)|cont(?:a|ou)|explic(?:a|ou)|escrev(?:e|eu)|declar(?:a|ou)|defend(?:e|eu)|critic(?:a|ou)|relat(?:a|ou)|coment(?:a|ou)|respond(?:e|eu)|lembr(?:a|ou)|acredita|morreu|nasceu|tweetou|tuitou|publicou|reagiu|acrescent(?:a|ou)|pergunt(?:a|ou))"
_PERSON_AFTER = re.compile(rf"^\s*(?:{_SAYS}\b|,\s*(?:de\s+)?\d{{1,2}}(?:\s+anos|,)|\(\d{{4}}[-–])", re.I)
_PERSON_BEFORE = re.compile(r"(?:\b(?:Sra?|Dra?|Prof|Sr[ªa])\.?|\b(?:senhora?|dona|dom|chamad[oa]|conhecid[oa] como|irm(?:ão|ã)|filh[oa]|usuári[oa]|estudante|menin[oa]|jovem))\s+$", re.I)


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
        self._people: dict[tuple[str, ...], bool] = {}
        self.names = [name for n in range(len(self.sentences)) for name in self._names(n)]
        self.within, self.called, self.with_word = defaultdict(list), defaultdict(list), defaultdict(set)      # by sentence, by key, by what _same looks at
        for name in self.names:
            self.within[name.sentence].append(name)
            self.called[name.key].append(name)
        for key in self.called:
            for mark in _marks(key):
                self.with_word[mark].add(key)
        self._kin: dict[tuple[str, ...], list[tuple[str, ...]]] = {}

    @cached_property
    def stems(self) -> list[set[str]]:
        return [set(content_stems(s.text)) for s in self.sentences]

    @cached_property
    def plain(self) -> list[str]:
        return [" " + " ".join(re.findall(r"[^\W_]+", fold(s.text))) + " " for s in self.sentences]

    def people(self) -> int:
        return sum(len(key) > 1 and any(map(self.person, called)) for key, called in self.called.items())

    def kin(self, key: tuple[str, ...]) -> list[tuple[str, ...]]:
        """The names of this text that may be this one."""
        if key not in self._kin:
            self._kin[key] = [k for k in set().union(*(self.with_word.get(mark, ()) for mark in _marks(key))) if _same(key, k)]
        return self._kin[key]

    def shared(self) -> set[str]:
        """The words of two names that are not the same: "Castro", when there are two of them."""
        by = defaultdict(set)
        for key in self.called:
            if len(key) > 1:
                for w in key:
                    by[w].add(key)
        return {w for w, keys in by.items() if len(keys) > 1 and any(not _same(a, b) for a in keys for b in keys)}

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
                if (place := _PLACE.match(s.text[start:end])) and len(re.findall(r"[^\W\d_]{2,}", s.text[start + place.end():end])) > 1:
                    start += place.end()                        # "o presidente dos Estados Unidos Donald Trump"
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

    def person(self, name: _Name) -> bool:
        """Does this text show that the name is of a person? A surname alone is, when the whole name is."""
        said = self.said(name)
        if len(name.key) == 1:
            if name.key not in self._people:
                self._people[name.key] = any(len(key) > 1 and name.key[0] in key and self.person(n) for key in self.with_word.get(name.key[0], ()) for n in self.called[key])
            return self._people[name.key]
        if re.search(r"\d|\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{4,}\b", said) or _A_BODY.match(name.key[0]) or len(name.key) > 5:
            return False                                        # "Covid-19", a heading, a ministry
        if name.key not in self._people:
            self._people[name.key] = name.key[0] in _FIRST or any(
                _PERSON_AFTER.match(self.text[n.end:n.end + 24]) or _PERSON_BEFORE.search(self.text[max(0, n.start - 24):n.start])
                or re.search(rf"\b{_OFFICE}\s+$", self.text[max(0, n.start - 24):n.start], re.I) for n in self.called[name.key])
        return self._people[name.key]

    def ruled_by(self, name: _Name) -> str:
        words = re.findall(r"[^\W\d_]+", self.text[max(0, name.start - 30):name.start])
        return _RULED_BY.get(words[-1].lower(), "") if words and self.text[name.start - 1:name.start].isspace() else ""

    def roles(self) -> list[_Role]:
        out = []
        for name in self.names:
            if _A_BODY.match(name.key[0]):
                continue
            s = self.sentences[name.sentence]
            left, right = self.text[s.start:name.start], self.text[name.end:s.start + len(s.text)]
            if m := _BEFORE.search(left[-110:]):
                comma, at = m[0].rstrip().endswith(","), len(left) - len(left[-110:]) + m.start()
                owned = comma and _WHOSE.search(left[:at])                          # "o assessor do presidente, Rui Prado"
                inside = comma and any(s.start + at < n.start and n.end < name.start and len(n.key) > 1 and not self.ruled_by(n) for n in self.within[name.sentence])
                owned = owned or not comma and _A_THING.search(m["what"].strip())       # "ministra do governo Rui Prado"
                if (comma or not _AFTER_A_PREPOSITION.search(left)) and not owned and not inside and not re.search(rf"\s{_OFFICE}\b", m["what"], re.I):
                    out.append(_Role(_office(m["office"]), frozenset(content_stems(m["what"] or "")), name, m[0].strip(" ,")))
            if (m := _AFTER.search(right)) and not _AFTER_A_PREPOSITION.search(left[-25:]):
                at = name.end + m.end()
                if not re.match(r"\s+[A-ZÀ-Ú]", self.text[at:at + 5]) and not any(at <= n.start <= at + 3 and not _A_BODY.match(n.key[0]) for n in self.within[name.sentence]):
                    out.append(_Role(_office(m["office"]), frozenset(content_stems(m["what"] or "")), name, f"{m['office']}{m['what'] or ''}".strip()))
        return out


def _office(word: str) -> str:
    plain = fold(word)
    return plain if plain.endswith(("ista", "fe", "oz")) else re.sub(r"(or|iz)a$", r"\1", re.sub(r"[ao]$", "", plain))


def _marks(key: tuple[str, ...]) -> set[str]:
    """Two names _same calls one share at least one of these."""
    return {*key, *("^" + w[:4] for w in key if len(w) > 3), "^" + key[0][0]}


@lru_cache(maxsize=65536)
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


def _offices(src: _Text, out: _Text, kept: set[int]):
    held = src.roles()
    whole = {w for n in src.names if len(n.key) > 1 for w in n.key}
    held = [r for r in held if len(r.name.key) > 1 or r.name.key[0] in whole]
    for role in out.roles():
        if role.name.sentence in kept or role.office.startswith("co-") or not role.of_what and role.office.startswith(_OF_MANY):
            continue                                            # "o deputado Davi Moura": there are 513 of them
        key, base = role.name.key, role.office.split("-")[-1]
        mine = [n for k in src.kin(key) for n in src.called[k]]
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


def _elsewhere(src: _Text, out: _Text, weight, names: set[str], kept: set[int]):
    family = src.shared()
    held = [(n, src.around(n, 9) - names) for n in src.names]
    holding, words_of = defaultdict(set), sorted({(w, n) for n, plain in enumerate(src.plain) for w in plain.split()})
    for i, (_, theirs) in enumerate(held):
        for stem in theirs:
            holding[stem].add(i)

    @lru_cache(maxsize=None)
    def near(key):
        """The sentences of the source that speak of this name, by the name, by a part of it or by its office ("o Rei interveio")."""
        found = {m.sentence for k in src.kin(key) for m in src.called[k]}
        for w in key:
            if len(w) > 3 and w not in family:
                at = bisect_left(words_of, (w, -1))
                while at < len(words_of) and words_of[at][0].startswith(w):
                    found.add(words_of[at][1])
                    at += 1
        for office in {r.office.split("-")[-1] for r in roles if _same(key, r.name.key)}:
            found |= speaks_of(office)
        return found

    @lru_cache(maxsize=None)
    def speaks_of(office):
        word = re.compile(rf"\b{re.escape(office)}\w{{0,2}}\b")
        return {n for n, plain in enumerate(src.plain) if word.search(plain)}

    seen, roles = set(), [*src.roles(), *out.roles()]
    for name in out.names:
        if name.sentence in kept or name.key in seen or not src.kin(name.key):
            continue
        words = out.around(name, 9) - names
        if len(words) < 3:
            continue
        rule, beside, mentions = out.ruled_by(name), [m.key for m in out.within[name.sentence]], near(name.key)
        beyond = 0 if set(name.key) & family else 1             # the next one may be "Ele disse", but not of two brothers
        mine = max((weight(words & set().union(*src.stems[max(0, n - beyond):n + 1 + beyond])) for n in mentions), default=0)
        other = max(((weight(words & held[i][1]), len(words & held[i][1]), -i, held[i][0]) for i in set().union(*(holding.get(stem, ()) for stem in words))
                     if held[i][0].sentence not in mentions and src.ruled_by(held[i][0]) == rule and not any(_same(held[i][0].key, b) for b in beside)), default=None)
        if other and other[1] >= 3 and other[0] >= max(1.6 * mine, .45 * weight(words)):
            seen.add(name.key)
            yield "around", name, other[3], ""


def _in_one_sentence(src: _Text, out: _Text, weight, names: set[str], kept: set[int]):
    beside = lru_cache(maxsize=None)(lambda key: [src.around(n, 6) - names for k in src.kin(key) for n in src.called[k]])
    fits = lambda key, words: max((weight(words & theirs) for theirs in beside(key)), default=0)
    for sentence, group in out.within.items():
        if sentence in kept:
            continue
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
    src = _Text(source)
    if src.people() < 2:
        return []                                               # nobody to trade with
    out = _Text(candidate)
    as_it_was = {s.text for s in src.sentences}
    kept = {n for n, s in enumerate(out.sentences) if s.text in as_it_was}      # nobody was put there: it is the sentence of the source
    if kept.issuperset(out.within):
        return []
    often = Counter(stem for stems in src.stems for stem in stems)
    weight = lambda stems: sum(math.log(1 + len(src.stems) / max(1, often[stem])) for stem in stems)
    names = {stem for t in (src, out) for n in t.names for w in n.key for stem in content_stems(w)}
    found, told = [], set()
    for how, here, there, office in [*_offices(src, out, kept), *_elsewhere(src, out, weight, names, kept), *_in_one_sentence(src, out, weight, names, kept)]:
        place = out if how == "sentence" else src
        pair = frozenset((here.key[-1], there.key[-1]))
        if any({*here.key, *there.key} <= set(n.key) for n in src.names):
            continue                                            # "Isabel" and "Veloso", of Isabel Veloso
        if pair in told or not place.person(there) or not (src.person(here) or any(src.person(n) for k in src.kin(here.key) for n in src.called[k])):
            continue
        told.add(pair)
        found.append({"how": how, "name": out.said(here), "other": place.said(there), "office": office, "sentence": out.sentences[here.sentence].text,
                      "source_sentence": "" if how == "sentence" else src.sentences[there.sentence].text})
    return found
