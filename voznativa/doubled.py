"""A word written twice: is it a slip, or do both words belong to the text? (v0.31 T3)

PROOFREAD deleted the second of two equal words, and in published pages a third of those deletions spoiled what was right
("a densidade é dupla da da Rússia", "Morpho aega aega"). ``said_twice`` looks for a sign that the double is the text's own;
where there is one, a person decides. No sign: it is a slip, and is fixed as before.

The general sign is the vocabulary: people double by mistake the words they write all the time. A double of a word that is
not common Portuguese is a scientific name, a loan or a syllable. The other signs are about the words around it.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "common_words_pt_br.txt"      # scripts/build_common_words.py

_GRAMMAR = frozenset(
    "a o as os um uma uns umas e de da do das dos em na no nas nos por pela pelo pelas pelos com para que se como ou mas ao aos "
    "à às é são ser foi era seu sua seus suas entre sobre até desde contra quando onde também num numa sem mais já não nem lhe me "
    "te eu ele ela eles elas este esta esse essa isso isto".split())
_VERY_COMMON = 3000                      # as common as this, a word after a name is a slip and not a species
_ALSO_SPECIES = {"americana", "africana", "bar"}
_PORTUGUESE_ENDING = re.compile(
    r"(?:ções|ção|mente|[aei]ndo|[aei]ram|[aei]rão|avam?|iam?|am|[aei]ssem?|[ai]d[oa]s?|[aeiou]u|ões|dades?|[áéíóúâêôãõç]\w*)$")
_VERB_ENDING = re.compile(r"(?:ou|eu|iu|[^i]am|em|ndo|mente)$")
_TWO_LETTERS = frozenset("ar cá dá dê ir lá lê má pé pó pô só vê vi vá ti si km lo los las no ao há dó sé fé nó nu".split())
_IDIOMS = frozenset("die that had is was you gran love quarto piano nem etc dito ora nada assim lá".split())      # "no quarto quarto", "os nem nem", "o dito dito"
_WITH_A = frozenset("boca corpo passo face cara gota ponta mano".split())           # "respiração boca boca": the "a" is missing
# "brincar de esconde esconde", "bala dum dum": names made of a word said twice, usually written with a hyphen
_GAMES = frozenset("esconde pega corre bate empurra puxa quebra troca mata pula mexe treme pisca roda gira cai rola agarra "
                   "esfrega pinga cola põe bota quero querê zero can chau tchau tom tam dum dam bam".split())
_IT_STOPS = re.compile(r"\b(?:ele|ela|você|gente|ninguém|quem|não|nunca|só|sempre|geralmente|mas|ônibus|autocarro|comboio|trem|"
                       r"carro|motorista)[ \t]+$", re.I)                             # "o ônibus para para um almoço"
_TITLE_BEFORE = re.compile(r"\b(?:Dra?|Sra?|Mrs?|Prof)\.[ \t]+$")                    # "o Dr. No no filme"
_HAVE_TO = re.compile(r"\bt(?:em|êm|inham?|eve|iveram|er|eria|erá)[ \t]+$", re.I)   # "tinha de de alguma forma frear"

_PIECE_BEFORE = re.compile(r"(?:[\u2010\u2011\u00ad]|[^\W\d_]['’.]|&\w*(?:tilde|acute|cedil|circ|grave|uml);|[\s(]\.|[^\s*]\*+)$")
#                          "entregou‑a a", "Xue'e e", "V. Ex.a a", "padr&atilde;o o", "o gTLD .com com"
_PIECE_AFTER = "\u00ad\u2010\u2011'´’"
_ITEM_BEFORE = re.compile(r"(?<![^\W_])(?<!;)[a-z]\)?,?[ \t]+$")                     # "d) e e)", "c, d e e do inciso"
_ITEM_AFTER = re.compile(r"\)|[ \t]+[b-df-np-z]\b(?!['’-])")                   # "e e)", "os planetas e e f"
_CLOSES = re.compile(r"[.,;:!?)=]| `")                                          # an article never comes before a full stop
_LINE_BEFORE = re.compile(r"(?:^|\n)[;:*#]*[ \t]*$")                              # a line of its own: the answers of an exercise
_LINE_AFTER = re.compile(r"[ \t]*(?:\n|$)")
_LOAN = re.compile(r"[bcdfghjkpqtv]$|([a-qt-z])\1")                             # "long long", "all all": not spelt as Portuguese
_LETTERS = re.compile(r"\b(?:voga(?:l|is)|letras?(?! por letra)(?<!por letra)|alíneas?|ditongos?|nasa(?:l|is)|mudo|"
                      r"t[óô]nic[oa]s?|sílabas?|copista|escrito com|emprego d[oe]|circunflexo|agudo|fonemas?|sufixos?|"
                      r"prefixos?|na palavra)\b|/[^\W\d_]\w?/", re.I)
# "diferente da da capital": the noun is understood after the first word
_THAN = re.compile(
    r"(?:[,;:]|\b(?:diferen(?:te|ça|cia)s?|difere[mn]?\w{0,3}|diverg\w+|disting\w+(?:-se)?|distint[oa]s?|divers[oa]s?|"
    r"separad[oa]s?|desligad[oa]s?|próxim[oa]s?|longe|além|acima|dupl[ao]|dobro|tripl[ao]|metade|vez|exce[pç]\w+|deriv\w+|nível|"
    r"par|depois|antes|imitação|semelhantes?|parecid[oa]s?|igua(?:l|is)|tamanho|lugar|logar|conta|nome|outr[ao]|de um[ao]?|inferior(?:es)?|superior(?:es)?|"
    r"contrári[oa]|\d+[ \t]?%|quanto|do que|(?:aproxim|assemelh)\w+(?:-se)?)(?:[ \t]+(?:\w+mente|bastante|muito|pouco))?)[ \t]+$", re.I)
_SURNAMES_IN_DE = frozenset(
    "Beauvoir Blasio Boer Bonald Boor Broglie Brosse Bruijn Bruyn Bruyne Burgo Candolle Chirico Duve Gasperi Gaulle "
    "Gea Gennes Graaf Haan Havilland Jong Klerk Kock Kooning Lattre Laurentiis Leeuw Lesseps Luynes Maistre "
    "Maupassant Meuron Moivre Molay Momper Montfort Morgan Musset Nigris Niro Palma Perthes Prony Quincey Rham Rougé "
    "Ruyter Sade Sanctis Santis Saussure Sica Sitter Staël Valera Vaucouleurs Vere Vigny Vries Waal Wahl Witt".split())
_NAME_BEFORE = re.compile(r"(?<![\w-])(?:([A-ZÀ-Ý][a-zà-ÿ]+)|[A-Z][a-z]{0,2}\.)[ \t]+$")
_MEDIEVAL = re.compile(r"\b(?:en|con|non|quen|ben|gran|mui|muy|moller|ouve|sen|aquel|pera|ũa|hũa|huns|huã|omagen|sa|y|lle|vo|"
                       r"bõa|bõo|porend|od)\b", re.I)
_NASAL_TILDE = re.compile("[ẽĩũỹ]")
_ALONE_BEFORE = re.compile(r"(?:^|[\n,;:.!?()\[\]'\"“—–-])[ \t]*$")
_ALONE_AFTER = re.compile(r"[ \t]*(?:$|[\n,;:.!?()\[\]'\"”—–])")


@lru_cache(maxsize=1)
def common_words() -> dict[str, int]:
    """The 20,000 most common words of Portuguese pages, each with its place in the order."""
    return {w: i for i, w in enumerate(DATA.read_text(encoding="utf-8").split())}


def _in_verse(text: str, start: int, end: int) -> bool:
    """A short line among short lines that are not items of a list and mostly do not end in a full stop."""
    a, b = text.rfind("\n", 0, start) + 1, text.find("\n", end)
    b = len(text) if b < 0 else b
    line = text[a:b].strip()
    around = ([x.strip() for x in text[max(0, a - 600):a].split("\n") if x.strip()][-3:] + [line]
              + [x.strip() for x in text[b:b + 600].split("\n") if x.strip()][:3])
    if len(line) > 60 or len(around) < 4:
        return False
    short = [x for x in around if 6 <= len(x) <= 60 and not re.match(r"[*#|;:=\d…]", x)]
    return len(short) >= len(around) - 1 and sum(x[-1] == "." for x in short) <= len(short) / 2


def _old_language(text: str, start: int, end: int) -> bool:
    near = text[max(0, start - 400):end + 400]
    return (len({w.lower() for w in _MEDIEVAL.findall(near)}) >= 3
            or len(_NASAL_TILDE.findall(text[max(0, start - 300):end + 300])) >= 2)


def said_twice(text: str, start: int, end: int, *, old_spelling: bool = False) -> str | None:
    """A sign that both words of the double at ``text[start:end]`` belong to the text. ``piece``: there is no repeated word (one
    of the two is part of a longer one, or "cada um um"). ``name``: a species and its subspecies. ``choice``: any other sign.
    None: nothing says it is not a slip."""
    first, second = text[start:end].split()
    word, before, after = first.lower(), text[max(0, start - 160):start], text[end:end + 60]
    if _PIECE_BEFORE.search(before) or after[:1] and after[0] in _PIECE_AFTER:
        return "piece"
    if len(word) == 1 and (re.search(r"[/)°º–]$", before) or re.match(r"\(\w+\)\w", after)):
        # "aberto/a a uma", "regist(r)a a", "90°e e", "foi a a(c)triz"
        return "piece"
    if word in ("um", "uma") and re.search(r"\bcada[ \t]+$", before, re.I) and re.match(r"[ \t]+[\"“'‘(]?\w", after):
        return "piece"
    if word == "a" and re.match(r"[ \t]+[b-df-np-z]\b(?!['’.-])", after):          # "no intervalo de a a b"
        return "piece"
    if word == "e" and (_ITEM_BEFORE.search(before) or _ITEM_AFTER.match(after)):
        return "piece"
    if (word in ("a", "e", "o") and _LETTERS.search(before[-90:] + " | " + after[:40])
            or word in ("no", "nos") and re.match(r"\.[ \t]*\d", after)
            or not re.fullmatch(r"[a-zà-öø-ÿœ]+", word)
            or word in ("da", "do", "das", "dos") and _THAN.search(before) and not re.match(r"[ \t]+qua(?:l|is)\b", after)
            or word == "de" and _surname_in_de(text, before, after)
            or word == "dia" and re.search(r"\bo[ \t]+$", before) and re.match(r" d[eao]s?\b", after)
            or word in _GRAMMAR and word not in ("um", "uma", "é") and _CLOSES.match(after)
            or word in _GRAMMAR and _LINE_BEFORE.search(before) and _LINE_AFTER.match(after)
            or word == "de" and re.match(r" l[ao]s? [A-ZÀ-Ý]", after)                        # "o governo de de la Rúa"
            or word not in _GRAMMAR and re.search(r"\t|\s{3}", text[start:end])                                       # two columns of a table
            or word == "de" and _HAVE_TO.search(before) and re.match(r" (?:algum|cert|qualquer|nov[oa]\b|fa[c]?to\b)", after)
            or first[0].isupper() and _TITLE_BEFORE.search(before)
            or word == "para" and _IT_STOPS.search(before)
            or re.search(r"[âîûìòùè]$|áa", word) and word not in _GRAMMAR
            or word in ("alta", "média", "baixa") and re.search(r"\bclasses?\b", before[-60:])
            or word in _WITH_A or word in _GAMES or word in _IDIOMS or old_spelling or _old_language(text, start, end)):
        return "choice"
    if word in _GRAMMAR:
        return None
    common = common_words()
    place = common.get(word)
    name = _NAME_BEFORE.search(before)
    if name and len(word) >= 3 and word.isascii() and not _VERB_ENDING.search(word) and not re.search(r"[ai]d[oa]s$", word):
        genus = (name.group(1) or "").lower()
        if genus not in common and genus not in _GRAMMAR and (place is None or place >= _VERY_COMMON or word in _ALSO_SPECIES):
            return "name"
    if (len(word) == 2 and word not in _TWO_LETTERS
            or len(first) > 1 and first.isupper() and second.islower()                       # "(PIB pib)"
            or _LOAN.search(word)
            or place is None and not _PORTUGUESE_ENDING.search(word) or word != "km" and re.search("[kwy]", word)
            or _in_verse(text, start, end)
            or _ALONE_BEFORE.search(before) and _ALONE_AFTER.match(after)
            or len(word) > 3 and re.search(r"(?:\b[oa]s?|\b[aà]o?s?)[ \t]+$", before, re.I) and re.match(r"[.,;:]", after)
            or len(re.findall(r"(?<![\w-])" + word + r"[ \t]+" + word + r"\b", text, re.I)) > 1):
        return "choice"
    return None


def _surname_in_de(text: str, before: str, after: str) -> bool:
    """"Lei de de Havilland": a surname that starts with "de", known, or seen elsewhere in the text after a first name. After a
    capital ("o Duque de de Bourbon", "Eugénio de de Mello") the name has one "de"."""
    m = re.match(r" ([A-ZÀ-Ý]\w+)", after)
    if not m:
        return False
    return (m.group(1) in _SURNAMES_IN_DE
            or not re.search(r"\b[A-ZÀ-Ý]\w+[ \t]+$", before)
            and bool(re.search(r"\b[A-ZÀ-Ý][a-zà-ÿ]+[ \t]+de " + re.escape(m.group(1)) + r"\b", text)))
