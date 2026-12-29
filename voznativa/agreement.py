"""v0.92: the agreement that gets lost after the noun: "as casas bonita", "as crianças ficaram feliz", "a reunião foi adiado", "ela ficou cansado",
"as duas menina", "os professor", "isso e importante". Every one is a suggestion.
"""
from __future__ import annotations

import re

from . import oldspelling
from .nearwords import _LIKE_A_PARTICIPLE, _plural_of
from .slips import _cased, _flat, _word_set

# Adjectives with "o" and "a", without their last letter; the ones that also say how something is done ("falam alto", "chegaram junto") stay out
_STEMS = (r"bonit|fei|velh|nov|lind|pequen|gord|magr|suj|chei|vazi|escur|pret|branc|vermelh|amarel|rox|frac|antig|modern|públic|econômic|negr|human|básic|eletrônic|históric|científic|"
          r"pront|quiet|viv|mort|solt|abert|cobert|ótim|péssim|perfeit|complet|necessári|obrigatóri|contrári|diári|vári|séri|ric|car|barat|cert|errad|sozinh|grávid|brasileir|estrangeir|"
          r"[a-zà-ú]{3,}[ai]d|[a-zà-ú]{2,}os|[a-zà-ú]{2,}ít|escrit|dit|feit|vist|eleit|impress|pres|satisfeit|inteir|típic|práctic|prátic|lógic|físic|químic|matemátic|automátic|polític")
# The ones with one form for both genders, and their plurals
_ONE_FORM = {w: w + "s" for w in ("grande importante diferente interessante inteligente triste contente alegre quente doente pobre independente presente ausente existente suficiente "
                                  "consciente responsável excelente elegante resistente permanente recente transparente constante brilhante leve livre verde seguinte").split()}
_ONE_FORM |= {w: w + "es" for w in ("feliz", "infeliz", "capaz", "incapaz", "maior", "menor", "superior", "inferior", "anterior", "posterior", "familiar", "popular", "escolar", "particular", "regular")}
_ONE_FORM |= {w: w[:-1] + "is" for w in ("igual social cultural nacional internacional ambiental especial principal atual normal digital mundial municipal estadual federal original natural pessoal profissional "
                                         "tradicional comercial industrial essencial fundamental emocional racial sexual manual mental legal ilegal").split()}
_ONE_FORM |= {w: w[:-2] + "eis" for w in ("fácil", "difícil", "útil", "inútil", "frágil")}
_ONE_FORM |= {"responsável": "responsáveis", "possível": "possíveis", "impossível": "impossíveis", "disponível": "disponíveis", "agradável": "agradáveis", "saudável": "saudáveis", "sustentável": "sustentáveis",
              "confortável": "confortáveis", "visível": "visíveis", "sensível": "sensíveis", "terrível": "terríveis", "incrível": "incríveis", "vulnerável": "vulneráveis", "jovem": "jovens", "ruim": "ruins", "comum": "comuns",
              "cruel": "cruéis", "fiel": "fiéis"}
_WITHOUT = "|".join(sorted(_ONE_FORM, key=len, reverse=True))
# Any other word with the ending of an adjective, if today's prose has its plural
_SHAPED = r"[a-zà-ú]{3,}(?:[ií]c[oa]|iv[oa]|[aá]ri[oa]|an[oa]|al|ante|ente|vel)"
_NOT_SHAPED = frozenset("""durante mediante perante diante adiante bastante gente dente somente semente mente cliente presente mal tal qual afinal sinal jornal canal capital local total natal hospital metal cristal
                           ano mano pano plano cano dano soprano arcano diário salário horário calendário cenário comentário dicionário secretário adversário empresário funcionário usuário operário bancário
                           fica pica rica dica explica indica significa aplica publica modifica dedica fabrica pratica critica motivo objetivo adjetivo arquivo relativo definitivo viva ativa motiva privativa semana banana cabana montanha americana
                           presidente frente ambiente acidente estudante comandante instante restaurante elefante amante gigante assaltante adolescente""".split())
_HOW = r"(?:(?:muito|mais|bem|tão|menos|pouco|bastante|super|meio|quase|sempre|totalmente|completamente|extremamente)\s+)?"
# What may come after for the adjective to be the end of its group: "os setores público e privado", "grande parte" are something else
_ENDS_HERE = (r"(?=\s*(?:[.;:!?)”\"]|$)|,\s+(?:e\s+|mas\s+|que\s+|porque\s+|pois\s+|eu\s+|ele\s+|ela\s+|o\s+|a\s+|os\s+|as\s+|por\s+|para\s+|com\s+|em\s+|quando\s+)|"
              r"\s+(?:de|d[oa]s?|em|n[oa]s?|n?um|n?uma|para|pra|por|pel[oa]s?|com|sem|sobre|entre|que|porque|pois|mas|quando|como|não|foi|foram|é|são|está|estão|era|eram|estava|estavam|ficou|ficaram|ficam|fica|"
              r"tem|têm|vai|vão|pode|podem|deve|devem|demais|ao|aos|à|às|desde|até|já|também|ainda|hoje|ontem|depois|antes|durante|após|sob|conforme|[a-zà-ú]{4,}mente|[a-zà-ú]{2,}(?:ou|eu|iu|am|aram|eram|iram|ava|avam))(?![\w-]))")
# Without a preposition: in "a vida das pessoas mais fácil" the adjective goes with "vida"
_MANY = r"(?P<det>os|as|dos|das|nos|nas|aos|às|pelos|pelas|meus|minhas|seus|suas|nossos|nossas|esses|essas|estes|estas|aqueles|aquelas|alguns|algumas|muitos|muitas|vários|várias|outros|outras|uns|umas|todos\s+os|todas\s+as)"
_AFTER_NOUN = re.compile(rf"(?<![\w-]){_MANY}\s+(?P<noun>[a-zà-ú]{{3,}}s)\s+{_HOW}(?P<at>(?P<stem>{_STEMS})(?P<end>[oa])|(?P<one>{_WITHOUT})|(?P<shape>{_SHAPED})){_ENDS_HERE}", re.I)
_WERE = r"(?P<be>são|eram|foram|serão|seriam|estão|estavam|estarão|ficaram|ficam|ficarão|ficavam|parecem|pareciam|continuam|continuaram|permanecem)"
_AFTER_VERB = re.compile(rf"(?<![\w/-]){_WERE}\s+{_HOW}(?P<at>(?P<stem>{_STEMS})(?P<end>[oa])|(?P<one>{_WITHOUT})|(?P<shape>{_SHAPED})){_ENDS_HERE}", re.I)
_DONE_TO = re.compile(rf"(?<![\w/-]){_WERE}\s+{_HOW}(?P<at>[a-zà-ú]{{3,}}[ai]d[oa]|escrit[oa]|feit[oa]|pag[oa]|entregue|descobert[oa]|salv[oa]|expresso)(?![\w(-])(?!\s+(?:um|uma|o|os|a\s+[a-zà-ú]+[ao])(?![\w-]))", re.I)
_WAS = r"(?P<be>é|era|foi|será|seria|está|estava|estará|ficou|fica|ficava|ficará|parece|parecia|continua|continuou|permanece)"
_ONE_GENDER = re.compile(rf"(?:^|(?<=[.!?;]\s)|(?<=,\s)|(?<=\bque\s)|(?<=\bmas\s)|(?<=\bporque\s)|(?<=\bquando\s))(?P<art>[oa]|ess[ea]|est[ea]|minha|meu|sua|seu|nossa|nosso|ele|ela)\s+(?:(?P<noun>[a-zà-ú]{{3,}})\s+)?(?:(?:não|já|também|ainda|só)\s+)?"
                         rf"{_WAS}\s+{_HOW}(?P<at>(?P<stem>{_STEMS})(?P<end>[oa]))(?![\w-])(?!\s+(?:um|uma|o|os|a\s+[a-zà-ú]+[ao])(?![\w-]))", re.I)
_THEY = re.compile(rf"(?<![\w-])(?P<who>eles|elas)\s+(?:(?:não|já|também|ainda|só|todos|todas)\s+)?{_WERE}\s+{_HOW}(?P<at>(?P<stem>{_STEMS})(?P<end>[oa])s?)(?![\w-])", re.I)
_COUNTED = re.compile(r"(?<![\w-])(?P<det>os|as|dos|das|nos|nas|aos|às|pelos|pelas|meus|minhas|seus|suas|nossos|nossas|esses|essas|estes|estas|outros|outras)\s+(?P<many>dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez)\s+(?P<at>[a-zà-ú]{3,})(?![\w-])(?=(?P<ends>" + _ENDS_HERE[3:-1] + r"|\s+[a-zà-ú]+s(?![\w-]))?)", re.I)
# "Os professor", "as mulher": the older rule leaves out what ends in "r" and "z", because of "os ver" and "as fez"
_IN_R = {w: w + "es" for w in ("professor jogador computador trabalhador valor setor autor motor vendedor morador eleitor leitor consumidor vereador governador doutor diretor cantor ator senador escritor servidor "
                               "pescador agricultor treinador torcedor pintor produtor fornecedor investidor empregador tambor cobertor corredor elevador ventilador refrigerador sensor fator tumor amor cor flor "
                               "dor melhor maior menor pior matriz atriz cicatriz altar lar dólar par líder repórter mulher colher talher lugar bar celular mar pilar militar luz voz cruz raiz rapaz juiz vez noz").split()}
_EITHER = frozenset("melhor maior menor pior militar líder repórter jovem".split())
_FEMALE_IN_R = frozenset("matriz atriz cicatriz cor flor dor mulher colher luz voz cruz raiz vez noz".split())
_WITH_R = re.compile(rf"(?<![\w-])(?P<det>os|as|dos|das|nos|nas|aos|às|pelos|pelas|meus|minhas|seus|suas|nossos|nossas|esses|essas|estes|estas|desses|dessas|destes|destas|aqueles|aquelas|alguns|algumas|muitos|muitas|vários|várias|outros|outras|uns|umas)\s+"
                     rf"(?P<at>{'|'.join(sorted(_IN_R, key=len, reverse=True))}|[a-zà-ú]{{3,}}[dts]or)(?![\w/(-])", re.I)
_THAT_IS = re.compile(r"(?:^|(?<=[.!?;]\s)|(?<=,\s)|(?<=\bque\s)|(?<=\bmas\s)|(?<=\bporque\s))(?:isso|isto|tudo|aquilo)\s+(?P<at>e)\s+(?:(?:muito|tão|bem|mais|só|apenas)\s+)?(?:possível|impossível|verdade|mentira|normal|importante|necessári[oa]|ótimo|bom|ruim|errado|certo|"
                      r"fundamental|simples|fácil|difícil|ridículo|horrível|lindo|perigoso|culpa|resultado|consequência|coisa|sinal|prova)(?![\w-])", re.I)
_IT_IS = re.compile(r"(?:^|(?<=[.!?]\s))(?:o|a|meu|minha|seu|sua|esse|essa|este|esta)\s+(?P<noun>[a-zà-ú]{4,})\s+(?P<at>e)\s+(?:(?:muito|tão|bem|mais)\s+)?(?:simples|fácil|difícil|importante|necessári[oa]|possível|impossível|fundamental|essencial|bonit[oa]|ótim[oa]|péssim[oa]|enorme|excelente)"
                    r"(?=\s*(?:[.!?;,]|$)|\s+(?:de|para|porque|pois|mas|demais|que)(?![\w-]))", re.I)

_AFTER_PREPOSITION = re.compile(r"(?<![\w-])(?:de|em|a|à|para|por|com|sem|sobre|entre|contra|sob|até|desde|perante|após|ante|e|ou|nem|que|como)\s+$", re.I)
_RELATIVE = re.compile(r"(?<![\w-])que\s+$", re.I)
_JOINED = re.compile(r"(?:d|n|pel)[oa]s$|aos$|às$")
_ALL_MANY = re.compile(r"(?<![\w-])(?!(?:mais|menos|depois|antes|através|atrás|apenas|dois|três|seis|dez|vezes)\s)[a-zà-ú]{3,}[aeor]s\s+$")             # "as reuniões dos ministros anual": one way or the other it is plural
_BE_MANY = frozenset("são eram foram serão seriam estão estavam estarão ficaram ficam ficarão ficavam parecem pareciam continuam continuaram permanecem".split())
_BE_ONE = frozenset("é era foi será seria está estava estará ficou fica ficava ficará parece parecia continua continuou permanece".split())
_NO_PLACE = frozenset("que qual quais tempos majestade excelência santidade alteza senhoria gente vítima maioria maior parte metade testemunha pessoa seguir priori posteriori rigor bordo convite pedido princípio tempo título exemplo meu todo dois certo mim fim esmo pouco muito".split())
_FEMININE_IN_O = frozenset("foto moto tribo libido".split())
# "Os alunos primeiro", "as notas segundo ele"; and nouns that look like adjectives
_NOUN_TOO = frozenset("lado estado sábado resultado mercado significado cuidado passado sentido pedido conteúdo partido período vestido ouvido marido tecido líquido apelido lide unido coitado obrigado devido segundo "
                      "caso casa medida saída entrada vida comida bebida ida chegada vez política preso presa físico química matemática física prática lógica público dado dada ferida jogada camada década estrada escada "
                      "retirada tomada parada chamada caminhada virada queda moda soda roda todo toda cada nada nado grado prosa rosa mariposa esposa esposo coisa causa pausa curioso visto vista escrita feito feita dito dita "
                      "demasiado demasiada assado enunciado media imposto oposto composto aposto posto posta sido tido".split())


def _verbs() -> frozenset:
    from .diagnose import _plurals
    return _plurals()["verbs"]                                  # "a função que a utiliza é mostrado": here the "a" is a pronoun


def _has_plural(noun: str, gender: str) -> bool:
    from .diagnose import _has_plural as known
    return known(noun, gender)


def _of_the_other_gender(noun: str, female: bool) -> bool:
    return _has_plural(noun, "masculine" if female else "feminine") and not _has_plural(noun, "feminine" if female else "masculine")


def _bare(noun: str) -> str:
    return noun[:-1] if noun.endswith("s") else noun


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)

    def add(kind: str, m: re.Match, message: str, fix: str | None) -> None:
        if not (m["at"][:1].isupper()):
            out.append((kind, *m.span("at"), message, fix and _cased(fix, m["at"])))

    def plural(m: re.Match) -> str:
        word = m["at"].lower()
        if m["one"]:
            return _ONE_FORM[m["one"].lower()]
        return word[:-1] + "is" if word.endswith("al") else word[:-3] + {"á": "áveis", "í": "íveis", "ó": "óveis", "ú": "úveis"}.get(word[-3], word[-3] + "veis") if word.endswith("vel") else word + "s"

    for m in _AFTER_NOUN.finditer(text):
        det, noun, word = m["det"].lower().split()[-1], m["noun"], m["at"].lower()
        female = det.endswith(("as", "às"))
        if noun.lower() == "vezes" or m["shape"] and (word in _NOT_SHAPED or word.endswith("mente")) or word == "independente" and re.match(r"\s+d", text[m.end():]) or _AFTER_PREPOSITION.search(text[:m.start()]) or det not in ("os", "as") and _JOINED.match(det) and not _ALL_MANY.search(text[:m.start()]) or word in _NOUN_TOO or word in _LIKE_A_PARTICIPLE or not noun.islower() or word[-1] in "oa" and (word[-1] == "a") != female or not oldspelling.is_current(plural(m)) or not oldspelling.is_current(_bare(noun.lower())) and not noun.endswith("es"):
            continue
        add("same_plural", m, f"'{m['noun']} {m['at']}': the plural goes on to the adjective" + (", or it is 'com base em'" if word.startswith("basead") else ""), None if word.startswith("basead") else plural(m))
    many, one = not have.isdisjoint(_BE_MANY), not have.isdisjoint(_BE_ONE)
    for m in _DONE_TO.finditer(text) if many else ():
        word = m["at"].lower()
        if word.startswith("feit") and not re.match(_ENDS_HERE, text[m.end():], re.I):
            continue                                            # "são feito cão e gato"
        if word not in _NOUN_TOO - {"feito", "feita"} and oldspelling.is_current(word + "s"):
            unsure = m["be"].lower().startswith("est") and not re.match(_ENDS_HERE, text[m.end():], re.I)      # "estão demonstrado umas": "demonstrando"
            add("participle_number", m, f"'{m['be']} {m['at']}': the verb is plural, and the participle goes with it", None if unsure else word + "s")
    for m in _AFTER_VERB.finditer(text) if many else ():
        if any(a == m.start("at") for _, a, *_ in out) or m["shape"] and (m["at"].lower() in _NOT_SHAPED or m["at"].lower().endswith("mente")):
            continue
        if re.match(r"\s+uma?(?![\w-])", text[m.end():]) or m["at"].lower() in _NOUN_TOO - {"feito", "feita", "visto", "vista", "preso", "presa", "público"} or not oldspelling.is_current(plural(m)):
            continue
        add("participle_number", m, f"'{m['be']} {m['at']}': the verb is plural, and the adjective goes with it", plural(m))
    for m in _ONE_GENDER.finditer(text) if one else ():
        art, noun, word = m["art"].lower(), (m["noun"] or "").lower(), m["at"].lower()
        if (art in ("ele", "ela")) == bool(noun) or word in _NOUN_TOO - {"feito", "feita", "visto", "vista", "preso", "presa"} or noun in _NO_PLACE:
            continue
        female = art in ("a", "ela") or art.endswith("a")
        if female and noun.endswith("o") and not noun.endswith("ão") and noun not in _FEMININE_IN_O or noun.endswith(("ar", "er", "ir")) and noun not in ("mulher", "colher") and female:
            continue                                            # "a princípio foi dito", "a seguir foi mostrado"
        if (m["end"].lower() == "a") == female or noun and _of_the_other_gender(noun, female) or art in ("a", "o") and _RELATIVE.search(text[:m.start()]) and not _has_plural(noun, "feminine" if female else "masculine"):
            continue                                            # "este pergunta foi feita": the slip is before; "o objeto que a contém é apagado"
        fix = m["stem"].lower() + ("a" if female else "o")
        if oldspelling.is_current(fix) and not re.match(r"determinad|certa?$", word):         # "ele é determinada pessoa"
            add("participle_gender", m, f"'{m[0].strip()}': the adjective agrees with '{noun or art}'", fix)
    for m in _THEY.finditer(text) if many and ("eles" in have or "elas" in have) else ():
        female = m["who"].lower() == "elas"
        if re.search(r"(?<![\w-])(?:entre|de|com|por|para|sobre|contra|sem|em|como)\s+$", text[:m.start()], re.I):
            continue                                            # v0.93: "as diferenças entre eles serão ressaltadas"
        if not m["at"].lower().startswith("apátrid") and (m["end"].lower() == "a") != female:
            add("participle_gender", m, f"'{m['who']} {m['be']} {m['at']}': the adjective agrees with '{m['who']}'", m["stem"].lower() + ("as" if female else "os"))
    if not have.isdisjoint(_IN_R) or any(w.endswith(("dor", "tor", "sor")) for w in have):
        for m in _WITH_R.finditer(text):
            female = m["det"].lower().endswith(("as", "às"))
            word = m["at"].lower()
            if (word in _EITHER or female == (word in _FEMALE_IN_R)) and oldspelling.is_current(word + "es") and not (word in ("melhor", "pior", "maior", "menor") and (m["det"].lower().startswith("outr") or not re.match(r"\s+[a-zà-ú]+s(?![\w-])|\s+(?:d[aeo]s?|em|n[oa]s?)(?![\w-])", text[m.end():]) or re.search(r"(?<![\w-])que\s+$", text[:m.start()], re.I))) and m["at"].islower() and not (word == "vez" and re.match(r"\s+(?:em\s+)?quando", text[m.end():])):
                add("same_plural", m, f"'{m['det']} {m['at']}': the noun is plural too", word + "es")
    if not have.isdisjoint(("dois", "duas", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez")):
        for m in _COUNTED.finditer(text):
            word = m["at"].lower()
            fix = word + "es" if word in _EITHER else _plural_of(word)
            if fix and word != "media" and (m["ends"] is not None or word not in _verbs()) and not re.match(r"\s+(?:a|à|e)\s", text[m.end():]) and word not in ("junto", "aqui", "ali", "agora", "mesmo", "lado", "frente", "cara"):
                add("same_plural", m, f"'{m['many']} {m['at']}': the noun is plural too", fix)
    if " e " in low:
        for m in (*(_THAT_IS.finditer(text) if not have.isdisjoint(("isso", "isto", "tudo", "aquilo")) else ()), *_IT_IS.finditer(text)):
            add("e_is", m, "the verb is 'é'", "é")
    return out
