"""v0.97: what a second blind reading showed that still went by: "o sistema não da erro", "o carro é bom mas, não anda", "onde esta o erro?",
"seria um boa ideia", "os botões do qual falei", "as duas portas fica abertas". Every one is a suggestion.
"""
from __future__ import annotations

import re

from . import oldspelling
from .slips import _cased, _word_set

# "É bom mas, não anda": the comma goes before the word that joins, not after it
_COMMA_AFTER = re.compile(r"(?<![\w-])(?P<at>(?P<word>mas|pois|porque|que|e|se|onde)\s?,)\s+(?P<rest>[^.;:!?\n]*)", re.I)
# "E, para concluir": there the slip, if any, is the comma that did not close what is said aside
_OPENS_A_CLAUSE = re.compile(r"(?:o|a|os|as|um|uma|eu|ele|ela|eles|elas|você|vocês|isso|esse|essa|este|esta|não|meu|minha|seu|sua|também|só)\s(?!cada\b)", re.I)
_ASKED_WHY = re.compile(r"(?:sei|sabe|saber|sabia|entendi|entendo|entender|perguntem|pergunte|perguntei|explica|explicar|descobri|descobrir|imagino)(?:\s+(?:o|bem|ainda|direito))?\s*$", re.I)
_CAN = re.compile(r"(?:consegu\w+|p[oô]de\w*|poderi\w+|poss\w+|v[ao][iu]|vão|vamos|pud\w+|soub\w+|quer\w*|quis\w*|tent\w+|dev\w+|para|pra|sem)\s*$", re.I)
_COMMA_IS_FINE = re.compile(r"\s*(?:sim|não(?!\s+[a-zà-ú])|claro|enfim|bom|bem|tipo|etc|(?:ao|pelo|muito\s+pelo)\s+contrário)\b", re.I)

# "Não da erro": from "dar"
_GIVES = re.compile(r"(?<![\w-])(?P<who>não|nao|me|te|lhe|nos|sempre|só|também|já|ainda|isso|isto|ele|ela|que|(?P<thing>código|programa|sistema|navegador|compilador|botão|página|função|query|consulta|(?<=o\s)[a-zà-ú]{3,}|(?<=[ae]\s)[a-zà-ú]{3,}))\s+(?P<at>da)\s+"
                    r"(?:erros?|errado|certo|certinho|problemas?|choques?|defeitos?|prejuízo|lucro|sono|azar|gosto|pra|para|nada|medo|tempo|resultado|trabalho|sorte|conta\s+d[eo]|jeito|certeza|a\s+(?:mensagem|impressão|entender)|o\s+(?:erro|resultado|mesmo)|um|uma|esse\s+erro|este\s+erro|mais\s+(?:erro|certo)|muito|aula|dica|como\s+(?:erro|inválido)|pau)(?![\w-])", re.I)
_WILL_GIVE = re.compile(r"(?<![\w-])(?:vou|vai|vamos|vão|pode|podem|posso|poderia|poderiam|puder|puderem|consegue|deve|quero|queria|sem|para|pra|gostaria\s+de)\s+(?:(?:não|nao|me|te|lhe|nos|se)\s+)?(?P<at>da|dá)\s+(?:um|uma|uns|umas|erros?|certo|problemas?|choque|defeito|medo|para|pra|nada)(?![\w-])", re.I)

# "Onde esta o erro?": before an article "esta" can only be the verb
_WHERE_IS = re.compile(r"(?<![\w-])(?:onde|como|aí|ai|aqui|assim|porque|qual|quanto|quem|é\s+que|o\s+que)\s+(?P<at>esta)\s+(?:o|os|as|um|uma|meu|minha|seu|sua|tudo|errad[oa]|cert[oa]|isso)(?![\w-])", re.I)
_IS_DOING = re.compile(r"(?<=[\w)\]\"'”])\s+(?P<at>esta)\s+(?P<next>[a-zà-ú]+[aeio]ndo)(?![\w-])", re.I)

# "Seria um boa ideia", "é um nova forma"
_QUALITIES = r"bo[am]|bons|boas|nov[oa]|únic[oa]|outr[oa]|pequen[oa]|ótim[oa]|cert[oa]|últim[oa]|primeir[oa]|segund[oa]|terceir[oa]|mesm[oa]|próxim[oa]|máxim[oa]|mínim[oa]|bel[oa]|long[oa]|vast[oa]|enorme|grande|simples|melhor|pior|determinad[oa]"
_ONE_GOOD = re.compile(rf"(?<![\w-])(?P<at>um|uma|o|a|no|na|do|da|ao|à|esse|essa|este|esta|nenhum|nenhuma|algum|alguma)\s+(?P<how>{_QUALITIES})\s+(?P<noun>[a-zà-ú]{{4,}})(?![\w-])", re.I)
_OTHER = {"um": "uma", "o": "a", "no": "na", "do": "da", "ao": "à", "esse": "essa", "este": "esta", "nenhum": "nenhuma", "algum": "alguma"}
_OTHER |= {b: a for a, b in _OTHER.items()}

# "Onde consta alguns botões"
_THERE_ARE = re.compile(r"(?:^|(?<=[.!?;:]\s)|(?<=[.!?;:]\s\s)|(?<=\bonde\s)|(?<=\bque\s)|(?<=\bqual\s)|(?<=\bnão\s)|(?<=\be\s)|(?<=\bmas\s)|(?<=\bainda\s)|(?<=\btambém\s))(?P<at>consta|constava|resta|restava|cabe|existia|existiu|havendo|entra|vale|aparece|aparecia|acontece|ocorre|surge|segue|sobra|falta|faltava|chega)\s+"
                        r"(?:alguns|algumas|vári[oa]s|muit[oa]s|divers[oa]s|dois|duas|três|quatro|cinco|outr[oa]s|poucos|poucas|ess[ea]s|est[ea]s|as\s+seguintes|os\s+seguintes)\s+(?P<noun>[a-zà-ú]{3,}s)(?![\w-])", re.I)
_ARE_MANY = {"consta": "constam", "constava": "constavam", "resta": "restam", "restava": "restavam", "cabe": "cabem", "existia": "existiam", "existiu": "existiram", "entra": "entram", "vale": "valem", "aparece": "aparecem", "aparecia": "apareciam",
             "acontece": "acontecem", "ocorre": "ocorrem", "surge": "surgem", "segue": "seguem", "sobra": "sobram", "falta": "faltam", "faltava": "faltavam", "chega": "chegam"}

# "Os botões do qual falei"
_OF_WHICH = re.compile(r"(?<![\w-])(?P<det>os|as|dos|das|nos|nas|uns|umas|alguns|algumas|vários|várias|dois|duas|três|esses|essas|estes|estas|meus|minhas|outros|outras)\s+(?P<noun>[a-zà-ú]{3,}s)\s+(?:(?:com|para|sobre|por|contra|entre|sob)\s+)?(?P<at>do\s+qual|da\s+qual|no\s+qual|na\s+qual|ao\s+qual|à\s+qual|pelo\s+qual|pela\s+qual|o\s+qual|a\s+qual)(?![\w-])", re.I)
_WHICH_HERS = frozenset(("da", "na", "à", "pela", "a"))
_OTHER_WHICH = {"do": "da", "no": "na", "ao": "à", "pelo": "pela", "o": "a", "da": "do", "na": "no", "à": "ao", "pela": "pelo", "a": "o"}
_WHICH_MANY = {"do": "dos quais", "da": "das quais", "no": "nos quais", "na": "nas quais", "ao": "aos quais", "à": "às quais", "pelo": "pelos quais", "pela": "pelas quais", "o": "os quais", "a": "as quais"}

# "As duas portas fica abertas"
_CLAUSE_OPENS_HERE = re.compile(r"(?:^|[.!?;:,]\s|(?<![\w])(?:que|mas|porque|quando|pois|se)\s)$", re.I)
_MANY_DO = re.compile(r"(?<![\w-])(?:(?:os|as|meus|minhas|seus|suas|esses|essas|estes|estas|alguns|algumas|nossos|nossas)\s+(?:(?:dois|duas|três|quatro|cinco|outros|outras)\s+)?|(?:dois|duas|três|quatro|cinco)\s+)"
                      r"(?P<noun>[a-zà-ú]{3,}s)\s+(?:(?:não|já|também|só|sempre|se|me|ainda)\s+)?(?P<at>[a-zà-ú]{3,}(?:[aei]|ou|eu|iu))(?![\w-])", re.I)

# "Não sei como faze isso"
_DO_IT = re.compile(r"(?<![\w-])(?:como|para|pra|vou|vai|vamos|pode|posso|preciso|quero|queria|consigo|consegue|sem|deve|poderia|tentando|gostaria\s+de|tentar|ao)\s+(?:(?:me|te|se|não)\s+)?(?P<at>[a-zà-ú]{3,}[aeiê])\s+(?=(?:isso|isto|o|os|as|um|uma|esse|essa|este|esta|meu|minha|algo|com|em|no|na)(?![\w-]))", re.I)


_NOT_ITS_VERB = frozenset("para entre contra sobre ante segue pela pelo mesma como durante conforme segundo exceto salvo".split())


# Accents that the older lists leave out, because the word without them exists too ("ele valida", "que contem as horas"), or because a count called it a word
_BARE = {"indice": "índice", "indices": "índices", "multiplas": "múltiplas", "multiplos": "múltiplos", "multipla": "múltipla", "multiplo": "múltiplo", "teriamos": "teríamos", "poderiamos": "poderíamos", "deveriamos": "deveríamos", "seriamos": "seríamos",
         "excluido": "excluído", "excluida": "excluída", "excluidos": "excluídos", "excluidas": "excluídas", "amigavel": "amigável", "amigaveis": "amigáveis", "validos": "válidos", "invalido": "inválido", "invalidos": "inválidos", "musicas": "músicas",
         "obtem": "obtém", "mantem": "mantém", "estara": "estará", "poderao": "poderão", "deverao": "deverão", "saira": "sairá"}
_BARE_WORD = re.compile(rf"(?<![\w./@#:&=%$-])(?P<at>{'|'.join(_BARE)})(?![\w@/=(-]|\.\w)", re.I)
_BARE_BY_ITS_PLACE = (
    (re.compile(r"(?<![\w-])(?:é|são|está|estão|ser|seja|foi|era|não|mais|muito|formato|valor|um|número|número\s+é|e-?mail|cpf|código|token|usuário)\s+(?P<at>valido)(?![\w(-])(?!\s+(?:o|os|as|um|uma|se|isso|esse|essa|no|na|com)(?![\w-]))", re.I), "válido"),
    (re.compile(r"(?<![\w-])(?:é|está|ser|seja|foi|era|uma|data|url|senha|resposta|entrada|opção|chave|string|solução|forma)\s+(?P<at>valida)(?![\w(-])(?!\s+(?:o|os|a|as|um|uma|se|isso|esse|essa|no|na|com|que|cada|todos|todas)(?![\w-]))", re.I), "válida"),
    (re.compile(r"(?<![\w-])(?:o|um|do|no|ao|neste|nesse|este|esse|seu|outro|algum|qualquer)\s+(?P<at>forum)(?![\w(-])", re.I), "fórum"),
    (re.compile(r"(?<![\w-])(?:a|uma|da|na|minha|sua|essa|esta)\s+(?P<at>camera)(?![\w(-])", re.I), "câmera"),
    (re.compile(r"(?<![\w-])(?:uma|na|da|minha|sua|essa|esta|boa|para|pra)\s+(?P<at>analise)(?![\w(-])", re.I), "análise"),
    (re.compile(r"(?<![\w-])(?:uma|a|minha|sua|essa|esta|calcular\s+a|tirar\s+a)\s+(?P<at>media)(?=\s+(?:d[aeo]s?|é|foi|final|aritm|ponderada|geral|entre|e)(?![\w-])|\s*[.,;?!])", re.I), "média"),
    (re.compile(r"(?<![\w-])(?:número|numero|é|valor|ou|linha|linhas)\s+(?P<at>impar)(?![\w(-])", re.I), "ímpar"),
    (re.compile(r"(?<![\w-])(?P<at>devera)(?=\s+(?:[a-zà-ú]{2,}r|ser|conter|retornar)(?![\w-]))", re.I), "deverá"),
    (re.compile(r"(?<![\w-])(?:(?:arquivo|tabela|página|lista|classe|string|texto|coluna|campo|pasta|código|projeto|array|objeto|banco|linha|variável|site|livro|ele|ela|não|e|(?:o|a|esse|essa|este|esta|cada|meu|minha|seu|sua|um|uma|nosso|nossa)\s+[a-zà-ú]{3,}(?<!s))\s+(?:só\s+|que\s+(?:só\s+)?)?)(?P<at>contem)(?=\s+(?:o|os|a|as|um|uma|uns|umas|dados|erros?|apenas|só|todos|todas|vários|várias|\d+|dois|duas|informações|valores|mais|muitos|muitas|algum|alguma|alguns|algumas|outros?|outras?|esse|essa|este|esta)(?![\w-]))", re.I), "contém"),
)
_BARE_SIGNS = frozenset((*_BARE, "valido", "valida", "forum", "camera", "analise", "media", "impar", "devera", "contem"))
_NOT_OURS = re.compile(r"(?<![\w-])(?:the|of|los|las|el|una|del|y|social|query|queries)(?![\w-])", re.I)

_QUALITY_WORDS = frozenset(w for q in _QUALITIES.split("|") for w in ([q[:q.index("[")] + x for x in q[q.index("[") + 1:-1]] if "[" in q else [q]))
_BEFORE_THE_VERB = frozenset("como para pra vou vai vamos pode posso preciso quero queria consigo consegue sem deve poderia tentando gostaria tentar ao".split())
_MANY_BEFORE = frozenset("os as meus minhas seus suas esses essas estes estas alguns algumas nossos nossas dois duas três quatro cinco".split())


def _noun(word: str) -> bool:
    from .agreement import _has_plural
    return _has_plural(word, "masculine") or _has_plural(word, "feminine")


def _verbs() -> frozenset:
    from .diagnose import _plurals
    return _plurals()["verbs"]


def _many_do(verb: str) -> str | None:
    """The plural of a verb in the third person, if today's prose has it."""
    for end, many in (("ou", "aram"), ("eu", "eram"), ("iu", "iram")):
        if verb.endswith(end):
            fix = verb[:-2] + many
            return fix if oldspelling.is_current(fix) else None
    fix = verb + "m"
    return fix if verb[-1] in "ae" and oldspelling.is_current(fix) else None


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    from .nounsgender import _gender
    out, have = [], _word_set(text)

    def add(kind: str, m: re.Match, message: str, fix: str | None) -> None:
        if not m["at"].isupper() or len(m["at"]) == 1:
            out.append((kind, *m.span("at"), message, fix and _cased(fix, m["at"])))

    for m in _COMMA_AFTER.finditer(text) if "," in text else ():
        word, before = m["word"].lower(), text[:m.start()].rstrip()
        if re.match(r"[a-zà-ú]+ndo\s", m["rest"], re.I):
            continue                                            # "mas, voltando ao assunto: …"
        if word == "porque" and (_ASKED_WHY.search(before) or re.match(r"(?:mas|pois|e|ou)\s", m["rest"], re.I)):
            continue                                            # "não sei porque, mas funciona"
        if "," in m["rest"] or not m["rest"].strip() or _COMMA_IS_FINE.match(m["rest"]) or re.match(r"[\"“'‘(]", m["rest"]) or before.endswith(",") and word in ("pois", "que", "se") or len(m["rest"].split()) < 2 \
                or word in ("e", "que", "se", "onde") and not _OPENS_A_CLAUSE.match(m["rest"]) or re.match(r"(?:como|quando|se|embora|segundo|conforme|ao|aos|após|depois|para|e|oh|ó|senhor\w*|car[oa]s?)\s", m["rest"], re.I) \
                or re.search(r"(?<![\w-])(?:por|com|de|conjunção|causal|conectivo|conector|palavra)$", before, re.I) and word in ("mas", "porque") or word == "onde" and re.search(r"(?<![\w-])o$", before, re.I) or word == "que" and re.search(r"(?<![\w-])(?:pergunt|sab|sei|entend)\w*\s+(?:para|por|o)$", before, re.I):
            continue
        add("comma_after_joint", m, f"'{m['word']},': the comma goes before '{word}', unless something is said aside between two commas", m["word"])
    if not have.isdisjoint(_BARE_SIGNS) and not _NOT_OURS.search(text):
        for m in _BARE_WORD.finditer(text):
            add("accent_in_context", m, f"'{m['at']}' lost its accent", _BARE[m["at"].lower()])
        for rule, right in _BARE_BY_ITS_PLACE:
            for m in rule.finditer(text):
                add("accent_in_context", m, f"'{m['at']}' exists, but here it is '{right}'", right)
    if "da" in have or "dá" in have:
        for m in _GIVES.finditer(text):
            if m["thing"] and not re.match(r"\s+(?:erros?|errado|certo|problemas?|choques?|defeitos?|prejuízo|lucro|sono|azar|medo|pra|para|[oe](?:sse)?\s+(?:erro|mesmo\s+erro))(?![\w-])", text[m.end("at"):], re.I):
                continue                                        # "o código da aula"
            if m["who"].lower() in ("me", "te", "lhe", "nos", "não", "nao") and _CAN.search(text[:m.start()]):
                continue                                        # "consegue me da um exemplo": "dar"
            add("accent_in_context", m, "from 'dar' it is 'dá'", "dá")
        for m in _WILL_GIVE.finditer(text):
            if not re.search(r"(?<![\w-])(?:para|sem)\s+$", text[:m.start("at")], re.I) or m["at"].lower() == "dá":
                add("lost_r", m, "after this verb it is 'dar'", "dar")
    if "esta" in have:
        for rule in (_WHERE_IS, _IS_DOING):
            for m in rule.finditer(text):
                if re.match(r"\s+[a-zà-ú]+ndo\s+[a-zà-ú]+(?:ou|eu|iu)(?![\w-])", text[m.end("at"):]):
                    continue                                    # "perguntou e esta sorrindo respondeu": she
                add("esta_estar", m, "the verb is written with an accent ('está')", "está")
    for m in _ONE_GOOD.finditer(text) if not have.isdisjoint(_QUALITY_WORDS) else ():
        art, how, noun = m["at"].lower(), m["how"].lower(), m["noun"].lower()
        hers, article_hers = _gender(noun), art in ("uma", "a", "na", "da", "à", "essa", "esta", "nenhuma", "alguma")
        if hers is None or hers == article_hers or m["how"][0].isupper() and not m["at"].isupper() or how.endswith("o") and hers or how.endswith("a") and not hers or how in ("bom", "bons", "boas") or art in ("a", "à", "da", "esta") and not hers:
            continue                                            # "uma bom livro": two words to change, and which is not clear
        add("article_gender", m, f"'{m['at']} … {m['noun']}': the noun is {'feminine' if hers else 'masculine'}", _OTHER[art])
    for m in _THERE_ARE.finditer(text) if not have.isdisjoint(_ARE_MANY) else ():
        if m["at"].lower() == "segue" and (re.search(r"(?<![\w-])(?:es[st][ea]s)\s+[a-zà-ú]+$", m[0], re.I) or re.search(r"(?<![\w-])que\s+$", text[:m.start()], re.I)):
            continue                                            # "ainda segue esses princípios"
        if m["noun"].lower() not in ("vezes", "dias", "horas", "anos", "meses", "semanas"):
            add("verb_first", m, f"'{m['at']} … {m['noun']}': who does it is plural", _ARE_MANY.get(m["at"].lower()))
    for m in _OF_WHICH.finditer(text) if "qual" in have else ():
        if m["det"].lower() in ("dos", "das") and re.search(r"[a-zà-ú]\s+$", text[:m.start()]):
            continue                                            # "um mercado dos sentidos no qual": the market
        det, first = m["det"].lower(), m["at"].lower().split()[0]
        hers = det.endswith("as") if det not in ("dois", "três") else None if det == "três" else False
        fix = _WHICH_MANY[_OTHER_WHICH.get(first, first) if hers is not None and hers != (first in _WHICH_HERS) else first]
        add("which_number", m, f"'{m['noun']} … {m['at']}': the noun is plural", fix if hers is not None else None)
    for m in _MANY_DO.finditer(text) if not have.isdisjoint(_MANY_BEFORE) else ():
        if not _CLAUSE_OPENS_HERE.search(text[max(0, m.start() - 9):m.start()] if m.start() else ""):
            continue
        verb, noun = m["at"].lower(), m["noun"].lower()
        fix = _many_do(verb)
        if fix and not _noun(verb) and verb in _verbs() and verb not in _NOT_ITS_VERB and noun not in ("vezes", "dias", "anos", "horas") and (_noun(noun[:-1]) or _noun(noun[:-2])):
            add("subject_verb", m, f"'{m['noun']} {m['at']}': who does it is plural", fix)
    for m in _DO_IT.finditer(text) if not have.isdisjoint(_BEFORE_THE_VERB) else ():
        word = m["at"].lower()
        if not oldspelling.is_current(word) and word[-1] != "ê" and oldspelling.is_current(word + "r") and oldspelling.is_current(word[:-1] + {"a": "ando", "e": "endo", "i": "indo"}[word[-1]]) and not (word[-1] != "e" and re.match(r"(?:como|não)", m[0], re.I)):
            add("lost_r", m, f"'{m['at']}': after this it is '{word}r'", word + "r")
    return out
