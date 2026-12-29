"""v0.88: what people write in a hurry and passes unseen, because the word exists without the accent too: "no inicio", "algo especifico", "uma
referencia", "so que", "vai la", "não ha como", "e ai"; and "o código e esta funcionando", "todos os campos tem", "se poderem ajudar".
Every one is a suggestion.

"Eu inicio", "que especifico" and "ele referencia" are verbs, and right: the word before says which one it is.
"""
from __future__ import annotations

import re

from .slips import _START, _cased, _flat, _foreign, _is_plural, _word_set

_THE_F = r"uma|na|da|à|pela|numa|duma|essa|esta|nessa|nesta|dessa|desta|aquela|minha|sua|nossa|qualquer|outra|nova|mesma|cada|toda|nenhuma|alguma|primeira|segunda|última|única|boa|grande|pequena|tal|própria"
_THE_M = r"um|no|do|ao|pelo|num|dum|esse|este|nesse|neste|desse|deste|aquele|meu|seu|nosso|qualquer|outro|novo|mesmo|cada|todo|nenhum|algum|primeiro|segundo|último|único|bom|grande|pequeno|tal|próprio"
_FEM = {"referencia": "referência", "sequencia": "sequência", "maquina": "máquina", "analise": "análise", "pratica": "prática", "instancia": "instância", "experiencia": "experiência", "frequencia": "frequência", "influencia": "influência",
        "copia": "cópia", "duvida": "dúvida", "critica": "crítica", "formula": "fórmula", "replica": "réplica", "evidencia": "evidência", "sentencia": None, "logica": "lógica", "historia": "história", "musica": "música", "tecnica": "técnica",
        "consequencia": "consequência", "ausencia": "ausência", "existencia": "existência", "dependencia": "dependência", "estatistica": "estatística", "agencia": "agência", "noticia": "notícia", "denuncia": "denúncia", "renuncia": "renúncia", "gloria": "glória",
        "fabrica": "fábrica", "duplica": None, "vitoria": "vitória", "academica": "acadêmica", "pagina": "página", "variavel": "variável"}
_MASC = {"inicio": "início", "exercicio": "exercício", "calculo": "cálculo", "publico": "público", "numero": "número", "titulo": "título", "circulo": "círculo", "comercio": "comércio", "premio": "prêmio", "oficio": "ofício", "deposito": "depósito",
         "transito": "trânsito", "habito": "hábito", "credito": "crédito", "debito": "débito", "termino": "término", "modulo": "módulo", "capitulo": "capítulo", "veiculo": "veículo", "catalogo": "catálogo", "dialogo": "diálogo", "vinculo": "vínculo", "estimulo": "estímulo",
         "negocio": "negócio", "anuncio": "anúncio", "silencio": "silêncio", "vicio": "vício", "beneficio": "benefício", "auxilio": "auxílio", "equilibrio": "equilíbrio", "deficit": None, "arbitro": "árbitro", "codigo": "código", "metodo": "método", "transitorio": None}
_FEM, _MASC = ({k: v for k, v in d.items() if v} for d in (_FEM, _MASC))
_NOUN_F = re.compile(rf"(?<![\w-])(?:{_THE_F})\s+(?:(?:nova|boa|mesma|outra|grande|única|própria|simples)\s+)?(?P<at>{'|'.join(_FEM)})(?![\w-])(?!\s*[(=.]\w)", re.I)
_NOUN_M = re.compile(rf"(?<![\w-])(?:{_THE_M})\s+(?:(?:novo|bom|mesmo|outro|grande|único|próprio|simples)\s+)?(?P<at>{'|'.join(_MASC)})(?![\w-])(?!\s*[(=.]\w)", re.I)
# "O inicio" and "a maquina": the article may be a pronoun ("eu o calculo", "peço que a analise")
_NOUN_A = re.compile(rf"(?P<before>^|[^\w\s]\s*|[^\W\d_]+\s+)(?P<art>o|a)\s+(?P<at>{'|'.join((*_FEM, *_MASC))})(?![\w-])(?!\s*[(=.]\w)", re.I)
_PRONOUN = re.compile(r"(?:eu|ele|ela|você|vc|voce|nós|a\s+gente|que|não|nao|já|também|só|se|quem|quando|nem|sempre|nunca|onde|e|ou|para|como)$", re.I)

# "Um caso especifico", "mais especifico", "em especifico": the word before is a noun, or says how much
_QUALITY = {"especifico": "específico", "especifica": "específica", "especificos": "específicos", "especificas": "específicas", "valido": "válido", "validos": "válidos", "validas": "válidas", "publico": "público",
            "pratico": "prático", "automatico": "automático", "dinamico": "dinâmico", "generico": "genérico", "basico": "básico", "logico": "lógico", "unico": "único", "critico": "crítico", "tecnico": "técnico"}
_AFTER_NOUN = re.compile(rf"(?<![\w-])(?P<one>um|uma|algum|alguma|o|a|no|na|do|da|ao|cada|este|esta|esse|essa|nesse|nessa|neste|nesta|desse|dessa|outro|outra|qualquer|nenhum|nenhuma|meu|minha|seu|sua|os|as|dos|das|uns|umas|alguns|algumas)\s+(?P<noun>[^\W\d_]{{3,}})\s+(?P<at>{'|'.join(_QUALITY)})(?![\w-])", re.I)
_HOW = re.compile(r"(?<![\w-])(?:mais|muito|bem|algo|menos|tão|em|nada|bastante|extremamente)\s+(?P<at>especific[oa]s?|pratico|generico|basico|dinamico|critico|logico)(?![\w-])", re.I)
_NOT_THAT_NOUN = re.compile(r"(?:que|não|nao|se|já|também|só|quando|onde|mesmo|qual|eu|você|sempre|mais|menos|ano|dia|mês|tempo|[a-zà-ú]+mente)$", re.I)

# "Essa variável especifica a causa", "a segunda evidencia o caráter": before an article these are verbs
_VERB_AFTER = re.compile(r"(?:,\s+[a-zà-ú]+,)?\s+(?:o|a|os|as|um|uma|uns|umas|que|se|seus?|suas?|quais|qual)(?![\w-])", re.I)
_ONE_OF = re.compile(r"(?<![\w-])(?:n?uma|outra|alguma)\s+[^\W\d_]+\s+$", re.I)                             # "uma pasta especifica que guarda"
_ORDER = re.compile(r"(?:primeir|segund|terceir|quart|quint|últim|outr|mesm)[oa]\s+$", re.I)
# "Ai, amor", "ai que saudade": a sigh
_SIGH = re.compile(r"\s+que\s+(?:saudades?|dor|medo|raiva|vontade|pregui|fome|sono|sede|del[ií]cia|lind|vergonha|ódio|calor|frio|susto|horror|tristeza|alegria|bom|boa|ótimo|coisa|gracinha|fof|inveja|nojo|pena)|,\s+(?:meu\s+|minha\s+)?[a-zà-ú]+[,!.]", re.I)

# "So que", "eu so preciso": in English it is another word
_ONLY = re.compile(r"(?:(?<![\w-])(?:eu|ele|ela|isso|você|voce|vc|mas|e|que|não|nao|é|e|aí|ai|porém|porem|agora|se|ou|está|esta|é|tem|como|aparece|funciona|pega|por|nem)\s+|^\W*|(?<=[.,;:!?(]\s))(?P<at>so)\s+(?=(?:que|um|uma|os?|as?|não|nao|preciso|consigo|consegui|funciona|quero|queria|para|pra|tem|tenho|com|"
                   r"falta|faltou|ele|ela|depois|quando|se|mesmo|isso|aparece|está|esta|estou|preciso|precisa|vai|vou|pega|retorna|mostra|em|no|na|pode|posso|dá|da|fazer|usar|mudar|colocar|trocar|pelo|assim|é|deu|dava|tinha|ver|ir|por)\b)", re.I)
_THERE = re.compile(r"(?:(?<![\w-])(?:está|esta|estão|estava|vai|vou|vão|foi|fui|ir|chegar|chega|cheguei|entra|entrar|coloca|colocar|coloquei|coloquei|aparece|fica|ficou|ficar|volta|voltar|olha|olhar|dá|tem|tinha|tenho|estou|já|pega|clica|clicar|veja|ver|vir|vem|até|sei|mais|digitar|escrever|salvar|deixar)\s+(?P<at>la)(?=\s*(?:[.,;:!?)]|$)|"
                    r"\s+(?:no|na|nos|nas|em|dentro|embaixo|fora|pelo|e|para|pra|que|mas|está|esta|tem|eu|ele|estava|quando|também|onde|do|da)\b))|(?<![\w-])(?P<too>la)(?=\s+(?:no|na|nos|nas|em\s+(?:cima|baixo)|embaixo|dentro|fora|embaixo)\b)", re.I)
_THERE_IS = re.compile(r"(?<![\w-])(?:(?:não|nao|que|se|onde|já|também|quando|mas|porque|pois|e|ainda|só)\s+(?P<at>ha)(?=\s+[^\W\d_]{2,})|(?P<too>ha)(?=\s+(?:algum|alguma|alguns|algumas|como|uma?|mais\s+de|muit[oa]s?|pouc[oa]s?|vári[oa]s|varios|varias|necessidade|nenhum|nenhuma|dias|anos|meses|semanas|(?:\d+|dois|duas|três|cinco)\s+(?:anos|dias|meses|semanas|horas))\b))", re.I)
_SO_THEN = re.compile(r"(?:(?<![\w-])(?:e|mas|então|entao|por|está|esta|estão|estao|que|vai|vem|segue|tem|estou|fica|taí|deu|se|até|vou|só|daqui)\s+|(?<=[.,;:!?)]\s)|^\W*)(?P<at>d?ai)(?=\s+(?:eu|ele|ela|eles|você|voce|vc|o|a|os|as|é|quando|vai|vou|basta|sim|no|na|já|ja|não|nao|fica|dá|da|pode|depende|só|so|se|está|esta|tem|começa|deu|que|para|pra|como|um|uma|seria|entra|por|"
                      r"aparece|usa|faz|chama|funciona|consegui|teria|precisa|em|coloca|coloquei|bastaria)\b|\s*(?:[.,;:!?)]|$))", re.I)

# "O código e esta funcionando", "Esta dando erro": with what one is doing, only the verb
_DOING = re.compile(r"(?:(?<![\w-])(?P<before>e|mas|onde|agora|como|quando|porém|pois|porque|aí|sempre|nao|ja|so|tudo|página|pagina|sistema|aplicação|consulta|função|conexão|imagem|tabela|query|class|classe)\s+|^\W*|(?<=[.;:!?)]\s)|(?<=,\s))(?P<at>esta)\s+(?:(?:me|te|lhe|se|sempre|só|apenas|tudo|também|ainda|já)\s+)?"
                    r"(?P<next>[a-zà-ú]{2,}[aei]ndo|tudo\s+(?:certo|ok|funcionando|correto)|ok|certo|errado|correto|funcionando)(?![\w-])", re.I)
_ONE_THAT = re.compile(r"(?:sendo|tendo|havendo|quando|segundo|comando|comandando|podendo|permitindo|devendo|ficando|servindo|passando|contendo|possuindo|cabendo|existindo|indo)$", re.I)
_TROUBLE = re.compile(rf"(?:{_START}|(?<![\w-])(?:mas|porém|porem|só\s+que|e)\s+)(?:(?:o|meu|único|unico|outro|grande|maior)\s+){{1,3}}(?:problema|erro|detalhe|ideal|objetivo|estranho|pior)\s+(?P<at>e)\s+(?=(?:que|quando|o\s+seguinte|esse|este|se)\b)", re.I)

# "Todos os campos tem", "os campos tem": who has is many
_ALL_HAVE = re.compile(rf"(?:{_START}|(?<![\w-])(?:(?<!do )(?<!da )que|mas|porque|pois|se|quando|onde|como|qual|quais|também)\s+)(?P<who>(?:(?:todos|todas|ambos|ambas)\s+)?(?:os|as|esses|essas|estes|estas|meus|minhas|seus|suas|alguns|algumas|muitos|muitas|vários|várias)\s+(?P<noun>[a-zà-ú]{{3,}}s)(?:\s+(?P<adj>[a-zà-ú]{{4,}}s))?)\s+(?:(?:não|já|só|também|sempre|ainda)\s+)?(?P<at>tem|contém|mantém)(?![\w-])", re.I)
_MANY_HAVE = {"tem": "têm", "contém": "contêm", "mantém": "mantêm"}
_TIMES = frozenset("vezes dias anos meses semanas noites tardes horas segundas casos aspectos sentidos demais".split())

# "Se poderem ajudar", "se você fazer", "quando eu ter": the form after "se" and "quando"
_IF = {"poder": "puder", "poderem": "puderem", "fazer": "fizer", "fazerem": "fizerem", "ter": "tiver", "terem": "tiverem", "querer": "quiser", "quererem": "quiserem", "dizer": "disser", "trazer": "trouxer", "saber": "souber", "saberem": "souberem",
       "estar": "estiver", "estarem": "estiverem", "ser": "for", "manter": "mantiver", "ir": "for", "pôr": "puser"}
_WHEN_ONE = re.compile(r"(?:(?<![\w-])|^)(?<!sei )(?<!sabe )(?<!saber )(?<!sabia )(?<!dúvida )(?<!duvida )(?<!ver )(?<!verificar )(?:se|quando)\s+(?P<who>eu|ele|ela|você|voce|vc|alguém|alguem|a\s+gente|o\s+usuário|o\s+usuario|o\s+cliente)\s+(?:(?:não|nao|já|só|também)\s+)?(?P<at>poder|fazer|ter|querer|dizer|trazer|saber|estar|ser|manter|ir|pôr)(?![\w-])", re.I)
_WHEN_THEY = re.compile(rf"(?:{_START}|(?<![\w-])(?:e|mas|que|porque|pois|então|muito|agradeço|grato|obrigado|tudo|isso|abraços?)\s+)(?:se|quando)\s+(?:(?:eles|elas|vocês|voces|vcs|não|nao|me|alguns|todos)\s+){{0,2}}(?P<at>poderem|fazerem|quererem|saberem|estarem|terem)(?![\w-])(?!\s+(?:\w+[aiíe]do|feito|dito|visto|posto)s?\b)", re.I)


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)
    if _SIGNS.isdisjoint(have):
        return out

    def add(kind: str, m: re.Match, message: str, fix: str, group: str = "at") -> None:
        word = m[group]
        if word.isupper() and len(word) > 1 or word[0].isupper() and re.search(r"[\w,;)\"“'‘]\s*$", text[:m.start(group)]) or text[m.end(group):m.end(group) + 1] in tuple("\"”'_/=[<") + ("(",):
            return                                              # a name, an abbreviation, a piece of code or of a path
        out.append((kind, *m.span(group), message, _cased(fix, word)))

    def accent(m: re.Match, fix: str, group: str = "at") -> None:
        if not _foreign(text, m):
            add("accent_in_context", m, f"'{m[group]}' exists, but here it is '{fix}'", fix, group)

    if not _BARE.isdisjoint(have):
        for m in _NOUN_F.finditer(text):
            if not (_ORDER.search(text[:m.start("at")]) and _VERB_AFTER.match(text, m.end("at"))):
                accent(m, _FEM[m["at"].lower()])
        for m in _NOUN_M.finditer(text):
            accent(m, _MASC[m["at"].lower()])
        for m in _NOUN_A.finditer(text):
            fix = (_FEM if m["art"].lower() == "a" else _MASC).get(m["at"].lower())
            if fix and not _PRONOUN.match(m["before"].strip()):
                accent(m, fix)
        for m in _AFTER_NOUN.finditer(text):
            if not _NOT_THAT_NOUN.match(m["noun"]) and not (m["at"][-1:] in "aA" and _VERB_AFTER.match(text, m.end("at")) and not _ONE_OF.search(text[:m.start("at")])) and m["noun"][1:].islower():     # "o OAuth especifica" is a verb
                accent(m, _QUALITY[m["at"].lower()])
        for m in _HOW.finditer(text):
            accent(m, _QUALITY[m["at"].lower()])
    for m in _ONLY.finditer(text) if "so" in have else ():
        accent(m, "só")
    for m in _THERE.finditer(text) if "la" in have else ():
        accent(m, "lá", "at" if m["at"] else "too")
    for m in _THERE_IS.finditer(text) if "ha" in have else ():
        accent(m, "há", "at" if m["at"] else "too")
    for m in _SO_THEN.finditer(text) if ("ai" in have or "dai" in have) and "=" not in text else ():
        if not (m["at"].lower() == "ai" and _SIGH.match(text, m.end("at"))):
            accent(m, "daí" if m["at"].lower() == "dai" else "aí")
    for m in _DOING.finditer(text) if "esta" in have else ():
        if not _ONE_THAT.search(m["next"]):
            add("esta_estar", m, f"'esta {m['next']}': the verb is written with an accent ('está')", "está")
    for m in _TROUBLE.finditer(text) if not _TROUBLES.isdisjoint(have) and any(sign in low for sign in _TROUBLE_SIGNS) else ():
        if not text.rstrip().endswith("?"):
            add("e_is", m, "the verb is 'é'", "é")
    for m in _ALL_HAVE.finditer(text) if not _MANY_HAVE.keys().isdisjoint(have) else ():
        noun = m["noun"].lower()
        if noun not in _TIMES and _is_plural(noun):
            add("plural_accent", m, f"'{m['who']} {m['at']}': with a plural subject it is '{_MANY_HAVE[m['at'].lower()]}'", _MANY_HAVE[m["at"].lower()])
    if ("se" in have or "quando" in have) and not _IF.keys().isdisjoint(have):
        for m in _WHEN_ONE.finditer(text):
            add("future_subjunctive", m, f"after 'se' or 'quando' the form is '{_IF[m['at'].lower()]}'", _IF[m["at"].lower()])
        for m in _WHEN_THEY.finditer(text):
            if re.search(r"(?<![\w-])(?:a|para|de|por|sem|ao)\s+(?:se\s+)?[a-zà-ú]+rem(?:-se)?\s+(?:[^.;!?]*\s)?e\s+$", text[:m.start()], re.I) or re.match(r"\s+(?:ouvir|escutar|ver|notar|sentir|respeitar|entender|valer|passar)(?![\w-])", text[m.end():]):
                continue                                        # "a se erguerem e se fazerem ouvir"
            add("future_subjunctive", m, f"after 'se' or 'quando' the form is '{_IF[m['at'].lower()]}'", _IF[m["at"].lower()])
    return out


_BARE = frozenset((*_FEM, *_MASC, *_QUALITY))
_TROUBLES = frozenset("problema erro detalhe ideal objetivo estranho pior".split())
_TROUBLE_SIGNS = (" e que ", " e quando ", " e o seguinte", " e esse ", " e este ", " e se ")
# Most sentences have none of these words, and need not be looked at again
_SIGNS = _BARE | _TROUBLES | _MANY_HAVE.keys() | _IF.keys() | {"so", "la", "ha", "ai", "dai", "esta"}
