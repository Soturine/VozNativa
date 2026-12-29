"""v0.74: the "a" that lost its accent before one thing ("quanto a história do Brasil", "fomos a praia"), and three slips that pass unseen beside it:
"fica há 20 km da capital", "não veio, e tão pouco avisou", "o prêmio foi entregado". Every one is a suggestion.

"Direito a educação" may have no article, and then no accent. The noun has one when something says which it is: what comes after it ("a história
do Brasil", "a morte de Pedro") or before it ("a mesma turma"). Only those are pointed at.
"""
from __future__ import annotations

import re

from . import oldspelling
from .slips import _cased, _flat, _word_set

# What asks for "a" by itself
_ASKS = (r"devido|quanto|(?:em|com)\s+relação|em\s+comparação|em\s+oposição|graças|referentes?|relativ[oa]s?|semelhantes?|equivalentes?|pertencentes?|inferior(?:es)?|superior(?:es)?|"
         r"rumo|destinad[oa]s?|associad[oa]s?|ligad[oa]s?|relacionad[oa]s?|adaptad[oa]s?|sujeit[oa]s?|submetid[oa]s?|dedicad[oa]s?|favorá(?:vel|veis)|contrári[oa]s?|próxim[oa]s?|"
         r"anterior(?:es)?|posterior(?:es)?|junto|frente|igua(?:l|is)|fi(?:el|éis)|inerentes?|alhei[oa]s?|(?:refer|pertenc)(?:e|em|ia|iam|iu|iram|eu|eram|ir|er|indo|endo)(?:-se)?")
# Nouns that ask for it, and are also verbs ("eu apoio a decisão da turma"): only after a word that shows the noun
_NOUNS_ASK = (r"apoio|combate|retorno|visitas?|críticas?|homenage(?:m|ns)|resistências?|oposição|adesão|respeito|acesso|ataques?|ameaças?|referências?|obediência|incentivos?|estímulos?|danos?|"
              r"ofensas?|alusão|alusões|equivalência|semelhança|submissão|fidelidade|aversão|candidat[oa]s?|candidaturas?|viage(?:m|ns)|idas?|voltas?")
_SHOWS_A_NOUN = re.compile(r"(?<![\w-])(?:[oa]s?|uma?|uns|umas|em|de|d[oa]s?|n[oa]s?|seus?|suas?|com|aos?|às?|por|pel[oa]s?|sem|sob|para|como|dar|deu|deram|dá|dão|dando|dado|fazer|fez|faz|fazem|fazia|fizeram|fazendo|"
                           r"diz|dizem|dizia|ter|tem|têm|teve|tinha|tinham|tendo|maior|menor|grande|forte|total|pleno|livre|fácil|difícil|permitir|permite|permitia|garantir|garante|prestar|prestou|prestaram|"
                           r"render|receber|recebeu|primeir[oa]|segund[oa]|algum|alguma|qualquer|nenhum|nenhuma|e|ou)\s+$", re.I)
_HEAD = re.compile(rf"(?<![\w-])(?:(?P<sure>{_ASKS})|(?P<noun>{_NOUNS_ASK}))\s+(?P<at>a)\s+", re.I)
_QUALITY = (r"grande|pequena|enorme|imensa|maior|menor|melhor|pior|má|boa|nova|velha|antiga|alta|baixa|forte|fraca|intensa|rápida|lenta|longa|curta|constante|crescente|recente|simples|"
            r"mera|suposta|possível|provável|futura|importante|excelente|famosa|péssima|verdadeira|falsa|total|plena|livre|má")
_WHICH = r"mesma|própria|primeira|segunda|terceira|quarta|quinta|última|penúltima|antiga|atual|referida|citada|mencionada|dita|então"
# After "a": the noun, and what says which one it is
_THE = re.compile(rf"(?:(?P<which>{_WHICH})\s+|(?:{_QUALITY})\s+)?(?P<noun>[^\W\d_]{{3,}})(?P<after>(?:\s+(?!d[aeo]s?\b)[a-zà-ú]{{3,}}(?:a|e|l|r|z))?\s+(?:d[ao]s?|dess[ea]s?|dest[ea]s?|del[ea]s?|daquel[ea]s?|de\s+(?-i:[A-ZÀ-Ú])[^\W\d_]+)\b)?", re.I)

_FEMALE_END = re.compile(r"(?:ção|são|dade|gem|ude|[aei]se|ose|ice|triz|ie|a)$")
_MALE_IN_A = re.compile(r"(?:[eo]ma|(?<![clfdr])(?<!tr)(?<!ch)ama|grama|ista|cida|nauta|(?<![mbo])arca|(?:plan|com|atl|po|prof|cap)eta|patriota|idiota|(?:tr|pr)ofa|íaca|crata|dia|guia|vigia|mapa|papa|puma|clima|colega|gorila|sofá|pijama|panda|karma|"
                        r"trema|delta|gama|alfa|beta|déspota|pirata|camarada|autarca|monarca|patriarca|guarda|policial)$")
_ALSO_FEMALE_IN_MA = re.compile(r"(?:forma|norma|firma|turma|^arma|alma|cama|^fama|^dama|^lama|chama|trama|^soma|^rama|^goma|lágrima|vítima|^rima|esgrima|prima|estima|vindima|gema$|algema|^ema|espuma|pluma|bruma|máxima|enzima)$")
_FEMALE = frozenset("morte parte sorte noite gente mente fonte ponte corte rede sede lei mulher cor flor dor mãe irmã manhã fé classe tribo equipe internet web torre chave nave neve greve arte carne fome face frase base índole prole tarde "
                    "saúde virtude vez rapidez gravidez escassez lucidez nudez viuvez timidez honradez solidez ordem margem origem imagem nuvem vertente corrente enchente patente semente estante lente tese hipótese síntese crise análise "
                    "libido foto moto tribo ONU opção região religião legião união reunião opinião rebelião comunhão gestão questão sugestão digestão combustão exaustão paixão conexão reflexão crucificação mão expansão pele febre sebe plebe "
                    "estirpe hélice matriz raiz voz paz luz cruz foz avestruz sigla área ideia aldeia veia teia cadeia plateia assembleia estreia odisseia".split())
_NOT_NOUNS = frozenset("cada toda tamanha uma nenhuma alguma essa esta aquela ela outra sua minha tua nossa vossa nada certa tanta quanta muita pouca cerca maioria coração artesão brasão faisão diapasão blusão são tesão bisão travessão açude alaúde talude grude "
                       "personagem selvagem hora meia fora agora ainda contra para dentro nunca numa duma era seja fosse estava tinha havia teria seria poderia deveria faria iria queria vira dera fora passada "
                       "distância procura partir pagem conta base ponta altura beira partida mostra tona míngua revelia deriva espreita escolha mando cavalo leste esse este isse doze treze quinze catorze quatorze onze "
                       "quase tese-se classe-se disse fosse houvesse tivesse pudesse estivesse viesse fizesse".split()) - {"altura", "distância", "base", "partida", "escolha", "procura"}
# A capital starts many a name of a person: of those only what names a thing
_NAMED = re.compile(r"(?:rodovia|universidade|igreja|faculdade|câmara|prefeitura|secretaria|assembleia|constituição|lei|guerra|copa|liga|casa|escola|companhia|polícia|república|diocese|arquidiocese|ordem|ilha|academia|associação|federação|"
                    r"confederação|fundação|sociedade|empresa|editora|revista|rádio|estação|avenida|rua|praça|ponte|estrada|serra|baía|capitania|província|paróquia|capela|catedral|basílica|biblioteca|seleção|série|divisão|justiça|marinha|força|"
                    r"academia|coreia|bahia|procuradoria|defensoria|comissão|comarca|região|coroa|revolução|batalha|convenção|declaração|organização|santa\s+sé)$", re.I)
_WHOSE = re.compile(r"(?<![\w-])(?:às?\s+qua(?:l|is)|aos?\s+qua(?:l|is)|a\s+que(?:m)?|à\s+que|aqual|a\s+cuj[oa]s?)\b[^,;:]{0,60}$", re.I)
# "Tinha pela frente a favorita da prova"; "uma ideia do quanto a área da pesquisa cresceu"
_NOT_ASKING = re.compile(r"(?<![\w-])(?:(?:pela|na|à|a)\s+frente|(?:[dn]?o|ao|de|sab\w+|mostr\w+|ver|vej\w+|tão|mais|menos)\s+quanto|"
                         # "como no ano anterior a sede mudou"; "receberam de volta a indiferença do rei"; "vê como equivalentes a fala e a escrita"
                         r"[dn]?[oa]\s+(?:ano|mês|dia|século|noite|semana|década|temporada)\s+anterior|(?:receb|coloc|pe[dç]|quer|quis|ped|pega|peg|dev|traz|trou|obt|ganh|compr)\w*\s+(?:\w+\s+)?de\s+volta|como\s+(?:equivalentes?|semelhantes?|iguais)|"
                         # v0.76: "adotou como referência a média do ano"; "caso contrário a candidatura cai"
                         r"(?:adot|tom|us|utiliz|escolh|eleg|consider|colo[cq]|receb|apont|apresent|indic|mencion|te(?:r|m|ve|ndo)|tê[mn]|tinha|tiver)\w*(?:-se)?\s+(?:\w+\s+)?como\s+(?:[^\W\d_]+\s+de\s+)?[^\W\d_]+|com\s+[^\W\d_]+\s+e\s+respeito|(?:caso|pelo|ao|do)\s+contrário)$", re.I)
_REFERS = re.compile(r"(?<![\w-])(?:se|me|nos)\s+(?:\w+\s+)?$", re.I)                                      # "que se refere a"; "os estudos referem a latência" reports it
_AS_MUCH = re.compile(r"(?<![\w-])(?:tão|tant[oa]s?)\b", re.I)

# "Fomos a praia": the place has its article, except "casa" and the towns
_GO = re.compile(r"(?<![\w-])(?:vou|vai|vamos|vão|fui|fomos|ir|irmos|irem|irá|irão|iremos|iria|iriam|iam|íamos|indo|vá|voltar|voltei|voltamos|voltando|cheguei|chegar|chegamos|chegando)\s+(?:(?:sozinh[oa]s?|juntos|todos|todas|sempre|hoje|ontem|cedo|direto|logo)\s+)?(?P<at>a)\s+"
                 r"(?P<noun>praia|igreja|escola|feira|praça|delegacia|prisão|rua|missa|cozinha|loja|padaria|biblioteca|justiça|polícia|guerra|falência|loucura|mesa|sede|fazenda|aldeia|floresta|faculdade|universidade|prefeitura|câmara|academia|"
                 r"farmácia|secretaria|festa|estação|rodoviária|piscina|garagem|sala|varanda|horta|roça|vila|capela|clínica|reunião|final|semifinal|luta|falésia|cachoeira|montanha|serra|papelaria|livraria|lanchonete|quadra|"
                 r"(?-i:Bahia|Paraíba|Argentina|Alemanha|Rússia|China|Índia|Suíça|Suécia|Noruega|Bélgica|Polônia|Polónia|Europa|Austrália|Bolívia|Venezuela|Colômbia|Turquia|Dinamarca|Finlândia|Irlanda|Croácia|Ucrânia|Hungria|Jamaica|Nigéria))\b(?!-)", re.I)

# "Fica há 20 km da capital": a distance, not a time
_FAR = re.compile(r"(?<![\w-])(?P<at>há)\s+(?:(?:cerca|mais|menos|perto)\s+de\s+|aproximadamente\s+|apenas\s+|só\s+|quase\s+|un?m?as?\s+|uns\s+|poucos\s+)?(?:\d[\d.,]*|duas|dois|três|quatro|cinco|seis|sete|oito|nove|dez|doze|quinze|vinte|trinta|quarenta|cinquenta|cem|duzentos|quinhentos|mil|poucos|alguns)?\s*"
                  r"(?:km|kms|quil[ôó]metros?|metros?|m|léguas?|milhas?|quarteirões|quadras)\b(?P<after>[^.;:!?]{0,40})", re.I)
_LIES = re.compile(r"(?<![\w-])(?:fica|ficam|ficava|ficavam|ficar|ficando|está|estão|estava|estavam|estar|estando|situad[oa]s?|situa-se|situam-se|localizad[oa]s?|localiza-se|localizam-se|distantes?|distância|mora|moram|morava|moravam|vive|vivem|vivia|viviam|parou|caiu|"
                   r"nasce|instalad[oa]s?|construíd[oa]s?|erguid[oa]s?|saltando|voa|voava|voando|encontra-se|encontram-se|encontrad[oa]s?|avistad[oa]s?|próxim[oa]s?)\s+(?:[^\W\d_]+\s+){0,3}$", re.I)
_FROM_HERE = re.compile(r"\s*(?:\([^)]*\)\s*)?(?:d[ao]s?\s+(?!(?:que|tipo|estrada|rio|percurso|linha|rede|trilha|praia)\b)|daqui\b|dali\b|dele\b|dela\b|de\s+(?:distância|altura|altitude|profundidade)\s+(?:d[aeo]s?|e|,)|(?:a[o]?\s+)?(?:norte|sul|leste|oeste)\s+d)", re.I)

# "Não veio, e tão pouco avisou": neither. "Tão pouco tempo", "tão pouco conhecido" say how much
_NEITHER = re.compile(r"(?:,|(?<![\w-])(?:e|nem|ou|mas))\s+(?P<at>tão\s+pouco)\s+(?P<next>[^\W\d_]+)", re.I)
_DENIED = re.compile(r"(?<![\w-])(?:não|nem|nunca|jamais|sem|ninguém|nada|nenhuma?)\b", re.I)
_HOW_MUCH = re.compile(r"(?:d[oa]s?|nte|nça|vel)$", re.I)
_LITTLE = frozenset("sexy tempo dinheiro espaço que quanto como cuidado esforço interesse caso valor texto conteúdo trabalho sentido apreço a mais menos uso amor respeito número público material peso ar sol sono jeito importa importante frequente frequentes comum usual provável "
                    "comuns clara claro eficaz eficiente relevante relevantes atraente natural brilho gente pão café açúcar assunto movimento resultado resultados numerosos numerosas".split())

# "O prêmio foi entregado": after "ser" these verbs have a short form, or the long one does not exist
_SHORT = {"entregad": "entregue", "aceitad": "aceit", "salvad": "salv", "expulsad": "expuls", "ganhad": "ganh", "pagad": "pag", "gastad": "gast", "elegid": "eleit", "prendid": "pres", "matad": "mort",
          "abrid": "abert", "escrevid": "escrit", "fazid": "feit", "dizid": "dit", "cobrid": "cobert", "descobrid": "descobert"}
_LONG = re.compile(r"(?<![\w-])(?:foi|foram|é|são|ser|serem|sendo|era|eram|será|serão|seja|sejam|fosse|fossem|seria|seriam|sido|está|estão|estava|estavam|ficou|ficaram)\s+(?:(?:logo|já|também|então|ainda|bem|sempre|finalmente|depois)\s+)?"
                   rf"(?P<at>(?P<stem>{'|'.join(_SHORT)})(?P<end>[oa]s?))\b", re.I)


def _is_female(noun: str) -> bool:
    """Whether the noun is a feminine one of today's prose, as far as its end and the word list tell."""
    low = noun.lower()
    if low in _NOT_NOUNS or not (_FEMALE_END.search(low) or low in _FEMALE) or noun[0].isupper() and not _NAMED.match(low):
        return False
    return not (low[-1] == "a" and _MALE_IN_A.search(low) and not _ALSO_FEMALE_IN_MA.search(low)) and (noun[0].isupper() or oldspelling.is_current(low))


def _reports(verb: str | None, before: str) -> bool:
    """Referir something is to report it; referir-se a something is to be about it."""
    return bool(verb) and re.match(r"refer(?!ente)", verb, re.I) is not None and not verb.lower().endswith("-se") and not _REFERS.search(before)


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low, have = [], _flat(text), _word_set(text)
    if "a" in have:
        for m in _HEAD.finditer(text):
            the, before = _THE.match(text, m.end()), text[:m.start()]
            if not the or not (the["which"] or the["after"]) or not _is_female(the["noun"]) or m["at"] == "A" and not m[0].isupper():
                continue
            if re.match(r"\s*parte\s+d[aeo]s?\b", text[m.end("at"):], re.I) or m["noun"] and not _SHOWS_A_NOUN.search(before) or (m["sure"] or "").lower() == "quanto" and _AS_MUCH.search(before) or _WHOSE.search(before) or _NOT_ASKING.search(text[:m.start("at")].rstrip()) or _reports(m["sure"], before):
                continue                                        # "eu apoio a decisão da turma"; "tanto o pai quanto a mãe do noivo"; "à qual pertence a casa do lago"
            out.append(("singular_crase", *m.span("at"), f"'{' '.join((m[0] + the[0]).split())}': the word before it asks for 'a', which joins the article ('à')", _cased("à", m["at"])))
        for m in _GO.finditer(text):
            out.append(("singular_crase", *m.span("at"), f"'{' '.join(m[0].split())}': one goes 'a' a place, and the 'a' joins the article ('à')", _cased("à", m["at"])))
    if "há" in have:
        for m in _FAR.finditer(text):
            if _LIES.search(text[:m.start()]) or _FROM_HERE.match(m["after"]):
                out.append(("distance_a", *m.span("at"), "a distance is written with 'a'; 'há' is for time gone by", _cased("a", m["at"])))
    if " tão pouco " in low:
        for m in _NEITHER.finditer(text):
            word = m["next"].lower()
            if word not in _LITTLE and not _HOW_MUCH.search(word) and _DENIED.search(text[:m.start("at")]):
                out.append(("tampouco", *m.span("at"), "'tão pouco' is 'so little'; what means 'neither' is 'tampouco'", _cased("tampouco", m["at"])))
    for m in _LONG.finditer(text):
        stem = _SHORT[m["stem"].lower()]
        fix = stem + "s" * m["end"].lower().endswith("s") if stem == "entregue" else stem + m["end"].lower()
        out.append(("long_participle", *m.span("at"), f"after 'ser' and 'estar' the form is '{fix}'", _cased(fix, m["at"])))
    return out
