"""v0.75: words that do not agree and that passed unseen: "sua pernas", "bastante coisas", "as milhares de pessoas", "talvez ele vai", "estou aqui a
quatro anos". Every one is a suggestion."""
from __future__ import annotations

import re

from . import crase
from .slips import _cased, _flat, _is_plural, _word_set

_OWN = re.compile(r"(?<![\w-])(?P<at>seu|sua|meu|minha|teu|tua|nosso|nossa)\s+(?P<noun>[a-zà-ú]{4,}s)\b(?!-)")
_ONE_BEFORE = re.compile(r"(?<![\w-])(?:[oa]|um|uma|[dn][oa]|pel[oa]|ao|à|cada|ess[ea]|est[ea]|dess[ea]|dest[ea])\s+$", re.I)
_NOT_THINGS = frozenset("pais teus meus seus nossos deles delas estes estas esses essas nestas nestes nessas nesses destes destas desses dessas demais apenas simples menos mais antes depois através "
                        "ambos ambas vários várias alguns algumas boas bons próximos próximas respetivas respectivas respectivos novos novas próprios próprias grandes melhores maiores piores menores principais "
                        "graças lattes situs primeiros primeiras últimos últimas óculos parabéns costas férias núpcias bodas arredores afazeres víveres pêsames".split())
_VERB_END = re.compile(r"(?:[aei]mos|[aei]stes|[aeiou]is|[aei]sses?)$")

_ENOUGH = re.compile(r"(?<![\w-])(?P<at>bastante)\s+(?P<noun>[a-zà-ú]{4,}s)\b(?!-)", re.I)
_COUNTED = frozenset("pessoas coisas amigos amigas livros anos dias detalhes informações fontes erros problemas artigos jogos turistas elogios críticas semelhanças referências edições discussões horas ideias histórias músicas filmes "
                     "fotos imagens páginas textos trabalhos alunos alunas professores clientes perguntas respostas dúvidas mudanças diferenças mulheres homens crianças moradores empresas lojas casas carros exemplos palavras frases "
                     "gols pontos votos leitores editores usuários visitas vezes gastos ganhos dados casos países cidades".split())

_THOUSANDS = re.compile(r"(?<![\w-])(?P<at>as|umas|das|nas|às|pelas|algumas|várias|muitas|poucas|outras|essas|estas|aquelas|minhas|suas|duas)\s+(?=(?P<many>milhares|milhões)\b)", re.I)
_MALE = {"as": "os", "umas": "uns", "das": "dos", "nas": "nos", "às": "aos", "pelas": "pelos", "algumas": "alguns", "várias": "vários", "muitas": "muitos", "poucas": "poucos", "outras": "outros", "essas": "esses",
         "estas": "estes", "aquelas": "aqueles", "minhas": "meus", "suas": "seus", "duas": "dois"}

# "Estou aqui a quatro anos", "moro em Olinda a mais de 20 anos": how long it has been so
_SINCE = re.compile(r"(?<![\w-])(?:estou|estamos|está|estão|moro|mora|moramos|moram|trabalho|trabalha|trabalhamos|trabalham|vivo|vive|vivemos|vivem|existe|existem|conheço|conhece|conhecemos|edito|contribuo|colaboro|acompanho|espero|esperamos|aguardo|"
                    r"aguardamos|casad[oa]s?|namoro|namoram|estudo|jogo|toco|leciono|atuo|atua|uso|usamos|sofro|sofre)\s+(?:(?!de\b|para\b|por\b|daqui\b|até\b|vai\b|condenad|que\b|e\b|ou\b|apenas\b|dois\b|duas\b|três\b|quatro\b|cinco\b|seis\b)[^\W\d_]+\s+){0,3}(?P<at>a)\s+(?:mais\s+de\s+|quase\s+|cerca\s+de\s+|uns\s+|umas\s+)?"
                    r"(?:\d+|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|doze|quinze|vinte|trinta|quarenta|cinquenta|vários|várias|muitos|muitas|alguns|algumas|tantos|tantas)\s+(?:anos|meses|semanas|dias|séculos|décadas|horas)\b"
                    r"(?!\s*-?\s*(?:de\s+)?luz|\s+(?:d[aeo]s?|antes|atrás|depois|após|à|a|ou|e)\b)", re.I)

_THE_WORK = re.compile(r"(?<![\w-])(?:o|seu|meu|um|do|no|ao|de|este|esse|cada|limit\w+)\s+$", re.I)              # "limita o trabalho extra a 360 horas"

# After these the verb goes to the subjunctive
_MOOD = {"é": "seja", "está": "esteja", "tem": "tenha", "vai": "vá", "faz": "faça", "pode": "possa", "quer": "queira", "sabe": "saiba", "vem": "venha", "dá": "dê", "há": "haja", "são": "sejam", "estão": "estejam", "têm": "tenham",
         "fazem": "façam", "podem": "possam", "querem": "queiram", "sabem": "saibam", "vêm": "venham", "deve": "deva", "devem": "devam", "existe": "exista", "existem": "existam", "fica": "fique", "ficam": "fiquem", "precisa": "precise",
         "precisam": "precisem", "somos": "sejamos", "estamos": "estejamos", "temos": "tenhamos", "podemos": "possamos",
         "acho": "ache", "tenho": "tenha", "posso": "possa", "sei": "saiba", "quero": "queira", "preciso": "precise", "estou": "esteja", "faço": "faça", "vou": "vá", "conheço": "conheça", "uso": "use", "entendo": "entenda", "funciona": "funcione",
         "acontece": "aconteça", "aparece": "apareça", "parece": "pareça", "consigo": "consiga", "consegue": "consiga", "conseguem": "consigam", "gosto": "goste", "gosta": "goste"}
_OF_ONE = frozenset("é está tem vai faz pode quer sabe vem dá deve existe fica precisa".split())                    # "eles pode": two slips in one, no form is offered
_WHO = r"(?:(?P<who>eu|ele|ela|eles|elas|você|vocês|isso|isto|a\s+gente|(?:o|a|os|as|esse|essa|este|esta|esses|essas|estes|estas|seu|sua|seus|suas)\s+(?!que\b|contrário\b)[a-zà-ú]{3,})\s+)?(?:(?:não|já|também|ainda|só|sempre|nunca)\s+)?"
_OPENED = re.compile(r"(?:(?<![\w-])(?P<though>embora)|(?<![\w-])(?P<maybe>talvez)|(?:^|(?<=[.;:!?(,]\s)|(?<=[(])|(?<=\be\s)|(?<=\bmas\s))(?P<case>caso)|(?<![\w-])(?P<so>para\s+que|a\s+fim\s+de\s+que|sem\s+que|antes\s+que|contanto\s+que|a\s+menos\s+que|a\s+não\s+ser\s+que)|"
                     r"(?<![\w-])(?P<needs>(?:é|era|seria)\s+(?:muito\s+|mais\s+)?(?:importante|necessário|preciso|essencial|fundamental|recomendável|desejável|provável|possível|impossível)\s+que)|"
                     r"(?<![\w-])(?P<wish>(?:quero|queremos|querem|prefiro|preferimos|peço|pedimos|exijo|exige|exigem|proponho|recomendo|desejo|desejamos|tomara|duvido)\s+que))\s+"
                     rf"{_WHO}(?P<at>{'|'.join(sorted(_MOOD, key=len, reverse=True))})(?![\w-])", re.I)
_FOR_WHAT = re.compile(r"(?:aten\w+|alert\w+|apont\w+)\s+$", re.I)                                             # "aponta para que só tem um"
_SOME_TIME = re.compile(r"\s+(?:[^\W\d_]+\s+|\d+\s+){0,3}(?:horas?|dias?|semanas?|m[eê]s(?:es)?|anos?|décadas?|séculos?|tempos?)\b", re.I)
_WISH_ITSELF = re.compile(r"(?:^|[.,;:!?(]\s*|(?<![\w-])(?:eu|não|só|e|mas|também|sempre|te|lhe|vos)\s+)$", re.I)                    # "eu desejo que", and not "o grande desejo que ele tem"
_SAID_SOME_TIME_BEFORE = re.compile(r"(?<![\w-])(?:di(?:sse|z|zia)|disseram|afirm\w+|declar\w+|inform\w+|explic\w+|cont(?:ou|aram))\b[^,;:]*\s(?:dias?|semanas?|m[eê]s(?:es)?|anos?|horas?|minutos?|pouco)\s+$", re.I)      # "disse em uma entrevista dias antes que o país não pode continuar"
_SAID = re.compile(r"(?<![\w-])(?:ou|pouco|logo|já|como|di[tsz]\w*|mencion\w+|fal\w+|escrev\w+|escrit\w+|cit\w+|afirm\w+|explic\w+|inform\w+|coment\w+|coloqu\w+|vi|viu|vimos|visto|mostr\w+)\s+$", re.I)          # "é dito antes que o número é maior"
_IN_A_STATE = re.compile(r"\s+(?:(?:não|já|ainda|sempre|também|bem|muito|mais|um|pouco|quase|tão|completamente|totalmente|atualmente|agora|hoje)\s+)*(?:[^\W\d_]+(?:ndo|[aií]d[oa]s?|nte|vel|os[oa])|em|n[oa]s?|n[eu]ma?|entre|sob|sobre|com|sem|a|de|dentro|fora|longe|perto|próxim[oa]|certo|errado|pront[oa]|chei[oa]|presente|livre|vivo|viva|aqui|ali|lá)\b", re.I)
_BEING = re.compile(r"(?<![\w-])(?:é|são|foi|foram|era|eram|ser|serem|sendo|está|estão|estava|estavam|ficou|ficaram|parecem?)\s+$", re.I)
_MANY_WHO = re.compile(r"s$", re.I)
_GONE = re.compile(r"(?<![\w-])(?:ir|vai|vou|vão|foi|fui|foram|fomos|indo|ido|vá|iria|irá|ia|iam|mandou|mandar|mandaram)(?:-se)?\s+$", re.I)          # "ir embora é bom"


def _one_of(noun: str) -> str:
    """The singular of a plural noun, near enough to tell its gender."""
    for many, one in (("ções", "ção"), ("sões", "são"), ("xões", "xão"), ("ões", "ão"), ("ns", "m"), ("res", "r"), ("zes", "z")):
        if noun.endswith(many):
            return noun[:-len(many)] + one
    return noun[:-1]


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)
    for m in _OWN.finditer(text):
        noun = m["noun"]
        if noun in _NOT_THINGS or _VERB_END.search(noun) or not _is_plural(noun):
            continue
        female = crase._is_female(_one_of(noun))
        if female != m["at"].endswith("a"):
            continue                                            # "por desdita nossa alojados": the two do not belong together
        out.append(("owner_number", *m.span("at"), f"'{m['at']} {noun}': one word is singular and the other plural", m["at"] + "s" if not _ONE_BEFORE.search(text[:m.start()]) else None))
    if "bastante" in have:
        for m in _ENOUGH.finditer(text):
            if m["noun"].lower() in _COUNTED and not _BEING.search(text[:m.start()]):         # "foram bastante críticas da série"
                out.append(("bastante_plural", *m.span("at"), f"'{m['at']} {m['noun']}': 'bastante' that counts things agrees with them ('bastantes'), or 'muitos', 'muitas'", _cased("bastantes", m["at"])))
    if "milhares" in have or "milhões" in have:
        for m in _THOUSANDS.finditer(text):
            out.append(("thousand_gender", *m.span("at"), f"'{m['many'].lower()}' is masculine, whatever is counted", _cased(_MALE[m["at"].lower()], m["at"])))
    if "a" in have:
        for m in _SINCE.finditer(text):
            if re.match(r"trabalho|estudo|jogo|uso|namoro|toco", m[0], re.I) and _THE_WORK.search(text[:m.start()]):
                continue
            if re.search(r"\b(?:localizad|situad|distante|afastad)", m[0], re.I) or re.match(r"\s+(?:ao?\s+(?:norte|sul|leste|oeste)|de\s+(?:carro|barco|ônibus|avião|trem|viagem|caminhada|distância))\b", text[m.end():], re.I):
                continue                                        # "está localizada a duas horas ao norte da capital"
            out.append(("ha_time", *m.span("at"), "time gone by is written with 'há'", _cased("há", m["at"])))
    if any(w in low for w in ("embora ", "talvez ", "caso ", " que ")):
        for m in _OPENED.finditer(text):
            verb, who, after = m["at"].lower(), (m["who"] or "").lower(), text[m.end():]
            if m["though"] and _GONE.search(text[:m.start()]) or verb == "há" and _SOME_TIME.match(after) or verb.startswith("precisa") and " " in who:
                continue                                        # "vai embora é bom"; "embora há poucas horas tenha"; "embora a data precisa seja"
            if m["so"] and m["so"].lower().startswith("para") and (not who and verb not in ("podemos", "podem", "pode", "estamos", "temos") or text.rstrip().endswith("?") or _FOR_WHAT.search(text[:m.start()])):
                continue                                        # "para que é que existe?"
            if m["so"] and m["so"].lower().startswith("antes") and (_SAID.search(text[:m.start()]) or _SAID_SOME_TIME_BEFORE.search(text[:m.start()])) or m["wish"] and m["wish"].lower().startswith("desejo") and not _WISH_ITSELF.search(text[:m.start()]):
                continue
            if m["case"] and not who and not re.search(r",(?!\s*(?:diz|dizem|disse|disseram|afirm|segundo|conforme|garant|inform)\w*)", after):
                continue                                        # "Caso é sem gravidade", a headline: the case itself
            if re.match(r"[oa]\s+\w+[ae]m$", who):
                continue                                        # v0.76: "caso o façam estão sujeitos à multa"
            if verb == "dá" and re.match(r"\s+(?:próxima|última|mesma|outra|primeira)\b", after, re.I):
                continue                                        # "peço que dá próxima vez avise", of "da"
            if m["at"] == "São":
                continue                                        # "embora São Vicente tenha", "talvez São Paulo"
            if verb == "está" and not who and not _IN_A_STATE.match(after):
                continue                                        # "embora está rejeite a proposta", of "esta"
            if verb == "está" and (nxt := re.match(r"\s+([^\W\d_]+)", after)) and crase._is_female(nxt[1]) and not nxt[1].endswith("da"):
                continue                                        # "embora está opinião", of "esta"
            if verb == "preciso" and re.search(r"(?<![\w-])(?:é|foi|era|seja|será)\s+$", text[:m.start()], re.I):
                continue                                        # "é talvez preciso": needed
            right = _MOOD[verb]
            word = next(m[g] for g in ("though", "maybe", "case", "so", "needs", "wish") if m[g])
            out.append(("subjunctive", *m.span("at"), f"after '{' '.join(word.split())}' the verb goes to the subjunctive ('{right}')", None if _MANY_WHO.search(who) and verb in _OF_ONE else _cased(right, m["at"])))
    return out
