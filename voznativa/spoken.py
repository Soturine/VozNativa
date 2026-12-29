"""v0.90: slips of who writes as one speaks, seen in a forum: "referente a linha", "cheguei a conclusão", "o código em baixo", "o exemplo a cima",
"um projeto aonde uso", "haviam erros", "existe outras formas", "não sei se isso e possível", "ao invez", "ele as vezes demora".
Every one is a suggestion.
"""
from __future__ import annotations

import re

from .mixups import _like_a_name
from .slips import _START, _cased, _flat, _is_plural, _word_set

# One of many, and so with its article: "referente a linha 5" is "à linha"; "acesso a educação" may have none and stays out
_ONE_OF_MANY = (r"tabela|página|pagina|linha|coluna|classe|função|funcao|variável|variavel|imagem|pasta|tela|lista|opção|opcao|tarefa|questão|pergunta|resposta|planilha|máquina|maquina|conta|entrada|saída|"
                r"quantidade|soma|posição|chave|palavra|letra|frase|figura|versão|sessão|query|consulta|string|url|aplicação|janela|câmera|foto|loja|empresa|turma|escola|data|hora|última|primeira|segunda|mesma|seguinte|outra\s+parte")
_ASKS = (r"referentes?|(?:em|com)\s+relação|acesso|igua(?:l|is)|relacionad[oa]s?|associad[oa]s?|vinculad[oa]s?|correspondentes?|pertencentes?|semelhantes?|equivalentes?|refere-se|referem-se|se\s+referem?|devido|graças|respeito")
_HAS_RELATED = re.compile(r"(?<![\w-])(?:ter|tem|têm|tinha|tinham|havia|haviam|tenha|tenham|teria|teriam|por|como)\s+$", re.I)          # "pode ter relacionado a quantidade", "tendo por referente a imagem"
_SUBJECT_AFTER = re.compile(r"(?<![\w-])(?:a|à|ao|às|aos)\s+(?:que|qual|quais|quem)(?:\s+se)?\s*$", re.I)                                  # "a questão a que se refere a nota"
_CRASE = re.compile(rf"(?<![\w-])(?:{_ASKS})\s+(?P<at>a)\s+(?P<noun>{_ONE_OF_MANY})(?![\w-])(?!\s+(?:e|ou)\s+(?:o|os|as)\b)", re.I)
_HAS_ACCESS = re.compile(r"(?<![\w-])(?:ter|terá|terão|tenha|tenho|tem|têm|teria|tinha|tive|teve|tendo|dar|dá|dou|dando|o|um|de|do|sem|seu|meu|com|ao|no|qualquer|algum|nenhum|todo|livre|total|permitir|permite|obter|ganhar|negar|bloquear|liberar|consigo|conseguir|conseguem|consegue)\s+$", re.I)      # "eu acesso a tela" is the verb
_WHY = re.compile(r"(?<![\w-])devido\s+(?P<at>a)\s+(?P<noun>falta|quantidade|existência|ausência|forma|complexidade|necessidade|presença|natureza|diferença|mudança|baixa|alta|grande)(?![\w-])", re.I)
_CONCLUDES = re.compile(r"(?<![\w-])cheg(?:o|a|am|uei|ou|amos|aram|ar|ando|aria|ado)\s+(?P<at>a)\s+(?:(?:seguinte|mesma)\s+conclusão|conclusão)(?![\w-])", re.I)
_SEARCHES = re.compile(r"(?<![\w-])(?:estou|está|estava|estamos|estão|estive|ando|vou|vai|vamos|saí|saiu|continuo)\s+(?P<at>a)\s+procura\s+d(?:e|o|a|os|as|esse|essa|isso)(?![\w-])", re.I)

# In Portugal "em baixo" is written apart, and right: the new rule speaks only where something shows Brazil
OF_PORTUGAL = re.compile(r"(?<![\w-])(?:factos?|contact(?:o|os|ar|e)|utilizador(?:es)?|ficheiros?|ecrãs?|equipas?|telemóve(?:l|is)|autocarros?|registos?|planeamento|connosco|comboios?|rapariga|casa\s+de\s+banho|"
                          r"[a-zà-ú]*[óé](?:ni|mi)[cmt][a-zà-ú]*|António|bebés?|est(?:ou|á|ão|amos|ava|avam|ás)\s+a\s+[a-zà-ú]+r|podes|tens|queres|fazes|aceder|consoante|gostava\s+de|telemovel|até\s+(?:à|ao)s?)(?![\w-])")
OF_BRAZIL = re.compile(r"(?<![\w-])(?:voc[eê]s?|vcs?|pra|pro|usu[aá]rios?|arquivos?|telas?|registros?|equipes?|planilhas?|celular(?:es)?|ônibus|galera|a\s+gente|cadastr\w+|"
                       r"(?:est|t)(?:á|a|ão|ou|ô|o|ava|avam)\s+(?!quando|segundo)[a-zà-ú]+ndo|[a-zà-ú]*[êô](?:ni|mi)[cmt][a-zà-ú]*)(?![\w-])", re.I)
# "O código em baixo" is a place; "em baixo nível", "em baixo relevo" say how
_BELOW = re.compile(r"(?<![\w-])(?P<at>em\s+baixo)(?=\s*(?:[.,;:!?)]|$)|\s+(?:d[aeo]s?|do\s+outro|segue|está|esta|é|o|a|os|um|uma|para|pra|e|que|não|eu|tem|temos|você|mostra|aparece|como|no|na|com|ou|foi)(?![\w-]))", re.I)
_HERE_BELOW = r"exemplos?|códigos?|codigos?|imagem|imagens|classe|função|funções|erros?|comandos?|scripts?|linhas?|links?|tabelas?|métodos?|metodos?|arquivos?|campos?|trechos?|query|consulta|figura|resposta|respostas|perguntas?|solução|forma|site|mostrad[oa]s?|citad[oa]s?|descrit[oa]s?|informad[oa]s?|logo|conforme|segue|seguem|como|mais"
_UP_DOWN = re.compile(rf"(?:(?<![\w-])(?P<before>{_HERE_BELOW})\s+|{_START})(?P<at>a\s+(?P<way>cima|baixo))(?![\w-])(?!\s+(?:renda|autoestima|estatura|temperatura|idade|qualidade))", re.I)

# "Um projeto aonde uso": nobody goes anywhere. With a verb that goes, "aonde" is right ("aonde ele vai", "aonde quero chegar")
_WHERE = re.compile(r"(?<![\w-])(?P<at>aonde)\s+(?P<rest>[^.;!?]{3,60})", re.I)
# "O dinheiro chega aonde as pessoas estão": the verb before goes too
_ARRIVES = re.compile(r"(?<![\w-])(?:(?:cheg|lev|volt|mand|envi|dirig|retorn|encaminh)\w*|vou|vai|vão|ir|foi|foram|fui|ia|iam|indo|v[aá])\s+(?:(?!onde)[^\W\d_]+\s+){0,2}$", re.I)
_GOES = re.compile(r"(?<![\w-])(?:ir|vá|vás|vão|irei|irá|irão|iria|vou|vai|vamos|vão|foi|fui|foram|fomos|for|forem|ia|iam|indo|cheg\w*|lev[aeo]\w*|volt[aeo]\w*|mand\w+|envi\w+|dirig\w+|retorn\w+|redirecion\w+|direcion\w+|aponta\w*|sub[aei]\w*|desc[ei]\w*|mov\w+|jog[aou]\w*|encaminh\w+|quis\w*|quiser\w*|queira\w*|vem|veio|vier\w*|pass[aeo]\w*|entr[aeo]\w*|coloc\w+|aport\w+|atrac\w+|desembarc\w+|migr\w+|emigr\w+|mud\w+|segu\w+|corr\w+|cai\w*|part\w+|caminh\w+|viaj\w+|fug\w+|conduz\w*)(?![\w-])", re.I)

# "Haviam erros", "se houverem registros"; "haviam chegado" and "haviam os alunos saído" have a subject
_THERE_WERE = re.compile(r"(?<![\w-])(?P<at>haviam|houverem|houvessem|haveriam)\s+(?P<many>(?:mais|muitos|muitas|outros|outras|esses|essas|grandes|diferentes|novos|novas)\s+)?(?P<noun>[a-zà-ú]{3,}s)(?![\w-])(?P<next>\s+[^\W\d_]+)?", re.I)
_WAS = {"haviam": "havia", "houverem": "houver", "houvessem": "houvesse", "haveriam": "haveria"}
_PARTICIPLE = re.compile(r"(?:[aiíe]d|feit|dit|vist|post|escrit|abert|mort|pres|eleit|vind|ganh|pag|gast)[oa]s?$", re.I)
_NO_THING = frozenset("nós nos eles elas vós lhes vos mais antes depois apenas simples pois três seis dois duas menos jamais demais ambos ambas todos todas uns umas os as aos às das dos nas nos muitos muitas alguns algumas vários várias outros outras esses essas diversos diversas tantos tantas poucos poucas inúmeros inúmeras".split())

# "Existe outras formas": what exists is many
_EXISTS = re.compile(r"(?<![\w-])(?P<at>existe|existia)\s+(?:vári[oa]s|varias|varios|outr[oa]s|alguns|algumas|muit[oa]s|divers[oa]s|dois|duas|três|esses|essas)\s+(?P<noun>[a-zà-ú]{3,})(?![\w-])", re.I)
_EXIST = {"existe": "existem", "existia": "existiam"}
_TIMES = frozenset("vezes anos dias meses semanas horas séculos décadas casos".split())

# "Não sei se isso e possível"
_IT_IS = re.compile(rf"(?:{_START}|(?<![\w-])(?:se|que|pois|porque|mas|pq|sei)\s+)(?:isso|isto|ele|ela)\s+(?P<at>e)\s+(?:poss[íi]vel|muito\s+(?!mais\b)[a-zà-ú]+|necess[áa]rio|obrigat[óo]rio|correto|errado|normal|recomendado|recomend[áa]vel|bem\s+[a-zà-ú]+)(?![\w-])(?=\s*(?:[.,;:!?)]|$|(?:com|em|fazer|de|para|no|na|usar|por|pois|porque|mas|e|sem|ter)\b))", re.I)

_INSTEAD = re.compile(r"(?<![\w-])ao\s+(?P<at>invez|inves|envez|envés|inveis)(?![\w-])", re.I)
_SOMETIMES = re.compile(r"(?P<word>[^\W\d_]+)(?P<comma>,?)\s+(?P<at>as\s+vezes)(?=\s+(?P<next>[a-zà-ú]+)|\s*[,.;:)])", re.I)
_VERBS_OF_NOW = re.compile(r"(?:pode|não|nao|é|está|fica|demora|dá|da|funciona|aparece|tem|vem|vai|precisa|acontece|retorna|falha|trava|varia|variam|podem|ficam|são|ele|ela|eu|o|a|preciso|tenho|quero|você|isso|quando|até|nem|só|também|um|uma|me|se)$", re.I)
_COUNTED = re.compile(r"(?:tod[oa]s|ambas|quantas|contar|conta|soma|somar|são|foram|de|das|nas|por|pel[ao]s|com|em|tantas|muitas|várias|demais|outras|e\s+todas|repet\w+|multiplic\w+|conforme|entre|sobre|durante)$", re.I)

_WORDS = frozenset("a em aonde haviam houverem houvessem haveriam existe existia e ao as".split())


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)
    if _WORDS.isdisjoint(have):
        return out

    def add(kind: str, m: re.Match, message: str, fix: str) -> None:
        if not (m["at"].isupper() and len(m["at"]) > 1 or m["at"][0].isupper() and _like_a_name(text, *m.span("at"))):
            out.append((kind, *m.span("at"), message, _cased(fix, m["at"])))

    if "a" in have:
        for m in (*_CRASE.finditer(text), *_WHY.finditer(text)):
            if m["at"] == "a" and not _SUBJECT_AFTER.search(text[:m.start()]) and not (re.match(r"(?:relacionad|referente)", m[0], re.I) and _HAS_RELATED.search(text[:m.start()])) and not (m[0].lower().startswith("devido") and re.match(r"\s+(?:não\s+)?[a-zà-ú]*[aeio]r(?![\w-])", text[m.end():])) and not text[m.start():m.end()].isupper() and (
                    not m[0].lower().startswith("acesso") or _HAS_ACCESS.search(text[:m.start()])):
                add("singular_crase", m, f"'{' '.join(m[0].split())}': the word before it asks for 'a', which joins the article ('à')", "à")
        if " conclusão" in low:
            for m in _CONCLUDES.finditer(text):
                add("singular_crase", m, "one arrives 'a' a conclusion, and the 'a' joins the article ('à')", "à")
        if " a procura d" in low:
            for m in _SEARCHES.finditer(text):
                add("lost_crase", m, "'à procura de' has the accent", "à")
        if " a cima" in low or " a baixo" in low:
            for m in _UP_DOWN.finditer(text):
                fix = "acima" if m["way"].lower() == "cima" else "abaixo"
                add("word_division", m, f"'{m['at']}' is written '{fix}'", fix)
    if " em baixo" in low and not re.search(r"\bem\s+baixo,?\s+(?:e|ou|a|médio|moderado|regular|e\s+médio)(?:\s+(?:e|ou))?\s+(?:em\s+)?(?:alto|médio|baixo|elevado)", text, re.I):
        for m in _BELOW.finditer(text):
            if m["at"][3:].strip()[0] == "b":
                add("connective", m, "'em baixo', of a place, is written 'embaixo'", "embaixo")
    if "aonde" in have:
        for m in _WHERE.finditer(text):
            if not _GOES.search(m["rest"]) and not _ARRIVES.search(text[:m.start()]) and not re.search(r"(?<![\w-])(?:até|de)\s+$", text[:m.start()], re.I):
                add("onde_aonde", m, "'aonde' is for going to a place; to be in one, 'onde'", "onde")
    if not _WAS.keys().isdisjoint(have):
        for m in _THERE_WERE.finditer(text):
            noun = m["noun"].lower()
            if noun in _NO_THING or not _is_plural(noun) or _PARTICIPLE.search(noun) or m["next"] and _PARTICIPLE.search(m["next"]) and not m["many"] and not m["next"].lower().endswith("s") or re.search(
                    r"(?<![\w-])(?:eles|elas|que|os\s+\w+|as\s+\w+|vocês|quem|se)\s+$", text[:m.start()], re.I) and m["at"].lower() == "haviam" and not re.search(r"(?<![\w-])(?:se|que)\s+$", text[:m.start()], re.I):
                continue                                        # "eles haviam", "haviam chegado"
            fix = _WAS[m["at"].lower()]
            add("existential_haver", m, f"'{m['at']} {noun}': 'haver' meaning 'existir' is impersonal (singular)", fix)
    if "existe" in have or "existia" in have:
        for m in _EXISTS.finditer(text):
            if m["noun"].lower() not in _TIMES and m["noun"].lower() != "não":
                fix = _EXIST[m["at"].lower()]
                add("verb_first", m, f"'{m[0]}': the verb agrees with what comes after it ('{fix}')", fix)
    if "e" in have:
        for m in _IT_IS.finditer(text):
            add("e_is", m, "the verb is 'é'", "é")
    if "ao" in have:
        for m in _INSTEAD.finditer(text):
            add("misspelling", m, "'ao invés' is written with an 's' and an accent", "invés")
    if " as vezes" in low:
        for m in _SOMETIMES.finditer(text):
            if not _COUNTED.search(m["word"]) and (m["next"] and _VERBS_OF_NOW.match(m["next"]) or not m["next"] and m["comma"]) and not re.search(r"[aei]r$", m["word"]):
                add("lost_crase", m, "'às vezes', of time, has the accent", "às vezes")
    return out
