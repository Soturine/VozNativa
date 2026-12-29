"""v0.96: what a blind reading of 60 paragraphs showed that still went by: "será listado os pedidos", "nenhuma das soluções deram certo",
"caso ele quiser", "de onde vem essas informações", "vou te ajuda", "bem sucedido". Every one is a suggestion.
"""
from __future__ import annotations

import re

from . import oldspelling
from .slips import _cased, _flat, _word_set

_DET_MANY = r"(?:os|as|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|vári[oa]s|alguns|algumas|muit[oa]s|divers[oa]s|tod[oa]s\s+[oa]s|ess[ea]s|est[ea]s|outr[oa]s|(?:os|as)\s+(?:seguintes|mesm[oa]s|noss[oa]s|meus|minhas|seus|suas))"

# "Será listado os pedidos", "está sendo usado duas tabelas": the verb comes first, and what it speaks of is plural
_COMES_FIRST = re.compile(rf"(?:^|(?<=[.!?;:,]\s)|(?<=\be\s)|(?<=\bque\s)|(?<=\bonde\s)|(?<=\bquando\s)|(?<=\bnão\s)|(?<=\bpois\s)|(?<=\bmas\s)|(?<=\bdepois\s))(?P<at>(?P<be>será|seria|está\s+sendo|estava\s+sendo|vai\s+ser|deve\s+ser|pode\s+ser|foi|era|é)\s+(?P<stem>[a-zà-ú]{{2,}}[ai]d|feit|escrit|abert|dit|vist)o)\s+"
                          rf"(?P<many>{_DET_MANY})\s+(?P<noun>[a-zà-ú]{{3,}}s)(?![\w-])", re.I)
_BE_MANY = {"será": "serão", "seria": "seriam", "está sendo": "estão sendo", "estava sendo": "estavam sendo", "vai ser": "vão ser", "deve ser": "devem ser", "pode ser": "podem ser", "foi": "foram", "era": "eram", "é": "são"}

# "Nenhuma das soluções deram certo": the verb goes with "nenhuma"
_NOT_ONE = re.compile(r"(?<![\w-])(?P<who>nenhum|nenhuma|cada\s+um|cada\s+uma|qualquer\s+um|qualquer\s+uma)\s+(?:d[oa]s|dess[ea]s|dest[ea]s|del[ea]s|d[oa]s\s+(?:meus|minhas|seus|suas|noss[oa]s|dois|duas))(?:\s+[a-zà-ú]{3,}s)?\s+(?:(?:não|já|me|se|nos|também)\s+)?(?P<at>[a-zà-ú]{2,}(?:ram|vam|am|em|ão|êm))(?![\w-])", re.I)
_ONE_DOES = {"contem": "contém", "contêm": "contém", "mantem": "mantém", "mantêm": "mantém", "tem": "tem", "são": "é", "estão": "está", "foram": "foi", "vão": "vai", "têm": "tem", "podem": "pode", "devem": "deve", "fazem": "faz", "deram": "deu", "fizeram": "fez", "tiveram": "teve", "vieram": "veio", "puderam": "pôde", "disseram": "disse", "quiseram": "quis", "trouxeram": "trouxe",
             "sabem": "sabe", "querem": "quer", "vêm": "vem", "eram": "era", "tinham": "tinha", "estavam": "estava", "iam": "ia", "dão": "dá", "souberam": "soube", "houveram": "houve", "serão": "será", "terão": "terá", "estiveram": "esteve", "ficaram": "ficou"}

# "Caso ele quiser": after "caso" the verb is in another form
_IN_CASE = re.compile(r"(?<![\w-])caso\s+(?:(?:eu|ele|ela|eles|elas|você|vocês|vc|a\s+gente|alguém|algum|alguma|nenhum|nenhuma|não|já|também|ainda|isso|isto|(?:o|a|os|as|seu|sua|um|uma|esse|essa|este|esta|algum|alguma)\s+[a-zà-ú]{3,})\s+){0,3}"
                      r"(?P<at>tiver|tiverem|quiser|quiserem|puder|puderem|fizer|fizerem|estiver|estiverem|vier|vierem|souber|souberem|houver|for|forem|der|derem|disser|precisar|existir)(?![\w-])", re.I)
_SO_IT_IS = {"tiver": "tenha", "tiverem": "tenham", "quiser": "queira", "quiserem": "queiram", "puder": "possa", "puderem": "possam", "fizer": "faça", "fizerem": "façam", "estiver": "esteja", "estiverem": "estejam", "vier": "venha", "vierem": "venham",
             "souber": "saiba", "souberem": "saibam", "houver": "haja", "for": "seja", "forem": "sejam", "der": "dê", "derem": "deem", "disser": "diga", "precisar": "precise", "existir": "exista"}

# "De onde vem essas informações?"
_COMES = re.compile(rf"(?<![\w-])(?:de\s+onde|daí|dali|então|depois|agora|aí)\s+(?P<at>vem)\s+(?:{_DET_MANY})\s+[a-zà-ú]{{3,}}s(?![\w-])", re.I)
_WELL_DONE = re.compile(r"(?<![\w-])(?P<at>bem\s+(?P<word>sucedid[oa]s?))(?![\w-])", re.I)
_IS_DOING = re.compile(r"(?<![\w-])(?:sempre|só|também|ainda|já|não|agora|código|programa|sistema|projeto|erro|que|onde|quando)\s+(?P<at>esta)\s+(?P<next>[a-zà-ú]+[aeio]ndo)(?![\w-])", re.I)

# "O jogo trás novidades": from "trazer"
_BRINGS = re.compile(r"(?<![\w-])(?P<who>[a-zà-ú]{3,})\s+(?:(?:não|já|me|nos|te|também|só|sempre)\s+)?(?P<at>trás)\s+(?:o|os|as|um|uma|mais|muit[oa]s?|nov[oa]s?|vári[oa]s|algum|alguma|alguns|algumas|tod[oa]s?|ess[ea]s?|est[ea]s?|[a-zà-ú]{3,}s)(?![\w-])", re.I)
# "Vou te ajuda", "gostaria de sabe": the "r" that is not heard
_WILL = r"(?:vou|vai|vamos|vão|quero|quer|queria|queremos|querem|posso|pode|podem|podemos|poderia|poderiam|preciso|precisa|precisam|devo|deve|devem|consigo|consegue|conseguem|conseguir|gostaria\s+de|tentei|tenho\s+que|tem\s+que|tenho\s+de)"
_WILL_WORDS = frozenset(w for w in re.findall(r"[a-zà-ú]{3,}", _WILL) if w not in ("que", "de"))
_LOST_R = re.compile(rf"(?<![\w-]){_WILL}\s+(?:(?P<who>me|te|lhe|nos|se)\s+)?(?P<at>[a-zà-ú]{{3,}}[ae])(?![\w-])(?P<then>\s+(?:o|os|a|as|um|uma|uns|umas|meu|minha|meus|minhas|seu|sua|seus|suas|esse|essa|este|esta|isso|isto|como|se|que|com\s+(?:você|vocês|ele|ela))(?![\w-]))?", re.I)
# "Chegou os livros": who arrives is what comes after
_CAME = re.compile(r"(?:^|(?<=[.!?;:]\s)|(?<=\bmas\s)|(?<=\be\s)|(?<=\bquando\s)|(?<=\bainda\s)|(?<=\bjá\s)|(?<=\bsó\s))(?P<at>chegou|sobrou|faltou|falta|aconteceu|ocorreu|surgiu|apareceu|nasceu|morreu|sumiu)\s+(?:os|as)\s+(?:(?:meus|minhas|seus|suas|noss[oa]s|primeir[oa]s|nov[oa]s|outr[oa]s)\s+)?(?P<noun>[a-zà-ú]{3,}s)(?![\w-])", re.I)
_CAME_MANY = {"chegou": "chegaram", "sobrou": "sobraram", "faltou": "faltaram", "falta": "faltam", "aconteceu": "aconteceram", "ocorreu": "ocorreram", "surgiu": "surgiram", "apareceu": "apareceram", "nasceu": "nasceram", "morreu": "morreram", "sumiu": "sumiram"}
# "Preciso de um gráficos", "O valores não batem"
_ONE_OF_MANY = re.compile(r"(?<![\w-])(?P<det>um|uma|(?-i:O))\s+(?P<at>[a-zà-ú]{4,}s)(?![\w-])", re.I)
_LOOKS_MANY = frozenset("campus campos bônus bónus virus mecenas cosmos pathos páthos ethos temos pelos somos fomos vamos podemos pandas rails vocês reticências séries series deles delas desses dessas destes destas daqueles daquelas nesses nessas nestes nestas eles elas simples status aspas reles outros outras demais ademais depois antes através atrás apenas ambos ambas quantos quantas todos todas poucos poucas tantos tantas óculos parabéns pêsames férias costas dias vezes campos pires tênis lápis ônibus vírus menos mais atlas".split())
# "O que você quer resolve assim", "se não quer começa a procurar outro": two verbs, each of its own clause
_OPENS = re.compile(r"(?<![\w-])(?:que|quem|se|quando|onde|como)\s+(?:(?:eu|você|vc|ele|ela|a\s+gente|se|me|não|nao|só|também)\s+){0,3}$", re.I)
_NOT_CLIPPED = frozenset("pode deve para pela cada nada fora sobre entre ante mesma mesmo certa toda outra essa nessa dessa alguma nenhuma uma numa hoje agora sempre onde quase bastante sobe".split())


def _noun(word: str) -> bool:
    from .agreement import _has_plural
    return _has_plural(word, "masculine") or _has_plural(word, "feminine")


def _has(word: str, gender: str) -> bool:
    from .agreement import _has_plural
    return _has_plural(word, gender)


def _one(word: str) -> str | None:
    if word in _ONE_DOES:
        return _ONE_DOES[word]
    fix = word[:-4] + "ou" if word.endswith("aram") else word[:-3] + "u" if word.endswith(("eram", "iram")) else word[:-1] if word.endswith(("am", "em")) else None
    return fix if fix and oldspelling.is_current(fix) else None


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)

    def add(kind: str, m: re.Match, message: str, fix: str | None) -> None:
        if not m["at"].isupper():
            out.append((kind, *m.span("at"), message, fix and _cased(fix, m["at"])))

    for m in _COMES_FIRST.finditer(text) if any(w in have for w in ("será", "seria", "sendo", "ser")) else ():
        be, many = " ".join(m["be"].lower().split()), m["many"].lower()
        if be in ("foi", "era", "é") or m["noun"].lower() in ("vezes", "dias", "horas", "meses", "anos", "minutos", "segundos", "semanas"):
            continue                                            # the older rule says these
        gender = "a" if re.search(r"as$", many) else "o" if re.search(r"(?:os|es|dois|alguns)$", many) else None
        add("participle_number", m, f"'{' '.join(m[0].split())}': what follows is plural", gender and f"{_BE_MANY[be]} {m['stem'].lower()}{gender}s")
    if not have.isdisjoint(("nenhum", "nenhuma", "cada", "qualquer")):
        for m in _NOT_ONE.finditer(text):
            word = m["at"].lower()
            fix = _one(word)
            if fix and fix != word and not re.search(r"(?<![\w-])(?:de|em|para|com|por|a|sobre|entre|sob|do|no)\s+$", text[:m.start()], re.I):          # "os arquivos em cada um deles serão"
                add("verb_agreement", m, f"'{m['who']} … {m['at']}': the verb goes with '{m['who']}', which is one", fix)
    for m in _IN_CASE.finditer(text) if "caso" in have else ():
        if not re.search(r"(?<![\w-])(?:o|no|do|ao|um|este|esse|neste|nesse|deste|desse|pelo|qualquer|todo|outro|cada|se|seu|meu|teu|nosso|[uú]ltimo|primeiro|segundo|melhor|pior)\s+$", text[:m.start()], re.I):
            fix = _SO_IT_IS[m["at"].lower()]
            if re.match(r"\s+[a-zà-ú]{2,}[aei]r(?![\w-])", text[m.end():]):
                fix = {"for": "vá", "forem": "vão"}.get(m["at"].lower(), fix)          # "caso for salvar": "ir", not "ser"
            add("future_subjunctive", m, f"after 'caso' the form is '{fix}'", fix)
    for m in _COMES.finditer(text) if "vem" in have else ():
        add("plural_accent", m, "what comes is plural, so it is 'vêm'", "vêm")
    for m in _WELL_DONE.finditer(text) if "bem" in have else ():
        add("written_apart", m, "'bem' joins this word with a hyphen", f"bem-{m['word'].lower()}")
    for m in _IS_DOING.finditer(text) if "esta" in have else ():
        add("esta_estar", m, f"'esta {m['next']}': the verb is written with an accent ('está')", "está")
    for m in _BRINGS.finditer(text) if "trás" in have else ():
        if m["who"].lower() not in ("para", "pra", "por", "atrás", "detrás", "lá", "trás", "até", "desde", "sobre", "anos", "dias", "meses", "pouco", "tempo", "passo", "passos", "metros"):
            add("tras_traz", m, "from 'trazer' it is 'traz'", "traz")
    for m in _CAME.finditer(text) if not have.isdisjoint(_CAME_MANY) else ():
        if _noun(m["noun"].lower()[:-1]) or _noun(m["noun"].lower()[:-2]):
            add("verb_first", m, f"'{m['at']} … {m['noun']}': who does it is plural", _CAME_MANY[m["at"].lower()])
    for m in _ONE_OF_MANY.finditer(text) if not have.isdisjoint(("um", "uma", "o")) else ():
        det, word = m["det"].lower(), m["at"].lower()
        if word not in _LOOKS_MANY and oldspelling.is_current(word) and not word.endswith("ês") and m["at"][0].islower() and not re.match(r"\.\w|[(\[_/]", text[m.end():]) and not re.search(r"(?:mil|cento|cem|vinte|[a-z]+[ei]nta)\s+e\s+$", text[:m.start()], re.I) and _has(word[:-1], "feminine" if det == "uma" else "masculine"):
            add("number_clash", m, f"'{m[0]}': one word is singular and the other plural", None)
    for m in _LOST_R.finditer(text) if not have.isdisjoint(_WILL_WORDS) else ():
        word = m["at"].lower()
        if word in _NOT_CLIPPED or m[0].lower().startswith(word) or not oldspelling.is_current(word) or not oldspelling.is_current(word + "r") or not oldspelling.is_current(word[:-1] + ("ando" if word[-1] == "a" else "endo")) or _OPENS.search(text[:m.start()]) and not m[0].lower().startswith(("vou", "vai", "vamos", "vão")) \
                or m[0].lower().startswith("preciso") and ((m["who"] or "").lower() == "se" or re.search(r"(?<![\w-])ser\s+$", text[:m.start()])) or m[0].startswith("Podemos") and re.search(r"\w\s+$", text[:m.start()]) or _noun(word) and not (m["then"] or m["who"] and m["who"].lower() in ("me", "te", "lhe")):
            continue
        add("lost_r", m, f"'{' '.join(m[0].split())}': after this verb it is '{word}r'", word + "r")
    return out
