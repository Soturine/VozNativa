"""v0.70: compounds written apart ("segunda feira", "recém nascido", "micro ondas") and hyphens that the agreement of 2009 took out
("auto-estima", "infra-estrutura", "dia-a-dia"). Every one is a suggestion.
"""
from __future__ import annotations

import re

from . import oldspelling
from .slips import _cased, _flat, _word_set

_VOWELS = "aeiouáéíóúâêôãõ"
_PLAIN = str.maketrans("áéíóúâêôãõ", "aeiouaeoao")
# Always with a hyphen, whatever comes after
_ALWAYS = ("pré", "pós", "recém", "ex", "vice")
_PREFIXES = ("anti", "auto", "bi", "co", "contra", "extra", "hidro", "hiper", "infra", "inter", "intra", "macro", "mega", "micro", "mini", "mono", "multi", "neo", "pluri", "poli", "pseudo", "re", "retro", "semi",
             "sobre", "socio", "sub", "super", "supra", "tele", "tri", "ultra")
# "O auto do boi", "super legal", "hora extra paga": words on their own, a prefix only beside the words listed
_FREE = {"auto": "estima|escola|escolas|retrato|retratos|ajuda|suficiente|suficientes|suficiência|biografia|biografias|crítica|avaliação|conhecimento|controle|defesa|determinação|didata|didatas|estrada|estradas|imagem|gestão|sustentável|sustentáveis|"
                 "medicação|proteção|promoção|limpante|adesivo|adesivos|imune|imunes|confiança|afirmação|declarado|declarados|declarada|declaradas|intitulado|intitulada|destruição|denominado|denominada|proclamado|proclamada|regulação|organização|exílio|explicativo|explicativa|explicativos|explicativas",
         "super": "homem|herói|heróis|mercado|mercados|heroína|heroínas|poder|poderes|produção|produções|potência|potências|lotado|lotada|lotados|lotação|população|valorizado|valorizada|faturado|faturada|faturamento|interessante|dotado|dotados|dosagem|vilão|vilões",
         "mini": "saia|saias|série|séries|curso|cursos|game|games|dicionário|jogo|jogos|van|vans|golfe|álbum|biografia|conto|contos|mercado|bar|usina|usinas",
         "extra": "terrestre|terrestres|conjugal|conjugais|curricular|curriculares|oficial|oficiais|escolar|escolares|judicial|judiciais|ordinário|ordinária|ordinários|ordinárias|corpóreo|corpórea|sensorial|sensoriais|campo",
         "micro": "ondas|empresa|empresas|empresário|empresários|organismo|organismos|região|regiões|empreendedor|empreendedores|ônibus|processador|processadores|computador|computadores|biologia|fone|fones|chip|chips|economia|clima|climas|filme|crédito|scópio|controlador|controladores",
         "macro": "economia|econômico|econômica|econômicos|econômicas|região|regiões|scópico", "mega": "evento|eventos|produção|produções|show|shows|operação|sena|empresa",
         "sub": "título|títulos|distrito|distritos|capítulo|capítulos|gênero|gêneros|espécie|espécies|grupo|grupos|solo|marino|marinos|tropical|consciente|categoria|categorias|prefeitura|prefeituras|região|regiões|seção|seções|desenvolvido|desenvolvidos|família|famílias|página|páginas|conjunto|conjuntos|divisão|divisões|utilizado",
         "ultra": "som|passado|passada|passar|leve|leves|violeta|sonografia|direita|maratona|conservador|conservadora|conservadores|nacionalista|nacionalistas|nacionalismo",
         "anti": None, "semi": None, "infra": "estrutura|estruturas|vermelho|vermelha|vermelhos|vermelhas", "multi": None, "hiper": None, "inter": "racial|raciais|estadual|estaduais|municipal|municipais|disciplinar|disciplinares|planetário|estelar|religioso|regional|universitário|governamental",
         "pseudo": None, "neo": None, "bi": "campeão|campeã|campeões|campeonato|lateral|laterais|mestral|mestre|cameral|centenário|articulado", "tri": "campeão|campeã|campeões|campeonato|mestral|mestre|dimensional|dimensionais", "socio": None, "tele": "novela|novelas|jornal|jornais|marketing|visão|conferência", "contra": "ataque|ataques|baixo|baixista|regra|partida|partidas|mão|cheque|filé|indicado|indicação|capa",
         "co": "autor|autora|autores|autoria|fundador|fundadora|fundadores|piloto|produtor|produtora|produtores|produção|produções|responsável|diretor", "poli": "esportivo|esportiva|esportivos", "hidro": "elétrica|elétricas|elétrico|via|vias", "retro": "alimentação|escavadeira|visor|projetor"}
_LATIN = frozenset("machina officio libris vivo situ nihilo ante post cathedra tunc nunc lege jure facto aequo opere iure professo more abrupto parte voto votos works factory dono".split())
_NOT_VICE = frozenset("em no na de do da e o a que foi é era são ou não se com por para ao já como mais das dos versa".split())
# v0.71: "no pré quanto no pós-operatório", "pós tal intervenção"
# v0.93: with these the prefix lost its accent and its hyphen: "predeterminado", "preconcebido"
_ONE_WORD = re.compile(r"^pré-(determin|conceb|estabelec|dispo|exist)", re.I)
_SMALL_WORDS = frozenset("tal tais quanto quando como cada este esta estes estas esse essa esses essas aquele aquela seu sua seus suas uma uns umas nos nas dos aos entre sobre até sem nem mas pois muito muita muitos muitas".split())
_VICE = r"presid|campe|govern|prefeit|diret|reit|almirant|líder|lider|cônsul|consul|rei|rainha|chancel|minist|capit|secret|decan|artilh|campeonat|coorden|chef|president|primeir|treinad"

_APART = re.compile(rf"(?<![\w-])(?P<at>(?P<pre>{'|'.join(sorted({*_ALWAYS, *_FREE}, key=len, reverse=True))})\s(?P<word>[a-zà-ú]{{3,}}))\b(?!-)", re.I)
_BOUND = re.compile(rf"(?<![\w-])(?P<at>(?P<pre>{'|'.join(sorted({*_PREFIXES, 'sócio', 'aero', 'agro', 'eletro', 'foto', 'geo', 'psico', 'radio', 'termo', 'vídeo', 'video', 'bio', 'moto'}, key=len, reverse=True))})-(?P<word>[a-zà-ú]{{3,}}))\b(?!-)", re.I)

# Compounds: what is written apart -> how it is written. After "a primeira e", "quarta feira do livro" is the fourth fair
_SET = [(signs, re.compile(p, re.I), fix) for signs, p, fix in (
    ((" feira",), r"(?<![\w-])(?P<at>(?P<a>segundas?|terças?|quartas?|quintas?|sextas?)\s(?P<b>feiras?))\b(?!\s+(?:d[aeo]s?\s+(?!cinzas|manhã|tarde|noite|carnaval|páscoa)|internacional|nacional|estadual|livre))", None),
    ((" vind",), r"(?<![\w-])(?P<at>(?P<a>bem)\s(?P<b>vind[oa]s?))\b", None),
    ((" vindas",), r"(?<![\w-])(?P<at>(?P<a>boas)\s(?P<b>vindas))\b", None),
    ((" estar",), r"\b(?:o|do|no|ao|seu|pelo|de|meu|nosso|esse|este|um|e|maior|com)\s+(?P<at>(?P<a>bem|mal)\s(?P<b>estar))\b(?!\s+(?:com\s|em\s+casa))", None),
    # v0.72: "gente mal educada", "um mal entendido"; "foi mal entendido" is another thing, somebody who was not understood
    ((" intencionad", " humorad", " educad", " assombrad", " agradecid", " amad", " acostumad"), r"(?<![\w-])(?<!\bbem\se\s)(?P<at>(?P<a>mal)\s(?P<b>(?:intencionad|humorad|educad|assombrad|agradecid|amad|acostumad)[oa]s?))\b(?!\s+(?:por|pel[oa]s?)\b)", None),
    ((" sucedid", " cheiros"), r"(?<![\w-])(?P<at>(?P<a>mal)\s(?P<b>(?:sucedid|cheiros)[oa]s?))\b", "+"),
    ((" entendido",), r"\b(?:uma?|o|do|no|ao|pelo|este|esse|deste|desse|algum|qualquer|seu|os|dos|aos|pelos|uns|alguns|vários|muitos|por|houve|de|esses|estes)\s+(?P<at>(?P<a>mal)\s(?P<b>entendidos?))\b(?!\s+(?:por|pel[oa]s?)\b)", None),
    ((" american",), r"(?<![\w-])(?P<at>(?P<a>norte|sul|latino|centro)\s(?P<b>american[oa]s?))\b", None),
    ((" metrage",), r"(?<![\w-])(?P<at>(?P<a>curtas?|longas?|médias?)\s(?P<b>metrage(?:m|ns)))\b", None),
    ((" ministr",), r"(?<![\w-])(?P<at>(?P<a>primeir[oa]s?)\s(?P<b>ministr[oa]s?))\b(?!\s+(?:d[aeo]s?|a|negr[oa]|mulher|evangélic[oa])\s)(?<!os primeiros ministros)", None),
    ((" chuva", " roupa", " costas"), r"(?<![\w-])(?P<at>(?P<a>guarda)\s(?P<b>chuvas?|roupas?|costas))\b", None),
    ((" retrato", " voz", " vozes", " aviões", " malas", " bandeira"), r"(?<![\w-])(?P<at>(?P<a>porta)\s(?P<b>retratos?|voz|vozes|aviões|malas|bandeiras?))\b", None),
    ((" cabeça",), r"(?<![\w-])(?P<at>(?P<a>quebra)\s(?P<b>cabeças?))\b(?!\s+d)", None),
    ((" prima",), r"(?<![\w-])(?P<at>(?P<a>obras?|matérias?)\s(?P<b>primas?))\b", None),
    ((" falante",), r"(?<![\w-])(?P<at>(?P<a>alto)\s(?P<b>falantes?))\b", None),
    ((" assinado",), r"\b(?:o|um|este|esse|do|no|ao|fazer|deste|desse)\s+(?P<at>(?P<a>abaixo)\s(?P<b>assinados?))\b(?!\s*[,:]|\s+(?:por|pel|na|no|em|declar|vem|requer))", None),
    ((" fé",), r"\b(?:de|a|da|na|sua|em|com|por|pura|agir|e)\s+(?P<at>(?P<a>má|boa)\s(?P<b>fé))\b", None),
    ((" socorro",), r"(?<![\w-])(?P<at>(?P<a>pronto)\s(?P<b>socorros?))\b", None),
    ((" chave",), r"(?<![\w-])(?P<at>(?P<a>palavras?)\s(?P<b>chaves?))\b", None),
    ((" papo", " boca"), r"(?<![\w-])(?P<at>(?P<a>bate)\s(?P<b>papos?|bocas?))\b", None),
    ((" lata",), r"(?<![\w-])(?P<at>(?P<a>vira)\s(?P<b>latas?))\b", None),
    ((" noite", " dia"), r"(?<![\w-])(?P<at>(?P<a>meia)\s(?P<b>noite))\b|\b(?:ao|o|até|às\s+\w+\s+do)\s+(?P<too>(?P<c>meio)\s(?P<d>dia))\b(?!\s+de)", None),
    ((" íris",), r"(?<![\w-])(?P<at>(?P<a>arco)\s(?P<b>íris))\b", None),
    (("ante ontem",), r"(?<![\w-])(?P<at>ante\sontem)\b", "anteontem"),
    (("quedas",), r"(?<![\w-])(?P<at>p[áa]ra[- ]quedas)\b(?!\s+d)", "paraquedas"),
    (("dia-a-dia",), r"(?<![\w-])(?P<at>dia-a-dia)\b", "dia a dia"),
    (("fim-de-semana", "fins-de-semana"), r"(?<![\w-])(?P<at>fi(?:m|ns)-de-semana)\b", "-"),
    (("mão-de-obra",), r"(?<![\w-])(?P<at>mão-de-obra)\b", "-"),
)]
# "Sócio-fundador" is a partner who founded; "socioeconômico" is one word
_OF_SOCIETY = re.compile(r"(?:econ|polít|polit|cultur|hist|ambient|educa|psic|demogr|linguí|técnic|espaci|jur|biol|geogr|emocion|afetiv|profission|relig|comunit)")
_NOT_AFTER_POS = frozenset("idade primeiro segundo terceiro primeira segunda terceira todas todos três dois quatro conceito conceitos".split())
# "Re-formada" is formed again, and "reformada" is another thing; the lottery is "Mega-Sena"
_ANOTHER_THING = re.compile(r"sub-zero|re-(?:form|cri|conhe|lembr|produ|present|solv|cort|ver|cobr|mover|part)|mega-sena|termo-chave|infra-red\b|re-volta\b|co-(?:mandante|missão|incid|aç(?:ão|ões)$)")
PREFIXES = frozenset((*_PREFIXES, "sócio", "aero", "agro", "eletro", "foto", "geo", "psico", "radio", "termo", "vídeo", "video", "bio", "moto"))
_FOREIGN = re.compile(r"[kwy]|th|^s[bcdfgklmnpqtvx]|tions?$|sh$|ing$|ch$|dl|ier$|(?:tune|fair|contest|bots?|covers?|trust|runner|play)$")
# The word list has not "inflamatório"
_OF_MEDICINE = re.compile(r"(?:matóri|alérgic|biótic|séptic|bacterian|virais|viral|térmic|ácid|coagulant|depressiv|oxidant)[oa]?s?$")
_LOOSE = frozenset((*_ALWAYS, *_FREE))
_STARTS = frozenset((*_ALWAYS, *_FREE, *_PREFIXES, "sócio", "aero", "agro", "eletro", "foto", "geo", "psico", "radio", "termo", "vídeo", "video", "bio", "moto",
                     *"segunda segundas terça terças quarta quartas quinta quintas sexta sextas bem mal boas norte sul latino centro curta curtas longa longas média médias primeiro primeira primeiros guarda porta quebra obra obras matéria matérias alto abaixo má boa pronto palavra palavras bate vira meia meio arco ante para pára dia fim fins mão".split()))


def joined(prefix: str, word: str) -> str:
    """How the agreement of 2009 writes a prefix and a word: "micro-ondas", "autorretrato", "anti-herói", "coautor", "infraestrutura"."""
    pre, first, last = prefix.lower(), word[0].lower().translate(_PLAIN), prefix[-1].lower().translate(_PLAIN)
    if pre in _ALWAYS or first == "h" and pre not in ("co", "re") or first == last and pre not in ("co", "re") or pre in ("inter", "hiper", "super") and first == "r" or pre == "sub" and first in "br" or pre in ("mal", "pan", "circum") and first in _VOWELS:
        return f"{prefix}-{word}"
    if first == "h":
        return prefix + word[1:]
    return prefix + word[0] + word if first in "rs" and last in "aeiou" else prefix + word


def find(text: str) -> list[tuple[str, int, int, str, str | None]]:
    """(kind, start, end, message, right form) of each in a sentence."""
    low, have, out = _flat(text), _word_set(text), []
    if _STARTS.isdisjoint(have):
        return out

    def add(kind: str, m: re.Match, fix: str, why: str, group: str = "at") -> None:
        around = re.split(r"[\s,;)]", text[m.end(group):], maxsplit=1)[0]
        if around.startswith("/") and (around.count("/") > 1 or "." in around[:-1]):
            return                                              # "má fé/spam/etc", "semi-presencial/b.learning": ``compare`` reads a path
        if "/" in (text[m.start(group) - 1:m.start(group)], text[m.end(group):m.end(group) + 1]) and re.search(r"/\S*/|(?:^|\s)[~.]*/", text[text.rfind(" ", 0, m.start(group)) + 1:].split(" ")[0]):
            return                                              # "auto-estrada/autostrada/avtocesta", "~/auto-escola": one name after the other, or a path
        if re.search(r"\bprefixo\s+$", text[:m.start(group)]) or m[group].lower() == "pós dia" and re.search(r"\bdia\s+$", text[:m.start(group)]):
            return                                              # v0.71: "o prefixo auto- designa"; "dia pós dia" lacks an "a" ("após")
        before = text[:m.start(group)]
        if m[group][:1].isupper() and re.search(r"[A-ZÀ-Ý][a-zà-ÿ]+\s+$", before) and (text[m.end(group):m.end(group) + 1] == "]" or re.search(r"\b(?i:no|na|do|da|o|a)\s+[A-ZÀ-Ý]\w+\s+$", before)
                                              or re.match(r"\s+(?:d[aeo]s?|em|n[ao]s?|e|para)\s+[A-ZÀ-Ý]", text[m.end(group):])) or before[-1:] == "(" and text[m.end(group):m.end(group) + 1] == ")" and "-" in m[group]:
            return                                              # v0.79: "Atividades Agro-marítimas em Portugal (1975)", "no Sina Micro-blog": a name is copied as it is; "(auto-móvel)" shows the parts of a word
        if re.search(r"\blong[ao]s?\s+(?:e|ou)\s+$", before, re.I) and m[group].lower().endswith("s") and not m[group].lower().startswith("curtas"):
            return                                              # "finalistas em longa e curta metragens"
        if m[group].lower() != fix.lower() and not re.search(r"[\s-][A-ZÀ-Ý]", m[group]):
            out.append((kind, *m.span(group), f"'{m[group]}' is written '{fix}'{why}", _cased(fix, m[group])))

    for m in () if _LOOSE.isdisjoint(have) else _APART.finditer(text):
        pre, word = m["pre"].lower(), m["word"].lower()
        if m["pre"][0].isupper() and re.search(r"[\w,;)]\s+$", text[:m.start()]):
            continue                                            # "a cidade viu Neo alegando que": a name
        if re.search(r"\w\s+:$|\.$", text[:m.start()]) or text.count("`", 0, m.start()) % 2 or word in ("sem", "com", "porque", "quando", "como", "mas", "para", "pois") or pre == "pseudo" and (word in ("dois", "duas", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez") or re.search(r"[aei]ria$", word)):
            continue                                            # "a extensão .ex podem": the end of a file name
        if pre in _ALWAYS:
            if word in _LATIN or word in _SMALL_WORDS or word in _NOT_VICE or word in _NOT_AFTER_POS or not oldspelling.is_current(word) or pre == "vice" and not re.match(_VICE, word) or pre == "recém" and (re.fullmatch(r"(?:es[ts]|aquel)[ea]s?|tod[oa]s?", word) or not re.search(r"(?:[ai]d|t|s)[oa]s?$", word)) or pre == "pós" and re.search(r"\b(?:os|dos|nos|aos|em|vários|uns|de)\s+$", text[:m.start()], re.I):
                continue
        elif _FREE[pre] is None:
            if not (oldspelling.is_current(word) or _OF_MEDICINE.search(word)) or len(word) < 5 or re.search(r"\b(?:o|os|um|uns|do|dos)\s+$", text[:m.start()], re.I) and pre in ("anti", "neo") and not _OF_MEDICINE.search(word):
                continue
        elif not re.fullmatch(_FREE[pre], word) or pre == "contra" and re.search(r"\w\s+$", text[:m.start()]) and not re.search(r"\b(?:o|um|em|no|de|do|seu|os|dos|uns|a|na)\s+$", text[:m.start()], re.I):
            continue
        add("written_apart", m, _ONE_WORD.sub(r"pre\1", joined(pre, word)), "")
    if "-" in low and not PREFIXES.isdisjoint(have):
        for m in _BOUND.finditer(text):
            pre, word = m["pre"].lower().replace("sócio", "socio").replace("vídeo", "video"), m["word"].lower()
            if word in ("critica", "analise") and re.search(r"(?<![\w-])(?:a|à|uma|da|na|sua|essa|esta|pela|de)\s+$", text[max(0, m.start("at") - 8):m.start("at")], re.I):
                word = {"critica": "crítica", "analise": "análise"}[word]        # v0.76: "faz a auto-critica"
            fix = joined(pre, "vírus" if word == "virus" else word)
            if word == "meio" and re.match(r"\s+ambiente", text[m.end("at"):]):
                continue                                        # "anti-meio ambiente": the prefix goes with both words
            if text.count("`", 0, m.start()) % 2 or text[m.start("at") - 1:m.start("at")] in ("@", "/") or text[m.end("at"):m.end("at") + 1] == "@":
                continue                                        # code, an address
            if word in _PREFIXES or word == "meso" or "-" in fix or _FOREIGN.search(word) or pre == "socio" and not _OF_SOCIETY.match(word) or _ANOTHER_THING.match(m["at"].lower()) or m["at"].lower().startswith("auto-falante") or not oldspelling.is_current(word) or word in ("se", "lhe", "nos", "las", "los", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez") or pre in ("video", "foto", "radio", "moto", "sobre", "contra", "re") and not oldspelling.is_current(fix):
                continue
            add("old_hyphen", m, fix, ", with no hyphen since the agreement of 2009")
    for signs, pattern, fix in _SET:
        if not any(sign in low for sign in signs):
            continue
        for m in pattern.finditer(text):
            group = "at" if m["at"] else "too"
            right = m["a"].lower() + m["b"].lower() if fix == "+" else fix or "-".join(m[group].lower().split())
            if re.search(r"\w\s+:$", text[:m.start(group)]):
                continue                                        # "a página :Curta metragem": the name of a page
            if m[group][0].isupper() and re.search(r"[\w,;]\s+$", text[:m.start(group)]) and not re.search(r"feira|ministr", m[group]):
                continue                                        # "no álbum Vira lata na Via Láctea"
            if (a := re.fullmatch(r"(\w+?)(s?)-(feira|metragem|metragens|prima|ministr[oa])(s?)", right)) and bool(a[2]) != bool(a[4] or a[3] == "metragens"):
                right = f"{a[1]}s-{'metragens' if a[3].startswith('metrage') else a[3] + 's'}"      # "longas e curtas metragem"
            old = "-" in m[group]
            add("old_hyphen" if old else "written_apart", m, m[group].lower().replace("-", " ") if fix == "-" else right, ", with no hyphen since the agreement of 2009" if old else "", group)
    return out
