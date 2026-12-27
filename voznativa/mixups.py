"""v0.65: words put for others that look or sound like them, and the plural that is lost between subject, verb and participle.

"O projeto esta sendo feito", "mais ele não veio", "não e verdade", "tem haver com", "o estudo trás resultados", "foram realizado",
"os documentos está". A spelling checker lets them pass: each word exists. Every one is a suggestion.
"""
from __future__ import annotations

import re

from .slips import _OPENS, _START, _THEY, _WHEN, _cased, _is_plural

_W = r"[a-zà-ú-]+"
_ADVERB = r"(?:(?:também|já|não|só|ainda|sempre|nunca|apenas|geralmente|normalmente)\s+)?"

# "Esta" is feminine: "esta relacionado" can only be "está". Not ", esta sendo a primeira" (this one being)
_THIS = re.compile(r"(?P<before>[^\W\d_]+\s+)?(?<![\w-])(?P<at>esta)\s+(?P<next>sendo|[a-zà-ú]{2,}[aei]ndo|[a-zà-ú]{3,}(?:[ai]do|[ai]da)|em|no|na|nos|nas|bem|muito|mais|certo|correto|errado|pronto|escrito|feito|aqui|aí|lá|claro|cheio|disponível|presente)\b", re.I)
_NOT_DOING = frozenset("quando segundo comando bando quanto".split())
_BEFORE_IS = frozenset("que não já ainda também ele ela isso isto você tudo nada ninguém alguém quem onde como só sempre agora aqui se".split())
_NOT_BEFORE_IS = frozenset("e ou de com por para em a o sobre entre sob sem até desde contra é foi era será mas nem do que todo toda mesmo apenas disse respondeu perguntou continuou completaram-se acrescentou tendo tenha ter havia sido".split())
_CAN = frozenset("pode podem deve devem vai vão vou poderia deveria devia para ir quer queria precisa consegue".split())      # "pode esta enviando": "estar"
_THINGS = frozenset("jogada entrada saída partida chegada parada estrada década medida vida comida bebida temporada camada tomada corrida subida descida ferida torcida avenida bancada empreitada caminhada madrugada escalada investida tomada pegada batida".split())

_BUT = re.compile(r"(?:,\s+|(?<=[.!?]\s)|^)(?P<at>mais)\s+(?=(?:não|eu|ele|ela|eles|elas|isso|isto|nós|você|vocês|também|infelizmente|nunca|agora|é|foi|tem|há|o\s+que(?!\s+[a-zà-ú]+[aei]r\b)|acho|creio|gostaria)\b)", re.I)
_IS = re.compile(r"\b(?P<lead>[^\W\d_]+)\s+não\s+(?P<at>e)\s+(?=(?P<next>um|uma|o|a|muito|tão|só|apenas|mais|bem|bom|boa|verdade|possível|necessári[oa]|corret[oa]|certo|permitid[oa]|relevante|assim|válid[oa]|suficiente|recomendad[oa]|obrigatóri[oa]|fácil|difícil|nada|"
                 r"meu|minha|seu|sua|para|por|de|da|do)\b)", re.I)
_CAN_BE = frozenset("isso isto ele ela aqui também ainda porque pois já artigo texto autor".split())
_ANSWER = frozenset("do o um ao no de ou sim que disse diz digo dizer respondeu talvez se claro por mas e porquê".split())
_TO_DO_WITH = re.compile(r"\b(?:tem|têm|tinha|tinham|ter|teria|teriam|tendo|teve|terá|tenha|tenham|tivesse)\s+(?:(?:muito|nada|tudo|algo|pouco|alguma\s+coisa|qualquer\s+coisa)\s+)?(?P<at>haver)\b(?=\s+(?:com|uma\s+coisa)\b|\s*[.,;?!])", re.I)
_BRINGS = re.compile(r"(?P<before>[^\W\d_]+)\s+(?:(?:não|já|também|ainda|nos|me|se|lhe|só)\s+)?(?P<at>trás)\s+(?=(?:o|a|os|as|um|uma|uns|umas|mais|como|consigo|muit[oa]s?|divers[oa]s|vári[oa]s|nov[oa]s?|à|informações|resultados|algu(?:ns|mas|m|ma)|grandes?|em\s+seu|em\s+sua|seus?|suas?)\b)", re.I)
_BEHIND = re.compile(r"\b(?:por|para|pra)\s+(?P<at>traz)\b(?=\s+(?:d[aeo]s?|dess[ea]s?|diss?o)\b|\s*[.,;?!)])", re.I)
_FIXED = re.compile(r"(?<![\w-])(?:(?P<repente>derrepente|derepente)|(?P<certeza>concerteza|comcerteza)|(?P<partir>apartir)\b(?=\s+d)|(?<!\ba\s)(?P<fim>afim)\s+de(?=\s+(?:que\b|[a-zà-ú]+[aei]r(?:-\w+)?\b|se\s+[a-zà-ú]+[aei]r\b))|(?<!\bpor\s)(?P<cima>encima)(?=\s+d[aeo]s?\b(?!\s+(?:los|las|la|el|mi|mí|tu|su)\b))"
                    r"|(?P<came>interviu|interviram))\b", re.I)
_RIGHT = {"repente": "de repente", "certeza": "com certeza", "partir": "a partir", "fim": "a fim", "cima": "em cima"}

_DONE_ONE = re.compile(rf"\b(?i:(?P<be>foram|serão|eram|sejam|seriam|fossem|estão|estavam|são))\s+{_ADVERB}(?P<at>[a-zà-ú]{{3,}}(?:[ai]d|íd|feit|escrit|post|vist)[oa])\b(?!-)")
_NOT_DONE = frozenset("fachada espada escada calçada salada almofada piada granada pousada fada namorada tonelada camada risada emboscada cilada porrada furada roubada torcida ferida dúvida bastida devido demaseado estado lado cada nada toda vida partida medida saída resultado mercado pedido comunidade cuidado significado sentido conteúdo ouvido lida idade sábado gado grado soldado partido marido "
                      "entrada década estrada bebida comida corrida jogada morada chamada demasiado tornado passado obrigado obrigada garotada pecado criançada rapaziada safado noivado reinado eleitorado".split())
_LISTED = r"(?:realizad|feit|efetuad|iniciad|criad|construíd|elaborad|desenvolvid|propost|incluíd|aprovad|definid|utilizad|apresentad|produzid|observad|verificad|identificad|encontrad|publicad|adicionad|removid|colocad|retirad|usad|coletad|analisad)"
_WAS_MANY = re.compile(rf"\b(?P<at>(?P<be>foi|será|é)\s+(?P<stem>{_LISTED})[oa])\s+(?P<many>os|as|dois|duas|três|quatro|cinco|vári[oa]s|divers[oa]s|algu(?:ns|mas)|muit[oa]s)\s+(?P<noun>[a-zà-ú]+s)\b", re.I)
_WERE = {"foi": "foram", "será": "serão", "é": "são"}

_ONE_VERB = {"está": "estão", "foi": "foram", "será": "serão", "pode": "podem", "deve": "devem", "vai": "vão", "possui": "possuem", "apresenta": "apresentam", "mostra": "mostram",
             "faz": "fazem", "precisa": "precisam", "permite": "permitem", "representa": "representam", "indica": "indicam", "sugere": "sugerem", "ocorre": "ocorrem", "depende": "dependem", "fica": "ficam",
             "estava": "estavam", "tinha": "tinham", "passou": "passaram", "começou": "começaram", "continua": "continuam", "recebe": "recebem", "utiliza": "utilizam", "parece": "parecem", "sofreu": "sofreram", "ficou": "ficaram"}
_THEY_DO = re.compile(rf"{_OPENS}(?P<who>{_THEY}\s+(?P<noun>[a-zà-ú-]+s)(?:\s+(?P<adj>[a-zà-ú-]+s))?|eles|elas|vocês)\s+{_ADVERB}(?P<at>{'|'.join(_ONE_VERB)})\b(?!\s+(?:ser\s+)?que\b|-)", re.I)
# Most sentences have no such verb after an "s": a look for that is cheaper than the pattern above
_MAY_CLASH = re.compile(rf"s\s+{_ADVERB}(?:{'|'.join(_ONE_VERB)})\b", re.I)

# "As declarações de Trump tem", "Os membros da equipe tem"; and "Estudos tem", with nothing before the noun
_HAVE_WORDS = {"tem": "têm", "vem": "vêm", "contém": "contêm", "mantém": "mantêm", "obtém": "obtêm", "detém": "detêm", "provém": "provêm", "retém": "retêm"}
_HAS = r"(?P<at>tem|vem|contém|mantém|obtém|detém|provém|retém)\b"
_AFTER_NOUN = (rf"\s+(?:d[aeo]s?|d(?:est|ess)[ae]s?|com|sem|n[ao]s?|em|para|entre|sobre)\s+(?:(?:os|as|o|a|um|uma|seus?|suas?)\s+)?"
               rf"(?:(?-i:[A-ZÀ-Ú])[\w-]+(?:\s+(?-i:[A-ZÀ-Ú])[\w-]+)*|(?!(?:que|quem)\b){_W}(?:\s+(?!(?:que|e|ou|se|não|foi|é|são|as|os)\b){_W}[aeoslr]\b)?)")
_FAR = re.compile(rf"{_OPENS}(?P<who>{_THEY}\s+(?P<noun>[a-zà-ú-]+s)(?:\s+(?P<adj>[a-zà-ú-]+s))?)(?P<rest>(?:{_AFTER_NOUN}){{1,2}})\s+{_ADVERB}{_HAS}", re.I)
_BARE = re.compile(rf"(?:^|(?<=[.;:!?]\s))(?P<who>(?P<noun>[A-ZÀ-Ú][a-zà-ú-]+s)(?:\s+[a-zà-ú-]+s)?)\s+{_ADVERB}{_HAS}")


# With no article a capital may be of a name ("Wells tem", "Morales tem"): only nouns that are plainly common ones
_COMMON = re.compile(r"(?:ções|sões|dades|mentos|adores|edores|idores|istas|antes|entes|ários|árias|ismos|feros|gens|logos)$|^(?:pessoas|referências|vizinhos|vizinhas|primos|irmãos|colegas|turistas|bairros|barcos|preços|prédios|ruas|casas|lojas|alunos|alunas|estudos|casos|artigos|jogos|livros|crianças|mulheres|homens|animais|filmes|empresas|cidades|escolas|"
                     r"países|plantas|dados|textos|nomes|verbos|regras|grupos|editores|autores|professor[ae]s|jovens|idosos|pais|mães|filhos|filhas|amigos|cientistas|páginas|objetos|mamíferos|aves|peixes|insetos|células|bactérias|vírus|doenças|produtos|"
                     r"pesquisas|pacotes|biografias|sistemas|projetos|programas|governos|bancos|carros|máquinas|times|clubes|médicos|pacientes|oficiais|europeus|brasileiros|portugueses|americanos|línguas|palavras|frases|obras|músicas|gorduras|alimentos)$")

# "Neves tem 46% dos votos": a name in the plural is one person or one place
_NAMES = frozenset("mas deus jesus quantos quantas apenas vassouras minas goiás campinas neves roxas bermudas maas les reis santos campos matos barros rios lemos chaves passos flores torres ramos alves nunes prates bastos pires moraes "
                   "palmas filipinas honduras bahamas maldivas comores américas emirados caldas pelotas canoas dourados chagas dantas farias freitas guimarães magalhães mendes vargas viegas fontes morais seixas barras lajes lages".split())


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each mix-up of a sentence."""
    out, low = [], " " + " ".join(text.lower().split()) + " "

    def seen(pattern: re.Pattern, *signs: str):
        return pattern.finditer(text) if any(sign in low for sign in signs) else ()

    def add(kind: str, m: re.Match, message: str, fix: str | None) -> None:
        fix = None if m["at"].isupper() and len(m["at"]) > 1 else fix           # in capitals ``compare`` reads a word as a name
        out.append((kind, *m.span("at"), message, fix and _cased(fix, m["at"])))

    for m in seen(_THIS, " esta "):
        before, after = (m["before"] or "").strip().lower(), m["next"].lower()
        if re.match(r"\s+(?:particular|especial)\b", text[m.end():]) or after in _NOT_DOING or after in _THINGS or not before:
            continue
        if after == "sendo" or after.endswith(("ando", "endo", "indo")):
            fits = before not in _NOT_BEFORE_IS or before == "que"
        elif after.endswith(("ado", "ido")) or after in ("certo", "correto", "errado", "pronto", "escrito", "feito", "claro", "cheio"):
            fits = before not in ("tendo", "tenha", "ter", "havia", "sido", "por")
        else:
            fits = before in _BEFORE_IS and (not after.endswith(("ada", "ida")) or bool(re.match(r"\s*(?:[.,;!?)]|$)|\s+(?:em|n[ao]s?|por|pel[ao]s?|para|com|de|d[ao]s?|a|ao|à|entre|sob|sobre|há)\b", text[m.end():], re.I)))
        if before == "como" and after in ("em", "no", "na", "nos", "nas") or m["at"] == "ESTA" and not m["next"].isupper() or before == "com" and not after.endswith("ndo") \
                or before == "que" and re.search(r"\bdo\s+$", text[:m.start()], re.I):
            continue                                            # "situações como esta em que", "mais longas do que esta na lista", "ESTA aprovado"
        if fits and before in _CAN:
            add("esta_estar", m, f"'{before} esta': after '{before}' the verb is 'estar'", "estar")
        elif fits:
            add("esta_estar", m, f"'esta {m['next']}': the verb is written with an accent ('está')", "está")
    for m in seen(_BUT, " mais "):
        if re.search(r"\bquant[oa]s?\b|\bnão\s+só\b", text[:m.start("at")], re.I):
            continue
        add("mais_mas", m, "'mais' is an amount; what opposes two ideas is 'mas'", "mas")
    for m in seen(_IS, " não e "):
        lead, light = m["lead"].lower(), m["next"].lower() in ("o", "a", "para", "por", "de", "da", "do", "meu", "minha", "seu", "sua")
        if lead not in _CAN_BE and (light or lead in _ANSWER and (lead != "que" or m["next"].lower() in ("um", "uma"))):
            continue                                            # "disse que não e o deputado retrucou", "sim ou não e uma razão"
        add("e_is", m, "'não e': the verb is 'é'", "é")
    for m in seen(_TO_DO_WITH, " haver"):
        add("a_ver", m, "what is related to something 'tem a ver' with it", "a ver")
    for m in seen(_BRINGS, " trás "):
        if m["at"] != "Trás" and m["before"].lower() not in ("por", "para", "pra", "de", "detrás", "atrás", "em", "a"):
            add("tras_traz", m, "'trás' is a place ('para trás'); the verb is 'traz'", "traz")
    for m in seen(_BEHIND, " traz"):
        add("tras_traz", m, "'traz' is the verb; the place is 'trás'", "trás")
    for m in seen(_FIXED, "derr", "derep", "certeza", "apartir", "afim ", "encima", "intervi"):
        kind = m.lastgroup
        fix = _RIGHT.get(kind) or {"interviu": "interveio", "interviram": "intervieram"}[m[kind].lower()]
        glued = text[:m.start(kind)].endswith(".")               # "2009..concerteza": ``compare`` reads the whole as a path
        out.append(("fixed_expression", *m.span(kind), f"'{m[kind]}': the form is '{fix}'", None if glued else _cased(fix, m[kind])))
    for m in seen(_DONE_ONE, "foram ", "serão ", "eram ", "sejam ", "seriam ", "fossem ", "estão ", "estavam ", "são "):
        if m["be"] == "Serão" and re.search(r"\w\s+$", text[:m.start()]):
            continue                                            # "Grande Serão organizado pela rádio": an evening party
        if m["be"].lower().startswith("est") and re.match(r"\s+(?:(?:um|uma|outr[oa]s?|seus?|suas?|ess[ea]s?)\s+(?!vez)[a-zà-ú]|[ao]s?\s+(?:sua|seu|[A-ZÀ-Ú]))", text[m.end():]):
            add("participle_number", m, f"'{m[0]}': what goes on is written with '-ndo'", m["at"][:-2] + "ndo")   # "estão aguardado outra avaliação"
        elif m["at"] not in _NOT_DONE and not re.match(r"\s+e\s+[a-zà-ú]+mente\b", text[m.end():]):
            add("participle_number", m, f"'{m[0]}': one word is plural and the other singular", m["at"] + "s")
    for m in seen(_WAS_MANY, " foi ", " será ", " é "):
        if m["noun"].lower() in _WHEN or not _is_plural(m["noun"].lower()):
            continue
        many = m["many"].lower()
        gender = "a" if many in ("as", "duas") or many.endswith(("as",)) else "o" if many in ("os", "dois", "alguns") or many.endswith("os") else m["at"][-1]
        add("participle_number", m, f"'{m[0]}': what follows is plural", f"{_WERE[m['be'].lower()]} {m['stem'].lower()}{gender}s")
    for m in _THEY_DO.finditer(text) if _MAY_CLASH.search(text) else ():
        noun = m["noun"] or ""
        if re.search(r"\bcomo\s+$", text[:m.start()], re.I) or m["at"].isupper() and not m["who"].isupper():
            continue                                            # "a casa, como todas as casas, deve ter porta"; "as unidades das FAZ"
        if not noun or noun.islower() and noun not in _WHEN and _is_plural(noun):
            add("verb_agreement", m, f"'{m['who']} {m['at']}': the subject is plural", _ONE_VERB[m["at"].lower()])
    for pattern in (_FAR, _BARE):
        for m in seen(pattern, " tem", " vem", "tém", "vém"):
            noun = m["noun"].lower()
            if m["at"].istitle() or pattern is _BARE and (noun in _NAMES or not _COMMON.search(noun) or re.match(rf"(?:{_THEY}|eles|elas|vocês|ambos|ambas|todos|todas)\b", m["who"], re.I)):
                continue
            if noun not in _WHEN and _is_plural(noun):
                add("plural_accent", m, f"'{m['who']} … {m['at']}': with a plural subject it is '{_HAVE_WORDS[m['at'].lower()]}'", _HAVE_WORDS[m["at"].lower()])
    return out
