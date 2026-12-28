"""v0.73: a word put in the place of its opposite ("votou a favor da obra" -> "votou contra a obra").

``turned(before, after)`` reads two sentences already known to be the same one and returns the words that traded. It says nothing when the
rewrite says the same: a denial on one side only ("não é fácil" -> "é difícil"), two trades that undo each other ("mais caro" -> "menos
barato"), or the sides trading along ("maior que o antigo" -> "o antigo é menor").
"""
from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache

from .text import fold, stem

# One pair a line, without accents: ``_forms`` spells out every form of a word. "~" marks the pairs that say the same when the sides trade
# ("A é maior que B", "B é menor que A"): they need the same word after them.
_PAIRS = """
afavorde|favorave(l|is)|favoravelmente = contra|contrari[oa]s?|desfavorave(l|is)|contrariamente
culpad[oa]s? = inocentes?
condena(d[oa]s?|r|ram|m)?|condenou|condenac(ao|oes) = absolv(id[oa]s?|er|eram|eu|e|em)|absolvic(ao|oes)
bem = mal
~mais = menos
muit[oa]s? = pouc[oa]s?
alt[oa]s? = baix[oa]s?
faci(l|eis)|facilmente = dific(il|eis)|dificilmente
facilidades? = dificuldades?
facilit(ou|a|am|ar|aram|ava|avam|ad[oa]s?) = dificult(ou|a|am|ar|aram|ava|avam|ad[oa]s?)
fortes?|fortemente = frac[oa]s?|fracamente
fortalec(eu|e|em|er|eram|ia|id[oa]s?)|fortalecimento = enfraquec(eu|e|em|er|eram|ia|id[oa]s?)|enfraquecimento
ric[oa]s? = pobres?
chei[oa]s? = vazi[oa]s?
nov[oa]s? = velh[oa]s?|antig[oa]s?
viv[oa]s? = mort[oa]s?
~cedo = tarde
segur[oa]s? = perigos[oa]s?|insegur[oa]s?
seguranca = inseguranca
presentes? = ausentes?
presenca = ausencia
verdadeir[oa]s? = fals[oa]s?
quentes? = fri[oa]s?
long[oa]s? = curt[oa]s?
lent[oa]s?|lentamente|devagar = rapid[oa]s?|rapidamente|depressa
~perto|proxim[oa]s? = longe|distantes?
grandes? = pequen[oa]s?
ganhou|ganhar|ganharam|ganha|ganham|venceu|venceram|vencer|vence|vencem|vitorias? = perdeu|perder|perderam|perde|perdem|derrotas?
~vencedor(a|es|as)? = perdedor(a|es|as)?|derrotad[oa]s?
entr(ou|ar|aram|a|am|ava|avam|ando)|entradas? = sai|sair|saem|saiu|sairam|saia|saiam|saindo|saidas?
prend(eu|er|eram|e|em) = solt(ou|ar|aram|a|am)|libert(ou|ar|aram|a|am)
pres[oa]s? = solt[oa]s?|libertad[oa]s?|livres?
aparec(eu|er|eram|e|em|ia|iam|endo) = desaparec(eu|er|eram|e|em|ia|iam|endo)
constru(iu|ir|iram|cao|coes|id[oa]s?)|construi|constroem = demoli(u|r|ram|cao|coes|d[oa]s?)|destru(iu|ir|iram|icao|id[oa]s?)
confirm(ou|ar|aram|a|am|ad[oa]s?) = desment(iu|ir|iram|e|em|id[oa]s?)|neg(ou|ar|aram|a|am|ad[oa]s?)
admit(iu|ir|iram|e|em|id[oa]s?) = neg(ou|ar|aram|a|am|ad[oa]s?)
concord(ou|ar|aram|a|am|ava|avam|ancia) = discord(ou|ar|aram|a|am|ava|avam|ancia)
apoi(ou|ar|aram|a|am|ava|avam|ad[oa]s?|o|os) = critic(ou|ar|aram|a|am|ava|avam|ad[oa]s?)|criticas?|combat(eu|er|eram|e|em|id[oa]s?)
elogi(ou|ar|aram|a|am|ad[oa]s?|os?) = critic(ou|ar|aram|a|am|ad[oa]s?)|criticas?
defend(eu|er|eram|e|em|ia|iam|id[oa]s?|endo) = atac(ou|ar|aram|a|am|ava|avam|ad[oa]s?|ando)|critic(ou|ar|aram|a|am|ad[oa]s?)
lembr(ou|ar|aram|a|am|ad[oa]s?) = esquec(eu|er|eram|e|em|id[oa]s?)
acert(ou|ar|aram|a|am|os?) = err(ou|ar|aram|a|am|os?)
~compr(ou|ar|aram|a|am|as|ad[oa]s?|ador|adores) = vend(eu|er|eram|e|em|as?|id[oa]s?|edor|edores)
sobreviv(eu|er|eram|e|em|entes?) = morr(eu|er|eram|e|em)|mort[oa]s?
nasc(eu|er|eram|e|em|imentos?) = morr(eu|er|eram|e|em)|mortes?
piorou|piorar|pioraram = melhorou|melhorar|melhoraram
avanc(ou|ar|aram|a|am|os?) = recu(ou|ar|aram|a|am|os?)|retroced(eu|er|eram|e|em)|retrocessos?
manteve|mantiveram|manter|mantem|mantid[oa]s? = suspend(eu|er|eram|e|em)|suspens[oa]s?|cancel(ou|ar|aram|a|am|ad[oa]s?)|revog(ou|ar|aram|a|am|ad[oa]s?)
atras(ou|ar|aram|a|am|ad[oa]s?|os?) = adiant(ou|ar|aram|a|am|ad[oa]s?)|antecip(ou|ar|aram|a|am|ad[oa]s?)
public[oa]s? = privad[oa]s?|particular(es)?
gratuit[oa]s?|gratis = pag[oa]s?
interior(es)?|intern[oa]s?|internamente = exterior(es)?|extern[oa]s?|externamente
dentro = fora
~acima = abaixo
~antes = depois|apos
direit[oa]s? = esquerd[oa]s?
~norte = sul
~leste = oeste
masculin[oa]s? = feminin[oa]s?
maxim[oa]s? = minim[oa]s?
~superior(es)? = inferior(es)?
otimistas?|otimismo = pessimistas?|pessimismo
vantage(m|ns) = desvantage(m|ns)
amig[oa]s? = inimig[oa]s?
aliad[oa]s? = adversari[oa]s?|rivais|rival
paz = guerra
saudave(l|is)|sadi[oa]s? = doentes?
temporari[oa]s?|provisori[oa]s? = permanentes?|definitiv[oa]s?
voluntari[oa]s? = obrigatori[oa]s?|forcad[oa]s?
opcional|opcionais|facultativ[oa]s? = obrigatori[oa]s?
simples = complex[oa]s?|complicad[oa]s?
barat[oa]s? = car[oa]s?
majoritari[oa]s?|maioria = minoritari[oa]s?|minoria
unanimes?|unanimidade = dividid[oa]s?
credores? = devedores?
"""
_PREFIX = re.compile(r"(?:in|im|ir|i|des)(?=[a-z]{5})")
# "imposto", "informado", "investido": the short word is another word, and the long one is no denial of it
_NO_DENIAL = re.compile(r"(?:impost|import|inform|invest|incorpor|inclin|inspir|instal|insist|inscri|intens|desenvol|descobert|destac|descri|"
                        r"desempenh|desport|despert|destin|desment|instant|instit|intent|invoc|indic|inflam|impress|implant|impuls|irrit)")
_DENIAL = frozenset("nao nem nunca jamais sem nenhum nenhuma ninguem tampouco deixou deixar deixaram falta ausencia pouco pouca poucos poucas".split())
_WORD = re.compile(r"[^\W\d_]+(?:-[^\W\d_]+)*|\d+")
_IN_FAVOUR = re.compile(r"\b(?:a|em) (?:favor|defesa) (?=d)", re.I)
_SMALL = frozenset("a o as os um uma uns umas de do da dos das em no na nos nas ao aos por pelo pela pelos pelas para pra com que se e ou the "
                   "foi e era sao foram ser esta estava ficou seu sua seus suas ele ela eles elas isso este esta esse essa como ja mais muito".split())


def _forms(pattern: str) -> list[str]:
    """Every word that a pattern of the list stands for: "ric[oa]s?" is "rico", "ricos", "rica", "ricas"."""
    whole, out, k = [], [""], 0
    while k < len(pattern):
        c, k = pattern[k], k + 1
        if c == "|":
            whole, out = whole + out, [""]
            continue
        if c == "(":
            depth, start = 1, k
            while depth:
                depth, k = depth + {"(": 1, ")": -1}.get(pattern[k], 0), k + 1
            part = _forms(pattern[start:k - 1])
        elif c == "[":
            end = pattern.index("]", k)
            part, k = list(pattern[k:end]), end + 1
        else:
            part = [c]
        if pattern[k:k + 1] == "?":
            part, k = [*part, ""], k + 1
        out = [x + y for x in out for y in part]
    return whole + out


@lru_cache(maxsize=1)
def _table() -> dict[str, tuple[tuple[int, int, bool], ...]]:
    """folded word -> (pair, which side, whether the sides may trade) for every pair it is in."""
    found: dict[str, list] = {}
    for n, line in enumerate(_PAIRS.strip().splitlines()):
        for side, pattern in enumerate(line.lstrip("~").split(" = ")):
            for word in dict.fromkeys(_forms(pattern)):
                found.setdefault(word, []).append((n, side, line[0] == "~"))
    return {w: tuple(v) for w, v in found.items()}


def _sides(word: str) -> tuple[tuple[int, int, bool], ...]:
    return _table().get(word, ())


def _denied(one: str, other: str) -> bool:
    """"legal" and "ilegal", "suficiente" and "insuficiente"."""
    short, long = sorted((one, other), key=len)
    return len(short) >= 5 and long.endswith(short) and bool(_PREFIX.fullmatch(long[:-len(short)]) or long[:-len(short)] in
                                                             {"in", "im", "ir", "des"} or long[0] == "i" and long[1:] == short and short[0] in "lmn") and not _NO_DENIAL.match(long)


_folded = lru_cache(maxsize=1 << 15)(fold)


@lru_cache(maxsize=256)
def _read(sentence: str) -> list[tuple[str, str]]:
    """(word, folded word) of a sentence; not to be changed by who asks for it."""
    return [(w, _folded(w)) for w in _WORD.findall(_IN_FAVOUR.sub("afavorde ", sentence) if "a" in sentence and ("favor" in sentence or "defesa" in sentence) else sentence)]


def _near(row: list[tuple[str, str]], at: int, step: int, many: int = 2) -> list[str]:
    """The stems of the ``many`` words of content nearest to ``at`` on one side."""
    out, k = [], at + step
    while 0 <= k < len(row) and len(out) < many and abs(k - at) <= 1 + 2 * many:
        if row[k][1] not in _SMALL and row[k][1] not in _DENIAL:
            out.append(stem(row[k][1]))
        k += step
    return out


def _governs(row: list[tuple[str, str]], at: int) -> bool:
    """"antes de sair", "após sair", and not "dias antes, saiu"."""
    return row[at][1] == "apos" or at + 1 < len(row) and row[at + 1][1] in ("de", "do", "da", "dos", "das", "que")


def _denials(row: list[tuple[str, str]], at: int) -> int:
    return sum(w in _DENIAL for _, w in row[max(0, at - 4):at])


def _sides_traded(one, i: int, two, j: int) -> bool:
    """"Ana chegou antes de Rui" -> "Rui chegou depois de Ana": what was before is after now, and the other way round."""
    before, after = ({stem(w) for _, w in part if w not in _SMALL} for part in (one[:i], one[i + 1:]))
    return bool(set(_near(two, j, 1)) & (before - after) and set(_near(two, j, -1)) & (after - before))


def _same_place(one, i: int, two, j: int, pair, loose: bool) -> bool:
    """Whether the words beside the two places are the same; ``loose`` when nobody said that the sentences are the same one."""
    if {one[i][1], two[j][1]} & {"antes", "depois"} and _governs(one, i) != _governs(two, j):
        return False
    many = 4 if loose else 2
    left, left_too, right, right_too = (_near(row, at, step, many) for step in (-1, 1) for row, at in ((one, i), (two, j)))
    shared = len(set(left) & set(left_too)) + len(set(right) & set(right_too))
    if not shared or pair and pair[2] and _sides_traded(one, i, two, j):
        return False
    return not loose or shared >= 2 and (left[:1] == left_too[:1] != [] or right[:1] == right_too[:1] != [])


def turned(before: str, after: str, loose: bool = False) -> list[tuple[str, str]]:
    """The words that gave place to their opposite, as (word of ``before``, word of ``after``)."""
    one, two = _read(before), _read(after)
    have, given = Counter(w for _, w in one), Counter(w for _, w in two)
    gone = [k for k, (_, w) in enumerate(one) if given[w] < have[w]]
    come = [k for k, (_, w) in enumerate(two) if have[w] < given[w]]
    found, traded = [], []
    for i in gone:
        mine = _sides(one[i][1])
        for j in come:
            pair = next((s for s in mine for t in _sides(two[j][1]) if s[0] == t[0] and s[1] != t[1]), None)
            if pair is not None or _denied(one[i][1], two[j][1]):
                traded.append((i, j))
                if _same_place(one, i, two, j, pair, loose):
                    found.append((i, j))
    # an odd number of denials around the pair, or a second trade beside it, turns the sentence back
    kept = [(i, j) for i, j in found if _denials(one, i) % 2 == _denials(two, j) % 2
            and not any(x != i and y != j and abs(x - i) <= 3 and abs(y - j) <= 3 for x, y in traded)]
    out = []
    for i, j in kept:
        words = tuple(re.sub("^afavorde$", "a favor", w) for w in (one[i][0], two[j][0]))
        if words not in out:
            out.append(words)
    return out


class Source:
    """The words of the original: which of its words have an opposite, and beside what it uses each one."""

    def __init__(self, text: str) -> None:
        self.row = _read(text)
        self.words = {w for _, w in self.row}
        self.sides = {(n, side) for w in self.words for n, side, _ in _sides(w)}
        self.beside: dict[str, set[str]] = {}

    def may_be_turned(self, sentence: str) -> bool:
        """Whether a word of the sentence is the opposite of one of the original."""
        return any((n, 1 - side) in self.sides for _, w in _read(sentence) for n, side, _ in _sides(w)) or any(
            len(w) >= 5 and (any(p + w in self.words for p in ("in", "im", "ir", "des", *"i" * (w[0] in "lmn"))) or _PREFIX.match(w) and any(
                w[k:] in self.words for k in (1, 2, 3))) for _, w in _read(sentence))

    def has_it_there(self, word: str, sentence: str) -> bool:
        """Whether the original already uses the word, or another form of it, beside the same word: "renda alta" and "renda baixa"."""
        row, word = _read(sentence), fold(word.split()[-1] if word != "a favor" else "afavorde")
        alike = lambda w: stem(w) == stem(word) or {s[:2] for s in _sides(w)} & {s[:2] for s in _sides(word)}
        if word not in self.beside:
            self.beside[word] = {(step, s) for k, (_, w) in enumerate(self.row) if alike(w) for step in (-1, 1) for s in _near(self.row, k, step)[:1]}
        return any((step, s) in self.beside[word] for k, (_, w) in enumerate(row) if w == word for step in (-1, 1) for s in _near(row, k, step)[:1])
