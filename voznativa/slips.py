"""v0.64: slips common in student writing that no rule pointed at.

"Ainda sim passou", "existe a séculos", "graças as doações", "os alunos tem", "pelo metais", "destaca-se as obras", "foi realizado a venda",
"de das duas". Every one is a suggestion: the form is nearly always wrong, and the person still decides.
"""
from __future__ import annotations

import re
from functools import lru_cache

from . import oldspelling

# A line that ends in "de" or "com" goes on in the next one ("o fator de\ntodas as pessoas precisa"): no sentence starts there
_GOES_ON = "".join(rf"(?<!\s{word}\n)" for word in "de do da dos das em no na nos nas com para por pelo pela sobre entre sem".split())
_START = rf"(?:^|(?<=[.;:!?(–—\n]\s)|(?<=[.;:!?(–—\n“\"«])|(?<=,\s)){_GOES_ON}"
_STILL = re.compile(r"(?<![\w-])(?P<at>ainda (?-i:sim|SIM))\b(?!\s*[,.;:!?…\"”)]|\s*$)", re.I)

# "existe a séculos", "a algum tempo": time gone by. Not "de meses a anos", "a dias da prova", "a anos-luz", "de tempos a tempos"
_BARE_TIME = re.compile(r"(?<![\w-])(?P<at>a)\s+(?:(?:algum|bastante|pouco|tanto)\s+tempo|séculos|décadas|milênios|anos|meses|semanas)\b(?![-–]|\s+(?:d[aeo]s?|luz|atrás|antes|depois|após|mais|menos|seguid[oa]s|à|a|na\s+pris\w+|(?:ou|e)\s+(?:até\s+)?(?:anos|séculos|décadas|meses|semanas|dias)|\w+(?:iores|inte?s|uros|uras|ivis|ários|árias)|[ivx]+)\b)", re.I)
_TO_A_TIME = re.compile(r"(?:\b(?:anos?|m[eê]s(?:es)?|dias?|semanas?|horas?|minutos?|segundos?|décadas?|séculos?|milênios?|tempos?|instantes?|\w+(?:ad|íd|it|ost|es)[oa]s?|\w+(?:vel|veis)|prazo|\w+r-l[oa]s?|\w+[êáôí]-l[oa]s?|relação|comparação|relativ[oa]s?|cond[ea]n\w+(?:\s+\w+)?|mud\w+|n[oa]s|respeito|quanto|devido|graças|frente|igual|iguais|"
                        r"superior(?:es)?|inferior(?:es)?|equival\w+|corresp\w+|cheg\w+|lev\w+|remont\w+|refer\w+|resist\w+|sobreviv\w+|limit\w+|estend\w+|dur\w+|vari\w+|pass\w+|até|e|ou|de|d[ao]s?|em|por|para|com|daqui|dali|daí|não|mais|menos)|\d|%|[,(:;–—-])\s*$", re.I)

# What asks for "a" and stands before "as" or "os": with the article it is "às", "aos"
_WANTS_A = re.compile(rf"(?:\b(?P<word>graças|(?:em|com)\s+relação|em\s+comparação|em\s+oposição|referentes?|rumo|semelhantes?|equivalentes?|pertencentes?|inferiores|superiores|relativ[oa]s?|"
                      rf"relacionad[oa]s?|adaptad[oa]s?|destinad[oa]s?|associad[oa]s?|dedicad[oa]s?|voltad[oa]s?|submetid[oa]s?)|{_START}quanto)\s+(?P<at>as|os)\s+(?=(?P<next>[^\W\d_]+))", re.I)
# "a que estão associados os fenômenos": what agrees with the noun after it may be the verb of that noun. "Destinados as áreas" may not
_AGREES = re.compile(r"[dv][oa]s$|(?:ente|ante)s$|ores$", re.I)
_ENDS_AND_ARTICLE = tuple(f"{end} {article} " for end in ("graças", "ação", "ição", "nto", "umo", "nte", "ntes", "lente", "ores", "ivo", "iva", "ivos", "ivas", "ado", "ada", "ados", "adas", "ido", "ida", "idos", "idas") for article in ("as", "os"))
_AFTER_COMPARING = frozenset("de do da dos das demais outros outras que".split())

_THEY = r"(?:os|as|muit[oa]s|vári[oa]s|algu(?:ns|mas)|divers[oa]s|ess[ea]s|est[ea]s|aquel[ea]s|outr[oa]s|tod[oa]s\s+[oa]s|seus|suas|meus|minhas|nossos|nossas)"
# Where a subject may start: a sentence, or right after a word that opens a clause
_OPENS = rf"(?:{_START}|(?<=(?<!\bdo)(?<!\bDo)\sque\s)|(?<=\bse\s)|(?<=\bmas\s)|(?<=\bpois\s)|(?<=\bporque\s)|(?<=\bquando\s)|(?<=\bonde\s)|(?<=\bcomo\s)|(?<=\benquanto\s)|(?<=\bembora\s)|(?<=\bainda\s)|(?<=\btambém\s))"
_HAVE = re.compile(rf"{_OPENS}(?P<who>{_THEY}\s+(?P<noun>[a-zà-ú-]+s)(?:\s+(?P<adj>[a-zà-ú-]+s))?|eles|elas|vocês|todos|todas|ambos|ambas)\s+(?:(?:também|já|não|só|ainda|sempre|nunca|apenas|geralmente|normalmente)\s+)?(?P<at>tem|vem|contém|mantém|obtém|detém|provém|retém|convém|intervém)\b", re.I)
_THEY_HAVE = {"tem": "têm", "vem": "vêm", "contém": "contêm", "mantém": "mantêm", "obtém": "obtêm", "detém": "detêm", "provém": "provêm", "retém": "retêm", "convém": "convêm", "intervém": "intervêm"}
# "As vezes tem" wants "às vezes"; "todos os dias tem aula" has no subject
_WHEN = frozenset("vezes dias anos meses semanas noites tardes manhãs horas segundas terças quartas quintas sextas sábados domingos feriados férias épocas mais menos".split())

_ONE = r"(?:d[oa]|n[oa]|pel[oa]|ao|ess[ea]|est[ea]|dess[ea]|dest[ea]|ness[ea]|nest[ea])"
_ONE_OF_MANY = re.compile(rf"(?<![\w-])(?P<at>(?P<one>{_ONE})\s+(?P<noun>[a-zà-ú]{{4,}}s))\b(?!-)")
_LOOKS_PLURAL = frozenset("cosmos deus blues multitarefas news simples menos mais demais pais reais atrás através detrás antes depois três dois seis lápis ônibus vírus campus tênis cais país mês gás bis plus status corpus bônus ânus ônus vênus atlas aids herpes "
                          "diabetes pires oásis chassis tórax marques jamais aliás quais tais cães dias duas várias muitos muitas poucos poucas todos todas ambos ambas outros outras entes trans libertadores palmeiras imigrantes bandeirantes americanas".split())
_SINGULAR = (("ões", ("ão",)), ("ães", ("ão",)), ("ais", ("al",)), ("éis", ("el",)), ("eis", ("el", "il")), ("óis", ("ol",)), ("uis", ("ul",)), ("ns", ("m",)), ("ores", ("or",)), ("ares", ("ar",)), ("eres", ("er",)),
             ("izes", ("iz",)), ("ozes", ("oz",)), ("ses", ("s", "se")), ("s", ("",)))

_ITSELF = re.compile(r"(?<![\w-])(?P<at>(?P<verb>destac|observ|not|cri|utiliz|us|realiz|identific|verific|aplic|analis|adot|adicion|consider|constat|elabor|coloc|compar|vend|constru|perceb|obt|faz|vê)(?P<end>a|ou|e|eu|iu|ói|ém|eve|)-se)"
                     r"\s+(?P<many>[oa]s|algu(?:ns|mas)|muit[oa]s|vári[oa]s|divers[oa]s|dois|duas|três|quatro)\s+(?P<noun>[a-zà-ú-]+s)\b", re.I)
_BOTH = {"a": "am", "ou": "aram", "e": "em", "eu": "eram", "iu": "íram"}

_DONE = re.compile(r"\b(?P<be>foi|é|será|seria|sendo|ser|está|estava|sido)\s+(?P<at>(?P<stem>realizad|feit|efetuad|iniciad|criad|construíd|elaborad|desenvolvid|propost|inclus|aprovad|definid|utilizad|apresentad|produzid|sugerid|observad|verificad|solicitad|registrad|identificad|determinad|encontrad)o)"
                   r"\s+a\s+(?P<noun>[a-zà-ú]+(?:ção|são|dade|agem|ência|ância|ura|ise))\b", re.I)

_NOBODY_YET = re.compile(rf"(?:{_START}|\b(?:também|já|não|ainda|onde|quando|e|porque|pois|se)\s+)$", re.I)

_TWICE = re.compile(r"(?<![\w-])(?P<at>de)\s+(?P<of>(?-i:d)[ao]s?|dess[ea]s?|dest[ea]s?|del[ea]s?)\s+(?=[a-zà-ú])|(?<![\w-])(?P<in>em)\s+(?P<on>(?-i:n)(?:[ao]|as)|ness[ea]s?|nest[ea]s?)\s+(?=[a-zà-ú])", re.I)

# "Em no máximo dez dias"; "a morte de dos Santos", a surname; "de dos mil", in Spanish
_NOT_TWICE = re.compile(r"(?i:em)\s+no\s+(?:m[áa]ximo|m[íi]nimo|contest)\b|(?i:de)\s+(?:dos\s+(?:Santos|Reis|Anjos|Passos|mil|cien|millones|billones)|d[ao]\s+(?:[Vv]inci|Silva|Gama|Costa|Cunha|Fonseca|Val|Valle|Carmo))\b")


def _is_plural(word: str) -> bool:
    """Whether the word is the plural of one today's prose has: "metais", and not "lápis" nor "atrás"."""
    if word in _LOOKS_PLURAL:
        return False
    for end, ones in _SINGULAR:
        if word.endswith(end):
            return any(len(word) - len(end) > 1 and oldspelling.is_current(word[:-len(end)] + one) for one in ones)
    return False


def _foreign(text: str, m: re.Match) -> bool:
    """Whether the passage is in another language, as ``oldspelling.in_another_language`` says, by the word list alone: the index
    without accents that one builds costs more than all these rules."""
    around = [w for w in re.findall(r"[^\W\d_]+", text[:m.start()])[-6:] + re.findall(r"[^\W\d_]+", text[m.end():])[:6] if w.islower()]
    return any(w in oldspelling._NOT_PORTUGUESE for w in around) or 2 * sum(len(w) > 3 and w not in oldspelling._words() for w in around) >= max(len(around), 3)


def _cased(word: str, like: str) -> str:
    return word.upper() if len(like) > 1 and like.isupper() else word[0].upper() + word[1:] if like[:1].isupper() else word


@lru_cache(maxsize=2)                                           # the three modules of slips ask for the same sentence, one after the other
@lru_cache(maxsize=4)                                                    # every family of rules asks for the same sentence
def _flat(text: str) -> str:
    """The sentence in small letters, with one space between words and at both ends: what the signs of each rule are looked up in."""
    return " " + " ".join(text.lower().split()) + " "


_WORD = re.compile(r"[^\W\d_]+")


@lru_cache(maxsize=4)
def _word_set(text: str) -> frozenset[str]:
    """The words of the sentence, in small letters: a rule whose words are not here has nothing to look for."""
    return frozenset(_WORD.findall(_flat(text)))


def _finder(text: str, low: str):
    """``seen(pattern, *signs)``: the matches in ``text``, without the search when no sign is in ``low``, as in most sentences."""
    def seen(pattern: re.Pattern, *signs: str):
        for sign in signs:                                      # a plain loop: this runs some thirty times for each sentence
            if sign in low:
                return pattern.finditer(text)
        return ()
    return seen


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each slip of a sentence."""
    out, low = [], _flat(text)

    seen = _finder(text, low)

    for m in seen(_STILL, "ainda sim"):
        out.append(("ainda_assim", *m.span("at"), "'ainda sim': what gives the idea of 'even so' is 'ainda assim'", _cased("ainda assim", m["at"])))
    for m in _BARE_TIME.finditer(text):
        if text[:m.start()].strip() and not _TO_A_TIME.search(text[:m.start()]):
            out.append(("ha_time", *m.span("at"), f"'{m[0]}': time gone by is written with 'há'", _cased("há", m["at"])))
    for m in seen(_WANTS_A, *_ENDS_AND_ARTICLE):
        word, article = (m["word"] or "quanto").lower(), m["at"].lower()
        if word.endswith("do") and re.search(r"\b(?:t[eê]m|tenham?|tenhamos|tínhamos|tivessem?|tinham?|ter|terem|teriam?|terão|tendo|teve|haviam?|haver|haja|hajam|houvessem?)\s+$", text[:m.start()], re.I):
            continue                                            # "tem relacionado os filhos"
        if word.startswith("relativ") and re.search(r"\b(?:torn|deix|faz)[a-zê]*\s+$", text[:m.start()], re.I):
            continue                                            # v0.93: "podem tornar relativas as medidas"
        if word == "quanto" and re.match(r"\W*quanto\s+[oa]s\s[^?]*\?\W*$", text, re.I):
            continue                                            # v0.79: "Quanto os presidentes pressionam?"
        if "Relação" in m[0] or word == "quanto" and re.search(r"\b(?:tanto|tão|tant[oa]s)\b", text[:m.start()], re.I):
            continue
        if _AGREES.search(word) and word[-2:] == article and not (word.startswith("relativ")) or word in ("inferiores", "superiores", "semelhantes", "equivalentes", "pertencentes", "referentes") and m["next"].lower() not in _AFTER_COMPARING \
                or word == "semelhante" and re.search(r"\b(?:de\s+)?(?:forma|modo|maneira)\s*$", text[:m.start()], re.I):
            continue
        right = {"as": "às", "os": "aos"}[article]
        out.append(("lost_crase", *m.span("at"), f"'{' '.join(m[0].split())}': the word before it asks for 'a', which joins the article ('{right}')", _cased(right, m["at"])))
    for m in seen(_HAVE, " tem", " vem", "tém", "vém"):
        noun = (m["noun"] or "").lower()
        if not noun or noun not in _WHEN and _is_plural(noun):
            out.append(("plural_accent", *m.span("at"), f"'{m['who']} {m['at']}': with a plural subject it is '{_THEY_HAVE[m['at'].lower()]}'", _cased(_THEY_HAVE[m["at"].lower()], m["at"])))
    for m in _ONE_OF_MANY.finditer(text):
        if re.match(r"es[st]", m["one"]) and re.search(r"[ai]d[oa]s$", m["noun"]) or _foreign(text, m):
            continue                                            # "a obra por este enviada"
        if re.match(r"d(?:[ao]s$|aquel|ess|est)", m["noun"], re.I) or m["one"].lower() in ("desse", "deste") and re.search(r"\bque\s+(?:[^\W\d_]+\s+){1,4}$", text[:m.start("at")]):
            continue                                            # v0.71: "um aumento no daquelas que"; "para que a ministra desse evidências"
        if m["noun"].lower() in ("logos", "whats", "polis", "calhas", "communitas") or m["one"] == "no" and not oldspelling.is_current(m["noun"].lower()):
            continue                                            # v0.76: "do logos", "grupos do whats app", "no threats"
        if _is_plural(m["noun"]) and m["noun"] != "libras":              # v0.71: "da libras", the sign language
            out.append(("number_clash", *m.span("at"), f"'{m['at']}': one word is singular and the other plural", None))
    for m in seen(_ITSELF, "-se "):
        if re.match(r"(?:anos|dias|meses|semanas|horas|séculos|décadas)\s+(?:depois|antes|mais|após)\b", m["noun"] + text[m.end():], re.I):
            continue                                            # "realizou-se dois anos depois"
        if _is_plural(m["noun"].lower()) and not re.search(r"\b(?:que|se|caso|você|vocês)\s+$", text[:m.start()], re.I):      # "peço que coloca-se": "colocasse"
            fix = m["verb"] + _BOTH[m["end"]] + "-se" if m["end"] in _BOTH and m["verb"].lower() not in ("obt", "vê", "faz") else None
            out.append(("passive_agreement", *m.span("at"), f"'{m[0]}': in formal writing the verb agrees with what follows, which is plural", fix))
    for m in seen(_DONE, "o a "):
        if m["noun"].lower() in ("temperatura", "distância", "altura", "pressão", "duração"):
            continue                                            # "é feito a temperatura ambiente"
        if m["stem"].lower() in ("propost", "apresentad") and not _NOBODY_YET.search(text[:m.start()]):
            continue                                            # "o texto deve ser proposto a eliminação": the text is what is proposed
        out.append(("participle_gender", *m.span("at"), f"'{m[0]}': the participle agrees with '{m['noun']}'; if the 'a' leads to who receives it, it is 'à'", m["stem"] + "a"))
    for m in seen(_TWICE, "de d", "em n"):
        if _foreign(text, m) or _NOT_TWICE.match(text[m.start():]) or m["of"] and re.search(r"\bmás\s+$", text[:m.start()], re.I):
            continue
        group = "at" if m["at"] else "in"
        if m[group].isupper() != (m["of"] or m["on"]).isupper():
            continue                                            # v0.76: "nos DE das disciplinas", the letters of something
        out.append(("double_preposition", m.start(group), m.end("of" if m["at"] else "on"), f"'{' '.join(m[0].split())}': the preposition is written twice", m["of"] or m["on"]))
    return out
