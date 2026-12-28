"""v0.77: what a word asks of the next one and did not get: "não sei porque ele saiu", "a cidade que eu moro", "os dados que dispomos", "pode vim",
"as mesma pessoas", "segue anexo os documentos", "a atriz, cuja foi premiada", "saiu a pouco tempo"."""
from __future__ import annotations

import re

from .slips import _cased, _flat, _word_set

# "Não sei porque ele saiu": a question told, so "por que". "Eu sei porque vi" gives the cause, and so does "não posso dizer porque é segredo"
_KNOWS = (r"(?:(?P<not>(?:não|nem|nunca|ninguém|jamais)\s+(?:(?:se|me|te|lhe|eu|consigo|consegue|conseguiu|consegui|conseguem|conseguimos|posso|pude|dá\s+para|dá\s+pra)\s+){0,2}(?:sei|sabe|sabem|sabemos|sabia|sabiam|saber|entendo|entende|entendem|entendemos|entendi|entendeu|"
          r"entendia|entender|compreendo|compreende|compreendi|compreender|imagino|explica|explicou|explicam|explicaram))|"
          r"(?P<want>(?:quer|quero|queria|queriam|queremos|gostaria|gostariam|gostaríamos|desejo|desejaria|preciso|precisa|precisamos|tent[aeo]\w*|procur\w+|pode|poderia|podem|poderiam|posso|vou|vai|ajuda|para|a|de|e|ou)\s+(?:de\s+|a\s+)?(?:me\s+|nos\s+|te\s+|lhe\s+)?(?:saber|entender|compreender|"
          r"descobrir|explicar)(?:-me|-nos|-lhe|-te|-lhes)?)|(?P<told>(?:agora|finalmente|hoje|já)\s+(?:eu\s+)?(?:entendo|entendi|sei|compreendo|compreendi)|perguntou(?:-lhe|-me)?|perguntei(?:-lhe)?|se\s+pergunta|perguntam|perguntar(?:-lhe|-me)?|"
          r"(?:isso|isto|o\s+que|ele|ela|autor|autora|texto|artigo)\s+(?:já\s+)?(?:explica|explicou)))")
_WHY_ASKED = re.compile(rf"(?<![\w-]){_KNOWS}\s+(?P<at>porque)(?![\w-])(?P<after>\s*(?:[.,;:!?)»”]|$)|\s+mas\b)?", re.I)
_NOT_BECAUSE = re.compile(r"\s+(?:senão|de|d[ao]s?)\b", re.I)
_NEVER_ASKED = re.compile(r"\s+(?:nunca|não\s+(?:quer\w*|quis\w*))\b", re.I)                        # "ninguém sabe porque nunca contamos"
_EASY = re.compile(r"(?<![\w-])f[áa]c(?:il|eis)\s+$", re.I)                       # "fáceis de entender porque são curtos"
_ASIDE = re.compile(r"\s*,\s+(?:segundo|conforme|apesar|mesmo|embora|ao|à|em|n[ao]s?|durante|depois|antes|para|de\s+acordo)\s+[^,.;:!?]+,\s+\w", re.I)
_WILL_NOT = re.compile(r"(?<![\w-])(?:não|nem|nunca)\s+$", re.I)
_THE_WHY = re.compile(r"(?<![\w-])(?:sab|entend|compreend|expli[cq]|sei|descobr|diz|diss|pergunt|mostr|perceb|justific|question|conhe[cç])\w*\s+o\s+(?P<at>porque)(?=\s*(?:[.,;:!?)»”]|$))", re.I)

# "A cidade que eu moro", "os dados que dispomos": the verb asks for "em", "de" or "a" before "que". The one who lives, needs or trusts is said, or is "eu" or "nós"
_DET = (r"(?P<det>(?:n?[oa]s?|d[oa]s?|aos?|às?|pel[oa]s?|n?uma?s?|uns|(?:n|d)?ess[ea]s?|(?:n|d)?est[ea]s?|(?:n|d)?aquel[ea]s?|àquel[ea]s?|seus?|suas?|meus?|minhas?|noss[oa]s?|alguns|algumas|vári[oa]s|muit[oa]s|tod[oa]s\s+[oa]s|cada|únic[oa]s?|primeir[oa]s?|últim[oa]s?|"
        r"mesm[oa]s?|melhor(?:es)?|outr[oa]s?|demais|dois|duas|três|quatro|em|de|para|com))")
# One word may come between: "as enormes quantidades", "a única pessoa"; and not "o projeto demonstra que"
_LIKE = r"(?:(?:[^\W\d_]+s\s+(?=[^\W\d_]+s\s))|(?:grande|únic[oa]|últim[oa]|primeir[oa]|mesm[oa]|própri[oa]|nov[oa]|melhor|pior|maior|menor|outr[oa]|pouc[oa]|quantidade|tipo|quant[oi]a|número|parte)\s+(?:de\s+)?)?"
_WHO = (r"(?P<who>(?:eu|tu|você|vocês|voc|vc|vcs|ele|ela|eles|elas|nós|a\s+gente|(?:o|a|os|as|seus?|suas?|meus?|minhas?|noss[oa]s?)\s+[^\W\d_]+)\s+)?")
_BETWEEN = r"(?:(?:já|ainda|não|mais|mesmo|sempre|tanto|também|hoje|agora|nunca|só|realmente|atualmente)\s+){0,2}"
_PLACE = (r"cidades?|casas?|pa[ií]s(?:es)?|lugar(?:es)?|loca(?:l|is)|bairros?|ruas?|empresas?|apartamentos?|vilas?|região|regiões|estados?|prédios?|mundo|planeta|escolas?|colégios?|universidades?|faculdades?|fazendas?|aldeias?|municípios?|povoados?|sítios?|quartos?|"
          r"projetos?|setor(?:es)?|lojas?|hospita(?:l|is)|jorna(?:l|is)|ambientes?|sociedade|comunidades?|departamentos?|laboratórios?|instituiç(?:ão|ões)|condições|laborat[óo]rio|continente|ilhas?|território|firma|fábricas?|escritórios?")
_LIVED = (r"mor(?:o|a|am|amos|ei|ou|aram|ava|avam|ávamos)|trabalh(?:o|a|am|amos|ei|ou|aram|ava|avam|ávamos)|viv(?:o|e|em|emos|i|eu|eram|ia|iam|íamos)|nasc(?:i|eu|emos|eram)|estud(?:o|a|am|amos|ei|ou|aram|ava|avam|ávamos)|resid(?:o|e|em|imos|i|iu|iram|ia|iam)")
_IN_IT = re.compile(rf"(?<![\w-]){_DET}\s+(?:(?:mesm|própri|pequen|grand|antig|nov|últim|primeir)\w+\s+)?(?P<noun>{_PLACE})\s+(?P<at>que)\s+{_WHO}{_BETWEEN}(?P<verb>{_LIVED})(?![\w-])(?P<after>\s+[^\W\d_]+)?", re.I)
_ENDS = r"(?=\s*(?:[.,;:!?)»”]|$)|\s+(?:para|e|mas|quando|em\s+\d|n[ao]|nas|nos(?!\s+[^\W\d_]+r\b)|naquel[ea]|hoje|agora|desde|até|durante|porque|pois|são|é|foi|foram|era|eram|está|estão|não)\b)"
_NEEDED = (r"precis(?:o|a|am|amos|ei|ou|aram|ava|avam|ávamos)|necessit(?:o|a|am|amos|ei|ou|ava|avam)|disp(?:onho|õe|õem|omos|unha|unham|ôs|us)|particip(?:o|a|am|amos|ei|ou|aram|ava|avam|ávamos)|depend(?:o|e|em|emos|ia|iam)")
_OF_IT = re.compile(rf"(?<![\w-]){_DET}\s+{_LIKE}(?P<noun>[^\W\d_]{{3,}})\s+(?P<at>que)\s+{_WHO}{_BETWEEN}(?P<verb>{_NEEDED})(?![\w-]){_ENDS}", re.I)
_TRUSTED = r"confi(?:o|a|am|amos|ei|ou|ava|avam)|acredit(?:o|a|am|amos|ei|ou|ava|avam)|insist(?:o|e|em|imos|i|iu)"
_ON_IT = re.compile(rf"(?<![\w-]){_DET}\s+{_LIKE}(?P<noun>[^\W\d_]{{3,}})\s+(?P<at>que)\s+{_WHO}{_BETWEEN}(?P<verb>{_TRUSTED})(?![\w-])(?=\s*(?:[.,;:!?)»”]|$))", re.I)
_BELONGS = re.compile(rf"(?<![\w-]){_DET}\s+{_LIKE}(?P<noun>[^\W\d_]{{3,}})\s+(?P<at>que)\s+{_WHO}{_BETWEEN}(?P<verb>pertenc(?:e|em|emos|i|eu|ia|iam)|me\s+refiro|me\s+referi|me\s+referia|nos\s+referimos|se\s+refer(?:e|em|iu|ia|iam))(?![\w-]){_ENDS}", re.I)
_FIRST_PERSON = re.compile(r"(?:o|i|ei|mos)$", re.I)
_OPENS_A_CLAUSE = frozenset("impressão ideia fato facto certeza vez opinião sensação notícia prova hipótese possibilidade medida caso hora momento dia ano época conclusão esperança dúvida medo sinal modo maneira forma ponto exemplo verdade resposta "
                            "ele ela eles elas essa esse isso essas esses esta este estas estes qual quais que quem tudo nada algo isso isto isto aquilo mais menos sempre mesmo claro óbvio certo tranquilo visto dado sendo será também assim logo antes depois desde além para acho acha creio disse diz dizem saber sabe parece pena sorte "
                            "vontade desculpa crença jeito vezes dias anos vista consideração conta única primeira segunda última primeiro único último mínimo máximo tanto tal tão muito pouco todos todas cada lugar tese teoria afirmação alegação argumento informação".split())
_LAW = re.compile(r"\b(?:lei|leis|código|decreto|artigo|constituição|norma|regulamento|estatuto|regimento|portaria)$")
_IT_WAS_THERE = re.compile(r"(?<![\w-])(?:é|foi|era|será|seria|sendo|fosse)\s+(?:(?:[^\W\d_]+)\s+){0,2}$", re.I)

def _spelled(alternatives: str) -> frozenset[str]:
    """Every word of ``mor(?:o|a)|viv(?:o|e)``: a look at the words of the sentence spares it the four patterns."""
    return frozenset(m[1] + end.replace("ç?", "") for m in re.finditer(r"(\w+)\(\?:([^)]*)\)", alternatives) for end in m[2].split("|"))


_ASKING = {_IN_IT: _spelled(_LIVED), _OF_IT: _spelled(_NEEDED), _ON_IT: _spelled(_TRUSTED),
           _BELONGS: _spelled("pertenc(?:e|em|emos|i|eu|ia|iam)|refer(?:e|em|imos|i|iu|ia|iam)|refir(?:o)")}

# "Pode vim conversar": the infinitive is "vir"
_COME = re.compile(r"(?<![\w-])(?:pod(?:e|em|emos|ia|iam|eria|eriam|er)|posso|dev(?:e|em|o|emos|ia|eria|eriam)|v[ãa]i?o?|vou|vamos|ia|iam|iria|iriam|quer|querem|quero|queria|queriam|quis|t[eê]m\s+(?:que|de)|tenho\s+(?:que|de)|tinha\s+(?:que|de)|teve\s+(?:que|de)|teria\s+(?:que|de)|terá\s+(?:que|de)|consegu\w+|"
                   r"costum\w+|precis\w+|(?:antes|depois|trabalho|liberdade|gost\w+|deix\w+|par\w+|oportunidade|vontade|medo|hora|vez|ideia|jeito|pretexto)\s+de|pr?ar?a|sem)\s+(?P<at>vim)(?![\w-])", re.I)
_WHERE_FROM = re.compile(r"(?<![\w-])(?:onde|aonde|quando|como|que|porque|quem)\s+[^.;!?]{0,25}$", re.I)

# "Os mesmo critérios", "as outra pessoas"
_SAME = re.compile(r"(?<![\w-])(?:(?:[oa]s|d[oa]s|n[oa]s|aos|às|pel[oa]s|(?:d|n)?ess[ea]s|(?:d|n)?est[ea]s)\s+)(?P<at>mesm[oa]|própri[oa]|outr[oa]|últim[oa])\s+(?:(?:dois|duas|três|quatro|cinco|\d+)\s+)?(?P<noun>[^\W\d_]{2,}s)(?![\w-])", re.I)
_SAME_ALONE = re.compile(r"(?<![\w-])(?P<det>[oa]s|d[oa]s|n[oa]s|aos|às|pel[oa]s)\s+(?P<at>mesm[oa])\s+(?=(?:são|foram|eram|estão|estavam|podem|devem|têm|tinham|serão|seriam|não|já|que)\b)", re.I)

# "A atriz, cuja foi premiada": "cujo" says whose, and what comes next has to be the thing owned
_WHOSE = re.compile(r"(?<![\w-])(?P<at>cuj[oa]s?)\s+(?P<verb>foi|foram|é|são|era|eram|está|estão|estava|estavam|não|já|nunca|será|serão|fosse|seja|também|se|tem|têm|teve|ainda|pode|podem|deve|devem)\s+(?P<next>[^\W\d_]+)?", re.I)
_SO_CALLED = re.compile(r"(?<![\w-])dit[oa]s?$", re.I)
_FINITE = re.compile(r"(?:[aeio]u|[aei]ram|ava|avam|iam|[aei]mos|[^aeo]ia|se)$(?<!ncia)(?<!ória)")
_BEING = frozenset("foi foram é são era eram está estão estava estavam será serão fosse seja tem têm teve pode podem deve devem".split())

# "Segue anexo os documentos"
_SENT = re.compile(r"(?<![\w-])(?P<at>segue(?P<how>\s+(?:em\s+anexo|anex[oa]|abaixo|aqui|junto)))\s+(?P<art>os|as|alguns|algumas|dois|duas|três|quatro)\s+(?P<noun>[^\W\d_]+s)(?![\w-])", re.I)

# "Saiu a pouco tempo": time gone by
_AGO = re.compile(r"(?<![\w-])(?P<at>a)\s+(?:muito\s+)?(?:pouco|algum|bastante|muito)\s+tempo(?![\w-])(?!\s+(?:d[aeo]s?|que\s+(?:falta|resta|vem))\b)", re.I)
_PAST = re.compile(r"(?<![\w-])(?:[^\W\d_]{2,}(?:ei|ou|eu|iu|aram|eram|iram|ava|avam|ia|iam|ada|ado|adas|ados|ida|ido|idas|idos)|foi|foram|fiz|fez|era|eram|está|estão|estou|existe|existem|conheço|conhece|sou|é|são|saí|li|vi|teve|veio|vieram|começou|já)(?![\w-])", re.I)
_NOT_AGO = re.compile(r"(?<![\w-])(?:daqui|daki|dali|dela|dele|devido|graças|quanto|relação|restrit\w+|limitad\w+|reduzid\w+|equival\w+|correspond\w+|igual|referentes?|relativ\w+|junto|até|d.aqui|dedic\w+|frente|respeito|inferior|superior|refer\w+|lev\w+|resum\w+|sujeit\w+)\s+(?:\w+\s+)?$", re.I)


# v0.78: how people write in messages
_OPENS = r"(?:^|(?<=[.!?,;:(]\s)|(?<=\bque\s)|(?<=\be\s)|(?<=\bmas\s)|(?<=\bmais\s)|(?<=\bse\s)|(?<=\bquando\s)|(?<=\bporque\s)|(?<=\bcomo\s)|(?<=\baí\s)|(?<=\bhoje\s)|(?<=\bamanhã\s)|(?<=\bentão\s))"
_THE_PEOPLE = re.compile(_OPENS + r"(?P<at>[Aa]gente)\s+(?:vai|vamos|tem|não|nem|se|pode|quer|fica|faz|fez|sabe|vê|viu|precisa|já|nunca|só|sempre|tava|estava|ia|podia|deve|fala|usa|gosta|conversa|combina|chega|sai|volta|espera|manda|compra|te|lhe|mesmo)(?![\w-])")
_OF_THE_POLICE = re.compile(r"\b(?:agentes|pol[ií]ci\w+|secret[oa]|pres[oa]|detid[oa]|FBI|CIA|PF|KGB|delegad[oa]|suspeit[oa]|crimes?|penitenciári[oa]|espi[ãa]o|espionagem|federal|serviço|funcionári[oa]|causador|patogênic[oa]|químic[oa]|infeccios[oa]|trânsito|saúde)\b", re.I)
_AT_THE_HOUR = re.compile(r"(?P<before>[^\W_]+)(?P<gap>,?\s+)(?P<at>as)\s+(?:\d{1,2}(?:h(?:oras?)?(?:\d\d)?(?:min)?|:\d\d(?:\s*h)?)|\d{1,2}\s+horas)\s*(?=[.,;!?)]|$)", re.I)
_NO_ACCENT_THERE = frozenset("é sao será até ate para paras pra após desde entre e ou todas das nas durante sobre contra por com sem antes depois às são eram foram só apenas de do da quase próximas primeiras últimas pelas perante ante".split())
_THERE = re.compile(r"(?<![\w-])(?P<before>por|e|até|daqui|dali)\s+(?P<at>(?-i:ai))(?![\w-])(?!!|\s+(?:de|d[aeo]s?|daquel[ea]s?|meu|seu|sua|que|jesus|minha)\b)(?!\s*,?\s*ai\b)", re.I)
_IT_IS = re.compile(r"(?:^|(?<=[.!?]\s))(?P<at>[Ee]sta)\s+(?=(?:tudo|faltando|errado|certo|pronto|cheio|bem|bom|ótimo|lindo|frio|quente|difícil|caro|quebrado|funcionando|chovendo)\b)")
_OF_THE_WORD = re.compile(r"\b(?:singular|plural|ortogr\w+|gram[aá]t\w+|palavras?|escrev\w+|escrit[oa]s?|separad[oa]|significa)\b", re.I)
_HERE_ARE = re.compile(r"(?:^\W*(?:[^\W\d_]+\s+){0,3}[^\W\d_]+[,!]\s|^|(?<=[.!?]\s))(?P<at>[Ss]egue)\s+(?=(?:os|as)\s+(?:arquivos|documentos|fotos|links|dados|comprovantes|anexos|informações|imagens|planilhas|relatórios|notas|fontes|datas|horários|orientações|instruções|respostas|contatos|boletos|recibos|referências|perguntas)\b)")


def _in_messages(text: str, have: set[str]) -> list:
    out = []
    if "agente" in have:
        for m in _THE_PEOPLE.finditer(text):
            if not _OF_THE_POLICE.search(text) and not _OF_THE_WORD.search(text):        # nor "escreveu 'agente vai', que é singular"
                out.append(("word_division", *m.span("at"), "who speaks says 'a gente', two words; 'agente' is who acts for a police or a company", _cased("a gente", m["at"])))
    if "as" in have:
        for m in _AT_THE_HOUR.finditer(text):
            if m["before"].lower() not in _NO_ACCENT_THERE and not (m["before"].endswith("r") and "horas" in m[0]) and not re.search(r"\bdas\s+\d[^.;]{0,12}$", text[:m.start("at")], re.I):
                out.append(("hour_crase", *m.span("at"), "the hour takes 'às'", _cased("às", m["at"])))
    if "ai" in have:
        for m in _THERE.finditer(text):
            out.append(("missing_accent", *m.span("at"), "the place is 'aí'; 'ai' is a cry", _cased("aí", m["at"])))
    if "esta" in have:
        for m in _IT_IS.finditer(text):
            out.append(("esta_estar", *m.span("at"), "'está', of the verb, has an accent", _cased("está", m["at"])))
    if "segue" in have:
        for m in _HERE_ARE.finditer(text):
            out.append(("sent_plural", *m.span("at"), "what is sent is plural", _cased("seguem", m["at"])))
    return out


def _asked(text: str) -> list[re.Match]:
    return [m for m in _WHY_ASKED.finditer(text) if not (_NOT_BECAUSE.match(text, m.end("at")) or m["at"].istitle()        # a title: "Se Não Sabe Porque É Que Pergunta"
                                                         or m["not"] and _NEVER_ASKED.match(text, m.end("at")) or _EASY.search(text[:m.start()]) or m["want"] and _WILL_NOT.search(text[:m.start()]))]        # "não posso explicar porque é segredo"


def asked_reasons(text: str) -> list[int]:
    """Where a "porque" stands for a question told: "não sei porque ele saiu"."""
    return [m.start("at") for m in _asked(text)]


def _why(text: str) -> list:
    out = []
    for m in _asked(text):
        end = m["after"] is not None and not _ASIDE.match(text, m.end("at"))       # "isso explica por que, segundo ela, a loja fechou"
        out.append(("why_form", *m.span("at"), "the reason somebody asks for is " + ("'por quê' at the end" if end else "'por que', two words"), _cased("por quê" if end else "por que", m["at"])))
    for m in _THE_WHY.finditer(text):
        out.append(("why_form", *m.span("at"), "'the reason' is one word: 'porquê'", _cased("porquê", m["at"])))
    return out


def _without_the_preposition(text: str, have: set[str]) -> list:
    out = []
    for rule, right in ((_IN_IT, "em que"), (_OF_IT, "de que"), (_ON_IT, "em que"), (_BELONGS, "a que")):
        if _ASKING[rule].isdisjoint(have):
            continue
        for m in rule.finditer(text):
            who, verb, noun, det = (m["who"] or "").strip().lower(), m["verb"].lower(), m["noun"].lower(), m["det"].lower()
            if not who and not _FIRST_PERSON.search(verb) or noun in _OPENS_A_CLAUSE and rule is not _IN_IT:
                continue                                        # "as crianças que precisam": they are the ones who need
            if det[0] == "n" and det not in ("nosso", "nossa", "nossos", "nossas") or det == "em":
                if _IT_WAS_THERE.search(text[:m.start()]):
                    continue                                    # "foi nesta casa que ele nasceu"
            if right == "de que" and det[0] == "d" and _IT_WAS_THERE.search(text[:m.start()]) or right == "a que" and (det in ("ao", "aos", "à", "às") or re.match(r"a\s+(?:el|est|ess|aquel)[ea]s?$", who)):
                continue                                        # "é dessa atitude que precisamos"; "é à tradução que me refiro"; "que a ela se refere"
            if re.match(r"[oa]\s", who) and verb.endswith("m"):
                continue                                        # "os prédios que o circundam pertencem à escola": the verb is not of "que"
            if verb.startswith("disp") and _LAW.search(who):
                continue                                        # "os fatos que a lei dispõe"
            if rule is _IN_IT and re.search(r"\bdi(?:z|zem|sse|sseram)|afirm\w+|declar\w+|cont(?:ou|aram)\b", text[max(0, m.start() - 60):m.start()], re.I) and noun.startswith("jorna"):
                continue                                        # "afirmou aos jornais que ela nasceu ali"
            if noun[0] != m["noun"][0]:
                continue                                        # "convencer os Thals que eles precisam"
            if rule is _IN_IT and verb.startswith(("trabalh", "estud", "viv")) and (m["after"] or "").strip().lower() in ("intensamente", "bem", "melhor", "muito"):
                continue
            out.append(("relative_preposition", *m.span("at"), f"'{' '.join(m[0].split())}': the verb asks for '{right.split()[0]}' ('{right}')", right))
    return out


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)
    if "porque" in have:
        out += _why(text)
    if "que" in have:
        out += _without_the_preposition(text, have)
    if "vim" in have:
        for m in _COME.finditer(text):
            if m["at"] == "vim" and not _WHERE_FROM.search(text[:m.start()]):
                out.append(("vir_form", *m.span("at"), "after another verb it is 'vir'; 'vim' is 'eu vim'", "vir"))
    out += _in_messages(text, have)
    if have & {"mesmo", "mesma", "próprio", "própria", "outro", "outra", "último", "última"}:
        for m in (*_SAME.finditer(text), *_SAME_ALONE.finditer(text)):
            hers, alone = text[m.start():m.start("at")].rstrip().lower().endswith(("as", "às")), "det" in m.groupdict()
            if hers != m["at"].lower().endswith("a") and not alone:
                continue                                        # "essas mesmo pequenas": even the small ones
            out.append(("same_plural", *m.span("at"), f"'{' '.join(m[0].split())}': the word before it is plural", m["at"][:-1] + ("as" if hers else "os")))
    if have & {"cujo", "cuja", "cujos", "cujas"}:
        for m in _WHOSE.finditer(text):
            before, verb, then = text[:m.start()].rstrip(), m["verb"].lower(), (m["next"] or "").lower()
            if before and m["at"][0].isupper() or _SO_CALLED.search(before) or verb not in _BEING and verb != "se" and then not in _BEING and not _FINITE.search(then):
                continue                                        # "o Hotel Cujas foi"; "o dito cujo não veio"; "cuja não aceitação", "cujo já famoso livro"
            alone = verb in _BEING and not (verb in ("é", "são", "era", "eram") and then in ("o", "a", "os", "as"))        # "cuja é a capital" is "de que", "da qual" or "que"
            out.append(("whose_alone", *m.span("at"), "'cujo' says whose, and the thing owned comes right after it; here it is 'que' or 'o qual'", "que" if alone else None))
    if "segue" in have:
        for m in _SENT.finditer(text):
            how = m["how"].lower()
            if how.strip() in ("anexo", "anexa"):
                how = " anexas" if m["art"].lower() in ("as", "algumas", "duas") else " anexos"
            out.append(("sent_plural", *m.span("at"), f"'{' '.join(m[0].split())}': what is sent is plural", _cased("seguem" + how, m["at"])))
    if " tempo" in low and "a" in have:
        for m in _AGO.finditer(text):
            before = text[:m.start()]
            if _PAST.search(before + " " + text[m.end():m.end() + 40]) and not _NOT_AGO.search(before):
                out.append(("ha_time", *m.span("at"), "time gone by is written with 'há'", _cased("há", m["at"])))
    return out
