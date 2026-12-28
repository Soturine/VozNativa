"""v0.68: a word for another that looks like it, settled by the words beside it ("bom censo", "infligiu a lei"); connectives ("a medida que",
"haja visto", "a cerca do tema"); the verb that stays or goes with its number ("devem haver", "falta dois dias"); a comma between the
subject and the verb. Every one is a suggestion.
"""
from __future__ import annotations

import re

from . import oldspelling
from .mixups import _like_a_name
from .slips import _cased, _flat, _is_plural

_CARGO = r"(?:cirurgião|cirurgiã|professora?|jurista|escritora?|político|política|advogad[oa]|cientista|médic[oa]|filósof[oa]|pesquisadora?|historiadora?|pensadora?|autoridade|figura|personalidade)"
_FIXED = r"(?:carros?|telhados?|ruas?|estradas?|celular(?:es)?|relógios?|geladeiras?|máquinas?|motos?|motor(?:es)?|bicicletas?|televis(?:ão|ões)|TV|computador(?:es)?|sapatos?|roupas?|aparelhos?|equipamentos?|eletrodomésticos|veículos?|barcos?|navios?|redes?|telefones?|encanamentos?|portão|elevador(?:es)?|ventilador(?:es)?|cano|canos)"
_PLAYED = r"(?:violino|piano|rock|música|orquestra|câmara|jazz|violão|flauta|órgão|abertura|encerramento)"
_SIZE = r"(?:mesa|sala|saia|corda|onda|pista|ponte|rio|cabelo|trilha|estrada|corpo|asa|cauda|fio|tubo|vestido|barco|túnel|arco|segmento|lado|lâmina|cabo|rua|terreno|campo|vetor|texto)"
_BAD_ACT = r"(?:leis?|regras?|normas?|regulamentos?|códigos?|direitos|legislação|política|políticas|constituição|estatuto|mandamentos?|patentes?|cláusulas?)"
# (kind, what a text without the slip lacks, the pattern with the wrong word as "at", the right one)
_PAIRS = [(signs, re.compile(p, re.I), fix) for signs, p, fix in (
    (("seção ", "seções "), r"\b(?P<at>seção|seções)\s+(?=(?:de\s+(?:cinema(?!\s+(?:mundial|brasileiro|nacional|latino\S*|independente|contemporâneo|francês)\b)(?!\s+d[aeo]\s+(?:loja|livraria|jornal|revista|site|biblioteca|sebo|catálogo))|terapia|fotos|autógrafos|fisioterapia|treino|treinos|treinamento|julgamento|psicoterapia|análise|massagem|quimioterapia|radioterapia|hipnose)|solene|plenária|extraordinária|ordinária|legislativa|espírita|inaugural)\b)", {"seção": "sessão", "seções": "sessões"}),
    (("sessão ", "sessões "), r"\b(?P<at>sessão|sessões)\s+(?=(?:de\s+(?:frios|congelados|esportes|brinquedos|cartas|hortifrúti|laticínios|comentários|referências|notícias|bibliografia|classificados))\b)", {"sessão": "seção", "sessões": "seções"}),
    (("sessão de ", "seção de ", "sessão dos ", "seção dos "), r"\b(?P<at>sessão|seção)\s+(?=(?:de|dos)\s+(?:direitos?\s+(?:autorais|de|do|da|sobre|creditórios|hereditários)|crédito|uso\s+de|imagem|terras|terreno)\b)", "cessão"),
    (("concerto",), rf"\b(?P<at>concertos?)\s+(?=(?:d[ao]s?|de(?!\s+(?:TV|televisão))|em(?=\s+(?:um|uma|meu|minha|seu|sua)\s)|n[ao]s?(?!\s+(?:telhados?|ruas?|estradas?|TV|televisão|redes?|navios?|barcos?)\b))\s+(?:(?:um|uma|meu|minha|seu|sua)\s+)?{_FIXED}\b)", {"concerto": "conserto", "concertos": "consertos"}),
    (("conserto",), rf"\b(?P<at>consertos?)\s+(?=(?:de|para|musical|musicais|sinfônicos?)\s*(?:{_PLAYED})?\b)(?=\S+\s+{_PLAYED}\b|musica|sinfôn)", {"conserto": "concerto", "consertos": "concertos"}),
    (("cumprimento",), rf"\b(?:\d+(?:[.,]\d+)?|dois|três|quatro|cinco|seis|dez|vinte|cem)\s*(?:m|cm|km|mm|metros?|centímetros?|quilômetros?|milímetros?|pés|palmos)\s+(?:de|em)\s+(?P<at>cumprimento)\b|\b(?P<too>cumprimento)\s+(?=d[ao]s?\s+{_SIZE}s?\b)|\b(?:largura|altura|profundidade)\s+(?:e|x|,)\s+(?:(?:de|o)\s+)?(?P<also>cumprimento)\b", "comprimento"),
    (("comprimentos ",), r"\b(?:meus|seus|nossos|cordiais|os)\s+(?P<at>comprimentos)\s+(?=(?:a|à|ao|aos|às|pelo|pela|pelos|cordiais|de\s+(?:ano|natal|boas))\b)", "cumprimentos"),
    ((" iminente",), rf"\b(?:o|a|um|uma|do|da|pelo|pela|dos|as|os)\s+(?P<at>iminentes?)\s+(?={_CARGO}s?\b)", {"iminente": "eminente", "iminentes": "eminentes"}),
    (("eminente",), r"\b(?:(?:perigo|risco|morte|ataque|colapso|desastre|ameaça|guerra|queda|falência|derrota|chegada|invasão|conflito|perda|extinção|crise|catástrofe|prisão|fim|parto)\s+(?:(?:é|era|foi|parece|parecia|estava|está|tão|mais|quase)\s+){0,2})(?P<at>eminente)\b", "iminente"),
    ((" acento",), r"\b(?:tom(?:e|ar|ou|em|ando|aram)|em\s+seu|no\s+seu)\s+(?P<at>acentos?)\s*(?=[.,!]|\s(?:no|na|à|ao|da\s+frente|de\s+trás|do\s+(?:carro|ônibus|passageiro|motorista|avião)|traseiro|dianteiro)\b)", {"acento": "assento", "acentos": "assentos"}),
    (("assento",), r"\b(?P<at>assentos?)\s+(?=(?:agudos?|circunflexos?|graves?|gráficos?|tônicos?|diferencia(?:l|is))\b)", {"assento": "acento", "assentos": "acentos"}),
    (("inflig",), rf"\b(?P<at>inflig(?:iu|ir|iram|em|e|indo|ia|iam|ido|i))\s+(?=(?:a|as|o|os|qualquer|alguma|uma|várias|nossas|suas|essa|esta|nenhuma)\s+{_BAD_ACT}\b)", ("inflig", "infring")),
    (("desapercebid",), r"\bpass(?:ar|ou|a|am|ava|avam|ado|aram|ando|e|em|aria|ará)\s+(?:(?:quase|totalmente|completamente|muito|bem|meio)\s+)?(?P<at>desapercebid[oa]s?)\b", ("desapercebid", "despercebid")),
    (("vultuos",), r"\b(?:quantias?|somas?|valor(?:es)?|dívidas?|investimentos?|recursos|obras?|lucros?|cifras?|montantes?|prejuízos?|empréstimos?|gastos?|verbas?|despesas?|contratos?|negócios?|fortuna|prêmios?)\s+(?:(?:mais|muito|tão|bem|bastante)\s+)?(?P<at>vultuos[oa]s?)\b", ("vultuos", "vultos")),
    (("tráfico ",), r"\b(?P<at>tráfico)\s+(?=(?:de\s+(?:veículos|caminhões|carros|aeronaves|trens|dados|pedestres|automóveis|rede|bondes|navios|passageiros|ônibus|internet|bicicletas)(?!\s+(?:roubad|furtad|clandestin|negreir|ilega))|aéreo|ferroviário|rodoviário|urbano|intenso\s+(?:de\s+veículos|na|no|nas|nos))\b)", "tráfego"),
    (("absorvid",), r"\b(?:réus?|rés?|acusad[oa]s?|suspeit[oa]s?|foi|foram|ser|sendo|sido)\s+(?:(?:foi|foram|sido|ser)\s+)?(?P<at>absorvid[oa]s?)\s+(?=(?:por\s+falta\s+de\s+provas|d[aeo]s?\s+(?:acusaç|crime|culpa|pecado)|pelo\s+(?:júri|juiz|tribunal)|em\s+(?:primeira|segunda)\s+instância))", ("absorv", "absolv")),
    (("mandado",), r"\b(?P<at>mandados?)\s+(?=(?:eletivos?|parlamentar(?:es)?|presidencia(?:l|is)|legislativos?|cassados?|de\s+(?:deputad[oa]|prefeit[oa]|vereador|senador|presidente|governador|quatro\s+anos)|como\s+(?:deputad[oa]|prefeit[oa]|vereador|senador|presidente|governador))\b)|\b(?:primeiro|segundo|terceiro|atual|último|seu)\s+(?P<too>mandado)\s+(?=(?:como|de|na|no|à)\s+(?:deputad|prefeit|vereador|senador|president|governador|presidência|prefeitura|câmara|senado))", {"mandado": "mandato", "mandados": "mandatos"}),
    (("caça",), r"\b(?P<at>caçar|caçou|caçaram|caça)\s+(?=(?:o|os|seu|seus)\s+(?:mandatos?|registros?|direitos|diplomas?|alvarás?)\b|a\s+(?:licença|liminar|candidatura)\b)", ("caç", "cass")),
    ((" censo",), r"\bbom\s+(?P<also>censo)\b(?!\s+(?:demográfico|escolar|do\s+IBGE|de\s+\d))|\b(?:mínimo\s+de|seu|falta\s+de|um|o|do)\s+(?P<at>censo)(?=\s+(?:comum|crítico|estético|moral|prático|ético|artístico|d[eo]\s+(?:humor|direção|justiça|responsabilidade|oportunidade|dever|ridículo|realidade|urgência|equilíbrio|organização|proporção))\b)|\b(?:tem|ter|usar|use|usem|há|de|com|seu|sem|haja|tenha|o|um|pelo|ao|por|tiver|tenham)\s+bom\s+(?P<too>censo)\b", "senso"),
    ((" senso",), r"\b(?P<at>senso)\s+(?=(?:demográfico|escolar|agropecuário|populacional|do\s+IBGE|de\s+(?:1[89]|20)\d\d|da\s+população)\b)", "censo"),
    (("sorti",), r"\b(?P<at>sorti(?:r|u|ram|ndo|a|do|rá))\s+(?=(?:(?:o|algum|nenhum|pouco|muito|qualquer|seu|mais|tanto|grande|bom)\s+)?(?:efeitos?|resultados?)\b)", ("sort", "surt")),
    ((" sela ",), r"\b(?P<at>sela)\s+(?=d[ae]\s+(?:prisão|cadeia|delegacia|presídio|penitenciária|detenção|convento|monge)\b)", "cela"),
    ((" cheque",), r"\b(?:p[ôo]r|pôs|pondo|posto|posta|põe|coloc\w+|fic\w+|deix\w+|est(?:á|ão|ava|avam|ar)|puseram|entr\w+)\s+(?:[^.,;!?]{0,30}\s)?em\s+(?P<at>cheque)\b(?!\s+(?:especial|de|em|nominal|sem|no\s+valor))", "xeque"),
    (("expectador",), r"\b(?P<at>expectador(?:es|as|a)?)\b", ("expect", "espect")),
    ((" espir",), r"\b(?:prazo|validade|contrato|mandato|vigência|licença|garantia|domínio|proteção|patente)\s+(?:[^.,;!?]{0,25}\s)?(?P<at>espir(?:ou|a|ado|ada|ar|am|aram|ava))\b", ("espir", "expir")),
    (("extrato",), r"\b(?P<at>extratos?)\s+(?=(?:socia(?:l|is)|da\s+(?:sociedade|população)|populaciona(?:l|is)|geológicos?|arbóreos?|arbustivos?|herbáceos?|médios?\s+da)\b)", ("extrat", "estrat")),
    (("previdência",), r"\b(?:tom(?:ar|ou|aram|e|em|adas|ando)|as\s+devidas|as|algumas|alguma)\s+(?P<at>previdências?)\s*(?=(?:cabíve(?:l|is)|necessárias?|para|quanto|sobre|contra|urgentes?|legais|jurídicas|a\s+respeito)\b|[.!])", ("previd", "provid")),
    (("providência",), r"\b(?P<at>providência)\s+(?=(?:social|privada|complementar)\b)", "previdência"),
    (("insipiente",), r"\b(?:ainda|muito|forma|estágio|mercado|indústria|fase|produção|desenvolvimento|bastante|modo|tão|economia|pesquisa)\s+(?P<at>insipientes?)\b", ("insip", "incip")),
    ((" quiz",), r"\b(?:não|nunca|eu|ele|ela|você|quem|sempre|só|já|também)\s+(?P<at>quiz)\s+(?=(?:me\s+|se\s+|te\s+)?(?:[a-zà-ú]{2,}(?:ar|er|ir|or)|que|dizer)\b)", "quis"),
    (("estou a ", "está a ", "estão a ", "estamos a ", "estava a ", "estavam a "), r"\best(?:ou|á|ão|amos|ava|avam)\s+(?P<at>a)\s+(?=(?:mais\s+de\s+|cerca\s+de\s+|quase\s+)?(?:\d+|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|quinze|vinte|trinta|alguns|algumas|vários|várias|muitos)\s+(?:dias|anos|meses|semanas|horas)\s+(?:sem|esperando|aguardando|tentando|procurando|trabalhando|morando|aqui|parad[oa]s?|fora\s+d)\b)", "há"),
    (("discriç", "descriç"), r"\b(?:ag(?:e|iu|ir|indo|iram|ia)|trat\w+|viv\w+|máxima|pede\w*|pediu)\s+(?:com\s+)?(?:(?:muita|total|toda|certa|bastante|extrema)\s+)?(?P<at>descrição)\s*(?=[.,;!]|e\s)", "discrição"),
)]

# Connectives and set phrases
_PHRASES = [(signs, re.compile(p, re.I), fix) for signs, p, fix in (
    ((" a medida que", "à medida em que"), r"(?:^|[.,;:!?(]\s*|\b(?:e|mas|que|pois|porque|também|aumenta|cresce|diminui|muda|mudando|surgindo|surgem)\s+)(?P<at>a\s+medida\s+que)(?=\s+(?!(?:se\s+tom|foi|é|era|será|foram|entra|entrou|seria|deve|exig|obrig|determin|proíb|permit|autoriz|prev|suspend|afet|tramit)\w*\b)\w)|\b(?P<too>à\s+medida\s+em\s+que)\b", "à medida que"),
    (("na medida que",), r"\b(?P<at>na\s+medida\s+que)\b", "na medida em que"),
    (("haja visto", "hajam vist"), r"\b(?P<at>haja\s+visto|hajam\s+vist[oa]s?)\s+(?=(?:o|a|os|as|que|um|uma|ess[ea]s?|est[ea]s?|su[ao]s?|não)\b)", "haja vista"),
    (("a cerca d",), r"\b(?:fal\w+|discut\w+|discussão|discussões|debat\w+|dúvidas?|informaç(?:ão|ões)|opini(?:ão|ões)|texto|artigo|livro|pesquisa|saber|perguntas?|coment\w+|escrev\w+|estudos?|consenso|dados|relat\w+|explic\w+|conhecimento|reflex(?:ão|ões)|nada|algo|mais|decis(?:ão|ões)|questionamentos?|esclarec\w+|avis\w+|conversa\w*)\s+(?P<at>a\s+cerca)\s+(?=d[aeo]s?\b(?!\s+\d))", "acerca"),
    (("acerca de",), r"\b(?P<at>acerca)\s+(?=de\s+(?:\d+|um|uma|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|vinte|trinta|cem|mil)\s*(?:km|m|quilômetros?|metros?|anos?|dias?|meses|horas?|minutos?|léguas?|quadras?|quarteir(?:ão|ões)|%)(?:\W|$))", "a cerca"),
    (("senão ",), r"(?:^|[.;,!?]\s+|\be\s+)(?P<at>senão)\s+(?=(?:chover|for|forem|houver|tiver|tiverem|puder|puderem|vier|quiser|fizer|der|estiver|me\s+engano|fosse|tivesse|houvesse)\b)", "se não"),
    ((" se quer",), r"\b(?:nem|sem)\s+(?P<at>se\s+quer)\b", "sequer"),
    (("de baixo d",), r"(?<!andar )(?<!parte )(?<!lado )(?<!piso )(?<!quarto )\b(?P<at>de\s+baixo)\s+(?=d[aeo]s?\s+(?:mesa|cama|chuva|sol|ponte|terra|água|árvore|braço|tapete|carro|casa|chão|viaduto|lona|neve|nariz|sofá|pano|teto)\b)", "debaixo"),
    ((" em baixo d", " em baixo,", " em baixo."), r"\b(?:fic\w+|est(?:á|ão|ava|avam|ar)|logo|ali|aí|lá|aqui|coloc\w+|escrit[oa]|assin\w+|bem|moram?)\s+(?P<at>em\s+baixo)(?=\s+d[aeo]s?\b|\s*[.,;!?])", "embaixo"),
    ((" por ventura",), r"\b(?:se|caso|quem|que|quando|acaso|e|não|você|alguém|algo|,)\s+(?P<at>por\s+ventura)\b|^(?P<too>por\s+ventura)\s+(?=[^.]*\?)", "porventura"),
    (("as vezes ",), r"(?:^|[,;:(]\s*|\b(?:e|mas|que|porque|pois|só|também|é|ou|eu|ele|ela)\s+)(?P<at>as\s+vezes)\s+(?!que\b|em\b|d[aeo]s?\b|n[ao]s?\b(?=\s+quais))(?=[a-zà-ú])", "às vezes"),
    ((" as pressas", " as escondidas", " as claras", " as cegas"), r"\b(?P<at>as\s+(?:pressas|escondidas|cegas(?!\s+(?:e|tão|que|são|eram|d\w+)\b)))\b", ("as ", "às ")),
    (("por hora,",), r"(?:^|[.;:]\s+|\b(?:mas|e|então|pois),?\s+)(?P<at>por\s+hora)(?=,)", "por ora"),
    ((" a toa",), r"(?<![\w-])(?P<at>a\s+toa)\b(?!\s+d)", "à toa"),
    ((" as custas d", " as margens d"), r"\b(?:viv\w+|enriquec\w+|sustent\w+|mantid\w+)\s+(?P<at>as\s+custas)\s+(?=d)", "às custas"),
)]

# "Devem haver", "vão haver": "haver" has no subject, and neither has the verb before it
_ALONE = {"devem": "deve", "podem": "pode", "vão": "vai", "deviam": "devia", "podiam": "podia", "iam": "ia", "deverão": "deverá", "poderão": "poderá", "deveriam": "deveria", "poderiam": "poderia", "costumam": "costuma", "costumavam": "costumava",
          "começaram a": "começou a", "passaram a": "passou a", "parecem": "parece", "possam": "possa", "devam": "deva", "irão": "irá", "precisam": "precisa", "puderam": "pôde", "chegaram a": "chegou a", "tornaram a": "tornou a"}
_MAY_THERE_BE = re.compile(rf"(?<![\w-])(?P<at>{'|'.join(_ALONE)})\s+(?=haver\b(?!-)(?!\s+(?:sido|se|de|que|com|[a-zà-ú]+(?:ad|id)[oa]s?\b(?!\s+[a-zà-ú]*s\b))))", re.I)
_LAPSE = re.compile(r"(?<![\w-])(?P<at>vão|devem|iam|deviam|já\s+vão|irão|deverão)\s+(?=fazer\s+(?:mais\s+de\s+|uns\s+|quase\s+|cerca\s+de\s+)?(?:\d+|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|quinze|vinte|trinta|muitos|alguns|vários)\s+(?:anos|dias|meses|semanas|horas|séculos)\s+(?:que|desde)\b)", re.I)

# "Falta dois dias", "ocorreu dois acidentes"
_COMES = {"falta": "faltam", "faltou": "faltaram", "faltava": "faltavam", "faltará": "faltarão", "sobra": "sobram", "sobrou": "sobraram", "resta": "restam", "restou": "restaram", "restava": "restavam", "basta": "bastam", "bastou": "bastaram", "bastava": "bastavam",
          "ocorre": "ocorrem", "ocorreu": "ocorreram", "aconteceu": "aconteceram", "acontece": "acontecem", "surgiu": "surgiram", "surge": "surgem", "apareceu": "apareceram", "existiu": "existiram", "existia": "existiam", "chegou": "chegaram", "morreu": "morreram", "nasceu": "nasceram", "participou": "participaram", "entrou": "entraram"}
_COMES_MANY = re.compile(rf"(?:^|[.,;:!?(–—]\s*|\b(?:não|só|ainda|já|também|mas|pois|porque|onde|quando|que|e|ali|aqui|lá|se|nunca)\s+)(?P<at>(?P<verb>{'|'.join(_COMES)}))\s+(?:(?:apenas|só|ainda|somente|mais|quase|pelo\s+menos)\s+)?(?P<many>dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|muit[oa]s|vári[oa]s|algu(?:ns|mas)|pouc[oa]s|divers[oa]s|tant[oa]s|os|as)\s+(?:(?:outr[oa]s|nov[oa]s|grandes|seguintes|primeir[oa]s|mesm[oa]s)\s+)?(?P<noun>[a-zà-ú]+s)\b", re.I)
_TIME = frozenset("anos dias meses semanas horas minutos segundos séculos décadas vezes gols metros quilômetros pontos noites tardes manhãs jogos partidas quartas terças quintas sextas segundas sábados domingos".split())
_HAS_A_THING = frozenset("falta faltou faltava faltará sobra sobrou resta restou restava basta bastou bastava".split())
_NEEDS_NOBODY = frozenset("falta faltou faltava faltará sobra sobrou resta restou restava basta bastou bastava ocorre ocorreu aconteceu acontece surgiu surge existiu existia apareceu".split())

# "Comprei dois pão", "três menino"
_TWO_ONE = re.compile(r"(?<![\w-])(?P<at>(?<!\bos )(?<!\bas )(?<!dos )(?<!das )(?<!nos )(?<!nas )(?<!\baos )(?<!\bàs )(?<!ses )(?<!sas )(?<!pelos )(?<!pelas )(?P<many>dois|duas|três|quatro|cinco|seis|oito|nove|dez|vários|várias|muitos|muitas|alguns|algumas|poucos|poucas)\s+(?P<noun>[a-zà-ú]{3,}))\b(?![-–’'/])", re.I)
_MANY = ("dois", "duas", "três", "quatro", "cinco", "seis", "oito", "nove", "dez", "vários", "várias", "muitos", "muitas", "alguns", "algumas", "poucos", "poucas")
_NOT_A_NOUN = frozenset("mil cento por com sem que até para entre sobre meio contra era foi pode deve tem vai são foram estão está ainda não também quando como onde seu sua dele dela deles desde perto dentro fora acima abaixo antes depois aqui ali mais menos bem mal então mesmo inclusive durante sob "
                        "ficou fica fala disse chegou bem jamais sempre nunca além logo hoje ontem cada ser estar ter fazer porque pois via versus grande "
                        "um uma uns umas este esta esse essa isso isto aquele aquela deste desta desse dessa neste nesta nesse nessa num numa dum duma ele ela você eu nós me te se lhe pelo pela ao do da no na dele devido fez verão vão muito muita bastante pouco pouca data porta padrão nem quase apenas "
                        "sido vírgula composta composto daquele daquela frente próximo próxima três sete quatro cinco seis oito nove dez zero sumo afim subtropical tropical leva sente "
                        "naquele naquela visto posto pro pra pros pras tempo sozinho sozinha todo toda qual onde cujo cuja maior menor melhor pior junto junta juntos contudo portanto entretanto segundo conforme embora caso nada tudo algo alguém ninguém tipo".split())


# "Seis executado em número um", "três multiplicado por três": a participle, unless it is one of the nouns that end like one
_LIKE_A_PARTICIPLE = frozenset("estado lado dado mercado resultado soldado partido pedido sentido vestido feriado deputado advogado convidado empregado condado tratado significado machado "
                               "cuidado namorado marido ouvido apelido tecido líquido fluido sábado recado gramado telhado atentado campeonato entrada estrada temporada jogada chamada camada "
                               "escada rodada década saída partida medida bebida comida corrida vida ferida pegada parada chegada olhada".split())


# "A fase dois ano 2035": the number belongs to the word before it. "Cinco pole positions", "três vice campeonatos", "dois ano 2035": the word is not the noun counted
_NOT_COUNTED = re.compile(r"(?:^|\s)(?:[oa](?!\s+quatro)|uma?|fase|capítulo|número|parte|grupo|nível|temporada|artigo|classe|tipo|categoria|volume|lote|zona|setor|etapa|faixa|lema|tamanho|top)\s+$"
                          r"|\b(?:bolas?|cestas?|arremessos?|linha)\s+de\s+$|\b(?:considerad[oa]s?|tid[oa]s?|vist[oa]s?|chamad[oa]s?|apontad[oa]s?)\s+por\s+$", re.I)
_HALF_A_NOUN = re.compile(r"(?:vice|áudio|vídeo|video|super|mini|ex|extra|micro|macro|web)\s+(?:e\s+)?[a-zà-ú]+\b|[a-zà-ú]+\s+\d", re.I)
_NEXT = re.compile(r"[a-zà-ú]+\s+([a-zà-ú]{4,})")
# "Ficou em quatro lugar", "no quatro trimestre": the ordinal, with two letters traded
_FOURTH = re.compile(r"\b(?:[oa]|ao|no|do|d[eé]cimo|seu)\s+$", re.I)

# By its shape: "trawlers", "highs", "novels", "positions"
_FOREIGN = re.compile(r"[kwy]|th|tions?$|sh$|ing$|[^\Waeiouáéíóúâêôãõàns]s$")


def _plural_of(noun: str) -> str | None:
    """The plural of a singular noun that today's prose has with both forms, or None."""
    if noun in _NOT_A_NOUN or noun.endswith(("ado", "ada", "ido", "ida")) and noun not in _LIKE_A_PARTICIPLE or noun.endswith(("s", "x", "am", "em", "ou", "iu", "eu", "ar", "er", "ir", "ndo")) and not noun.endswith(("agem", "omem", "vem", "lher", "lugar")) or not oldspelling.is_current(noun):
        return None
    ends = {"ão": ("ões", "ães", "ãos"), "al": ("ais",), "el": ("éis", "eis"), "il": ("is",), "ol": ("óis",), "ul": ("uis",), "m": ("ns",), "r": ("res",), "z": ("zes",)}
    for end, many in ends.items():
        if noun.endswith(end):
            got = [noun[:-len(end)] + one for one in many if oldspelling.is_current(noun[:-len(end)] + one)]
            return got[0] if len(got) == 1 else None
    return noun + "s" if noun[-1] in "aeoáéêóôãú" and oldspelling.is_current(noun + "s") else None


def _clash(many: str, noun: str) -> bool:
    """Whether the two words are of different genders, so that something else is wrong there ("alguns seção"), or nothing is ("muitos desejada")."""
    male, female = many in ("dois", "vários", "muitos", "alguns", "poucos"), many in ("duas", "várias", "muitas", "algumas", "poucas")
    if female and noun.endswith("or") and noun not in ("cor", "flor", "dor"):
        return True
    return male and (noun.endswith(("ção", "são", "dade", "gem", "ície", "écie", "érie", "ariante")) or noun.endswith("a") and not noun.endswith(("ema", "oma", "ama", "ista", "dia", "mapa", "planeta", "poeta", "atleta", "colega"))) \
        or female and noun.endswith("o") and not noun.endswith(("ão", "foto", "moto", "tribo", "libido"))


_FOR_ME = re.compile(r"\b(?:para|pra|de|por|sem|contra|sobre)\s+(?P<at>eu)(?=\s*(?:[.!?;)]|$))", re.I)
# "Já é duas horas", "são uma hora", "são meio-dia"
_IT_IS_TWO = re.compile(r"(?:^|[.,;:!?]\s*|\b(?:já|agora|ainda|quase|que|quando|mas|e|só)\s+)(?P<at>é|era)\s+(?=(?:quase\s+)?(?:duas|três|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|[2-9]|1\d|2[0-3])\s+(?:horas?\b(?!\s+(?:d\w+\s+(?!(?:manhã|tarde|noite|madrugada))\w|a\s+(?:mais|menos)|por|que|no|na|antes|depois))|e\s+(?:meia|pouco|quinze|dez|vinte)\b(?=\s*(?:[.,;!?]|d[ae]\s+(?:manhã|tarde|noite|madrugada)))))", re.I)
_THEY_ARE_ONE = re.compile(r"\b(?P<at>são|eram)\s+(?=(?:quase\s+)?(?:uma\s+hora\s*(?:[.,;!?]|$|d[ae]\s+(?:manhã|tarde|madrugada))|uma\s+e\s+(?:meia|pouco|dez|quinze|vinte)\b|meio-dia\b|meia-noite\b))", re.I)
# "Eles próprio fizeram", "ela próprio"
_THEMSELVES = re.compile(r"\b(?P<who>ela|elas|eles)\s+(?P<at>próprio)\b(?!\s+d)", re.I)
_CAME = re.compile(r"\b(?:se|caso|quando)\s+(?:você|ele|ela|alguém|ninguém|a\s+gente|isso)\s+(?:não\s+)?(?P<at>vim)\b", re.I)

# "Os alunos da turma da manhã, chegaram cedo"; "eu acho, que"
_FINITE = (r"(?:é|são|foi|foram|era|eram|será|serão|está|estão|estava|estavam|tem|têm|tinha|tinham|teve|tiveram|pode|podem|deve|devem|vai|vão|disse|disseram|afirmou|afirma|chegou|chegaram|saiu|saíram|começou|começaram|ficou|ficaram|"
           r"fica|ficam|possui|possuem|representa|representam|mostra|mostram|mostrou|causou|causa|causam|decidiu|decidiram|recebeu|receberam|venceu|venceram|precisa|precisam|continua|continuam|permite|permitem|apresenta|apresentam|ocorre|ocorreu|aconteceu)")
_NP = r"(?:[oa]s?|est[ea]s?|ess[ea]s?|aquel[ea]s?|noss[oa]s?|seus?|suas?|cada|tod[oa]s?\s+[oa]s?)\s+[a-zà-ú-]+(?:\s+[a-zà-ú-]+(?:[ai]d[oa]s?|os?|as?|a[li]s?|es?|is))?(?:\s+(?:d[aeo]s?|em|n[ao]s?)\s+[a-zà-ú-]+){0,2}"
_COMMA_BEFORE_VERB = re.compile(rf"^(?P<who>{_NP})(?P<at>,)\s+(?:(?:não|já|também|ainda|sempre|nunca|só)\s+)?(?P<verb>{_FINITE})\s+(?!(?:que|a|o)\s*,)[a-zà-ú]", re.I)
# "A seguir, foi": the "a" is a preposition; "a certa altura", "a meu ver"
_NOT_A_SUBJECT = re.compile(r"a\s+(?!foto\b|moto\b|tribo\b|libido\b)(?:[a-zà-ú]+(?:o|r|os)|certa|dada|meu|seu|nosso|curto|longo|médio|cada|nível|que|tal|priori|posteriori|algu[a-z]+|est[ea]s?|ess[ea]s?|aquel[ea]s?|noss[oa]s|tod[oa]s?|muit[oa]s)\b|esta\s+(?!foto\b|moto\b|tribo\b|libido\b)[a-zà-ú]+(?<!ã)o\b|(?:cada|todos?|todas?)\s+(?:os?\s+|as?\s+)?(?:vez|dia|ano|semana|mês|noite|dias|anos)\b|ess[ea]s?\s+(?:vez|dia|ano|semana|noite)|(?:o|a)\s+(?:princípio|partir)", re.I)
_COMMA_BEFORE_THAT = re.compile(r"\b(?:eu\s+(?:acho|sei|espero|acredito|creio|penso|quero)|(?:ele|ela|você|presidente|diretora?|professora?|ministr[oa]|autora?)\s+(?:disse|afirmou|acha|informou|falou|declarou|pediu|contou|explicou)|(?:(?<=^)|(?<=[.;:!?] )|(?<=não )|(?<=mas )|(?<=Mas )|(?<=pois )|(?<=que )|(?<=também ))(?:é|foi)\s+(?:importante|necessário|possível|preciso))(?P<at>,)\s+que\s+(?!(?:eu\s+saiba|seja|aliás|tal|bom|pena|ótimo)\b)", re.I)
# "Aos sócios, foi oferecido um jantar" with the preposition left out: what was done does not agree with the words before the comma
_DONE = re.compile(r"\s+(?:(?:não|já|também|ainda|sempre|nunca|só)\s+)?(?:foi|foram|é|são|será|serão|era|eram)\s+[a-zà-ú]+[ai]d(?P<sex>[oa])(?P<many>s?)\b", re.I)


def _agrees(who: str, after: str) -> bool:
    m, first = _DONE.match(after), who.split()[0].lower()
    if not m or first == "cada":
        return True
    return (m["sex"] == "a", bool(m["many"])) == (first.rstrip("s").endswith("a"), first.endswith("s"))


def _stem(sign: str) -> str:
    return max(_WORD.findall(sign), key=len)[:4]


# Which rules each word could start: a sentence of twenty words asks twenty times, however many rules there are
_WORD = re.compile(r"[^\W\d_]+")
_RULES = [(kind, signs, pattern, fix) for kind, pairs in (("near_word", _PAIRS), ("connective", _PHRASES)) for signs, pattern, fix in pairs]
_BY_STEM: dict[str, list[int]] = {}
for _k, (_, _signs, _, _) in enumerate(_RULES):
    for _one in {_stem(sign) for sign in _signs}:
        _BY_STEM.setdefault(_one, []).append(_k)
_OTHERS = frozenset(("haver", "fazer", "eu", "meio", "meia", "hora", "horas", "pouco", "quinze", "dez", "vinte", "próprio", "vim", *_COMES, *_MANY))


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    out, low = [], _flat(text)
    words = set(_WORD.findall(low))
    rules, others = sorted({k for word in words for k in _BY_STEM.get(word[:4], ())}), not words.isdisjoint(_OTHERS)
    if not rules and not others and "," not in low:
        return out

    def seen(pattern: re.Pattern, *signs: str):
        for sign in signs:
            if sign in low:
                return pattern.finditer(text)
        return ()

    def add(kind: str, m: re.Match, message: str, fix: str | None, group: str = "at") -> None:
        if _like_a_name(text, *m.span(group)) or re.search(r"\s[A-ZÀ-Ý]", m[group]):
            return                                              # the title of something
        out.append((kind, *m.span(group), message, fix and _cased(fix, m[group])))

    for kind, signs, pattern, fix in (_RULES[k] for k in rules):
        for m in seen(pattern, *signs):
            group = next(g for g in ("at", "too", "also") if g in m.re.groupindex and m[g])
            word = " ".join(m[group].lower().split())
            right = fix[word] if isinstance(fix, dict) else word.replace(*fix) if isinstance(fix, tuple) else fix
            add(kind, m, f"'{word}' is another word; here it is '{right}'" if kind == "near_word" else f"'{word}' is written '{right}' here", right, group)
    if " haver" in low:
        for m in _MAY_THERE_BE.finditer(text):
            fix = _ALONE[" ".join(m["at"].lower().split())]
            add("haver_modal", m, f"'haver' meaning 'to exist' has no subject, so '{m['at']}' stays in the singular", fix)
    for m in seen(_LAPSE, " fazer "):
        fix = {**_ALONE, "já vão": "já vai"}[" ".join(m["at"].lower().split())]
        add("haver_modal", m, "'fazer' for time gone by has no subject: the verb stays in the singular", fix)
    if not words.isdisjoint(_COMES):
        for m in _COMES_MANY.finditer(text):
            noun, verb = m["noun"].lower(), m["verb"].lower()
            after = text[m.end():]
            if re.match(r"\s+(?:[a-zà-ú]+\s+){0,5}?(?:[a-zà-ú]+(?:arem|erem|irem)|serem|terem|irem)\b", after) or re.match(r"\s+(?:[a-zà-ú]+\s+)?(?:depois|antes|atrás|mais\s+tarde)\b", after) \
                    or re.search(r"\bd?o\s+que\s+(?:(?:já|também|ainda|não|só)\s+)*$", text[:m.start("at")], re.I):
                continue                                        # "basta as pessoas presenciarem"; "só ocorreu dois anos depois"; "o que aconteceu as empresas" (às)
            if not _is_plural(noun) and noun not in _TIME or verb not in _NEEDS_NOBODY or noun in _TIME and verb not in _HAS_A_THING:
                continue
            add("verb_first", m, f"'{m['verb']} {m['many']} {m['noun']}': what follows is plural", _COMES[verb])
    if not words.isdisjoint(_MANY):
        for m in _TWO_ONE.finditer(text):
            noun = m["noun"].lower()
            fix = _plural_of(noun)
            if fix and not _clash(m["many"].lower(), noun) and not _NOT_COUNTED.search(text[:m.start()]) and not _HALF_A_NOUN.match(text, m.start("noun")):
                after = _NEXT.match(text, m.start("noun"))
                if after and _FOREIGN.search(after[1].lower()):
                    continue                                    # "duas visual novels", "cinco pole positions"
                if m["many"].lower() == "quatro" and (_FOURTH.search(text[:m.start()]) or noun == "lugar" and text[:m.start()].lower().endswith("em ")):
                    add("number_noun", m, f"'{m['at']}': the ordinal is 'quarto'", None)
                    continue
                add("number_noun", m, f"'{m['at']}': the noun is plural too", None if noun == "ajuda" else f"{m['many']} {fix}")
    if others:
        for m in seen(_FOR_ME, " eu"):
            add("pronoun_case", m, "after a preposition, with no verb, it is 'mim'", "mim")
        for m in seen(_IT_IS_TWO, " horas", " e meia", " e pouco", " e quinze", " e dez", " e vinte"):
            add("hour_verb", m, "from two o'clock on, the hours are plural", {"é": "são", "era": "eram"}[m["at"].lower()])
        for m in seen(_THEY_ARE_ONE, "uma hora", "uma e ", "meio-dia", "meia-noite"):
            add("hour_verb", m, "one o'clock, noon and midnight are singular", {"são": "é", "eram": "era"}[m["at"].lower()])
        for m in seen(_THEMSELVES, " próprio"):
            add("number_noun", m, f"'{m[0]}': 'próprio' agrees with the person", {"ela": "própria", "elas": "próprias", "eles": "próprios"}[m["who"].lower()])
        for m in seen(_CAME, " vim"):
            add("future_subjunctive", m, "after 'se' or 'quando' the form is 'vier'", "vier")
    if "," in low:
        m = _COMMA_BEFORE_VERB.match(text)
        if m and text.count(",") == 1 and not _NOT_A_SUBJECT.match(m["who"]) and _agrees(m["who"], text[m.end("at"):]) and not re.search(r"\s(?:na\s+verdade|no\s+entanto|então|porém|contudo|portanto|assim|também|agora|hoje|trata\w*|depois|antes|por\s+exemplo)$", m["who"], re.I) and not re.search(rf"\s(?:{_FINITE}|que|esta|[a-zà-ú]+ndo)(?:\s|$)", m["who"], re.I) and not re.match(r"\s*,\s+(?:é|foi|era|será)\s+(?:de|possível|preciso|necessário|importante|provável|claro|evidente|que)\b", text[m.start("at"):], re.I):
            add("subject_comma", m, "no comma between the subject and its verb", "")
        for m in seen(_COMMA_BEFORE_THAT, ", que "):
            if re.search(r"(?:[,—–(-]|\b(?:porque|se|quando|como|o\s+que))\s*$", text[:m.start()], re.I):
                continue                                        # "tem, eu acho, que esperar"; "não é porque você acha, que não é"
            add("subject_comma", m, "no comma between the verb and the 'que' it asks for", "")
    return out
