"""v0.66: forms that school books list as wrong and that no rule pointed at.

"Se ele propor", "tinha chego", "tratam-se de casos", "cujo o dono", "ela têm", "das 8h as 18h", "mandato de prisão", "é necessário a presença".
Every one is a suggestion.
"""
from __future__ import annotations

import re

from . import oldspelling
from .mixups import _like_a_name
from .slips import _OPENS, _WHEN, _cased, _flat, _is_plural

_NOT = r"(?:(?:não|também|já|só|ainda|me|te|se|nos|lhe|o|a)\s+){0,2}"

# "Se ele propor", "quando você ver": after these the form is that of "propuser", "vir"
_STEM = {"ver": "vir", "rever": "revir", "prever": "previr", "pôr": "puser", "por": "puser", "ter": "tiver", "fazer": "fizer", "refazer": "refizer", "desfazer": "desfizer", "trazer": "trouxer",
         "dizer": "disser", "querer": "quiser", "poder": "puder", "saber": "souber", "estar": "estiver", "haver": "houver", "ser": "for", "ir": "for", "intervir": "intervier", "caber": "couber"}
_STEM.update({p + "por": p + "puser" for p in ("pro", "com", "dis", "im", "re", "su", "ex", "o", "de", "pres", "contra", "trans", "inter")})
_STEM["supor"], _STEM["opor"] = "supuser", "opuser"
_STEM.update({p + "ter": p + "tiver" for p in ("man", "con", "ob", "de", "re", "sus", "abs")})
_LONG = sorted(_STEM, key=len, reverse=True)
_WHEN_HE = re.compile(rf"(?<![\w-])(?:se|quando|enquanto|assim\s+que|sempre\s+que|logo\s+que)\s+(?P<who>eu|você|ele|ela|a\s+gente|alguém|ninguém|isso|vocês|eles|elas|nós)\s+{_NOT}(?P<at>(?P<verb>{'|'.join(v for v in _LONG if v != 'por')})(?P<end>em|mos)?)\b(?!-)", re.I)

_PRONOUN = re.compile(r" (?:se|que|quando|enquanto) (?:e[ul]|voc|a g|algu|ning|iss|nós)")

# "Tinha chego", "havia trago"
_HAD = r"(?:tinha|tinham|havia|haviam|tínhamos|ter|teria|teriam|tivesse|tivessem|tenha|tenham|tendo|terem)"
_SHORT = {"chego": "chegado", "trago": "trazido", "compro": "comprado", "perco": "perdido", "peço": "pedido", "faço": "feito"}
_TINHA_CHEGO = re.compile(rf"\b{_HAD}\s+(?:(?:já|não|lhe|me|se|o|a|os|as)\s+)?(?P<at>chego|trago|compro|perco|peço|faço)\b", re.I)

# "Está meia cansada"
_HALF = re.compile(r"\b(?:está|estão|estava|estavam|estou|fica|ficam|ficou|ficaram|é|são|era|eram|foi|parece|parecem|parecia|achei|acho|anda|sou|sendo|estar|ficar|ser)\s+(?P<at>meias?)\s+"
                   r"(?P<adj>[a-zà-ú]+(?:ad|id|os|iv|ic)as?|abertas?|tontas?|loucas?|estranhas?|confusas?|tristes?|bravas?|difíceis|difícil|antigas?|velhas?|fracas?|inútil|inúteis|mortas?|chatas?|feias?|lentas?|vagas?)\b", re.I)
_HALF_THING = frozenset("entrada entradas vida partida partidas jornada jornadas década estrada camada tonelada cada temporada dúzia medida música volta corrida".split())

# "É necessário a presença", "é proibido a entrada"
_NEEDED = re.compile(r"(?<![\w-])(?P<be>é|era|foi|será|seria|torna-se|faz-se|fosse|seja)\s+(?:(?:muito|sempre|também|expressamente|terminantemente|estritamente|ainda|mais)\s+)?(?P<at>(?P<stem>proibid|necessári|permitid|obrigatóri|precis|vedad)o)\s+a\s+"
                     r"(?P<noun>[a-zà-ú]+(?:ção|são|dade|agem|ência|ância|ura|ise|ença|trada|eza)|ajuda|troca|venda|compra|leitura|retirada|data|fonte|posse|prova|entrega|escolha|busca|pesquisa|análise|mudança|cobrança)\b", re.I)

# "Tratam-se de casos": with "de" there is no subject for the verb to agree with
_NOBODY = re.compile(r"(?<![\w-])(?P<at>(?P<verb>tratam|tratavam|precisam|necessitam|tratem|tratarem)-se)\s+(?=d[aeo]s?\b(?!\s+(?:manhã|noite|tarde|novo|graça|forma|modo|maneira|acordo)\b)|dess|dest|del[ea])|\b(?:quando|não|pois|porque|já\s+que|onde)\s+(?P<pro>se\s+tratam)\s+(?=d[aeo]s?\b)", re.I)
_NO_SUBJECT = re.compile(r"(?:^|[.,;:!?()–—-]|\b(?:pois|porque|mas|que|se|quando|afinal|entretanto|portanto|enfim))\W*(?:(?:não|também)\s+)?$", re.I)
_ONE_FORM = {"tratam": "trata", "tratavam": "tratava", "precisam": "precisa", "necessitam": "necessita", "tratem": "trate", "tratarem": "tratar"}

_WHOSE = re.compile(r"(?<![\w-])(?P<at>cuj[oa]s?\s+(?P<article>[oa]s?))\s+(?=[a-zà-ú]{3,}|[A-ZÀ-Ú])", re.I)
_BETWEEN = re.compile(r"\bentre\s+(?P<at>eu)\s+e\s+(?=\w)|\bentre\s+(?:você|vocês|ele|ela|eles|elas|tu|(?:[oa]\s+)?(?-i:[A-ZÀ-Ú])[\w-]+)\s+e\s+(?P<last>eu)\b(?=\s*[.,;:!?)]|\s*$|\s+(?:não|há|existe|houve|foi|é|está|sobre|no|na|em)\b)", re.I)
_AGO = re.compile(r"(?<![\w-])(?P<at>(?P<keep>há\s+(?:(?:mais|menos|cerca|quase|uns|umas|muit[oa]s?|pouc[oa]s?|algu(?:ns|mas)|vári[oa]s|de|\d+|[a-zà-ú]+)\s+){1,4}(?:tempo|anos?|m[eê]s(?:es)?|dias?|semanas?|horas?|minutos?|décadas?|séculos?))\s+atrás)\b", re.I)

# One word cut in two, or two stuck together
_CUT = re.compile(rf"(?<![\w-])(?:(?P<acima>a\s+cima)(?=\s*(?:[.,;:!?)]|$)|\s+(?:citad|mencionad|descrit|referid|expost|apresentad|d[aeo]s?\b))|(?P<abaixo>a\s+baixo)(?=\s*(?:[.,;:!?)]|$)|\s+(?:assinad|citad|descrit|listad|d[aeo]s?\b))"
                  r"|(?P<portanto>por\s+tanto)(?=\s*,)|(?P<contudo>(?:(?<=^)|(?<=[.;!?]\s))com\s+tudo)(?=,\s+(?:não|ele|ela|o|a|os|as|é|há|eu|isso|nós)\b)|(?P<enfim>em\s+fim)(?=\s*[,.!?])|(?P<sobretudo>sobre\s+tudo)(?=\s+(?:n[ao]s?|quando|se|porque|por|em|para)\b)|(?P<enquanto>em\s+quanto)(?=\s+(?:isso|que|ele|ela|eu|eles|o|a|os|as|não)\b)"
                  r"|(?P<comigo>com\s+migo)|(?P<devagar>de\s+vagar)(?!\s+(?:por|pel[ao]s?|n[ao]s?|em|entre|sem)\b)|(?P<depressa>de\s+pressa)|(?P<apenas>a\s+penas)(?=\s+(?:um|uma|dois|duas|três|o|\d)\b))(?!\w)"
                  r"|(?<![\w-])(?P<stuck>porisso|denovo|(?<!\bo\s)(?<!\bum\s)oque|porfavor|porcausa|poriso|emvez|aomenos|umavez|sóque|afinalde)(?![\w-])", re.I)
_UNSTUCK = {"porisso": "por isso", "poriso": "por isso", "denovo": "de novo", "oque": "o que", "porfavor": "por favor", "porcausa": "por causa", "emvez": "em vez", "aomenos": "ao menos", "umavez": "uma vez", "sóque": "só que", "afinalde": "a final de"}
_THE_PEOPLE = re.compile(r"\b(?:que|se|quando|porque|onde|como|e|pois|mas|aí|então)\s+(?P<at>agente)\s+(?:não\s+)?(?:vai|tem|precisa|quer|fica|faz|pode|deve|sabe|está|fala|vê|chega|acha|usa|coloca|tenta|vive|conhece|gosta|foi|fez|tinha|possa|consegue)\b", re.I)

_PLURAL = {"cidadões": "cidadãos", "cidadães": "cidadãos", "degrais": "degraus", "troféis": "troféus", "chapéis": "chapéus", "papéls": "papéis", "cristões": "cristãos", "órgões": "órgãos", "orgões": "órgãos", "irmões": "irmãos", "órfões": "órfãos",
           "capitões": "capitães", "escrivões": "escrivães", "tabeliões": "tabeliães", "alemões": "alemães", "qualquers": "quaisquer", "caráteres": "caracteres", "carácteres": "caracteres", "lêm": "leem", "crêm": "creem", "dêm": "deem", "relêm": "releem",
           "menas": "menos", "poblema": "problema", "pobrema": "problema", "poblemas": "problemas", "mendingo": "mendigo", "previlégio": "privilégio", "previlégios": "privilégios", "beneficiente": "beneficente", "beneficientes": "beneficentes", "reinvindicar": "reivindicar", "reinvindicação": "reivindicação", "reinvindicações": "reivindicações",
           "asterístico": "asterisco", "asterísticos": "asteriscos", "perca total": "perda total"}
del _PLURAL["menas"]                                                            # it has a rule of its own
_BAD_SIGNS = ("dões", "dães", "degrais", "féis", "chapéis", "papéls", "tões", "gões", "mões", "fões", "vões", "liões", "quers", "áteres", "ácteres", "lêm", "crêm", "dêm", "blema", "brema", "mending", "previl", "beneficien", "reinvind", "asterís", "perca ")
_BAD_WORD = re.compile(rf"(?<![\w-])(?P<at>{'|'.join(_PLURAL)})(?![\w-])", re.I)

# "Ela têm", "o balde contêm"
_ONE_HAS = {"têm": "tem", "vêm": "vem", "contêm": "contém", "mantêm": "mantém", "obtêm": "obtém", "detêm": "detém", "provêm": "provém", "retêm": "retém", "convêm": "convém"}
_HE_HAVE = re.compile(rf"{_OPENS}(?P<who>ele|ela|você|isso|isto|alguém|ninguém|(?:[oa]|este|esta|esse|essa|cada|seu|sua|um|uma|nenhum|nenhuma|aquele|aquela)\s+(?P<noun>[a-zà-ú-]+)(?:\s+(?P<adj>[a-zà-ú-]+))?)\s+(?:(?:também|já|não|só|ainda|sempre|nunca|apenas)\s+)?(?P<at>{'|'.join(_ONE_HAS)})\b(?!-)", re.I)
_MANY_IN_ONE = frozenset("maioria minoria parte metade grupo série conjunto casal par dupla trio quantidade número totalidade resto restante dezena centena equipe gente".split())

_HOUR = r"\d{1,2}(?:\s*h(?:oras?)?\d{0,2}|:\d\d(?:\s*h)?|)"
_TO_HOUR = re.compile(rf"\bdas\s+{_HOUR}\s*(?:horas\s*)?(?P<at>as)\s+(?=\d{{1,2}}\s*(?:h|:|hora|[.,;)]|$))|\b(?:cheg\w+|começ\w+|inici\w+|termin\w+|encerr\w+|abr\w+|fech\w+|sai\w*|saí\w*|marcad[oa]s?|previst[oa]s?|agendad[oa]s?|aconte\w+|ocorr\w+|acord\w+|acab\w+|é|foi|será|realizad[oa]s?)\s+(?P<late>as)\s+(?=(?:\d{{1,2}}\s*(?:h\b|h\d\d|:\d\d|horas)|(?:duas|três|quatro|cinco|seis|sete|oito|nove|dez|onze)\s+horas)\b)", re.I)
_TO_THAT = re.compile(r"(?<![\w-])(?P<at>a\s+(?P<that>aquel[ea]s?|aquilo))\b", re.I)
_NO_PREPOSITION = re.compile(r"(?:^|[.;:!?(“\"]\s*|\b(?:tod[oa]s?|se|que|quando|porque|mas|como|enquanto|embora|é|são|era|foi|para|por|com|sobre|até|contra|entre|desde|durante)\s+)$", re.I)
_MALE_A = re.compile(r"(?<![\w-])(?P<at>à)\s+(?=(?:domicílio|respeito|bordo|vapor|título|nível|cargo|princípio|critério|convite|pedido|rigor|granel|lápis|óleo|gás|álcool|laser|pouco|tempo)\b)", re.I)

_WHY_END = re.compile(r"(?<![\w-])(?P<at>porque|por\s+que)\s*(?=\?)", re.I)
_THE_WHY = re.compile(r"\b(?:o|os|um|do|no|ao|seu)\s+(?P<at>por\s*qu[eê]|porque)\s+(?=(?:d[aeo]s?|diss?o|dess[ea]s?|dest[ea]s?)\s)", re.I)
_WHY_START = re.compile(r"^\W*(?P<at>porque)\s+(?=(?:não|você|vocês|ele|ela|eles|elas|o|a|os|as|é|será|esse|essa|este|esta|isso|então|diabos|só|no|na|foi|motivo|razão)\b[^.!]*\?\W*$)", re.I)
_WHERE_TO = re.compile(r"(?<![\w-])(?P<at>aonde)\s+(?=(?:(?:ele|ela|eles|elas|você|eu|se|não|o|a)\s+)?(?:está|estão|estava|estavam|fica|ficam|ficava|mora|moram|morava|é|são|era|eram|há|havia|tem|têm|tinha|nasceu|viveu|existe|existem|encontra|encontram|trabalha|trabalhou|estudou|jogou|houve|ocorreu|ocorre|foi\s+\w+[ai]d[oa])\b)", re.I)

# "Assisti o jogo", "obedecer o regulamento", "prefiro chá do que café"
_SEE = re.compile(r"\bassist(?:i|ir|iu|imos|iram|indo|ia|iam|ido|e|em|a|am)\s+(?P<at>os?|as|um|uma)\s+(?=(?:[a-zà-ú]+\s+)?(?:jogos?|filmes?|vídeos?|episódios?|séries?|programas?|aulas?|partidas?|shows?|novelas?|peças?|televisão|tv|palestras?|apresentaç(?:ão|ões)|temporadas?|espetáculos?|corridas?|cenas?|animes?|desenhos?|documentários?|lutas?|missas?|finais?)\b)", re.I)
_OBEY = re.compile(r"\b(?:des)?obede(?:cer|ce|cem|ceu|ceram|cendo|cia|ciam|ça|çam|ço)\s+(?P<at>os?|as)\s+(?=[a-zà-ú]{3,})", re.I)
_RATHER = re.compile(r"\bprefir[oa]m?\s+[^.,;:!?]{2,40}?\s+(?P<at>do\s+que)\b(?!\s+(?:tem|tinha|há|havia|é|era|foi)\b)|\bprefer(?:e|em|imos|iu|iram|ia|iam|ir)\s+[^.,;:!?]{2,40}?\s+(?P<than>do\s+que)\b(?!\s+(?:tem|tinha|há|havia|é|era|foi)\b)", re.I)
_JOIN = {"o": "ao", "os": "aos", "a": "à", "as": "às", "um": "a um", "uma": "a uma"}

# "Segue anexo as fotos"
_ATTACHED = re.compile(r"(?<![\w-])(?P<at>(?P<verb>segue|vai)\s+(?:(?P<adj>anex[oa])|em\s+anexo))\s+(?P<many>[oa]s|algu(?:ns|mas)|dois|duas|três)\s+[a-zà-ú]+s\b|\bsegue\s+(?P<one>anexo)\s+(?:a|uma|sua|minha|nossa)\s+[a-zà-ú]|\bsegue\s+(?P<male>anexa)\s+(?:o|um|seu|meu|nosso)\s+[a-zà-ú]", re.I)

# "Foram vendido", "foi realizada duas reuniões"
_DONE_ONE = re.compile(r"\b(?i:(?P<be>foram|serão|eram|sejam|seriam|fossem|estão|estavam|são))\s+(?:(?:também|já|não|só|ainda|sempre|nunca|apenas|geralmente|normalmente)\s+)?(?P<at>[a-zà-ú]{3,}(?:[ai]d|íd|feit|escrit|post|vist)[oa])\b(?!-)")
_NOT_DONE = frozenset("calçado sobrevida coutada empregado advogado deputado senador aliado legado mestrado doutorado telhado bordado fachada espada escada calçada salada almofada piada granada pousada fada namorada tonelada camada risada emboscada cilada porrada furada roubada torcida ferida dúvida bastida devido demaseado estado lado cada nada toda vida partida medida saída resultado mercado pedido comunidade cuidado significado sentido conteúdo ouvido lida idade sábado gado grado soldado partido marido "
                      "entrada década estrada bebida comida corrida jogada morada chamada demasiado tornado passado obrigado obrigada garotada pecado criançada rapaziada safado noivado reinado eleitorado".split())
_LISTED = r"(?:realizad|feit|efetuad|iniciad|criad|construíd|elaborad|desenvolvid|aprovad|definid|utilizad|produzid|observad|verificad|identificad|encontrad|publicad|removid|retirad|usad|coletad|analisad|vendid|entregad|adicionad|incluíd|colocad|apresentad)"
_WAS_MANY = re.compile(rf"\b(?P<at>(?P<be>foi|será|é)\s+(?P<stem>{_LISTED})[oa])\s+(?P<many>os|as|dois|duas|três|quatro|cinco|vári[oa]s|divers[oa]s|algu(?:ns|mas)|muit[oa]s)\s+(?P<noun>[a-zà-ú]+s)\b", re.I)
_WERE = {"foi": "foram", "será": "serão", "é": "são"}
_MEASURES = frozenset("centenas dezenas milhas metros quilômetros milhares centímetros graus pontos por".split())

# A word for another that sounds like it, where the word beside it settles which one it is
_ALIKE = [(re.compile(p, re.I), fix) for p, fix in (
    (r"\bem\s+(?P<at>fragrante)\b", "flagrante"),
    (r"\b(?P<at>tráfego)\s+(?=(?:internacional\s+)?de\s+(?:drogas|influências?|armas|cocaína|entorpecentes|escravos|seres\s+humanos|animais\s+silvestres|órgãos)\b|internacional\s+de\s+pessoas\b)", "tráfico"),
    (r"\b(?P<at>descriminação)\s+(?=(?:racial|social|contra|de\s+gênero|religiosa|sexual|étnica|por)\b)", "discriminação"),
    (r"\b(?P<at>mandato)\s+(?=de\s+(?:segurança|prisão|busca|injunção|captura|intimação)\b)", "mandado"), (r"\b(?P<at>mandatos)\s+(?=de\s+(?:segurança|prisão|busca|injunção|captura|intimação)\b)", "mandados"),
    (r"\b(?P<at>infringiu)\s+(?=(?:um|uma|a|sua)\s+(?:\w+\s+)?(?:derrotas?|perdas?|dor|castigo|golpe|humilhação)\b)", "infligiu"), (r"\b(?P<at>infringir)\s+(?=(?:um|uma|a)?\s*(?:\w+\s+)?(?:derrotas?|perdas?|dor|castigo|golpe|humilhação)\b)", "infligir"),
    (r"\b(?P<at>comprimento)\s+(?=(?:d[ao]s?|de)\s+(?:lei|leis|dever|deveres|normas?|regras?|pena|metas?|contratos?|ordens?|prazos?|obrigações|missão|promessas?)\b)", "cumprimento"),
    (r"\b(?:perigo|risco|morte|ataque|colapso|desastre|ameaça|guerra)\s+(?P<at>eminente)\b", "iminente"),
    (r"\b(?:uma|a|da|na|boa|minha|sua|essa|esta|próxima|primeira|longa|em)\s+(?P<at>viajem)\b", "viagem"),
    (r"\b(?P<at>mau)\s+(?=(?:feit[oa]s?|escrit[oa]s?|interpretad[oa]s?|entendid[oa]s?|entendidos?|humorad[oa]s?|educad[oa]s?|sucedid[oa]s?|acabad[oa]s?|traduzid[oa]s?|redigid[oa]s?|formulad[oa]s?|formatad[oa]s?|usad[oa]s?|utilizad[oa]s?|vist[oa]s?|explicad[oa]s?|intencionad[oa]s?|estruturad[oa]s?|elaborad[oa]s?)\b)", "mal"),
    (r"\b(?:um|de|do|o|em|no|seu|por|pelo|ao)\s+(?P<at>mal)\s+(?=(?:humor|caráter|gosto|exemplo|cheiro|uso|tempo|estado|desempenho|funcionamento|comportamento|jeito|hábito|aluno|jogador|negócio|agouro|presságio|sinal)\b)", "mau"),
    (r"\b(?:não|já|também|nunca|que|onde|quando|porque)\s+(?P<at>ouve)\s+(?=(?:(?:um|uma|nenhum|nenhuma|algum|alguma|qualquer|muit[oa]s?|uns|umas|vári[oa]s|mais|tant[oa]s?|grande|pouc[oa]s?)\s+)?(?:consensos?|respostas?|erros?|problemas?|mudanças?|tempo|discuss(?:ão|ões)|necessidade|acordos?|vandalismos?|edições|edição|dúvidas?|casos?|aumento|queda|conflitos?|vot(?:ação|os)|decis(?:ão|ões)|reuni(?:ão|ões)|acidentes?|engano|confusão|alteraç(?:ão|ões)|momentos?|época|ano|anos|dia|dias|gente)\b)", "houve"),
    (r"\b(?:mandato|mandatos|direitos|registro|licença)\s+(?:\w+\s+)?(?P<at>caçad[oa]s?)\b", None),
)]
_ALIKE_SIGNS = ("fragrante", "tráfego ", "descrimin", "mandato", "infringi", "comprimento ", "eminente", "viajem", " mau ", " mal ", " ouve ", "caçad")


def _from_a_verb(word: str) -> bool:
    """Whether the participle has a verb: "vendido" has "vender", and all four endings; "espada" and "fachada" have neither."""
    if word[-3:-1] not in ("ad", "id", "íd"):
        return True
    return any(oldspelling.is_current(word[:-3] + end) for end in (("ar",) if word[-3:-1] == "ad" else ("er", "ir"))) or all(oldspelling.is_current(word[:-1] + end) for end in ("o", "a", "os", "as"))


_IN_TITLES = ("onde_aonde", "future_subjunctive", "look_alike", "word_form", "entre_mim")


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each such form in a sentence."""
    out, low = [], _flat(text)

    def seen(pattern: re.Pattern, *signs: str):
        for sign in signs:                                      # a plain loop: this runs some thirty times for each sentence
            if sign in low:
                return pattern.finditer(text)
        return ()

    def add(kind: str, m: re.Match, message: str, fix: str | None, group: str = "at") -> None:
        if _like_a_name(text, *m.span(group)) or re.search(r"\s[A-ZÀ-Ý]", m[group]):
            if kind in _IN_TITLES:                              # "a canção Aonde Está Você": the title of something
                return
            fix = None
        if fix and fix.lower() == m[group].lower():
            return                                              # "o porquê da demora" is right as it is
        out.append((kind, *m.span(group), message, fix and _cased(fix, m[group])))

    if ("se " in low or "quando " in low or "enquanto " in low or " que " in low) and _PRONOUN.search(low):
        for m in _WHEN_HE.finditer(text):
            who, stem, end = " ".join(m["who"].lower().split()), _STEM[m["verb"].lower()], (m["end"] or "").lower()
            if m[0].lower().startswith("se") and re.search(r"\b(?:sei|saber|sabe|sabia|sabemos|pergunt\w+|dúvida|verifi\w+|ver)\s+$", text[:m.start()], re.I):
                continue                                        # "não sei se você saber ler": "sabe"
            if (who in ("vocês", "eles", "elas")) != (end == "em") or (who == "nós") != (end == "mos"):
                continue
            add("future_subjunctive", m, f"'{m[0]}': after 'se' or 'quando' the form is '{stem}{end}'", stem + end)
    for m in seen(_TINHA_CHEGO, " chego", " trago", " compro", " perco", " peço", " faço"):
        fix = _SHORT[m["at"].lower()]
        add("short_participle", m, f"'{' '.join(m[0].split())}': the participle is '{fix}'", fix)
    for m in seen(_HALF, " meia"):
        if m["adj"].lower() not in _HALF_THING:
            add("meio_adverb", m, f"'{m['at']} {m['adj']}': 'a little' is 'meio', which does not change", "meio")
    for m in seen(_NEEDED, "o a "):
        add("needed_agreement", m, f"'{m[0]}': with the article before the noun, the word agrees with '{m['noun']}'; if the 'a' leads to who it is for, it is 'à'", m["stem"] + "a")
    for m in seen(_NOBODY, "m-se ", "se tratam"):
        group = "pro" if m["pro"] else "at"
        alone = _NO_SUBJECT.search(text[:m.start(group)])
        fix = "se trata" if m["pro"] else _ONE_FORM[m["verb"].lower()] + "-se"
        add("impersonal_se", m, f"'{m[group]} de' has no subject, so the verb stays in the singular" + ("" if alone else "; with a subject, the 'se' is what is left over"), fix if alone else None, group)
    for m in seen(_WHOSE, " cuj"):
        if re.match(r"(?:qual|quais|mesm[oa]s?)\b", text[m.end():], re.I):
            add("cujo_article", m, "'cujo' and 'o qual' do the same work: one of them is enough", m["article"].lower())
            continue
        add("cujo_article", m, f"'{' '.join(m['at'].split())}': no article after 'cujo', which agrees with what follows", "cuj" + m["article"].lower())
    for m in seen(_BETWEEN, "entre "):
        if re.match(r"(?:(?:o|os|a)\s+)?(?:outros?|mundo|não-eu|tu|corpo|sociedade)\b", text[m.end():], re.I) or re.search(r"\b(?:distinção|diferenciação|fronteiras?|separação|cisão|limites?|dialética)\s+$", text[:m.start()], re.I):
            continue                                            # "a distinção entre eu e o outro": the self
        add("entre_mim", m, "after 'entre' the form is 'mim'", "mim", "at" if m["at"] else "last")
    for m in seen(_AGO, " atrás"):
        if "Atrás" in m[0]:
            continue                                            # "Há Dez Mil Anos Atrás": the title of a song
        if re.search(r"\b(?:relação|comparação)\s+$", text[:m.start("at")], re.I):
            add("ago_twice", m, "after 'em relação' it is the preposition 'a', and 'atrás' stays", "a" + m["at"][2:])
            continue
        add("ago_twice", m, "'há' and 'atrás' both say that the time is past: one of them is enough", " ".join(m["keep"].split()))
    for m in seen(_CUT, " a cima", " a baixo", "por tanto", "com tudo", "em fim", "sobre tudo", "em quanto", "com migo", "de vagar", "de pressa", "a penas", *_UNSTUCK):
        kind = m.lastgroup
        if kind == "enquanto" and re.search(r"\b(?:base|baseado|baseada|interesse|pensar|pensando|depende|em)\s+$", text[:m.start()], re.I) or kind == "devagar" and (
                re.search(r"\b(?:depois|antes|além|fim|liberdade|direito|cans\w+|acab\w+|deix\w+|par\w+|gost\w+|hábito|ato|vontade|capaz)\s+$", text[:m.start()], re.I) or re.match(r"\s+(?:um\s+pouco|à\s+vontade|livremente)", text[m.end():], re.I)):
            continue                                            # "com base em quanto ele pagou", "depois de vagar pela cidade"
        if kind in ("acima", "abaixo") and re.search(r"\b(?:de|do|da)\s+(?:\w+\s+)?$", text[:m.start()], re.I):
            continue                                            # "de cima a baixo", "do alto a baixo"
        fix = _UNSTUCK[m[kind].lower()] if kind == "stuck" else kind
        add("word_division", m, f"'{' '.join(m[kind].split())}' is written '{fix}'", fix, kind)
    for m in seen(_THE_PEOPLE, " agente "):
        add("word_division", m, "'agente' is who acts for others; 'we' is 'a gente'", "a gente")
    for m in seen(_BAD_WORD, *_BAD_SIGNS):
        fix = _PLURAL[m["at"].lower()]
        add("word_form", m, f"'{m['at']}': the form is '{fix}'", fix)
    for m in seen(_HE_HAVE, "têm ", "vêm ", "têm", "vêm"):
        noun = (m["noun"] or "").lower()
        if (m["who"] or "").lower() == "a princípio" or re.search(r"\b(?:como|quanto|nem|ou)\s+$|\b(?:do|maior|maiores|menor|menores|mais|menos)\s+(?:\w+\s+)?que\s+$", text[:m.start()], re.I):
            continue                                            # "tanto o pai como o filho têm"
        if noun == "que" or noun.endswith(("am", "em")) and noun != "bem" and not noun.endswith(("gem", "mem", "vem")) or m["adj"] and m["adj"].endswith(("am", "em")):
            continue                                            # "os professores que o visitaram têm"
        if noun and (noun in _MANY_IN_ONE or noun in _WHEN or noun.endswith("s") or (m["adj"] or "").endswith("s") or m["adj"] in ("e", "ou", "que")):
            continue
        add("singular_accent", m, f"'{m['who']} {m['at']}': with a singular subject it is '{_ONE_HAS[m['at'].lower()]}'", _ONE_HAS[m["at"].lower()])
    for m in seen(_TO_HOUR, " as "):
        one = re.match(r"(?:1|01)\s*(?:h|:|$|[.,;)])|uma\s+hora", text[m.end():], re.I)
        add("hour_crase", m, "the hour takes 'à' or 'às'", "à" if one else "às", "at" if m["at"] else "late")
    for m in seen(_TO_THAT, " a aquel", " a aquilo"):
        if _NO_PREPOSITION.search(text[:m.start("at")]):
            add("crase_aquele", m, f"'{' '.join(m['at'].split())}': the 'a' is left over", m["that"].lower())
            continue                                            # "toda a aquela gente", "se a aquela hora fosse nossa"
        add("crase_aquele", m, f"'{' '.join(m['at'].split())}' is written 'à{m['that'].lower()[1:]}'", "à" + m["that"].lower()[1:])
    for m in seen(_MALE_A, "à "):
        add("male_crase", m, f"'{m[0].strip()}' before a masculine word has no accent", "a")
    for m in seen(_WHY_END, "porque", "por que"):
        named = re.search(r"\b(?:o|um|do|no|seu)\s+$", text[:m.start("at")], re.I)
        add("why_form", m, "'the reason' is one word: 'porquê'" if named else "at the end of a question it is 'por quê'", "porquê" if named else "por quê")
    for m in seen(_THE_WHY, "porque", "por que", "por quê"):
        add("why_form", m, "'the reason' is one word: 'porquê'", "porquê")
    for m in seen(_WHY_START, "porque "):
        if len(text.split()) > 16 or re.match(r"\s*eu\s+(?:acho|acredito|sou)\b", text[m.end():], re.I) or re.search(r"(?:\bné|\bcerto|\bnão\s+é|\bentendeu|\bok)\s*\?\W*$", text, re.I):
            continue                                            # "porque eu acho que…": an answer that ends in a question
        add("why_form", m, "a question is asked with 'por que'", "por que")
    for m in seen(_WHERE_TO, "aonde "):
        if re.match(r"(?:\w+\s+){1,3}(?:indo|levando|chegando|caminhando)\b", text[m.end():], re.I) or re.search(r"\b(?:ir|vai|vou|vão|ia|iam|fui|foi|foram|cheg\w+|lev\w+|met\w+|volt\w+|vir|veio)\s+$", text[:m.start()], re.I):
            continue
        add("onde_aonde", m, "'aonde' is for going to a place; to be in one, 'onde'", "onde")
    for m in seen(_SEE, "assist"):
        add("verb_government", m, "to watch something is 'assistir a'", _JOIN[m["at"].lower()])
    for m in seen(_OBEY, "obede"):
        if re.search(r"\b(?:que|qual|quais)\s+(?:(?:deve|devem|devia|deviam|deveria|deveriam|pode|podem|precisa|precisam|não|também)\s+){0,2}$", text[:m.start()], re.I):
            continue                                            # "as regras a que devem obedecer os sócios"
        add("verb_government", m, "what one obeys takes 'a'", _JOIN[m["at"].lower()])
    for m in seen(_RATHER, "prefir", "prefer"):
        if re.match(r"\s*\d", text[m.end():]):
            continue                                            # "preferem águas mais quentes do que 20 °C"
        add("verb_government", m, "one prefers a thing 'a' another, not 'do que' another", None, "at" if m["at"] else "than")
    for m in seen(_ATTACHED, " anex"):
        if m["one"] or m["male"]:
            fix = "anexa" if m["one"] else "anexo"
            add("attached_agreement", m, f"'{fix}' agrees with what goes attached", fix, "one" if m["one"] else "male")
        else:
            many = m["many"].lower()
            verb = "seguem" if m["verb"].lower() == "segue" else "vão"
            fix = verb + (" em anexo" if not m["adj"] else " anexas" if many in ("as", "algumas", "duas") else " anexos" if many in ("os", "alguns", "dois") else " " + m["adj"].lower() + "s")
            add("attached_agreement", m, f"'{' '.join(m['at'].split())}': what follows is plural", fix)
    for m in seen(_DONE_ONE, "foram ", "serão ", "eram ", "sejam ", "seriam ", "fossem ", "estão ", "estavam ", "são "):
        word, after, lone = m["at"], text[m.end():], m["be"].lower().startswith("est")
        if m["be"] == "Serão" and re.search(r"\w\s+$", text[:m.start()]) or word in _NOT_DONE or re.match(r"\s+(?:e|a|ou)\s+[a-zà-ú]+mente\b", after) or not _from_a_verb(word):
            continue                                            # "Grande Serão organizado pela rádio", "são moderada a fortemente"
        unsure = lone and not re.match(r"\s*(?:[.;!?)]|$)|\s+(?:em|n[ao]s?|de|d[ao]s?|por|pel[ao]s?|com|como|para|ao?s?|às?|até|entre|sob|sobre)\s", after) or re.match(r"\s+(?:o|a|um|uma)\s+[a-zà-ú]*[^s\W]\b", after)      # "estão tentado ajudar" is "tentando"; "sejam alterada a lista" is "seja"
        add("participle_number", m, f"'{m[0]}': one word is plural and the other singular" + (", or what goes on is written with '-ndo'" if lone else ""), None if unsure else word + "s")
    for m in seen(_WAS_MANY, " foi ", " será ", " é "):
        if m["noun"].lower() in _WHEN or m["noun"].lower() in _MEASURES or not _is_plural(m["noun"].lower()):
            continue
        many = m["many"].lower()
        gender = "a" if many.endswith("as") else "o" if many == "dois" or many.endswith(("os", "alguns")) else m["at"][-1]
        add("participle_number", m, f"'{m[0]}': what follows is plural", None if m["many"].lower() in ("os", "as") and m["stem"].lower() in ("adicionad", "incluíd", "colocad", "apresentad") else f"{_WERE[m['be'].lower()]} {m['stem'].lower()}{gender}s")   # "foi adicionado as amostras": "às"
    if any(sign in low for sign in _ALIKE_SIGNS):
        for pattern, fix in _ALIKE:
            for m in pattern.finditer(text):
                right = fix or m["at"].lower().replace("ç", "ss")
                add("look_alike", m, f"'{m['at']}' is another word; here it is '{right}'", right)
    return out
