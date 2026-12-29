"""v0.87: everyday slips that passed unseen when they were planted in published sentences: "a cidade tornou se famosa", "existe outros casos",
"ontem a noite", "as bases foram feita por ele", "em 1991 eles foi", "o vilarejo esta em festa", "o problema e que", "os três tem".
Every one is a suggestion.

"Pode se perder", "deve se casar" and "perguntou se ela vinha" are right with no hyphen: only the verbs that leave no doubt are here.
"""
from __future__ import annotations

import re

from .slips import _START, _cased, _finder, _flat, _is_plural, _word_set

_W = r"[a-zà-ú]"
# What asks for the pronoun before the verb: there the hyphen would be another slip
_PULLS = re.compile(r"(?<![\w-])(?:não|nunca|jamais|que|quem|quando|onde|embora|enquanto|porque|como|já|também|sempre|ainda|só|cuj[oa]s?)\s+(?:[^\W\d_]+\s+)?$", re.I)

# 1. "Tornou se", "trata se de", "observa se que": the pronoun lost its hyphen
_SAID = (r"observ|not|verific|consider|constat|estim|destac|ressalt|ressalv|esper|acredit|afirm|imagin|cont|coment|fal|entend|perceb|sab|diz|sup|conclu|pretend|julg|pens|relat|salient|revel|cogit|especul|calcul")
_THAT = re.compile(rf"(?<![\w-])(?P<at>(?P<verb>(?:{_SAID})(?:a|e|ia|ava|ou|eu|iu|ui|õe)|vê|viu|dizia)\s+(?P<se>se))\s+que\b", re.I)
_DEALS = re.compile(r"(?<![\w-])(?P<at>(?P<verb>trat(?:a|ava|am|avam|ou|ando|ar|aria))\s+(?P<se>se))\s+(?:d[aeo]s?|dum|duma|dess[ea]s?|dest[ea]s?|apenas|somente|também|sim|então|aqui)\b", re.I)
_BECAME = re.compile(r"(?<![\w-])(?P<at>(?P<verb>torn(?:ou|aram|ando|a|am|ava|avam)|cas(?:ou|aram)|aposent(?:ou|aram)|suicid(?:ou|aram)|form(?:ou|aram)|mud(?:ou|aram)|mat?ricul(?:ou|aram)|candidat(?:ou|aram)|"
                     r"inici(?:ou|aram)|transform(?:ou|aram|ando)|encontr(?:a|am|ava|avam)|local(?:iza|izam|izava)|situ(?:a|am)|refer(?:e|em|ia|iu|indo)|dedic(?:ou|aram|a|am|ando)|destac(?:ou|aram|a|am|ando)|"
                     r"apresent(?:ou|aram)|reun(?:iu|iram)|conhec(?:eram)|divorci(?:ou|aram)|separ(?:ou|aram)|junt(?:ou|aram|ando)|alist(?:ou|aram)|exil(?:ou|aram)|estend(?:e|em|ia|eu)|mant(?:ém|êm|eve|iveram)|"
                     r"sagr(?:ou|aram)|aperceb(?:eu|eram)|aperfeiço(?:ou|aram)|deu|deram|deve|devem|chama|chamava|chamavam|compõe|compõem|baseia|baseiam|caracteriza|caracterizam|divide|dividem|opôs|desenvolv(?:eu|eram)|aproxim(?:ou|aram)|afast(?:ou|aram)|retir(?:ou|aram)|"
                     r"rend(?:eu|eram)|tornar|encontrar|manter|dedicar|mudar|casar|formar)\s+(?P<se>se))\s+(?P<next>[^\W\d_]+)", re.I)
# What may follow each: "casou se com", "deve se ao", "encontra se em". "Mudou se quer ficar" is a condition
_AFTER_SE = {
    "torn": rf"(?!(?:o|a|os|as|ele|ela|eles|elas|você|for|houver|não|eu|alguém)$){_W}+", "cas": "com|em|n[ao]|novamente|pela", "aposent": "em|n[ao]|como|d[ao]|por|aos", "suicid": "em|com|n[ao]|aos|após|por|depois", "form": "em|n[ao]|pel[ao]|como|a|uma?",
    "mud": "para|pra|com", "matricul": "n[ao]|em", "maricul": "n[ao]|em", "candidat": "a|à|ao|pel[ao]|como|para", "inici": "em|n[ao]|a|o|com|uma?", "transform": "em|n[ao]|num|numa", "encontr": r"em|n[ao]s?|num|numa|com|entre|sob|disponível|[a-zà-ú]+[ai]d[oa]s?",
    "local": "em|n[ao]s?|a|ao|entre|perto|próxim[oa]", "situ": "em|n[ao]s?|a|ao|entre|perto", "refer": "a|ao|à|às|aos", "dedic": "a|ao|à|às|aos|também|apenas|somente", "destac": "como|n[ao]s?|por|pel[ao]s?|entre|em|também|o|a|os|as", "apresent": "em|n[ao]s?|como|com|ao|à|para|diante",
    "reun": "com|em|n[ao]s?|para|a|ao", "conhec": "em|n[ao]s?|quando|durante|através", "divorci": "de|em|d[ao]|n[ao]", "separ": "de|em|d[ao]s?", "junt": "a|ao|à|aos|às|com", "alist": "n[ao]|em|como", "exil": "em|n[ao]s?", "estend": "por|pel[ao]s?|até|de|d[ao]|a|ao|à",
    "mant": rf"em|n[ao]s?|como|fiel|fiéis|firmes?|viv[oa]s?|até|por|{_W}+[ai]d[oa]s?", "manter": rf"em|n[ao]s?|como|fiel|fiéis|firmes?|viv[oa]s?|até|por|{_W}+[ai]d[oa]s?", "deu": "em|n[ao]s?|por|pel[ao]s?|início|conta|quando|através|a|o", "deram": "em|n[ao]s?|por|pel[ao]s?|conta|através",
    "deve": "ao|à|aos|às", "devem": "ao|à|aos|às", "chama": rf"(?!(?:o|a|os|as|for|não|ele|ela|eles|elas|você|alguém|quer|quiser)$){_W}+", "compõe": "de|d[ao]s?|por", "compõem": "de|d[ao]s?|por", "baseia": "em|n[ao]s?", "baseiam": "em|n[ao]s?",
    "caracteriza": "por|pel[ao]s?|como", "caracterizam": "por|pel[ao]s?|como", "divide": "em|n[ao]s?|entre", "dividem": "em|n[ao]s?|entre", "opôs": "a|ao|à|às|aos", "desenvolv": "em|n[ao]s?|a|ao|com|de|entre", "aproxim": "de|d[ao]s?", "afast": "de|d[ao]s?", "retir": "de|d[ao]s?|para|em",
    "sagr": rf"(?:bi|tri|vice-?|penta|tetra)?campe\w+|vencedor\w*|{_W}+", "aperceb": "de|d[aeo]s?|que", "aperfeiço": "em|n[ao]s?|com", "rend": "a|ao|à|aos|às", "tornar": rf"(?!(?:o|a|os|as|ele|ela|for|houver|não|necessário|preciso|possível)$){_W}+", "encontrar": "com|em|n[ao]s?", "dedicar": "a|ao|à|às|aos", "mudar": "para|pra", "casar": "com|em|n[ao]", "formar": "em|n[ao]|pel[ao]"}
_AFTER_SE = {stem: re.compile(p, re.I) for stem, p in _AFTER_SE.items()}
_STEMS = sorted(_AFTER_SE, key=len, reverse=True)
_ENOUGH_INFINITIVE = re.compile(r"(?<![\w-])(?:pod\w+|dev\w+|vai|vão|ia|iam|foi|foram|quer\w*|consegu\w+|começ\w+|pass\w+|cheg\w+|a|sem|de|para|por|ao|iria|irá|irão|vieram|veio|tent\w+|precis\w+|procur\w+|decid\w+|resolv\w+|além\s+de|e|costum\w+|conseguiram)\s+$", re.I)
_SE = frozenset(("se",))

# 2. "Existe outros casos", "não existe provas", "falta fontes"
_THERE = re.compile(rf"(?:{_START}|(?<![\w-])(?:não|também|já|ainda|só|onde|mas|porque|pois|e|que|apenas|quando|se|nunca|hoje|sempre|aqui|ali|aí|nele|nela|lá|como|nos?|nas?)\s+)"
                    rf"(?P<at>existe|existia|existiu|existirá|falta|faltava|faltou)\s+(?:(?:mais|menos|apenas|só|somente|também|ainda|muito\s+mais|muito\s+menos|sim)\s+)?(?:(?P<how>outr[oa]s|tant[oa]s|cert[oa]s|ess[ea]s|est[ea]s|tais|diferentes|grandes|nov[oa]s|bo[na]s|bons|pequen[oa]s|os|as|uns|umas)\s+)?(?P<noun>{_W}{{4,}}s)\b(?!-)", re.I)
_THEY_ARE = {"existe": "existem", "existia": "existiam", "existiu": "existiram", "existirá": "existirão", "falta": "faltam", "faltava": "faltavam", "faltou": "faltaram"}
_NOT_WHAT_EXISTS = frozenset("mais menos vezes apenas depois antes anos dias meses semanas horas séculos décadas milênios através jamais demais atrás simples graças".split())
_WE = re.compile(r"[aei]rmos$|^(?:termos|pormos)$")                                                             # "só falta termos o açúcar"
_INSIDE = re.compile(r"(?:n|d)(?:est|ess|outr|aquel|el)[aeo]s$|(?:nos|nas|dos|das|aos|pelos|pelas|entre)$")                    # "existe noutras línguas"
_LACK = re.compile(r"(?<![\w-])(?:a|à|da|na|pela|uma|de|por|sem|em|com|alguma|muita|sua|cuja|essa|esta|nenhuma|sente|sentiu|faz|fazem|fez|e|ou)\s+$", re.I)

# 3. "Ontem a noite", "as vezes, ele chora", "estou a disposição", ", a medida que o tempo passa"
_NIGHT = re.compile(r"(?<![\w-])(?P<day>ontem|hoje|anteontem|amanhã|sábado|domingo|(?:segunda|terça|quarta|quinta|sexta)(?:-feira)?)\s+(?P<at>a)\s+(?:noite|tarde)\b(?!\s+(?:é|foi|era|está|estava|será|fic\w+|promete\w*|cai\w*|começ\w+|termin\w+|chuv\w+|d[aeo]s?|que|toda|inteira|mais|pode|vai|ser\w*|teve|tem|terá|em\s+que)\b)", re.I)
_SOMETIMES = re.compile(r"(?:^|(?<=[.;:!?,(–—]\s)|(?<=\()|(?<![\w-])(?:e|que|mas|porque|pois|ou|só|quando|também|se)\s+)(?P<at>as)\s+vezes\s*[,)]", re.I)
_AT_HAND = re.compile(r"(?<![\w-])(?:est(?:ou|á|ão|amos|ava|avam|arei|ará|ar|amos)|fic(?:o|a|am|amos|arei|ará|ar|ou|aram)|continu(?:o|a|am|amos|o)|coloc\w+(?:-(?:me|se|nos))?|pôs-se|ponho-me|permane\w+|encontr\w+-se|sempre|deix\w+|post[oa]s?)\s+(?:(?:aqui|sempre|também|inteiramente|totalmente|todos|ainda)\s+)?(?P<at>a)\s+disposição\b", re.I)
_WHILE = re.compile(r"(?:^|(?<=[.;,(–—]\s)|(?<=\()|(?<![\w-])(?:e|que)\s+)(?P<at>a)\s+medida\s+(?:em\s+)?que\s+(?!(?:foi|é|será|era|se\s+(?:propõe|refere)|visa|prevê|permit\w+|proíbe|obrig\w+|vai|tom\w+|entr\w+)\b)", re.I)

# 4. "As bases foram feita por ele": the list of participles had not "feito"
_MADE = re.compile(r"(?<![\w-])(?P<be>foram|serão|sejam|são|eram|seriam|fossem)\s+(?:(?:também|já|todos|todas|ainda|só|apenas|muito|bem|depois|então)\s+)?(?P<at>feit[oa])\b(?!-)", re.I)

# 5. "Em 1991 eles foi", "logo em seguida eles vai"
_THEY_DO = {"foi": "foram", "é": "são", "está": "estão", "vai": "vão", "quer": "querem", "fez": "fizeram", "faz": "fazem", "era": "eram", "estava": "estavam", "pode": "podem", "deve": "devem", "tinha": "tinham", "teve": "tiveram", "disse": "disseram", "ficou": "ficaram", "será": "serão"}
_THEY = re.compile(rf"(?P<before>[^\s]+)\s+[\"“'(]?(?P<who>eles|elas)\s+(?:(?:não|já|também|só|ainda|nunca|sempre)\s+)?(?P<at>{'|'.join(_THEY_DO)})\b(?!-|\s+(?:que|quem)\b|\s+(?:[^\W\d_]+\s+)?(?:tempo|anos?|dias?|meses)\b)", re.I)
# "Para eles é fácil", "um deles e elas foi", "maior do que eles era o medo", "a nenhum de eles"
_NOT_THE_SUBJECT = re.compile(r"(?:para|pra|com|por|entre|sobre|contra|sem|a|à|às|ante|até|como|que|de|em|sob|perante|após|desde|segundo|conforme|contra|e|ou|nem|menos|exceto|salvo|todos|todas|ambos|são|é|foi|foram|eram|era|ser|sendo|só|apenas|quem|nós|eu|você|ele|ela|[a-zà-ú]+(?:[aei]r|[aei]ndo))$", re.I)

# 6. "O vilarejo esta em festa", "a produção esta em baixa": after the noun it can only be the verb
_NOUN_IS = re.compile(rf"(?<![\w-])(?P<art>o|a|este|esse|aquele|essa|aquela|meu|seu|nosso|minha|sua|nossa|um|uma|do|no|ao|da|na)\s+(?P<noun>{_W}{{3,}}|(?-i:[A-ZÀ-Ú])[a-zà-ú-]+)\s+(?:(?:não|já|também|ainda|só|sempre)\s+)?(?P<at>esta)\s+(?P<next>em|no|na|muito|bem|mal|{_W}{{2,}}[aei]ndo|{_W}{{3,}}[ai]do|aqui|lá|errado|errada|certo|certa|correto|correta|completo|completa|pronto|pronta|disponível|cheio|cheia|incompleto|incompleta|vazio|vazia)\b", re.I)
_NOT_DOING = frozenset("quando segundo comando bando quanto mundo fundo lado estado sentido partido período marido pedido".split())

# 7. "O problema e que", "isso e muito bom": the verb lost its accent
_IS_THAT = re.compile(rf"(?:{_START}|(?<![\w-])(?:mas|porque|pois)\s+)(?:(?:o|a|meu|minha|nosso|nossa|único|única|grande)\s+){{1,2}}(?:problema|verdade|fato|facto|ideal|questão|pior|ponto|curioso|importante|interessante|engraçado|estranho|triste)\s+(?P<at>e)\s+(?=que\b)", re.I)
_THIS_IS = re.compile(rf"(?:{_START}|(?<![\w-])(?:que|mas|porque|pois|quando|se)\s+)(?:isso|isto|aquilo|tudo\s+isso)\s+(?P<at>e)\s+(?=(?:um|uma|muito|verdade|importante|bom|ruim|só|apenas|óbvio|claro|normal|possível|impossível|necessário|errado|certo|fundamental|essencial|absurdo|ridículo|comum|fácil|difícil|inaceitável)\b)", re.I)

# 8. "Os três tem", "os outros tem": a plural with no noun beside it
_THE_THREE = re.compile(rf"(?:{_START}|(?<![\w-])(?:que|mas|porque|pois|quando|se|onde|como|e)\s+)(?P<who>(?:os|as)\s+(?:dois|duas|três|quatro|cinco|outros|outras|demais|primeiros|primeiras|últimos|últimas)|ambos|ambas)\s+(?:(?:não|já|também|ainda|só|sempre)\s+)?(?P<at>tem|vem|mantém|contém|obtém)\b(?!-)", re.I)
_HAVE = {"tem": "têm", "vem": "vêm", "mantém": "mantêm", "contém": "contêm", "obtém": "obtêm"}

# 9. ", mais presumo", ", mais após", ", mais a verdade é": what is opposed, not added
_BUT = re.compile(r",\s+(?P<at>mais)\s+(?=(?:após|depois\s+que|quando|se\s+(?:eu|ele|ela|você|não|for|fosse|houver|quiser)|embora|apesar|talvez|sempre\s+(?:que|foi|é)|ainda\s+(?:não|assim|é|há|está|falta)|sinto|presumo|penso|sei\s+(?:que|se)|quero|queria|posso|podemos|pode|podem|deve|devem|estou|está|estão|estava|"
                  r"foram|são|era|eram|acabou|acabaram|continua|continuou|permanec\w+|depende|preciso\s+(?:de|que|[a-zà-ú]+[aei]r)|prefiro|espero|nem\s+(?:sempre|todos|todas|tudo)|a\s+verdade|o\s+problema|o\s+resultado\s+(?:não|é|foi)|quase\s+nada|mesmo\s+assim|ao\s+mesmo\s+tempo|aí|aqui|no\s+entanto|sem\s+sucesso|sim\s+de|acredito|já|existe|existem|percebi|consegui|gosto|infelizmente)\b)", re.I)
_HOW_MUCH = re.compile(r"\bquant[oa]s?\b|\bnão\s+só\b|\bmais\b[^.;]{0,60}$|\bmenos\b[^.;]{0,40}$|\d\s*$|(?<![\w-])e$", re.I)

# 10. "Porque mudar o nome?", "Porque eu não posso entrar?"
_WHY = re.compile(r"^[\s\"“'(—–-]*(?P<at>porque)\s+(?=(?:eu\s+(?:não\s+)?(?:posso|devo|tenho|preciso|deveria|teria|faria|iria|seria)|tant[oa]s?|mud[ao]r?|cri[ao]r?|us[ao]r?|faz(?:er|em)?|exist\w+|há|meu|minha|seu|sua|nosso|nossa|ninguém|alguém|quem|algu(?:ns|mas)|tem|têm|tenho|"
                  r"precis\w+|dev\w+|pod\w+|quer\w*|acontec\w+|escolh\w+|estud\w+|compr\w+|vot\w+|l[eê]r?|vocês|nós|foram|era|está|estão|ainda|nunca|já|todos|todas|tudo)\b[^.!]*\?\W*$)", re.I)

# 11. Written as one word, or with a letter for another
_GLUED = {"envez": "em vez", "porenquanto": "por enquanto", "asvezes": "às vezes", "ásvezes": "às vezes", "àsvezes": "às vezes", "denovo": "de novo", "porisso": "por isso", "apartir": "a partir", "oque": "o que", "poriso": "por isso", "comtudo": "contudo", "encontra-sem": None}
_GLUED = {k: v for k, v in _GLUED.items() if v}
_LETTERS = {"proceço": "processo", "proceços": "processos", "recurço": "recurso", "recurços": "recursos", "interece": "interesse", "intereces": "interesses", "suscesso": "sucesso", "susesso": "sucesso", "nescessário": "necessário", "nescessária": "necessária", "nescessidade": "necessidade",
            "poblema": "problema", "poblemas": "problemas", "pograma": "programa", "pogramas": "programas", "esceto": "exceto", "exeto": "exceto", "análize": "análise", "análizes": "análises", "compania": "companhia", "companias": "companhias", "discursão": "discussão", "discursões": "discussões",
            "pesquiza": "pesquisa", "pesquizas": "pesquisas", "infelismente": "infelizmente", "felismente": "felizmente", "espectativa": "expectativa", "espectativas": "expectativas", "supresa": "surpresa", "adimitir": "admitir", "opnião": "opinião", "opniões": "opiniões", "iguinorar": "ignorar",
            "corrupição": "corrupção", "conhecimeto": "conhecimento", "socidade": "sociedade", "atráz": "atrás", "atraz": "atrás", "trabalhos-se": None, "dificudade": "dificuldade", "dificudades": "dificuldades", "encomodar": "incomodar", "encomoda": "incomoda", "impório": None, "envolvimeto": "envolvimento"}
_LETTERS = {k: v for k, v in _LETTERS.items() if v}
_ONE_WORD = re.compile(rf"(?<![\w.@#/:-])(?P<at>{'|'.join(sorted({*_GLUED, *_LETTERS}, key=len, reverse=True))})(?![\w@/-]|\.\w)", re.I)
_WORDS = frozenset((*_GLUED, *_LETTERS))


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)
    seen = _finder(text, low)

    def add(kind: str, m: re.Match, message: str, fix: str | None) -> None:
        if m["at"].isupper() and len(m["at"]) > 1 and not text.isupper() or m["at"][0].isupper() and re.search(r"[\w,;)]\s+$", text[:m.start("at")]):
            return                                              # a name, or an abbreviation
        out.append((kind, *m.span("at"), message, fix and _cased(fix, m["at"])))

    if not _SE.isdisjoint(have):
        for pattern in (_THAT, _DEALS, _BECAME):
            for m in pattern.finditer(text):
                verb = m["verb"].lower()
                if pattern is _BECAME:
                    stem = next(s for s in _STEMS if verb.startswith(s))
                    if not _AFTER_SE[stem].fullmatch(m["next"]) or verb.endswith("r") and not _ENOUGH_INFINITIVE.search(text[:m.start()]):
                        continue
                if re.search(r"(?<![\w-])(?:se|me|te|nos|lhe)\s+$", text[:m.start()], re.I):
                    continue                                    # "se tornou se": said twice
                if verb == "chama" and re.search(r"(?<![\w-])(?:a|à|da|na|uma|pela|essa|esta|sua)\s+$", text[:m.start()], re.I):
                    continue                                    # "quando a chama se apagou": the flame
                pulled = _PULLS.search(text[:m.start()])
                add("clitic_hyphen", m, f"'{m['at']}': the pronoun is joined to the verb by a hyphen" + (", or comes before it" if pulled else ""), None if pulled else f"{m['verb']}-{m['se']}")
    for m in seen(_THERE, " exist", " falt"):
        noun, how, lack = m["noun"].lower(), (m["how"] or "").lower(), m["at"].lower().startswith("falt")
        if noun in _NOT_WHAT_EXISTS or m["noun"][0].isupper() or _INSIDE.match(noun) or lack and _WE.search(noun) or not _is_plural(noun) or lack and (how in ("os", "as") or m["at"].lower() == "falta" and _LACK.search(text[:m.start("at")])):
            continue
        add("verb_first", m, f"'{m['at']} … {m['noun']}': what follows is plural", _THEY_ARE[m["at"].lower()])
    for m in seen(_NIGHT, " a noite", " a tarde"):
        add("lost_crase", m, "the time of the day takes 'à'", "à")
    for m in seen(_SOMETIMES, " as vezes", "(as vezes"):
        add("lost_crase", m, "'now and then' is written 'às vezes'", "às")
    for m in seen(_AT_HAND, " a disposição"):
        add("lost_crase", m, "'at the disposal of' is 'à disposição'", "à")
    for m in seen(_WHILE, " a medida ", "(a medida "):
        add("lost_crase", m, "'as' in time is 'à medida que'", "à")
    for m in seen(_MADE, " feita", " feito"):
        if m["at"].lower() == "feito" and re.match(r"\s+(?:um|uma|o|a|gente|louc[oa]s?|cão|gato|crianças?|animais)\b", text[m.end():], re.I):
            continue                                            # "são feito gente": like people
        add("participle_number", m, f"'{m['be']} {m['at']}': the participle agrees with the subject, which is plural", m["at"].lower() + "s")
    for m in seen(_THEY, " eles ", " elas ", "\"eles ", "“eles ", "(eles ", "\"elas ", "“elas ", "(elas "):
        if not _NOT_THE_SUBJECT.search(m["before"]) and not re.search(r"\bd[eo]\s+que\s+$", text[:m.start("who")]):
            add("verb_agreement", m, f"'{m['who']} {m['at']}': the subject is plural", _THEY_DO[m["at"].lower()])
    for m in seen(_NOUN_IS, " esta "):
        after, noun = m["next"].lower(), m["noun"].lower()
        if after in _NOT_DOING or noun in ("que", "com", "para", "por") or noun.endswith(("ndo", "ar", "er", "ir", "ou", "mente")) and noun not in ("lugar", "ar") or m["art"].lower() in ("a", "da", "na") and noun.endswith(("ou", "am")) or re.match(r"\s+(?:particular|especial)\b", text[m.end():]):
            continue
        add("esta_estar", m, f"'{m['noun']} esta {m['next']}': the verb is written with an accent ('está')", "está")
    for m in seen(_IS_THAT, " e que "):
        if not text.rstrip().endswith("?"):
            add("e_is", m, "the verb is 'é'", "é")
    for m in seen(_THIS_IS, "isso e ", "isto e ", "aquilo e "):
        add("e_is", m, "the verb is 'é'", "é")
    for m in seen(_THE_THREE, " tem", " vem", "tém"):
        add("plural_accent", m, f"'{m['who']} {m['at']}': with a plural subject it is '{_HAVE[m['at'].lower()]}'", _HAVE[m["at"].lower()])
    for m in seen(_BUT, ", mais "):
        if not _HOW_MUCH.search(text[:m.start()]) and not re.match(r"[^.;!?]{0,60}\sdo\s+que\b", text[m.end():]):              # "mais eram contra do que a favor"
            add("mais_mas", m, "'mais' is an amount; what opposes two ideas is 'mas'", "mas")
    for m in seen(_WHY, "porque "):
        if len(text.split()) <= 16 and not re.search(r"(?:\bné|\bcerto|\bnão\s+é|\bentendeu|\bok)\s*\?\W*$", text, re.I):
            add("why_form", m, "a question is asked with 'por que'", "por que")
    if not _WORDS.isdisjoint(have):
        for m in _ONE_WORD.finditer(text):
            word = m["at"].lower()
            if word in _GLUED:
                said = _GLUED[word].startswith("a ") and re.search(r"(?<![\w-])a\s+$", text[:m.start()], re.I)       # "a apartir de": the "a" is there already
                add("fixed_expression", m, f"'{m['at']}': the form is '{_GLUED[word]}'", None if said else _GLUED[word])
            else:
                add("misspelling", m, f"'{m['at']}' is written '{_LETTERS[word]}'", _LETTERS[word])
    return out
