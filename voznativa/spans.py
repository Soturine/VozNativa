"""Protected-span extraction for PT-BR text.

A span is a piece of content that a rewrite must keep verbatim or with an
equivalent normalized value: numbers, money, dates, times, quantities,
versions, identifiers, URLs, code, paths, quotes and named entities.

Each span carries a normalized ``key`` so that equivalent surface forms
compare equal ("R$ 1.500,00" == "R$1.500,00", "18/10/2026" == "18 de outubro
de 2026", "18h30" == "18:30", "três" == "3"). Keys are what the comparison
layer counts; ``text`` is what reports show.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

from . import numerals
from .text import STOPWORDS, fold

MONTHS = {
    "janeiro": 1, "fevereiro": 2, "marco": 3, "abril": 4, "maio": 5, "junho": 6,
    "julho": 7, "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12,
}
_MONTH_ALT = "janeiro|fevereiro|mar[cç]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro"

NUMBER_WORDS = {
    "zero": 0, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6,
    "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12, "treze": 13,
    "catorze": 14, "quatorze": 14, "quinze": 15, "dezesseis": 16, "dezessete": 17,
    "dezoito": 18, "dezenove": 19, "vinte": 20, "trinta": 30, "quarenta": 40,
    "cinquenta": 50, "sessenta": 60, "setenta": 70, "oitenta": 80, "noventa": 90,
    "cem": 100, "duzentos": 200, "duzentas": 200, "trezentos": 300, "quinhentos": 500,
    "dobro": "x2", "metade": "x0.5", "triplo": "x3",
}
MULTIPLIERS = {"mil": 1000, "milhao": 10**6, "milhoes": 10**6, "bilhao": 10**9, "bilhoes": 10**9,
               "mi": 10**6, "bi": 10**9}
# v0.11: longest first; "mil" is a prefix of "milhões", and a pattern without a word boundary after the
# group read "2 milhões" as 2 mil (see the number key below)
_MULT_ALT = r"milh(?:ão|ões|ao|oes)|bilh(?:ão|ões|ao|oes)|mil|mi|bi"

UNITS = {
    "ms": "ms", "milissegundo": "ms", "milissegundos": "ms",
    "s": "s", "seg": "s", "segundo": "s", "segundos": "s",
    "min": "min", "minuto": "min", "minutos": "min",
    "h": "h", "hora": "h", "horas": "h",
    "dia": "d", "dias": "d", "semana": "wk", "semanas": "wk",
    "mes": "mo", "meses": "mo", "ano": "y", "anos": "y",
    "kb": "kb", "mb": "mb", "gb": "gb", "tb": "tb", "kib": "kib", "mib": "mib", "gib": "gib",
    "km": "km", "m": "m", "cm": "cm", "mm": "mm", "kg": "kg", "g": "g", "mg": "mg",
    "l": "l", "ml": "ml", "°c": "c", "ºc": "c", "graus": "deg",
    # integral round (CP4): names of mass, length, volume and Celsius, like the time units above
    "miligrama": "mg", "miligramas": "mg", "grama": "g", "gramas": "g", "quilograma": "kg", "quilogramas": "kg",
    "quilo": "kg", "quilos": "kg", "quilometro": "km", "quilometros": "km", "metro": "m", "metros": "m",
    "centimetro": "cm", "centimetros": "cm", "milimetro": "mm", "milimetros": "mm", "litro": "l", "litros": "l",
    "mililitro": "ml", "mililitros": "ml", "graus celsius": "c", "grau celsius": "c",
    "req/s": "rps", "rps": "rps", "requisicoes por segundo": "rps", "requisicao por segundo": "rps",
    # v0.39 (C3): "50 m²" passed as "50 km²", and "50 metros quadrados" failed; the name and the symbol are one unit
    "m²": "m2", "m2": "m2", "metro quadrado": "m2", "metros quadrados": "m2", "km²": "km2", "km2": "km2",
    "quilometro quadrado": "km2", "quilometros quadrados": "km2", "cm²": "cm2", "cm2": "cm2", "centimetro quadrado": "cm2",
    "centimetros quadrados": "cm2", "mm²": "mm2", "mm2": "mm2", "m³": "m3", "m3": "m3", "metro cubico": "m3",
    "metros cubicos": "m3", "cm³": "cm3", "cm3": "cm3", "centimetro cubico": "cm3", "centimetros cubicos": "cm3",
    "ha": "ha", "hectare": "ha", "hectares": "ha", "t": "t", "tonelada": "t", "toneladas": "t", "acre": "acre", "acres": "acre",
    "alqueire": "alqueire", "alqueires": "alqueire", "arroba": "arroba", "arrobas": "arroba", "milha": "mi", "milhas": "mi",
    "polegada": "in", "polegadas": "in", "pes": "ft", "volt": "v", "volts": "v", "v": "v", "watt": "w", "watts": "w", "w": "w",
    "kw": "kw", "quilowatt": "kw", "quilowatts": "kw", "caloria": "cal", "calorias": "cal", "cal": "cal", "kcal": "kcal",
    "quilocaloria": "kcal", "quilocalorias": "kcal",
    "x": "x", "vezes": "times", "pontos": "pt", "pp": "pp", "usuarios": "users",
}
_UNIT_ALT = (r"requisi[cç](?:ões|oes|ão|ao) por segundo|milissegundos?|segundos?|minutos?|horas?|"
             r"(?:quil[oô]|cent[ií])?metros? (?:quadrados?|c[uú]bicos?)|hectares?|toneladas?|acres?|alqueires?|arrobas?|milhas?|"
             r"polegadas?|pés|volts?|(?:quilo)?watts?|(?:quilo)?calorias?|[kcm]?m[²³]|[kcm]?m2|c?m3|kcal|cal|kw|ha|"
             r"miligramas?|quilogramas?|gramas?|quilos?|quil[oô]metros?|cent[ií]metros?|mil[ií]metros?|metros?|"
             r"mililitros?|litros?|graus? celsius|"
             r"dias?|semanas?|m[eê]s|meses|anos?|req/s|rps|kib|mib|gib|kb|mb|gb|tb|km|cm|mm|kg|mg|ml|"
             r"[°º]c|graus|ms|seg|min|h|s|m|g|l|t|v|w|x|vezes|pontos|pp")
# v0.39 (C3): what may follow a unit after a bar ("km/h", "mg/kg", "g/cm³"). The unit is still the unit; what it is counted
# by is compared with the words that say the same ("por hora"), in ``compare``.
_PER = (r"(?:h|hora|min|s|seg|dia|semana|sem|m[eê]s|ano|kg|g|mg|ml|dl|l|ha|[kcm]?m[²³]|[kcm]?m2|c?m3|km|cm|m|hab|habitantes?|"
        r"pessoas?)(?!\w)")
_UNIT_ENDS = rf"(?!\w)(?!/(?!\s?{_PER}))"

WEEKDAYS = {"segunda": "mon", "terca": "tue", "quarta": "wed", "quinta": "thu", "sexta": "fri",
            "sabado": "sat", "domingo": "sun"}

RELATIVE_TIME = {
    "hoje": "today", "amanha": "tomorrow", "ontem": "yesterday", "anteontem": "day_before_yesterday",
    "depois de amanha": "day_after_tomorrow", "semana que vem": "next_week",
    "proxima semana": "next_week", "mes que vem": "next_month", "proximo mes": "next_month",
    "ano que vem": "next_year", "proximo ano": "next_year", "fim do mes": "end_of_month",
    "final do mes": "end_of_month", "fim de semana": "weekend", "agora": "now",
    "meio-dia": "time:12:00", "meio dia": "time:12:00", "meia-noite": "time:00:00",
}

# Types whose loss or unsupported addition is a hard failure.
HARD_TYPES = frozenset({
    "code_block", "inline_code", "command", "url", "email", "path", "quote", "date", "time",
    "weekday", "relative_time", "money", "percent", "quantity", "version", "identifier",
    "number", "ordinal", "protected_term",
})


@dataclass
class Span:
    type: str
    text: str
    start: int
    end: int
    key: str
    anchors: tuple = field(default_factory=tuple)

    def as_dict(self) -> dict:
        return {"type": self.type, "text": self.text, "start": self.start, "end": self.end,
                "key": self.key}


def _dec(raw: str) -> str:
    """Parse a PT-BR or EN number to a canonical decimal string.

    "1.500" -> 1500 (dot + three digits is a thousands separator in PT-BR),
    "1.500,25" -> 1500.25, "3,5" -> 3.5, "2.75" -> 2.75.
    """
    s = re.sub(r"\s", "", raw)
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"(?!0)\d{1,3}(?:\.\d{3})+", s):        # v0.39: "0.124" is a decimal
        s = s.replace(".", "")
    try:
        value = Decimal(s).normalize()
    except InvalidOperation:
        return raw
    text = format(value, "f")
    return text.rstrip("0").rstrip(".") if "." in text else text


def _scaled(number: str, multiplier: str | None) -> str:
    base = _dec(number)
    if not multiplier:
        return base
    factor = MULTIPLIERS.get(fold(multiplier))
    try:
        return format((Decimal(base) * factor).normalize(), "f")
    except (InvalidOperation, TypeError):
        return base


# v0.39 (C9): a space also separates thousands ("12 500 metros"), as the metric convention writes them
_NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|[1-9]\d{0,2}(?:[ \u00a0\u2009\u202f]\d{3})+(?!\d)(?:,\d+)?|\d+(?:[.,]\d+)?"

# v0.23 T4 (v0.22 conference, "venceu por 1x0"): numbers glued by "x" (a score, a work schedule, a size) had no span:
# changing one passed, and only spacing them failed. The left side is read as "1 x" always was, so that swapping the
# sides is a change; "por 1 a 0" is the same score. "0x1F" (a letter follows the digits) is not a pair.
_AFTER_X = r"(?:(?<![\w.,])|(?<=\d[xX×]))"
_PAIR_LEFT = re.compile(
    rf"{_AFTER_X}(?:{_NUM})\s?[xX×](?=\s?\d+(?:[.,]\d+)?(?:[xX×]\d|\s?(?:mm|cm|dm|km|m|h)\b|(?!\w)))|"
    rf"(?<=\bpor )\d{{1,2}}(?: a(?= )|\s?[-–])(?=\s?\d{{1,2}}(?![\w.,/]*\d)(?!\s?(?:%|(?:{_UNIT_ALT})\b))(?!\w))|"
    r"(?<![\w.,/-])\d{1,2} a(?= 0(?![\w.,/%]| ?[%°º]))")
# v0.39 (C9): "nos anos 80" names the 1980s, as "nos anos 1980" and "na década de 1980" do
_DECADE = re.compile(r"\b(?:(?:[nd]?os|aos|pelos|d?esses|n?aqueles|daqueles)\s+anos(?:\s+de)?|d[ée]cadas?\s+de)\s+"
                     r"(?P<v>[1-9]0)\b(?!\s*(?:%|por cento|[ºª°])|[.,]\d)", re.I)
_DECADE_IN_A_LIST = re.compile(r"(?:(?<=\b[1-9]0 e )|(?<=\b[1-9]0 a )|(?<=\b[1-9]0 ou )|(?<=\b[1-9]0 aos )|(?<=\b[1-9]0, ))(?P<v>[1-9]0)\b(?!\s*%|[.,]\d)")
# the year that a range or a season cuts short: "2017–18", "1891–2", "1994/95"
_SHORT_YEAR = re.compile(r"(?<![\w.,/-])(?P<y>1[5-9]\d\d|20\d\d)\s?[-–/]\s?(?P<v>\d{1,2})(?![\w/–-]|[.,]\d|\s?%)")
# the days of one date said together: "3 e 4 de agosto de 2015" and "3 de agosto e 4 de agosto de 2015"
_DAY = r"(?:\d{1,2}(?:\.?[ºª°])?|1o)"
_AND_DAY = rf"\s*(?:,|\s(?:e|a|ou|até|até\s+[ao]|e\s+o|ao)(?=\s))\s*(?:dia\s+)?{_DAY}"
_DAY_OF_A_LIST = re.compile(rf"(?<![\w.,/-]){_DAY}(?=(?:{_AND_DAY}){{1,6}}\s+de\s+(?:{_MONTH_ALT})\b)", re.I)
_MONTH_AHEAD = re.compile(rf"(?:{_AND_DAY}){{1,6}}(\s+de\s+(?:{_MONTH_ALT})\b(?:\s+de\s+\d{{4}}\b)?)", re.I)
_YEAR_AHEAD = re.compile(rf"\s*(?:e|a|ou|até|até\s+[ao]|e\s+o|ao)\s+(?:o\s+)?(?:dia\s+)?{_DAY}\s+de\s+(?:{_MONTH_ALT})(\s+de\s+\d{{4}})\b", re.I)


def _decade_said_before(text: str, start: int) -> bool:
    """"nos anos 40 aos 60": the second number is a decade only if the list starts as one."""
    begin = max(0, start - 60)
    return bool(re.search(r"\banos(?:\s+de)?\s+(?:[1-9]0(?:,| e| a| ou| aos)\s+)+$", text[begin:start], re.I))


def _whole_year(first: str, short: str) -> str | None:
    """"18" after "2017" is 2018; only a later year of the same century is read so."""
    year = first[:-len(short)] + short
    return year if int(year) > int(first) else None


def _whole_date(text: str, start: int, end: int) -> str:
    """The date at ``text[start:end]`` with the month and the year that the next date of the same phrase gives it."""
    raw = text[start:end]
    if re.fullmatch(_DAY, raw, re.I):
        raw += _MONTH_AHEAD.match(text, end).group(1)
    if not re.search(r"\d{4}", raw):
        year = _YEAR_AHEAD.match(text, end)
        raw += year.group(1) if year else ""
    return raw

_CLOCK_FULL = re.compile(r"\b(?:(?P<h>\d{1,3})h\s?(?P<m>[0-5]?\d)(?:\s?min(?:utos)?|m)(?:\s?(?P<s>[0-5]?\d)\s?s(?:eg)?)?|"
                         r"(?P<m2>\d{1,3})\s?min\s?(?P<s2>[0-5]?\d)\s?s(?:eg)?|(?P<h3>\d{2,3})h(?P<m3>[0-5]\d))(?!\w)", re.I)

_QUOTE = re.compile(r"“(?:[^”\n]|\n(?![ \t]*\n)){1,300}”|«(?:[^»\n]|\n(?![ \t]*\n)){1,300}»|"
                    r"\"(?:[^\"\n]|\n(?![ \t]*\n)){1,300}\"")
# A quotation of any length inside its paragraph. Marks that open and close say where it ends; straight ones only when
# the paragraph has an even number of them (an inch mark makes it odd), and then ``_QUOTE`` and its limit decide.
_LONG_QUOTE = re.compile(r"“(?:[^”\n]|\n(?![ \t]*\n))+”|«(?:[^»\n]|\n(?![ \t]*\n))+»")
_STRAIGHT_QUOTE = re.compile(r"\"[^\"]+\"")
_PARAGRAPH = re.compile(r"(?:[^\n]|\n(?![ \t]*\n))+")
_BLOCK_QUOTE = re.compile(r"(?m)^[ \t]*>[^\n]*")


_QUOTE_MARK = re.compile(r"[“”«»\"]")
_MARK_CLOSES = re.compile(r"[,;:)!?]|\.(?![\w.])")
# the prose already says who spoke ("..., afirmou o ministro"): a mark still open before it was forgotten
_ATTRIBUTION = re.compile(
    r"[,.!?…–—-]\s*(?:(?:afirm|declar|explic|acrescent|complet|ressalt|destac|coment|enfatiz|observ|avali|lembr|relat|apont|"
    r"inform|salient|sublinh|reiter|reforç|alert|critic|justific|fris|pontu|adiant|argument|pergunt|cont)(?:ou|a|aram|am)|"
    r"diz|dizem|disse|disseram|escreve|escreveu|responde|respondeu|conclui|concluiu|defende|defendeu|garante|garantiu)\b")
_CLOSING = {"“": "”", "«": "»", "\"": "\""}


def _mark_role(text: str, i: int) -> str:
    """Whether a quotation mark opens or closes. Curly and angle ones say it, but one stuck to the word before it and
    followed by punctuation closes whatever its design (“assim“, disse); a straight one is read by its neighbours."""
    before, after = text[i - 1:i] or " ", text[i + 1:i + 2] or " "
    if text[i] in "”»":
        return "close"
    if _MARK_CLOSES.match(text, i + 1):
        return "close"
    if text[i] in "“«":
        return "open"
    if not after.isspace() and (before.isspace() or before in ":([—–" or not before.isalnum() and after.isalnum()):
        return "open"
    return "close" if not before.isspace() and not after.isalnum() else "unclear"


def _without(text: str, start: int, end: int, spans: list[tuple[int, int]]) -> str:
    """``text[start:end]`` with the ``spans`` blanked."""
    out = text[start:end]
    for a, b in spans:
        out = out[:a - start] + " " * (b - a) + out[b - start:]
    return out


def _read_marks(text: str, start: int, end: int) -> tuple[list[tuple[int, int]], bool]:
    """The marks of a paragraph read one by one (v0.27): the outermost pairs, whatever their design, and whether each
    pair has one design and no mark is left over."""
    marks = [(m.start(), _mark_role(text, m.start())) for m in _QUOTE_MARK.finditer(text, start, end)]
    if any(role == "unclear" for _, role in marks):
        return [], True
    pairs, opened, regular = [], [], True
    for n, (i, role) in enumerate(marks):
        if role == "open":
            top = text[opened[-1]] if opened else ""
            starts_line = not text[text.rfind("\n", start, i) + 1 or start:i].strip()
            if text[i] == top == "\"":
                regular = False
                if starts_line:                              # a straight mark that opens a line leaves the last one behind
                    opened.pop()
            if text[i] != top or top == "\"" or not starts_line:
                opened.append(i)                             # else each line opens again («a / «b»), as verse once did
        elif not opened:
            regular = False
        else:
            wanted = _CLOSING[text[opened[-1]]]
            if text[i] == "\"" != wanted and text[i - 1].isdigit() and n + 1 < len(marks) and text[marks[n + 1][0]] == wanted:
                continue                                                   # “uma tela de 24" para a sala”
            regular = regular and text[i] == wanted
            first = opened.pop()
            inside = [p for p in pairs if first < p[0] and text[p[0]] == "\""] if text[first] == text[i] == "\"" else ()
            ends = {b - first for _, b in inside}            # "a "b?", pergunta. c": that says who asked b
            if inside and any(m.start() not in ends for m in _ATTRIBUTION.finditer(_without(text, first, i, inside))):
                continue                                     # "a obra atrasou, disse. O "velho" caiu": one was forgotten
            pairs.append((first, i + 1))
    for i in opened:                                         # “calma em uma “nova onda”: one mark closes both
        inner = next((p for p in pairs if i < p[0] and text[p[0]] == text[i] != "\"" and text[p[1] - 1] == _CLOSING[text[i]]), None)
        if inner and not _ATTRIBUTION.search(text, i, inner[0]):
            pairs.append((i, inner[1]))
    outer = [p for p in pairs if not any(q[0] < p[0] and p[1] < q[1] for q in pairs)]
    return outer, regular and not opened


def quotations(text: str) -> list[tuple[int, int]]:
    """Where the text quotes: between quotation marks, of any length inside a paragraph, or a line that starts with
    ``>`` (v0.25). ``extract`` protects the first kind (v0.26). In a paragraph whose marks do not pair by design
    (“assim", a mark forgotten), each mark is read by what it does (v0.27)."""
    found = [m.span() for m in _BLOCK_QUOTE.finditer(text)]
    for paragraph in _PARAGRAPH.finditer(text):
        start, end = paragraph.span()
        spans, regular = _read_marks(text, start, end)
        if regular:
            straight = _STRAIGHT_QUOTE.finditer(text, start, end) if paragraph.group(0).count('"') % 2 == 0 else ()
            spans = [m.span() for ms in (_LONG_QUOTE.finditer(text, start, end), straight, _QUOTE.finditer(text, start, end))
                     for m in ms]
        for span in spans:
            if not any(a <= span[0] < b for a, b in found):
                found.append(span)
    return sorted(found)


def across_paragraphs(text: str) -> list[tuple[int, int]]:
    """Passages that may be a quotation that runs over paragraphs (v0.29): from a mark that its paragraph leaves open to the
    first one that closes with nothing open after it. A paragraph may open it again with the same mark. A mark somebody
    forgot to close reads the same, so this says where not to fix by itself, not what is a protected value."""
    found, opened = [], None
    for p in _PARAGRAPH.finditer(text):
        paragraph = p.group(0)
        first, inside = p.start() + len(paragraph) - len(paragraph.lstrip()), []
        for m in _QUOTE_MARK.finditer(text, *p.span()):
            i, role = m.start(), _mark_role(text, m.start())
            if role == "open" and not (opened is not None and i == first and text[i] == text[opened]):
                inside.append(i)
            elif role == "close" and inside:
                inside.pop()
            elif role == "close" and opened is not None:
                found.append((opened, i + 1))
                opened = None
        if opened is None and inside:
            opened = inside[0]
    return found


# v0.39 (C9): "na sexta posição", "na segunda rodada", "na Segunda Guerra": the word numbers what follows. Nouns that
# ordinals usually count, and endings no verb has; anything else keeps the reading of the day ("na segunda começa a obra").
_NOT_AN_ORDINAL = (
    r"(?!\s+(?:[^\W\d_]{2,}(?:ção|ssão|dade|ência|ância|tura)|posi[cç][ãa]o|divisão|versão|vez|temporada|escolha|noite|semana|guerra|"
    r"parte|fase|etapa|rodada|série|metade|casa|via|turma|linha|página|fileira|volta|tentativa|colocad[ao]|dinastia|república|"
    r"maior|menor|melhor|pior|mais|menos|principal|cidade|vida|língua|esposa|mulher|filha|irmã|equipe|partida|corrida|prova|"
    r"batalha|onda|leva|fila|classe|categoria|copa|liga|obra|peça|faixa|música|pessoa|potência|base|camada|estrofe|sinfonia|"
    r"vitória|derrota|medalha|visita|viagem|aula|cirurgia|dose|quinzena|década|vaga|força|igreja|carta|ordem|coluna|"
    r"passagem|imagem|mensagem|contagem|chamada|entrada|parada|escala|marcha|causa|pergunta|questão|razão)\b)"
    r"(?<!(?-i:[STQ]egunda)(?=\s+(?-i:[A-ZÀ-Ý])))(?<!(?-i:Terça|Sexta)(?=\s+(?-i:[A-ZÀ-Ý])))"
    r"(?<!(?-i:Quarta|Quinta)(?=\s+(?-i:[A-ZÀ-Ý])))")

PATTERNS: list[tuple[str, re.Pattern]] = [
    ("code_block", re.compile(r"(```|~~~)[^\n]*\n.*?\n\s*\1", re.S)),
    ("inline_code", re.compile(r"`[^`\n]+`")),
    ("command", re.compile(r"(?m)^\s*[$>]\s+\S.*$")),
    ("url", re.compile(r"\bhttps?://[^\s<>\"'`]+[^\s<>\"'`.,;:!?)\]}]")),
    ("email", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    # v0.10.5 (V105-GAP-07): a quote may cross one line break (hard-wrapped text, PDF copies); before, the
    # same quote was a span only after the lines were joined, and unwrapping read as a critical change.
    # A blank line still ends it.
    ("quote", _QUOTE),
    ("date", re.compile(r"\b\d{4}-\d{2}-\d{2}\b")),
    ("date", re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b")),
    ("date", re.compile(
        rf"\b{_DAY}\s+de\s+(?:{_MONTH_ALT})(?:\s+de\s+\d{{4}})?\b", re.I)),
    ("date", _DAY_OF_A_LIST),
    ("date", re.compile(rf"\b(?:{_MONTH_ALT})\s+de\s+\d{{4}}\b", re.I)),
    # v0.39: "em janeiro 1946", with nothing after it that the number could count
    ("date", re.compile(rf"\b(?:{_MONTH_ALT})\s+(?:1[5-9]|20)\d{{2}}(?=\s*(?:[,.;:)\]]|$)|\s+(?:e|a|até|ou|para|quando|por|pel[ao]|"
                        rf"n[ao]|em|o|os|as|foi|com)\b)", re.I)),
    ("date", re.compile(r"\b(?:0?[1-9]|[12]\d|3[01])/(?:0?[1-9]|1[0-2])\b(?!/)")),
    # "2 da tarde" is 14:00, the same time as "14h" (H4: false red when a
    # rewrite switched between the two clock styles).
    ("time", re.compile(r"\b(?:[01]?\d)(?:h|\s+horas?)?\s+da\s+(?:manh[ãa]|tarde|noite|madrugada)\b", re.I)),
    # v0.22 (transcribed speech): "14h30min" is the clock time "14h30"; it had no span at all, so changing or cutting it
    # passed. With hours above 23 or with seconds ("26h15min", "2min10s") it is a duration, compared the same way.
    ("time", _CLOCK_FULL),
    ("time", re.compile(r"\b(?:[01]?\d|2[0-3])(?::[0-5]\d(?:\s?h(?:s|rs?)?)?|h[0-5]\d|h(?:rs?)?)(?![\w:])", re.I)),
    # "N horas" is a clock time only after às/das/pelas; "leva 2 horas" is a duration.
    ("time", re.compile(r"\b(?:[àa]s|das|pelas)\s+(?P<v>(?:[01]?\d|2[0-3])\s+horas)\b", re.I)),
    ("path", re.compile(
        r"(?<![\w/])(?:[A-Za-z]:\\[\w\\.-]+|(?:~|\.{1,2})?/[\w.-]+(?:/[\w.-]+)*|"
        r"[\w-]+(?:/[\w.-]+)+\.\w+|[\w.-]+/[\w.-]+/[\w./-]+|"
        r"[\w-]+\.(?:py|js|mjs|ts|tsx|jsx|md|yml|yaml|json|toml|txt|sh|ps1|cfg|ini|html|css|go|rs|"
        r"java|rb|php|sql|csv|lock|env|xml|ipynb))(?![\w/])")),
    ("money", re.compile(rf"(?:R\$|US\$|U\$|€|£|\$)\s?(?:{_NUM})(?:\s+(?:{_MULT_ALT})\b)?", re.I)),
    ("money", re.compile(rf"\b(?:{_NUM})(?:\s+(?:{_MULT_ALT})\b)?\s+(?:de\s+)?(?:reais|real|d[oó]lares|euros)\b", re.I)),
    ("percent", re.compile(rf"(?<![\w.,])(?:{_NUM})\s?%|\b(?:{_NUM})\s+por\s+cento\b", re.I)),
    # v0.11: "2.000.000" is a PT-BR number with thousands separators, not a version (it never matched "2 milhões")
    ("version", re.compile(r"(?<![\w.])(?!\d{1,3}(?:\.\d{3}){2,}(?![\w.-]))v?\d+(?:\.\d+){2,}(?:-[0-9A-Za-z.]+)?\b|\bv\d+(?:\.\d+)?\b")),
    ("identifier", re.compile(r"\b[A-Z][A-Z0-9]+(?:[-_][A-Z0-9]+)*[-_]\d+[A-Z0-9]*\b")),
    ("identifier", re.compile(r"\b(?:HTTP|RFC|ISO|NBR|ABNT|CVE|PEP|ADR|LGPD|PL|PR|CPU|GPU)\s?-?\d[\d.:/-]*\b")),
    ("identifier", re.compile(r"(?<![\w.])(?:[a-z]+(?:_[a-z0-9]+)+|[a-z]+(?:[A-Z][a-z0-9]+)+)(?:\(\))?(?![\w])")),
    ("identifier", re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")),
    # v0.24: "0x1F" mixes digits and letters, so neither side of the "x" was read. All digits ("0x10") is still a
    # number on each side of the "x", as in a score.
    ("identifier", re.compile(r"(?<![\w.])0[xX](?=[0-9A-Fa-f]*[A-Fa-f])[0-9A-Fa-f]+(?![\w])")),
    # v0.10.5 (fire trial, real text): letters glued to digits name a thing ("L1", "PETR4", "#petr4",
    # "@usuario10"); changing the digit changed the referent and nothing noticed it.
    ("identifier", re.compile(r"(?<![\w.@#])(?:[@#][\w.]*\d\w*|[A-Za-z]{1,20}\d{1,4}[A-Za-z]?)(?![\w])")),
    # v0.13 (science corpus): an author-date citation tells two works of one year apart by a letter ("Prado,
    # 1998a"); year and letter name the work, and a year glued to its letter was not read at all
    ("identifier", re.compile(r"(?<![\w.,])(?:1[5-9]|20)\d{2}[a-h](?![\w])")),
    ("quantity", _PAIR_LEFT),
    ("quantity", re.compile(
        rf"{_AFTER_X}(?:{_NUM})(?:\s+(?:{_MULT_ALT})\b)?(?:\s+de(?=\s))?\s?(?:{_UNIT_ALT}){_UNIT_ENDS}", re.I)),
    # v0.10.5: the old spelling of the ordinal ("a 7a companhia", "o 1o lugar", Gutenberg texts)
    ("ordinal", re.compile(r"\b\d+\.?[ºª°]|\b\d{1,3}(?:a|o|as|os)\b(?=\s)")),
    # v0.15 F4 (fresh science discussions): the mirror of "L1": letters glued after a number name a thing
    # ("imagens 2D e 3D", "4K", "1080p"); "2D" -> "9D" passed with no alert. Placed after quantities and ordinals,
    # which keep their own reading where they overlap (the first pattern wins).
    ("identifier", re.compile(r"(?<![\w.,])\d{1,4}[A-Za-z]{1,3}(?![\w])")),
    ("number", _DECADE),
    ("number", _DECADE_IN_A_LIST),
    ("number", _SHORT_YEAR),
    ("number", re.compile(rf"{_AFTER_X}(?:{_NUM})(?:\s+(?:{_MULT_ALT})\b)?(?![\w])", re.I)),
    ("number", re.compile(r"\b(?:dobro|metade|triplo)\b", re.I)),
    # Multiplier verbs state a value ("a receita triplicou" = x3; ho-007).
    # "dobrar" also means to fold or to turn a corner: it counts as x2 only
    # without an object right after it ("a receita dobrou", "dobrou em 2025"),
    # never in "dobrou a esquina" / "dobrou o papel".
    ("number", re.compile(
        r"\b(?:duplic|triplic|quadruplic)(?:a|ou|aram|am|ar|ará|arão|ando|ado|ada|ados|adas|aria|ariam)\b", re.I)),
    ("number", re.compile(
        r"\bdobr(?:a|ou|aram|am|ará|arão|aria|ariam)\b(?!\s+(?:[ao]s?|um|uma|seu|sua|meu|minha)\b)", re.I)),
    ("weekday", re.compile(r"\b(?:segunda|ter[cç]a|quarta|quinta|sexta)-feira\b|\bs[aá]bado\b|\bdomingo\b", re.I)),
    ("weekday", re.compile(
        r"\b(?:at[eé]|na|nesta|pr[oó]xima|esta|toda|de|pra|para)\s+(?:a\s+)?(?P<v>segunda|ter[cç]a|quarta|quinta|sexta)\b"
        + _NOT_AN_ORDINAL, re.I)),
    # Chat style drops the preposition ("reunião segue quinta às 10h"); a clock
    # time right after the bare day name makes it a weekday, not an ordinal.
    ("weekday", re.compile(
        r"\b(?P<v>segunda|ter[cç]a|quarta|quinta|sexta)(?=,?\s+(?:[àa]s?\s+)?\d{1,2}(?:h|:\d{2}))", re.I)),
    # A bare day name in a temporal slot ("começo segunda no time", "o prazo é
    # sexta.") is a weekday: nothing follows it that it could number, and no
    # article precedes it. Ordinals keep a noun after them ("segunda opção",
    # "terça parte") or an article before ("a segunda é melhor"). Without this,
    # "começo segunda" -> "começo na segunda" was span_added (false red seen in
    # ptbr-bench-v2 bv2-li-02, and the "é sexta" limitation of PLAN_v0.4.0).
    ("weekday", re.compile(
        r"(?<![\w-])(?<!\b[aoAO]\s)(?<!\b[aoAO]s\s)(?<!\bum\s)(?<!\buma\s)(?<!\bd[aoe]\s)(?<!\bn[ao]\s)"
        r"(?P<v>segunda|ter[cç]a|quarta|quinta|sexta)"
        r"(?=\s*(?:[.,;:!?)]|$)|\s+(?:no|na|nos|nas|em|e|ou|que|pela|pelo|cedo|[àa]\s+(?:tarde|noite)|de\s+manh[ãa])\b)",
        re.I)),
    ("relative_time", re.compile(
        r"\b(?:depois de amanh[aã]|anteontem|amanh[aã]|hoje|ontem|semana que vem|pr[oó]xima semana|"
        r"m[eê]s que vem|pr[oó]ximo m[eê]s|ano que vem|pr[oó]ximo ano|(?:fim|final) do m[eê]s|"
        r"meio-dia|meio dia|meia-noite)\b", re.I)),
]

# Number words run after structural spans (code, URLs, quotes, dates, paths)
# and before digit values, so "R$ 1.500" and "mil e quinhentos reais" both win.
_NUMERALS_AT = next(i for i, (kind, _) in enumerate(PATTERNS) if kind == "money")

_ENTITY_RE = re.compile(r"\b[A-ZÀ-Ý][\wÀ-ÿ]*(?:[A-Z][\wÀ-ÿ]*)+\b|\b[A-Z]{2,}[0-9]*\b|\b[A-ZÀ-Ý][a-zà-ÿ]+\b")


def _key(kind: str, raw: str) -> str:
    low = fold(raw)
    if kind in {"code_block", "inline_code", "command", "path", "identifier", "version", "email"}:
        return kind + ":" + re.sub(r"\s+", " ", raw.strip())
    if kind == "url":
        return "url:" + raw.rstrip("/")
    if kind == "quote":
        inner = raw[1:-1].strip("'’‘ ").rstrip(".,;")
        return "quote:" + re.sub(r"\s+", " ", fold(inner)).strip()
    if kind == "date":
        return "date:" + _date_key(raw)
    if kind == "time":
        if low.strip() in RELATIVE_TIME:
            return RELATIVE_TIME[low.strip()]
        full = _CLOCK_FULL.fullmatch(raw.strip())
        if full:
            hour, minute, second = (int(full[a] or full[b] or 0) for a, b in (("h", "h3"), ("m", "m2"), ("s", "s2")))
            minute = minute or int(full["m3"] or 0)
            return f"time:{hour:02d}:{minute:02d}" + (f":{second:02d}" if second else "")
        m = re.match(r"(\d{1,2})\s*(?::|h(?:rs?)?|\s+horas?)?\s*(\d{2})?", low)
        hour, minute = (int(m.group(1)), int(m.group(2) or 0)) if m else (0, 0)
        if re.search(r"\bda noite\b", low) and hour == 12:
            hour = 0
        elif re.search(r"\bda (?:tarde|noite)\b", low) and hour < 12:
            hour += 12
        return f"time:{hour:02d}:{minute:02d}"
    if kind == "money":
        currency = "BRL"
        if re.search(r"us\$|u\$|d[oó]lar|dolar", low) or low.startswith("$"):
            currency = "USD"
        elif "€" in raw or "euro" in low:
            currency = "EUR"
        elif "£" in raw:
            currency = "GBP"
        m = re.search(rf"({_NUM})(?:\s+({_MULT_ALT})\b)?", raw, re.I)
        return f"money:{currency}:{_scaled(m.group(1), m.group(2)) if m else raw}"
    if kind == "percent":
        m = re.search(_NUM, raw)
        return f"percent:{_dec(m.group(0))}"
    if kind == "quantity":
        m = re.match(rf"({_NUM})(?:\s+({_MULT_ALT})\b)?(?:\s+de\s)?\s?(.+)$", raw.strip(), re.I)
        if m:
            value = _scaled(m.group(1), m.group(2))
            unit_raw = "x" if m.group(3).strip() in {"×", "a", "-", "–"} else m.group(3)   # v0.23 T4: "2×2", "por 1 a 0", "por 5-4"
        else:  # number word + unit ("dois anos")
            word, unit_raw = raw.strip().split(None, 1)
            value = str(NUMBER_WORDS.get(fold(word), fold(word)))
        unit = UNITS.get(fold(unit_raw).strip(), fold(unit_raw).strip())
        return _quantity_key(value, unit)
    if kind == "ordinal":
        return "ordinal:" + re.match(r"\d+", raw).group(0)
    if kind == "number":
        for prefix, factor in (("duplic", "x2"), ("dobr", "x2"), ("triplic", "x3"), ("quadruplic", "x4")):
            if low.startswith(prefix):
                return f"number:{factor}"
        if low in NUMBER_WORDS:
            return f"number:{NUMBER_WORDS[low]}"
        m = re.match(rf"({_NUM})(?:\s+({_MULT_ALT})\b)?", raw, re.I)
        return f"number:{_scaled(m.group(1), m.group(2))}"
    if kind == "weekday":
        return "weekday:" + WEEKDAYS.get(low.split("-")[0].replace("ç", "c"), low)
    if kind == "relative_time":
        value = RELATIVE_TIME.get(low, RELATIVE_TIME.get(low.replace("-", " "), low))
        return value if value.startswith("time:") else "relative_time:" + value
    if kind == "entity":
        return "entity:" + low
    return f"{kind}:{low}"


SECONDS = {"ms": Decimal("0.001"), "s": 1, "min": 60, "h": 3600, "d": 86400, "wk": 604800}


def _quantity_key(value: str, unit: str) -> str:
    if unit in SECONDS:
        try:
            seconds = (Decimal(value) * SECONDS[unit]).normalize()
            return f"quantity:{numerals.as_text(seconds)}:s"
        except InvalidOperation:
            pass
    return f"quantity:{value}:{unit}"


class _Occupied:
    """Character ranges already claimed by a span (v0.8, V08-GAP-02).

    Replaces a list scanned in full for every candidate match, which made
    ``extract`` quadratic (18.6 s for 40k words, 2026-11-07). One byte per
    character answers the same question: ``overlaps(start, end)`` is True iff
    some claimed range ``(s, e)`` has ``start < e and end > s``. Claimed ranges
    may overlap each other (``_numeral_spans`` extends a range over "reais" or
    a unit after checking it), which an index of disjoint intervals would get
    wrong; a byte map does not care.

    Two degenerate cases of the old expression are kept exactly, although no
    caller produces them today (every claim and query is a non-empty match):
    an empty query ``(p, p)`` overlapped a single range with ``s < p < e``
    (the byte map cannot tell one range from two adjacent ones, so it is
    answered by the old scan), and an empty claim ``(p, p)`` overlapped any
    query with ``start < p < end``."""

    __slots__ = ("_map", "_ranges", "_points")

    def __init__(self, size: int):
        self._map = bytearray(size)
        self._ranges: list[tuple[int, int]] = []
        self._points: list[int] = []

    def overlaps(self, start: int, end: int) -> bool:
        if start >= end:
            return any(start < e and end > s for s, e in self._ranges)
        return 1 in self._map[start:end] or any(start < p < end for p in self._points)

    def add(self, start: int, end: int) -> None:
        self._ranges.append((start, end))
        if start < end:
            self._map[start:end] = b"\x01" * (end - start)
        else:
            self._points.append(start)


_CURRENCY_AFTER = re.compile(r"\s+(?:de\s+)?(reais|real|d[oó]lares|d[oó]lar|euros|euro)\b", re.I)
_UNIT_AFTER = re.compile(rf"\s+({_UNIT_ALT}){_UNIT_ENDS}", re.I)
# v0.11: "e meio" / "e meia" after a value adds half of its last unit ("2 milhões e meio", "2 horas e meia");
# it used to be left out of the span, so cutting it read as the same value. "meio ambiente" is a noun.
_HALF_AFTER = re.compile(r"\s+e\s+mei[oa]\b(?!\s+ambiente)", re.I)
# integral round: an hour in words is a clock time like its digits ("às oito horas" = "às 8h"): with "horas" only
# after às/das/pelas (else "leva oito horas" is a duration), with "da manhã/tarde/noite" always
_CLOCK_BEFORE = re.compile(r"(?:^|\W)(?:[àa]s|à|das?|pelas?)\s+$", re.I)  # "à uma", "da uma", "pela uma"
# v0.11 debt: a lone "um"/"uma" is an article for ``numerals``; before a unit ("uma hora", "um quilo") or as the hour
# after à/da/pela ("à uma e meia") it is the number one
_ONE = re.compile(rf"\b(?P<one>um|uma)\b(?=\s+(?:{_UNIT_ALT}){_UNIT_ENDS})(?!\s+segundo\s+(?!(?:e|a|ou|de|depois|antes|após|para|por|"
                  rf"que|em|n[ao]|mais|sequer|atrás|apenas|só|até|com|sem|ao)\b)\w)|(?<!\w)(?:à|da|pela)\s+(?P<hour>uma)\b", re.I)
_CLOCK_AFTER = re.compile(r"(?P<h>\s+horas?)?(?P<half>\s+e\s+meia\b)?"
                          r"(?:\s+da\s+(?P<part>manh[ãa]|tarde|noite|madrugada)\b)?", re.I)


def _plus_half(raw: str) -> str:
    """``raw`` with its number increased by one half of its unit: "R$ 2 milhões" -> "R$ 2,5 milhões"."""
    m = re.search(_NUM, raw)
    value = Decimal(_dec(m.group(0))) + Decimal("0.5")
    return raw[:m.start()] + format(value.normalize(), "f").replace(".", ",") + raw[m.end():]


def _numeral_spans(text: str, occupied: _Occupied) -> list[Span]:
    """Number words ("vinte e três", "mil e quinhentos reais", "meia hora")."""
    out = []
    found = numerals.find(text)
    taken = [(s, e) for s, e, _ in found]
    ones = [(m.start(g), m.end(g)) for m in _ONE.finditer(text) for g in ("one", "hour") if m.group(g)]
    found += [(s0, e0, Decimal(1)) for s0, e0 in ones if not any(s <= s0 < e for s, e in taken)]
    for start, end, value in sorted(found):
        if occupied.overlaps(start, end):
            continue
        number = numerals.as_text(value)
        rest = text[end:]
        # "duas e meia" arrives as 2.5: the half is already in the value
        inner_half = value % 1 == Decimal("0.5") and fold(text[start:end]).endswith("meia")
        whole = value == value.to_integral_value() or inner_half
        clock = _CLOCK_AFTER.match(rest) if whole and 0 <= value < 24 else None
        after_preposition = bool(_CLOCK_BEFORE.search(text[max(0, start - 8):start]))
        if clock and (clock.group("part") or ((clock.group("h") or clock.group("half") or inner_half) and after_preposition)):
            hour, part = int(value), fold(clock.group("part") or "")
            hour = 0 if part == "noite" and hour == 12 else hour + 12 if part in {"tarde", "noite"} and hour < 12 else hour
            end += clock.end()
            occupied.add(start, end)
            out.append(Span("time", text[start:end], start, end, f"time:{hour:02d}:{30 if clock.group('half') or inner_half else 0:02d}",
                            _anchors(text, start, end)))
            continue
        currency = _CURRENCY_AFTER.match(rest)
        unit = _UNIT_AFTER.match(rest)
        if currency:
            end += currency.end()
            code = "USD" if "lar" in fold(currency.group(1)) else "EUR" if "euro" in fold(currency.group(1)) else "BRL"
            kind, key = "money", f"money:{code}:{number}"
        elif unit:
            end += unit.end()
            half = _HALF_AFTER.match(text, end)
            if half:  # "duas horas e meia" = 2,5 h
                end = half.end()
                number = numerals.as_text(value + Decimal("0.5"))
            unit_key = UNITS.get(fold(unit.group(1)), fold(unit.group(1)))
            kind, key = "quantity", _quantity_key(number, unit_key)
        elif value == Decimal("0.5"):
            continue  # a bare "meia" is not a number ("meia noite" is handled elsewhere)
        else:
            kind, key = "number", f"number:{number}"
        occupied.add(start, end)
        out.append(Span(kind, text[start:end], start, end, key, _anchors(text, start, end)))
    return out


def _date_key(raw: str) -> str:
    low = fold(raw)
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", low)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})", low)
    if m:
        year = m.group(3)
        year = f"20{year}" if len(year) == 2 else year
        return f"{year}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})", low)
    if m:
        return f"----{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.fullmatch(r"(\d{1,2})(?:\.?[ºª°oa])?\s+de\s+(\w+)(?:\s+de\s+(\d{4}))?", low)
    if m:
        day = int(m.group(1))
        month = MONTHS.get(m.group(2), 0)
        year = m.group(3) or "----"
        return f"{year}-{month:02d}-{day:02d}"
    m = re.fullmatch(r"(\w+)\s+(?:de\s+)?(\d{4})", low)
    if m:
        return f"{m.group(2)}-{MONTHS.get(m.group(1), 0):02d}"
    return low


_SENTENCE_START_RE = re.compile(r"(?:^|[.!?…:]\s+|\n\s*(?:[-*+•]\s+|\d+[.)]\s+|#+\s+)?)$")
# Every character a match of _SENTENCE_START_RE can contain (the ^ branch is empty).
_SENTENCE_START_CHAR = re.compile(r"[\s\d.!?…:\-*+•#)]")


def _sentence_start(text: str, start: int) -> bool:
    """``bool(_SENTENCE_START_RE.search(text[:start]))`` without copying or
    scanning the whole prefix (v0.8, V08-GAP-02).

    A match ends at ``start`` (or before a final newline there) and consists
    only of characters in ``_SENTENCE_START_CHAR``, so it cannot begin before
    the run of such characters that ends at ``start``. Searching from there
    with ``endpos=start`` keeps the semantics of the slice: ``$`` sees
    ``start`` as the end of the string and ``^`` still matches only at 0."""
    low = start
    while low > 0 and _SENTENCE_START_CHAR.match(text, low - 1):
        low -= 1
    if _SENTENCE_START_RE.search(text, low, start) is not None:
        return True
    # v0.10.5 (V105-GAP-15): a provision of a legal text starts its sentence after the paragraph sign or an item
    # marker with no period ("§ 3° Pendendo…", "I - Enquanto…", "a) Quando…"). Only the head of the current line
    # is read, bounded, so the check stays linear.
    line = text.rfind("\n", max(0, start - 24), start) + 1
    if line == 0 and start > 24:
        return False
    return _LEGAL_LEAD_RE.fullmatch(text, line, start) is not None


_LEGAL_LEAD_RE = re.compile(r"[ \t]*(?:§{1,2}[ \t]*\d+[ \t]*[°ºo.]?|[IVXLCDM]{1,6}[ \t]*[-–—]|[a-z]\))[ \t]+")


def _entities(text: str, occupied: _Occupied) -> list[Span]:
    """Named-entity candidates: CamelCase/ALLCAPS tokens anywhere, Capitalized
    tokens only when they are not sentence-initial (PT-BR capitalizes proper
    nouns, not common nouns)."""
    out = []
    for m in _ENTITY_RE.finditer(text):
        start, end = m.span()
        if occupied.overlaps(start, end):
            continue
        token = m.group(0)
        simple_capitalized = token[0].isupper() and token[1:].islower()
        if simple_capitalized:
            if _sentence_start(text, start) or fold(token) in _FOLDED_STOP:
                continue
        out.append(Span("entity", token, start, end, _key("entity", token)))
    return out


_FOLDED_STOP = frozenset(fold(w) for w in STOPWORDS)
_ANCHOR_WORD_RE = re.compile(r"\w+(?:-\w+)*", re.UNICODE)


def _anchors(text: str, start: int, end: int) -> tuple:
    """Nearest content word before and after a span, used to detect values
    that were swapped between entities ("17 casos e 71 erros")."""
    before = [w for w in _ANCHOR_WORD_RE.findall(text[max(0, start - 60):start])
              if fold(w) not in _FOLDED_STOP and not w[0].isdigit()]
    after = [w for w in _ANCHOR_WORD_RE.findall(text[end:end + 60])
             if fold(w) not in _FOLDED_STOP and not w[0].isdigit()]
    out = []
    if before:
        out.append(("prev", fold(before[-1])[:6]))
    if after:
        out.append(("next", fold(after[0])[:6]))
    return tuple(out)


def extract(text: str, include_entities: bool = True, protect: list[str] | tuple = ()) -> list[Span]:
    """``protect``: user terms that must survive verbatim (product names,
    internal acronyms, fixed expressions). They are matched first, by whole
    word and case-insensitively, and count as hard spans."""
    occupied = _Occupied(len(text))
    out: list[Span] = []
    for term in sorted({t.strip() for t in protect if t and t.strip()}, key=len, reverse=True):
        for match in re.finditer(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, re.IGNORECASE):
            start, end = match.span()
            if occupied.overlaps(start, end):
                continue
            occupied.add(start, end)
            out.append(Span("protected_term", match.group(0), start, end, "protected_term:" + fold(term),
                            _anchors(text, start, end)))
    for index, (kind, pattern) in enumerate(PATTERNS):
        if index == _NUMERALS_AT:
            out.extend(_numeral_spans(text, occupied))
        group = "v" if "v" in pattern.groupindex else 0
        # v0.26: a quotation has one definition, whatever its length (``quotations``); a ``>`` line is a "command" here
        found = (match.span(group) for match in pattern.finditer(text)) if kind != "quote" else \
            (q for q in quotations(text) if text[q[0]] in "“«\"")
        for start, end in found:
            raw = text[start:end]
            if kind == "command":
                raw_stripped = raw.strip()
                start += len(raw) - len(raw.lstrip())
                raw = raw_stripped
                end = start + len(raw)
            if start == end or occupied.overlaps(start, end):
                continue
            key_raw = raw
            if kind == "date":
                key_raw = _whole_date(text, start, end)
            elif pattern is _DECADE:
                key_raw = "19" + raw
            elif pattern is _DECADE_IN_A_LIST:
                if not _decade_said_before(text, start):
                    continue
                key_raw = "19" + raw
            elif pattern is _SHORT_YEAR:
                key_raw = _whole_year(re.search(r"(\d{4})\D+$", text[:start][-12:]).group(1), raw)
                if key_raw is None:
                    continue
            half = _HALF_AFTER.match(text, end) if kind in ("number", "money", "quantity") else None
            if half and not occupied.overlaps(end, half.end()) and re.search(_NUM, raw):
                key_raw, end = _plus_half(raw), half.end()
                raw = text[start:end]
            occupied.add(start, end)
            out.append(Span(kind, raw, start, end, _key(kind, key_raw), _anchors(text, start, end)))
    if include_entities:
        out.extend(_entities(text, occupied))
    return sorted(out, key=lambda span: span.start)
