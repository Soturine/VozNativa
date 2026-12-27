"""v0.56: a source that quotes people in English or Spanish, and the summary that tells it in Portuguese.

A summary has to translate what it tells, and ``compare`` read the "3 de maio" of "May 3" and the "não" of "no one was allowed" as inventions.
Here the dates, amounts, denials and doubts of those passages are read in Portuguese, so that they count as said by the source. Nothing else is
translated: whether the summary tells the passage right is a question for whoever reads both.
"""
from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from functools import lru_cache

from . import oldspelling

# Small words of other languages that Portuguese does not have. "me", "por", "son", "se" and "la" would say nothing
_SMALL = frozenset("the of and to is was were that with for from this have has are his her they not be by on at an which who will would its their it or but had been we you he she my "
                   "el los las del y en una con sus al lo fue han pero muy más esta estos hay su le les et est dans pour sur pas avec ce sont aux nous vous je "
                   "der und ist nicht mit von den dem ein eine auf zu di che non per è della sono gli".split())
_PORTUGUESE = frozenset("o a os as do da dos das no na nos nas ao aos à às um uma e é que de em para com não se mais ou foi são ser pelo pela seu sua como mas ele ela isso "
                        "lhe até já também sobre entre".split())
_PIECE = re.compile(r"(?<=[.!?…])[\"”»’']?\s+|\n+|(?=[“«])|(?<=[”»])")
_WORD = re.compile(r"[^\W\d_]+")


def _is_foreign(piece: str) -> bool:
    words = _WORD.findall(re.sub(r"\bet al\b", " ", piece))
    if len(words) < 4:
        return False
    lower = [w.lower() for w in words]
    theirs, ours = [w for w in lower if w in _SMALL and w not in _PORTUGUESE], sum(w in _PORTUGUESE for w in lower)
    long = [w for w in words if w.islower() and len(w) > 3]
    unknown = sum(not oldspelling._is_known(w) for w in long) / len(long) if long else 0
    return len(long) > 2 and unknown >= .4 and len(theirs) > 0 or len(set(theirs)) > 1 and (len(theirs) > ours or unknown >= .2) \
        or len(long) > 3 and unknown >= .6


@lru_cache(maxsize=64)
def passages(text: str) -> tuple[str, ...]:
    """The pieces of the text that are not in Portuguese."""
    return tuple(p.strip() for p in _PIECE.split(text) if p and _is_foreign(p))


_MONTHS = {m: pt for names, pt in (
    ("january enero", "janeiro"), ("february febrero", "fevereiro"), ("march marzo", "março"), ("april abril", "abril"), ("may mayo", "maio"), ("june junio", "junho"),
    ("july julio", "julho"), ("august agosto", "agosto"), ("september septiembre setiembre", "setembro"), ("october octubre", "outubro"),
    ("november noviembre", "novembro"), ("december diciembre", "dezembro")) for m in names.split()}
_MONTH = "|".join(sorted(_MONTHS, key=len, reverse=True))
_WORDS = {w: pt for names, pt in (
    ("two dos", "dois"), ("three tres", "três"), ("four cuatro", "quatro"), ("five", "cinco"), ("six", "seis"), ("seven siete", "sete"), ("eight ocho", "oito"), ("nine nueve", "nove"),
    ("ten diez", "dez"), ("eleven once", "onze"), ("twelve doce", "doze"), ("thirteen trece", "treze"), ("fourteen catorce", "quatorze"), ("fifteen", "quinze"), ("sixteen dieciséis", "dezesseis"),
    ("seventeen diecisiete", "dezessete"), ("eighteen dieciocho", "dezoito"), ("nineteen diecinueve", "dezenove"), ("twenty veinte", "vinte"), ("thirty treinta", "trinta"),
    ("forty cuarenta", "quarenta"), ("fifty cincuenta", "cinquenta"), ("sixty", "sessenta"), ("seventy", "setenta"), ("eighty ochenta", "oitenta"), ("ninety noventa", "noventa"),
    ("hundred cien ciento", "cem"), ("thousand", "mil"), ("million millón millones", "milhões"), ("half mitad", "metade"),
    ("second seconds segundos", "segundos"), ("minute minutes", "minutos"), ("hour hours", "horas"), ("day days día días", "dias"), ("week weeks", "semanas"),
    ("month months mes", "meses"), ("year years año años", "anos"), ("percent", "por cento"), ("ciento", "cento"), ("dollars dólares", "dólares"), ("euros", "euros"),
    ("kilometers kilometres kilómetros", "quilômetros"), ("meters metres", "metros"), ("kilos kilograms", "quilos"),
    ("noon midday mediodía", "meio-dia"), ("midnight medianoche", "meia-noite"), ("today hoy", "hoje"), ("yesterday ayer", "ontem"), ("tomorrow", "amanhã"),
    ("monday mondays lunes", "segunda-feira"), ("tuesday tuesdays martes", "terça-feira"), ("wednesday wednesdays miércoles", "quarta-feira"), ("thursday thursdays jueves", "quinta-feira"),
    ("friday fridays viernes", "sexta-feira"), ("saturday saturdays", "sábado"), ("sunday sundays", "domingo")) for w in names.split()}
_ENGLISH = frozenset("the and of to is was were with for from this have has they not which who will would".split())
_A_WORD = re.compile(r"\b(?:" + "|".join(sorted(map(re.escape, _WORDS), key=len, reverse=True)) + r")\b", re.I)


_HOURS = "one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve"
_ONE = {"minute": "um minuto", "hour": "uma hora", "hora": "uma hora", "day": "um dia", "día": "um dia", "week": "uma semana", "semana": "uma semana", "month": "um mês", "mes": "um mês",
        "year": "um ano", "año": "um ano"}
_NEXT = {"week": "próxima semana", "month": "próximo mês", "year": "próximo ano"}


def _day(day: str, month: str, year: str | None) -> str:
    return f"{int(day)} de {_MONTHS[month.lower()]}" + (f" de {year}" if year else "")


def _clock(match) -> str:
    hour, minutes, half = int(match[1]), match[2] or "", match[3].lower()
    return f"{hour % 12 + (12 if half == 'p' else 0)}h{minutes}"


def in_portuguese(passage: str) -> str:
    """The passage with its dates, hours and amounts as Portuguese writes them; the rest stays as it is."""
    text = passage
    if any(w.lower() in _ENGLISH for w in _WORD.findall(text)):
        text = re.sub(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,])", lambda m: m[0].replace(",", "."), text)
        text = re.sub(r"(?<![\d.,])(\d+)\.(\d{1,2})(?![\d.])", r"\1,\2", text)
    text = re.sub(rf"\b({_MONTH})\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+(\d{{4}})\b)?", lambda m: _day(m[2], m[1], m[3]), text, flags=re.I)
    text = re.sub(rf"\b(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+|de\s+)?({_MONTH})\b(?:,?\s+(?:de[l]?\s+)?(\d{{4}})\b)?", lambda m: _day(m[1], m[2], m[3]), text, flags=re.I)
    text = re.sub(rf"\b({_MONTH})\s+(?:de[l]?\s+|of\s+)?(\d{{4}})\b", lambda m: f"{_MONTHS[m[1].lower()]} de {m[2]}", text, flags=re.I)
    text = re.sub(r"\b(1[0-2]|0?[1-9])(?::([0-5]\d))?\s?([ap])\.?m\b\.?", _clock, text, flags=re.I)
    text = re.sub(r"\b(\d{1,3})(?:\s*yrs?\b|[- ]years?[- ]old\b)", r"\1 anos", text, flags=re.I)
    text = re.sub(r"(?<!\w)#(\d{1,3})\b|\b(\d{1,3})(?:st|nd|rd|th)\b", lambda m: f"{m[1] or m[2]}º", text)
    text = re.sub(r"\b(\d{1,2}|" + _HOURS + r")\s+o\s?['’]\s?clock\b", lambda m: "às " + m[1] + " horas, " + m[1] + " hora" + "s" * (m[1].lower() not in ("1", "one")), text, flags=re.I)
    text = re.sub(r"\b(?:an?|one|un|una)\s+(minute|hour|day|week|month|year|mes|año|semana|hora|día)\b", lambda m: _ONE[m[1].lower()], text, flags=re.I)
    text = re.sub(r"\bnext\s+(week|month|year)\b", lambda m: _NEXT[m[1].lower()], text, flags=re.I)
    text = re.sub(r"\bmedio d[ií]a\b", "meio-dia", text, flags=re.I)
    text = re.sub(r"\bde la (?:mañana|madrugada)\b", "da manhã", text, flags=re.I)
    text = re.sub(r"\bde la tarde\b", "da tarde", text, flags=re.I)
    text = re.sub(r"\bde la noche\b", "da noite", text, flags=re.I)
    text = re.sub(r"\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)-(one|two|three|four|five|six|seven|eight|nine)\b",
                  lambda m: f"{_WORDS[m[1].lower()]} e {_WORDS.get(m[2].lower(), 'um')}", text, flags=re.I)
    return _A_WORD.sub(lambda m: _WORDS[m[0].lower()], text)


# An English or Spanish date is a date wherever it stands: "— Gaza Notifications (@…) January 15, 2025"
_DATED = re.compile(rf"\b(?:{_MONTH})\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}}\b|\b\d{{1,2}}(?:st|nd|rd|th)\s+(?:of\s+)?(?:{_MONTH})\b(?:,?\s+\d{{4}}\b)?", re.I)


def dates(text: str) -> list[str]:
    return [m[0] for m in _DATED.finditer(text)]


# Names whose Portuguese form does not look like the English or the Spanish one
_NAMES = {pt: set(names.split()) for pt, names in (row.split(": ") for row in """espanha: spain españa
alemanha: germany alemania|egito: egypt egipto|grecia: greece|inglaterra: england|holanda: netherlands holland|suecia: sweden|suica: switzerland suiza|noruega: norway|polonia: poland
hungria: hungary|turquia: turkey|libano: lebanon|jordania: jordan|marrocos: morocco marruecos|argelia: algeria|ucrania: ukraine|japao: japan japón|filipinas: philippines|gales: wales
pequim: beijing pekin pekín|londres: london|moscou: moscow moscú|bruxelas: brussels bruselas|genebra: geneva ginebra|atenas: athens|viena: vienna|varsovia: warsaw|havana: habana|cairo: cairo
estado: state|estados: states|unidos: united|unidas: united|nacoes: nations naciones|reino: kingdom|nova: new nueva|novo: new nuevo|norte: north|sul: south sur|leste: east este|oriente: east
oeste: west|ocidente: west|deus: god dios|alcorao: quran koran qur|corao: quran koran qur|biblia: bible|igreja: church iglesia|palacio: palace|praca: square plaza|rua: street calle|rio: river|mar: sea|ilha: island isla
ilhas: islands islas|artigo: article|lei: law ley|tribunal: court corte|suprema: supreme|supremo: supreme|parceria: partnership|acordo: agreement|governo: government gobierno|exercito: army ejército
policia: police|guerra: war|primeiro: prime|rei: king rey|rainha: queen reina|banco: bank|partido: party|uniao: union|direitos: rights derechos|humanos: human|mundo: world|mundial: world
saude: health salud|paz: peace|seguranca: security seguridad|justica: justice|liberdade: freedom liberty libertad|independencia: independence|exterior: foreign|exteriores: foreign|relacoes: affairs
negocios: affairs|defesa: defense defence|educacao: education|trabalho: labor labour work|desenvolvimento: development desarrollo|conselho: council|comissao: commission committee|comite: committee
dia: day|camara: chamber house|casa: house|branca: white|senado: senate|cidade: city town ciudad|universidade: university|escola: school escuela|livro: book libro|premio: prize award
natal: christmas navidad|pascoa: easter|ramada: ramadan ramadhan""".replace("\n", "|").split("|"))}
# Names that look alike and are not the same
_APART = frozenset(frozenset(pair.split()) for pair in ("austria australia", "iran iraque", "ira iraque", "niger nigeria", "eslovaquia eslovenia", "guiana guine", "dominica dominicana", "india indiana",
                                                        "congo gongo", "libia libano", "maurício mauritania", "mali malta"))


def _letters(word: str) -> str:
    """The word with the spellings Portuguese does not use brought to its own: "Turkmenistan", "Johannesburg", "Riyadh"."""
    bare = "".join(c for c in unicodedata.normalize("NFD", word.lower()) if c.isalpha())
    for theirs, ours in (("ph", "f"), ("sh", "x"), ("k", "c"), ("y", "i"), ("w", "v"), ("h", ""), ("tion", "cao"), ("cion", "cao")):
        bare = bare.replace(theirs, ours)
    return re.sub(r"(.)\1", r"\1", bare)


def names(text: str, name: str) -> bool:
    """Whether a passage in another language says the name: "Turcomenistão" for "Turkmenistan", "Espanha" for "Spain"."""
    said = {w.lower() for p in passages(text) for w in _WORD.findall(p)}
    ours = "".join(c for c in unicodedata.normalize("NFD", name.lower()) if c.isalpha())
    if _NAMES.get(ours, set()) & said:
        return True
    mine = _letters(name)
    return len(mine) > 3 and any(w[0] == mine[0] and abs(len(w) - len(mine)) < 4 and SequenceMatcher(None, mine, w).ratio() >= .8 and frozenset((mine, w)) not in _APART
                                 for w in {_letters(w) for w in said if len(w) > 3} if w)


_DENIAL = re.compile(r"\b(?:not|no|never|nobody|nothing|none|neither|nor|without|cannot|nunca|jamás|nadie|nada|ningun\w*|ningún|ni|sin|tampoco)\b|n['’]t\b", re.I)
_MAY = re.compile(r"\b(?:may|might|could|can|maybe|perhaps|possibl\w+|puede\w*|pued[ao]\w*|podr[ií]a\w*|quizás?|tal vez|posibl\w+)\b(?!\s+\d)", re.I)
_MUST = re.compile(r"\b(?:must|should|shall|ought|need(?:s|ed)?|ha(?:ve|s|d) to|deben?|deber[ií]a\w*|tienen? que|hay que)\b", re.I)
_HEARSAY = re.compile(r"\b(?:allegedly|reportedly|apparently|seems?|seemed|looks? like|supposed\w*|according to|parece\w*|supuest\w+|según|aparentemente)\b", re.I)
_LIKELY = re.compile(r"\b(?:probabl\w+|likely)\b", re.I)
_SAID = {"negation": _DENIAL, "modality.possibility": _MAY, "modality.obligation": _MUST, "modality.evidential": _HEARSAY, "modality.probability": _LIKELY}


def said(text: str, label: str) -> list[str]:
    """The passages in another language that deny, doubt or oblige, each as many times as it does."""
    pattern = _SAID.get(label)
    return [p for p in passages(text) for _ in pattern.findall(p)] if pattern else []


def share(passage: str, stems: set[str]) -> int:
    """How many words of a sentence in Portuguese the passage has with another ending: "governo" and "government", "religioso" and "religious"."""
    theirs = {_letters(w)[:4] for w in _WORD.findall(passage) if len(w) > 3}
    return len({s for s in (_letters(s)[:4] for s in stems) if len(s) == 4} & theirs)
