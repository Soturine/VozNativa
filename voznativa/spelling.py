"""v0.67: a word written without its accent or cedilla ("a policia chegou", "nao", "votacao") and classic misspellings ("excessão", "atravez").

Only words that today's Portuguese does not have are pointed at: "esta", "pais" and "secretaria" are words, whatever the writer meant.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from . import oldspelling
from .slips import _cased
from .spans import _SENTENCE_START_RE

# In the counts of today's prose only because people leave the accent out there too
_NEVER_A_WORD = frozenset("sao nao dao apos vitimas vitima vitoria virus veiculo tecnicas paises maquinas lideres lider incluia incluiam incluiram incluido incluidos incluida incluidas heroi herois gas "
                          "estadio espanhois empresario dolares cientifico cientifica cientificas areas aniversario albuns album videos video audio radio sera ate mes juri dificil dai penalti penaltis bonus "
                          "camera misseis construiram substituido substituida atribuido cha propos simbolo especificas".split())
# Also a form of a verb ("ele publica", "eu duvido"): a slip only after a word that asks for a noun
_VERB_TOO = frozenset("sumaria instancia potencia amalgama publica publicas publico copia copias continuo continua negocio negocios influencia influencias noticia noticias duvida duvidas critico critica criticas celebre exercito deposito depositos transito premio premios "
                      "medico historia titulo circulo auxilio beneficio beneficios silencio vicio vicios sacrificio indicio indicios incendio exilio dialogo diagnostico pronuncia renuncia denuncia denuncias agencia comercio oficio estagio "
                      "calculo calculos catalogo modulo orbita anuncio anuncios inicio parodia termino musica habito habitos domestico pratico lirico fabrica fabricas maquina analise analises arbitro numero secretario plastico contrario equilibrio "
                      "divorcio premia sequencia sequencias evidencia evidencias referencia referencias providencia existencia licencia financia vario medio media ultimo legitimo legitima solicito valida valido liquido liquida fluido "
                      "comodo integra integro proposito principio principia principe odio obvio opera apostolo domino rotulo rotulos veiculo simbolo esta reune reuna distancia distancias experiencia experiencias indico destitui repudio previas perdoes sitia angustia calunia injuria copio principio sumario salario inventario refugio remedio contagio divida dividas regia perpetua perpetuo pacifica pacifico solida domestica estimulo intima intimo animo estatua angulo moveis mascara mascaras rapidos solitario patrimonio libero homologa homologas pecas taca tacas supero arbitra autentica autenticas celebres continuas diagnosticas dizima coreografa coreografo descontinua descontinuas descontinuo domesticas "
                      "estipulas explicito explicita explicitas filosofa filosofo formulas incomodo incomoda incomodos indices intermedio intermedias invalido invalida invalidas invalidos licita licitas liquidas maculas matriculas operas orbitas oxido parodias praticas prestigio privilegio pronuncias propicias regulo reinicio renuncias replicas trafego trafico tramite validas vivencias vomito concilio computo credito medicas copula ancoras assedio catalise premie plagio presidio resido suicidio tumulo vinculo vinculos volume".split())
_BEFORE_A_NOUN = re.compile(r"(?:^|[^\w])(?:[oa]s?|uma?|uns|umas|d[aeo]s?|n[ao]s?|pel[ao]s?|ao|aos|à|às|em|sem|com|por|para|est[ea]s?|ess[ea]s?|aquel[ea]s?|dest[ea]s?|dess[ea]s?|nest[ea]s?|ness[ea]s?|seus?|suas?|meus?|minhas?|noss[oa]s?|"
                            r"algu(?:m|ma|ns|mas)|nenhuma?|cada|tod[oa]s?|outr[oa]s?|primeir[oa]s?|segund[oa]s?|mesm[oa]s?|muit[oa]s?|pouc[oa]s?|dois|duas|tr[êe]s|v[áa]ri[oa]s|sob|sobre|entre|como|é|foi|ser)\s+$", re.I)
_OBJECT_OF_A_VERB = re.compile(r"(?<!\w)(?:[oa]s|nos|me|te|lhes?)\s+$", re.I)          # a plural that the word after it does not follow is a pronoun
_CUT_WORD = re.compile(r"(?<![\w'’])[b-df-hj-np-tv-z]\s$")
_A_SPECIES = re.compile(r"\b(?:[A-Z]\.|v\.|([A-Z][a-z]{2,}[aeismx]))\s+$")                                         # "C. sanguinea", "Fasciola hepatica"
# Latin, another language, a word the counts missed, or two words in one
_LEAVE = frozenset("dubio pro alo articulos superavit california libertaria incrimina linfoides monolito blastoporo poco irma estan pokemon pokemons linha sic etc pos pre fas fara dara dera cre fe tera poe pes pe ve la "
                   "grao graos sos sus nos vos pas tes cas tonus medium requiem hepatica teliosporos basidiosporos pa po ma cha merce maio bau estar vasa domini gloria historiae res rei per via tras te tu ha faze paes aureola caracter fieis "
                   "calcadas calcados calcado calcada loucas trocos lidia paria forcas romas suca saba sabas bales bones canada coupes gambas logos metis polio servio servios sopes vies desacredita reanima recaia tiria bumbas deficits editos mangakas gales maltes serias taxons infero traia extraia extraiam nomea revende conserta calca poem deja marques termitas ana isla asi loa porno ioruba avo grena taro plato raja treno uca "
                   "acude acudes agar angel augure augures baco bale buque buques cabaca cagado cagados carie destrocada destrocado dispares dubia forcado forcados ganza genica goes joao cesar juris lacado lapides leones lilas "
                   "maios maracas paleto palmares pareo parias patina platos pornos rajas roca rocas servias tao tenca trenos daimio daimios "
                   "acer ansia ansias boer boers caja cantones cipos corazon cumbia deco derbi derbis estudios etudes ima iman imanes julio kristang munus nee oscar oscares ras sec telson tilia tripe birmanes dao numenorianos regia bebes acessoria acessorias".split())
_NOT_A_PAST = frozenset("sera mascara mascaras colera satira vespera vesperas aspera operas inumeras camara camaras cameras cairam sairam contribuiram avancaram lancaram comecaram".split())
_ACUTE_FOR_CIRCUMFLEX = str.maketrans("âêô", "áéó")
# "corticoide", "heroico", "ideia", "proveem", "voo": the agreement of 2009 took the accent out, so the form with it is the old one
_SINCE_2009 = re.compile(r"(?:o[iï]d[eao]s?|[eo]ic[oa]s?|[eo]ias?|eem|oos?)$")
_WORD = re.compile(r"(?<![\w./@#:&=%-])[A-Za-zà-ú][a-zà-ú]+(?![\w@/=-]|\.\w)")
# With a capital, where a sentence starts, only the words that are never a name
_OPENERS = {w.capitalize(): w for w in "nao voce voces tambem entao ate alem porem ninguem alguem apos atraves estao excessão atravez talves infelismente felismente simplismente ultimamente sao abracos saudacoes informacoes agradeco peco ola".split()}
# ... and these only in a message of one sentence: "Ja" is German, "Ate" is English, "So" and "Ha" are names
_OPEN_A_MESSAGE = {w.capitalize(): w for w in "ja ate so ha".split()}


@lru_cache(maxsize=1)
def _accented() -> dict[str, str | None]:
    """Each form without accents -> the word it is, or None when it could be two."""
    known, by = oldspelling._words(), {}                        # "homenageá", of "homenageá-lo", is not a word of its own
    for word, (kind, level) in known.items():
        plain = word.translate(oldspelling._PLAIN)
        if kind == "current" and plain != word and "ü" not in word and not _SINCE_2009.search(plain) and not (word[-1] in "áêíô" and known.get(plain + "r")):
            by.setdefault(plain, []).append((level, word))
    out = {}
    for plain, words in by.items():
        if known.get(plain, ("",))[0] == "current" and plain not in _NEVER_A_WORD:
            continue
        top = max(level for level, _ in words)
        if top < min(1, known.get(plain, ("", 0))[1]) or re.search("[aei]ra[sm]?$", plain) and plain not in _NOT_A_PAST or len(plain) == 2 and plain not in ("ja", "so"):
            continue                                            # "ama" is not "amá"; "falara" is a past, not only "falará"
        likely = {word for level, word in words if level == top}
        likely -= {word.translate(_ACUTE_FOR_CIRCUMFLEX) for word in likely if set(word) & set("âêô")}       # "gênero" and "género": the first
        out[plain] = likely.pop() if len(likely) == 1 else None
    return out


_MISSPELT = {wrong: right for right, forms in json.loads((Path(__file__).resolve().parent / "data" / "misspellings_pt_br.json").read_text(encoding="utf-8"))["words"].items()
             for wrong in forms.split()}
# Small words of English, and of Spanish, that the other list leaves out because one of them alone may be a slip in Portuguese ("la na praça")
_NOT_HERE = frozenset("in at by an or its his her we you it be".split())
_SPANISH = frozenset("la lo su sus en con sin un una el los las y".split())
_SURELY_SPANISH = frozenset("en el los las del y una muy El En Los Las Del Universidad Facultad è che della degli".split())
# What tells that the words around are Latin ("do termo latino carie", "a contrario sensu"), or of a book or a law of before 1943 ("Lisboa, 1875", "d'este reino", "teem")
_LATIN = re.compile(r"\blati(?:m|n[oa]s?)\b|\b(?:sensu|opinio|nomina|nomen|motu|pater|senatus|ist|und)\b|\b(?:ssp|subsp|var)\.", re.I)
# "do francês dolmen", "La familia", and the English of records and films: "home video", "radio edit"
_CITED = re.compile(r"\b(?:franc[êe]s|ingl[êe]s|espanhol|castelhano|italiano|alem[ãa]o|[Ll][aeo]|[Ii]l|di|du|des)\s+$")
_ANOTHER_WORD = re.compile(r"\b(?:é|foi|ser|está|são|sendo|e)\s+dividas?$", re.I)          # "é divida em três", of "dividida"
_IN_ENGLISH_TOO = frozenset("video videos radio radios audio album albums".split())
_BESIDE_IT = re.compile(r"(?:\b(?:home|music|lyric|live|google|full|motion|official|digital)\s+\S+|\S+[ —-]+(?:games?|on|edits?|mix|streams?|frames?|versions?|remix|enhanced|live|clips?|players?|single|city|show|tracks?|house))$", re.I)
_OF_ITS_TIME = re.compile(r"\b1(?:[5-8]\d|9[0-3])\d\b|\b[dn]['’](?:es[ts]|aquel|el|um)|\bteem\b", re.I)
_CODE_OF_A_LANGUAGE = re.compile(r"\[[a-z]{2}\s*(?:\]|,\s*\w+\])")
_PUT_BY_THE_EDITOR = re.compile(r"\[[a-zà-ú]{4,}\]")
_OF_A_COUNTRY = frozenset("frances ingles portugues japones chines holandes escoces irlandes".split())
_MANY_BEFORE = re.compile(r"[a-zà-ú]{3,}[aeo]s\s+$")
_PLAIN_WORD = re.compile(r"[A-Za-zà-ú]+")


@lru_cache(maxsize=1)
def _all_forms() -> frozenset[str]:
    return frozenset(_accented()).union(_MISSPELT, _OPENERS, _OPEN_A_MESSAGE).difference(_LEAVE)


def _english(text: str, start: int, end: int) -> bool:
    before = re.search(r"\S+\s+$", text[:start])
    after = re.match(r"[\s—-]+[^\W\d_]+", text[end:])
    return bool(before and _BESIDE_IT.search(before[0] + text[start:end]) or after and _BESIDE_IT.search(text[start:end] + after[0]))


# v0.69: only in running prose. Lists, headings, cards and quotations are where titles, other languages and old books are
_NOT_PROSE = re.compile(r"\s*(?:[*#|;{]|==|[\w ]+\s=\s)")
_SMALL = frozenset("não uma um são os as do da dos das em no na nos nas ao aos à às pelo pela que é foi com para por mais seu sua seus suas ele ela eles elas você eu meu minha isso este esta esse essa ou se como mas quando também já muito foram ser está "
                   "nao voce tambem ja sao esta".split())
_YEAR_OF_OLD = re.compile(r"\b1(?:[5-8]\d|9[0-3])\d\b")
_MADE_IN_PORTUGUESE = re.compile(r"(?:[aei]ram|[ae]va[m]?|ei|ou|ções|ção|mente|ões|inh[oa]s?|ndo|sse[m]?)$")
_SENTENCE_ENDS = re.compile(r"[.!?…]\s|\n")
_WHOLE = re.compile(r"[^\W\d_]+(?:['’-][^\W\d_]+)*")


_ENGLISH = frozenset("what is the much many are can do not of to and this that with was were have has long".split())


# "eu peco por excesso" (pecar), "Peco Energy"; "Ola Toivonen marcou" is a name, "Ola Maria, tudo bem?" a greeting, and "a ola" the wave of a crowd
_NOT_AS = {"peco": re.compile(r"\s+(?:por|em|contra|quando|se|ao|pel[oa]s?|n[oa]s?|[A-ZÀ-Ú]\w*)\b"), "ola": re.compile(r"\s+[A-ZÀ-Ú][\w-]*(?!\s*[,!.:?]|[\w-])")}


def _whole_message(text: str, left: int, start: int, end: int, right: re.Match | None) -> bool:
    """v0.78: "Ele nao veio.", "Obrigado pela atencao.": a short sentence, closed, in which every other word is of Portuguese."""
    stop = right.start() + 1 if right else len(text)
    said = text[left:stop].strip()
    if not said[:1].isupper() or right and right[0] == "\n" or said[-1:] not in ".!?…":
        return False
    others = [w.lower() for w in _WHOLE.findall(text[left:start]) + _WHOLE.findall(text[end:stop]) if len(w) > 1]
    if not 0 < len(others) <= 12 or not (_SPANISH - {"su", "no"} | _SURELY_SPANISH | _NOT_HERE | _ENGLISH).isdisjoint(others) or not all(w in _SMALL or w in oldspelling._words() or w in _all_forms() or _MADE_IN_PORTUGUESE.search(w) for w in others):
        return False
    # a message that is this sentence and no more was written to be read as Portuguese; inside a longer text it may be a title or a line in another language
    return len(said) >= len(text.strip()) or text[start:end].lower() in _NEVER_A_WORD or any(w in _SMALL and w not in _SPANISH_TOO or _MADE_IN_PORTUGUESE.search(w) for w in others)


# Small words that Spanish and Italian have as well: "La historia es para todos"
_SPANISH_TOO = frozenset("para no nos se como mas ser esta este por a o e que as os da un una".split())


# v0.89: words that neither Spanish, Italian, Latin nor English has. Three of them make the sentence Portuguese, whatever "divs", "android" or "refresh" stands in it
_ONLY_HERE = frozenset("não nao você voce vocês voces é são uma com do dos das em ao aos pelo pela pelos pelas à às num numa no na nos nas meu minha meus minhas seu isso isto esse essa esses essas foi tem têm mas eu ele ela eles elas também tambem "
                       "já ja quando quais então entao estou está estão estava fazer faço preciso quero consigo posso pode tenho muito mais ou até ate alguém alguem algum alguma nenhum nenhuma ser sem qual onde porque pois apenas só ainda gostaria obrigado".split())
_THEIRS_TOO = frozenset("no na nos nas do em ser qual ou mais ate das tem num".split())      # each of these another language has: they do not count alone

# With the accent they are Portuguese, and without it nothing else has them
_NO_OTHER_LANGUAGE = frozenset("nao voce voces tambem alguem ninguem porem entao estao atraves funcao funcoes botao usuario usuarios codigo codigos variavel variaveis pagina paginas possivel necessario conteudo conteudos duvida duvidas".split())


_BESIDE_ENGLISH = (_ENGLISH | _NOT_HERE | frozenset("on and far under over the of ses tes des les et il lo gli".split())) - {"do", "a"}
_FOREIGN_END = re.compile(r"[a-zéèêô]{4,}(?:tions?|eurs?|eaux|ness)$")


def surely_portuguese(text: str, start: int, end: int) -> bool:
    """Whether the sentence is Portuguese beyond doubt, and so is the word just before (or just after, when nothing comes before)."""
    left = max((m.end() for m in _SENTENCE_ENDS.finditer(text, max(0, start - 300), start)), default=max(0, start - 300))
    right = _SENTENCE_ENDS.search(text, end, end + 300)
    before, after = _WHOLE.findall(text[left:start]), _WHOLE.findall(text[end:right.start() if right else end + 300])
    here = {w.lower() for w in before + after} & _ONLY_HERE
    if len(here) < 3 or len(here - _THEIRS_TOO) < 2:
        return False
    if any(w in _BESIDE_ENGLISH or _FOREIGN_END.search(w) for w in map(str.lower, before[-1:] + after[:1])):
        return False                                            # "and so on"
    if text[start:end].lower() in _NO_OTHER_LANGUAGE:
        return True
    near = before[-1] if before and re.search(r"[\w'’-]\s+$", text[:start]) else after[0] if after and re.match(r"\s+\w", text[end:]) else ""
    if before and near is before[-1] and len(before) == 1 and (len(near) == 1 or near[1:].islower()):
        near = near.lower()                                     # v0.92: "Eu ja usei o z-index": the first word of the sentence
    return near.islower() and (near in _ONLY_HERE or oldspelling.is_current(near))


def _in_prose(text: str, start: int, end: int) -> bool:
    """Whether the word stands in a sentence of today's Portuguese: not in a list, a heading, a card, a quotation or a title, nor beside words nobody knows."""
    if _NOT_PROSE.match(text, text.rfind("\n", 0, start) + 1):
        return False
    before, near = text[max(0, start - 400):start], text[max(0, start - 150):end + 150]
    if before.count("“") > before.count("”") or before.count("«") > before.count("»") or text.count('"', text.rfind("\n", 0, start) + 1, start) % 2 or _YEAR_OF_OLD.search(near):
        return False
    left = max((m.end() for m in _SENTENCE_ENDS.finditer(text, max(0, start - 600), start)), default=max(0, start - 600))
    right = _SENTENCE_ENDS.search(text, end)
    words = _WHOLE.findall(text[left:start]) , _WHOLE.findall(text[end:right.start() if right else end + 600])
    others = {w for w in words[0] + words[1] if w.islower()}
    if _whole_message(text, left, start, end, right) and not (words[0] and words[0][-1][:1].isupper() and len(words[0]) > 1):
        return True
    if len(_SMALL & others) < 2 and sum(len(w) > 2 and (w in _SMALL or w in _all_forms() or oldspelling.is_current(w) or _MADE_IN_PORTUGUESE.search(w) is not None) for w in others) < 2:
        return False
    if text[start:end].lower() not in _NEVER_A_WORD and any(len(w) > 2 and w.islower() and w not in _all_forms() and not oldspelling._is_known(w) and not _MADE_IN_PORTUGUESE.search(w)
                                                            for w in words[0][-2:] + words[1][:2]) and not surely_portuguese(text, start, end):
        return False
    return not (len(words[0]) > 1 and words[0][-1][:1].isupper() and text[start - 1].isspace() and re.search(r"[^\W\d_]\s+$", text[:start]))      # "Vinlad insula"


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each such word of a text."""
    if _all_forms().isdisjoint(_PLAIN_WORD.findall(text)):
        return []
    out, known, around = [], _accented(), None

    def add(kind: str, m: re.Match, fix: str | None) -> None:
        fix = fix and _cased(fix, m[0])
        out.append((kind, *m.span(), f"'{m[0]}' is written '{fix}'" if fix else f"'{m[0]}' lacks an accent", fix))

    for m in _WORD.finditer(text):
        word = _OPENERS.get(m[0], m[0])
        if m[0] in _OPEN_A_MESSAGE and not text[:m.start()].strip() and _whole_message(text, 0, *m.span(), _SENTENCE_ENDS.search(text.strip(), m.end())):
            word = _OPEN_A_MESSAGE[m[0]]
        right = _MISSPELT.get(word)
        if m[0].lower() in _NOT_AS and _NOT_AS[m[0].lower()].match(text, m.end()) or m[0] == "ola":
            continue
        if word != m[0] and not _SENTENCE_START_RE.search(text[:m.start()]):
            continue
        if not right and (word not in known or word in _LEAVE or word in _VERB_TOO and not _BEFORE_A_NOUN.search(text[max(0, m.start() - 16):m.start()])):
            continue
        if word in _VERB_TOO and word[-1] != "s" and _OBJECT_OF_A_VERB.search(text[max(0, m.start() - 6):m.start()]) or _CUT_WORD.search(text[max(0, m.start() - 3):m.start()]):
            continue                                            # v0.71: "o que os angustia", "as distancia das outras"; "índices de p so", of "peso"
        if word == "manha" and re.search(r"\bchei[oa]s?\s+de\s+$", text[max(0, m.start() - 14):m.start()], re.I) or word == "substancia" and re.match(r"\s+(?:a|o|as|os|um|uma)\s", text[m.end():m.end() + 6]) and not re.search(
                r"\b(?:a|as|uma|da|na|pela|essa|esta|sua|de|outra|nova)\s+$", text[max(0, m.start() - 8):m.start()], re.I):
            continue                                            # v0.71: "cheias de manha"; "esse percurso substancia a análise"
        genus = _A_SPECIES.search(text[max(0, m.start() - 24):m.start()])
        if genus and (genus[1] or "").lower() not in oldspelling._words() or not {"\xad", "•", "¬"}.isdisjoint((text[m.start() - 1:m.start()], text[m.end():m.end() + 1])) or text.count("`", 0, m.start()) % 2:
            continue                                            # "C. sanguinea"; a word cut at the end of a line; code
        if text[:m.start()].endswith(("<", "</")) and re.match(r"[\s/>]", text[m.end():]):
            continue                                            # "<video controls>", "</video>": the name of an HTML tag
        if _LATIN.search(text[max(0, m.start() - 100):m.end() + 40]) or oldspelling.was_written_so(word) and _OF_ITS_TIME.search(text[max(0, m.start() - 200):m.end() + 200]):
            continue
        if _CITED.search(text[max(0, m.start() - 14):m.start()]) or _ANOTHER_WORD.search(text[max(0, m.start() - 12):m.end()]) or word in _IN_ENGLISH_TOO and _english(text, *m.span()):
            continue
        if word in ("republica", "publica") and re.match(r"\s+(?:[oa]s?|uma?|[a-zà-ú]{4,}s)\s", text[m.end():]) and re.search(r"[A-ZÀ-Ú][a-zà-ú]+ $", text[:m.start()]):
            continue                                            # "Amaral republica citações": he does
        if len(word) < 4 and _CODE_OF_A_LANGUAGE.match(text[max(0, m.start() - 1):m.end() + 6]) or len(_PUT_BY_THE_EDITOR.findall(text[max(0, m.start() - 200):m.end() + 200])) > 1 or word in _OF_A_COUNTRY and _MANY_BEFORE.search(
                text[max(0, m.start() - 24):m.start()]):
            continue                                            # v0.76: "[ja]", in Japanese; "[cinco] ordens de tejolo"; "leitores frances" lacks more than the accent
        if word == "distancia" and re.search(r"\b(?:que|não)\s+[oa]\s+$", text[:m.start()]) or word.endswith("ncias") and re.search(r"\b(?:[od]os|n?os|aos|[snv]e?[uo]s|nossos|esses|estes)\s+$", text[:m.start()], re.I) or m[0][:1].isupper() and re.match(r"\s+[A-ZÀ-Ý][a-zà-ÿ]+s\b", text[m.end():]):
            continue                                            # v0.79: "uma origem que a distancia da mãe"; "seus referencias" (referenciais); "Voces Bolivianas"
        if word == "digito" and not re.match(r"\s+a\s+d[ií]gito", text[m.end():]) and (re.search(r"\b(?:eu|quando|se|vez que|sempre que|não|nao|também|navegador)\s+$", text[max(0, m.start() - 12):m.start()], re.I) or re.match(
                r"\s+(?:[\"“'‘]|(?:os?|as?|um|uma|esses?|essas?|isso|algo|algum|alguma|qualquer)\s)", text[m.end():]) and not re.search(r"(?:\b(?:o|um|do|no|cada|último|ultimo|primeiro|segundo|ser|seja|dígito|digito a)|[ºª°])\s+$", text[max(0, m.start() - 12):m.start()], re.I)):
            continue                                            # v0.89: "quando digito o valor", of "digitar"
        if word == "so" and re.search(r"\b(?:o|do|no|ao|meu|seu|teu|outro|este|esse|cada|qual|sistema)\s+$", text[max(0, m.start() - 10):m.start()], re.I):
            continue                                            # v0.89: "o meu so", the operating system
        if word == "camara" and re.search(r"[A-ZÀ-Ú][a-zà-ú]+ $", text[:m.start()]):
            continue                                            # a surname: "Luís camara"
        if around is None:
            around = [(w[0], w.start()) for w in oldspelling._TOKEN.finditer(text)]
        at = next((i for i, (_, start) in enumerate(around) if start == m.start()), None)
        wide = [] if at is None else [w for w, _ in around[max(0, at - 10):at + 11]]
        beside = [] if at is None else [w for w, _ in around[max(0, at - 5):at] + around[at + 1:at + 6]]
        if at is not None and not right and word not in _NEVER_A_WORD and any(w.islower() and len(w) > 3 and w not in _all_forms() and not oldspelling._is_known(w) for w, _ in around[max(0, at - 1):at + 2]) and not surely_portuguese(text, *m.span()):
            continue                                            # "kanku dai", "lo so spiegare"
        if at is None or (oldspelling.in_another_language(beside) or not _NOT_HERE.isdisjoint(beside)) and not surely_portuguese(text, *m.span()) or not _SURELY_SPANISH.isdisjoint(wide) or len(_SPANISH.intersection(beside)) > 1:
            continue
        if not _in_prose(text, *m.span()):
            continue
        if right:
            add("misspelling", m, right)
        elif word == "socias" and re.search(r"(?:[eo]s|\bmídias|\bmidias|ências|íticas)\s+$", text[max(0, m.start() - 8):m.start()]):
            add("misspelling", m, "sociais")                    # v0.76: "os meios socias"
        elif word == "empresarias" and re.search(r"(?:des|ões|ias|ças|as)\s+$", text[max(0, m.start() - 6):m.start()]) and not _BEFORE_A_NOUN.search(text[max(0, m.start() - 16):m.start()]):
            add("misspelling", m, "empresariais")               # v0.89: "atividades empresarias"
        elif word == "presidencias" and not _BEFORE_A_NOUN.search(text[max(0, m.start() - 16):m.start()]):
            add("misspelling", m, "presidenciais")              # "eleições presidencias"
        else:
            add("missing_accent", m, known[word])
    return out
