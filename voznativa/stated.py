"""v0.63: a value the source states in another form is not a value somebody made up.

"8 outubro de 2008", "setembro/2024", "23,3/100.000", "Eduardo Campos, 49," and "um total de 1 175 casos" say what the summary says with
"8 de outubro de 2008", "setembro de 2024", "23,3 por 100 mil", "49 anos" and "1.175 casos". `compare` reads a value whole, and called
each of these "not in the source", which fails the text.

``stated`` gives one of these answers:

* ``same``: the source has it, and the words around it came along;
* ``apart``: the source has it, or all of its parts, but not there: "em agosto" in one sentence and "2024" in another, a number that had
  no unit, a number beside other words. Only the reader knows if they were rightly put together;
* ``counted``: "os dois lados". Only the reader knows if they are two;
* ``None``: the source does not have it. Nothing changes: it still fails the text.
"""
from __future__ import annotations

import re
from bisect import bisect_right
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from . import numerals
from .ledger import content_stems
from .text import fold

_MONTHS = {name: n for n, names in enumerate((
    "janeiro january enero janvier jan", "fevereiro february febrero fevrier fev feb", "marco march marzo mars mar", "abril april avril abr apr",
    "maio may mayo mai", "junho june junio juin jun", "julho july julio juillet jul", "agosto august aout ago aug", "setembro september septiembre septembre set sept sep",
    "outubro october octubre octobre out oct", "novembro november noviembre novembre nov", "dezembro december diciembre decembre dez dec"), 1) for name in names.split()}
_FOREIGN = {w: n for n, ws in enumerate((
    "one", "two deux", "three tres trois", "four cuatro quatre", "five cinq", "six seis", "seven siete sept", "eight ocho huit", "nine nueve neuf", "ten diez dix"), 1) for w in ws.split()}
_SCALE = {"mil": 1000, "thousand": 1000, "mille": 1000, **dict.fromkeys("milhao milhoes mi million millions millon millones".split(), 10 ** 6),
          **dict.fromkeys("bilhao bilhoes bi billion billions milliard milliards".split(), 10 ** 9), **dict.fromkeys("trilhao trilhoes tri trillion trillions".split(), 10 ** 12)}
_THOUSANDS = re.compile(r"(?<![\d.,])(\d{1,3})((?:[ \u00a0\u202f]\d{3})+)(?![\d.,]*\d)")
# the unit that comes after a number, read the same way whether it is a symbol or a word
_UNITS = {**dict.fromkeys("h hs hr hrs hora horas hour hours".split(), "hora"), **dict.fromkeys("min mins minuto minutos minute minutes".split(), "minuto"),
          **dict.fromkeys("s seg segundo segundos second seconds".split(), "segundo"), **dict.fromkeys("dia dias day days jour jours".split(), "dia"),
          **dict.fromkeys("semana semanas week weeks".split(), "semana"), **dict.fromkeys("mes meses month months mois".split(), "mes"),
          **dict.fromkeys("ano anos year years yr yrs ans annees".split(), "ano"), **dict.fromkeys("km quilometro quilometros".split(), "km"),
          **dict.fromkeys("m metro metros meter meters".split(), "m"), **dict.fromkeys("cm centimetro centimetros".split(), "cm"), **dict.fromkeys("mm milimetro milimetros".split(), "mm"),
          **dict.fromkeys("kg quilo quilos quilograma quilogramas".split(), "kg"), **dict.fromkeys("g grama gramas".split(), "g"), **dict.fromkeys("mg miligrama miligramas".split(), "mg"),
          **dict.fromkeys("t tonelada toneladas ton tons".split(), "t"), **dict.fromkeys("l litro litros".split(), "l"), **dict.fromkeys("ml mililitro mililitros".split(), "ml"),
          **dict.fromkeys("ha hectare hectares".split(), "ha"), **dict.fromkeys("% por_cento porcento percent".split(), "%"), **dict.fromkeys("oc ac ºc ªc °c graus grau".split(), "grau"),
          **dict.fromkeys("euro euros €".split(), "euro"), **dict.fromkeys("dolar dolares us$ dollars".split(), "dolar"), **dict.fromkeys("real reais r$".split(), "real"), **dict.fromkeys("£ libra libras".split(), "libra")}
_NOT_COUNTED = frozenset("que com para por pelo pela pelos pelas como mas ate desde entre sobre contra sem sob nas nos das dos aos foi foram sao esta estao era eram tem ainda segundo conforme quando ontem hoje and the for with from out has are was were per los las del con por une les des est".split())
_AFTER = re.compile(r"\s*(por cento|[%€£]|[º°ª]\s?[cC]\b|[^\W\d_]+)")
_THE_TWO = re.compile(r"\b(?:[oa]s|[ad]os|[dn]as|nos|pel[oa]s|ess[ea]s|est[ea]s|ambos os|ambas as)\s+$")      # "os dois lados" counts what was just said
_FEW = frozenset("dois duas tres quatro cinco seis".split())
_A_SECOND = re.compile(r"^\s+(?!(?:antes|depois|apos|de|do|da|e|ou|por|para|em|no|na|mais|a|o)\b)[a-z]{4,}")      # "um segundo turno"
_IN_A_WEEK = re.compile(r"(?:feira|s[áa]bado|domingo|segunda|ter[çc]a|quarta|quinta|sexta|ontem|hoje|amanh[ãa])\s\($", re.I)
_ONE_TO = re.compile(r"(?<!\w)(uma?)(?=\s+(?:a|ou)\s+(?:\d|dois|duas|tres|quatro|cinco|seis)\b)")
_THE_DAY = {"antes": r"\b(?:dia anterior|vespera)\b", "depois": r"\bdia seguinte\b"}
# v0.83: "mais de uma centena" is "mais de cem", and "na última década", "nos últimos dez anos"
_SETS = {"centena": (100, ""), "dezena": (10, ""), "duzia": (12, ""), "milhar": (1000, ""), "decada": (10, "ano"), "seculo": (100, "ano"), "bimestre": (2, "mes"),
         "trimestre": (3, "mes"), "semestre": (6, "mes"), "quinzena": (15, "dia"), "bienio": (2, "ano"), "trienio": (3, "ano"), "quinquenio": (5, "ano")}
_SET = re.compile(rf"(?<!\w)({'|'.join(_SETS)})(s|es)?(?!\w)")
# v0.83: the date at the top of a news item gives the month of "no dia 10 passado" and of "nesta quarta-feira (16)"
_DATELINE = re.compile(r"(?:[^\n\d]{1,40}[•|–—-]\s*)?(\d{1,2})[oº°]?\s+de\s+([^\W\d_]+)\s+de\s+(\d{4})\.?")
KINDS = frozenset({"number", "quantity", "money", "percent", "ordinal", "date", "time", "weekday", "relative_time", "identifier", "path"})


def _number(raw: str) -> list[Decimal]:
    """What a figure may be worth: "2.400" is two thousand here and may be two point four in a foreign passage."""
    readings = [raw.replace(".", "").replace(",", ".")] if "," in raw or re.fullmatch(r"\d{1,3}(?:\.\d{3})+", raw) else [raw]
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", raw):
        readings.append(raw.replace(",", ""))
    out = []
    for reading in readings:
        try:
            out.append(Decimal(reading).normalize())
        except InvalidOperation:
            pass
    return out


class _Value:
    """A number as it stands in a text: the figure, what it may be worth ("2 mil" is 2,000), the unit beside it ("" when there is none)
    and where it is."""
    __slots__ = ("figure", "worth", "unit", "start", "end")

    def __init__(self, figure, worth, unit, start, end):
        self.figure, self.worth, self.unit, self.start, self.end = figure, worth, unit, start, end


def dateline(text: str) -> tuple[int, int, int] | None:
    """Day, month and year of the line with only a place and a date among the first four of the text."""
    top = (line.strip(" *_#") for line in [line for line in text[:1200].split("\n") if line.strip()][:4])
    return next(((int(m[1]), _MONTHS[fold(m[2])], int(m[3])) for line in top if (m := _DATELINE.fullmatch(line)) and fold(m[2]) in _MONTHS), None)


class Values:
    """Every number and month of a text, read loosely: glued to a letter, split by a space, in figures or in words."""

    def __init__(self, text: str):
        self.text, self.plain = text, re.sub(r"\s+", " ", fold(text))
        flat = _THOUSANDS.sub(lambda m: m[1] + re.sub(r"\D", "\u2060", m[2]), text)       # "1 175": one number, and no offset moves
        self.numbers = []
        for m in re.finditer(r"\d[\d\u2060]*(?:[.,]\d+)*", flat):
            if worth := _number(m[0].replace("\u2060", "")):
                self.numbers.append(self._read(flat, m.start(), m.end(), worth))
            else:                                               # "07.05.2020"
                self.numbers += [self._read(flat, m.start() + part.start(), m.start() + part.end(), _number(part[0])) for part in re.finditer(r"\d+", m[0])]
        self.numbers += [self._read(flat, a, b, [Decimal(v).normalize()]) for a, b, v in numerals.find(text) if not text[a:b].isdigit()]
        self.numbers += [self._read(flat, m.start(), m.end(), [Decimal(_FOREIGN[m[0].lower()])]) for m in re.finditer(r"(?<!\w)[a-z]{3,6}(?!\w)", text, re.I) if m[0].lower() in _FOREIGN]
        self.numbers += [_Value(Decimal(1), [Decimal(1)], "", m.start(), m.end()) for m in _ONE_TO.finditer(fold(text)) if len(fold(text)) == len(text)]
        self.months = [(_MONTHS[fold(m[0])], m.start(), m.end()) for m in re.finditer(r"(?<![^\W\d_])[^\W\d_]{3,10}(?![^\W\d_])", text) if fold(m[0]) in _MONTHS]
        self.sets = []
        flat = fold(text)
        for m in _SET.finditer(flat) if len(flat) == len(text) else ():
            how_many = next((v.worth[0] for v in self.numbers if 0 <= m.start() - v.end <= 1), None if m[2] else 1)
            if how_many:
                size, unit = _SETS[m[1]]
                self.sets.append(_Value(how_many * size, [Decimal(how_many * size).normalize()], unit, m.start(), m.end()))
        self.dateline = dateline(text)
        self.breaks = [0, *(m.end() for m in re.finditer(r"[.!?](?=\s+[A-ZÀ-Ý“\"(—-])|\n", text))]

    @staticmethod
    def _read(text: str, start: int, end: int, worth: list[Decimal]) -> _Value:
        unit, figure, first = "", worth[0], end
        after = _AFTER.match(text, end)
        if after and (scale := _SCALE.get(fold(after[1]))) and "\n" not in after[0]:
            worth = [w * scale for w in worth]
            end = after.end()
            after = _AFTER.match(text, end)
        if after and "\n" not in after[0]:
            word = fold(after[1]).replace(" ", "_")
            unit = _UNITS.get(word) or _UNITS.get(word.rstrip("."), "")
            if word == "segundo" and figure != 1:
                unit = ""                                       # "desde 1950 segundo o Cemaden"
            elif not unit and word not in _NOT_COUNTED and re.search(r"[²³]$|^(?![A-Z]?[a-z]*$)[A-Za-z]{1,3}[a-z]?$", after[1]):
                unit = after[1]                                 # "512 MB" is not "512 GB", nor "50 m²" "50 km²"
            elif not unit and word not in _NOT_COUNTED and (stems := content_stems(after[1])):
                unit = "?" + stems[0]                           # "12 pessoas" is not "12 dias"
        if not unit or unit[0] == "?":
            if re.fullmatch(r"(?:1[5-9]|20)\d\d", text[start:first]):
                unit = "year"
            elif first - start > 2:
                pass
            elif text[start - 1:start] == "/" or _IN_A_WEEK.search(text[max(0, start - 16):start]) and text[first:first + 1] == ")" or text[first:first + 1] == "/" or after and fold(after[1]) == "de" and re.match(r"\s*([^\W\d_]+)", text[after.end():]) and fold(
                    re.match(r"\s*([^\W\d_]+)", text[after.end():])[1]) in _MONTHS or after and fold(after[1]) in _MONTHS:
                unit = "day"
        if not unit and (before := re.search(r"(R\$|US\$|€|£)\s?$", text[max(0, start - 5):start])):
            unit = _UNITS[fold(before[1])]
        return _Value(figure, worth, unit, start, first)

    def beside(self, start: int, end: int) -> set[str]:
        """The content words and the other numbers within four words of a value, in its sentence."""
        before = re.split(r"[.!?;]\s|\n", self.text[max(0, start - 200):start])[-1].split()[-4:]
        after = re.split(r"[.!?;](?:\s|$)|\n", self.text[end:end + 200])[0].split()[:5]
        near = " ".join(before + after)
        return set(content_stems(near)) | set(re.findall(r"\d[\d.,]*\d", near))

    def times(self, raw: str) -> int:
        """How often the text has the number of ``raw``."""
        asked = Values(raw).numbers
        return sum(asked[0].worth[0] in v.worth for v in self.numbers) if asked else 0

    def around(self, at: int) -> set[str]:
        """The content words of the sentence, with those of the ones beside it."""
        n = bisect_right(self.breaks, at) - 1
        begin, end = self.breaks[n], self.breaks[n + 1] if n + 1 < len(self.breaks) else len(self.text)
        return set(content_stems(self.text[max(begin, at - 400):min(end, at + 400)]))


def _calendar(raw: str) -> tuple[int | None, int | None, int | None] | None:
    """Day, month and year of a date as `compare` reads one."""
    low = fold(raw)
    if m := re.fullmatch(r"(?:(\d{1,2})[oºª°]?\s+de\s+)?([a-z]+)(?:\s+de\s+(\d{4}))?", low):
        return (int(m[1]) if m[1] else None, _MONTHS.get(m[2]), int(m[3]) if m[3] else None) if m[2] in _MONTHS else None
    if m := re.fullmatch(r"(\d{1,2})[oºª°]?[/.-](\d{1,2})(?:[/.-](\d{4}|\d{2}))?", low):
        year = int(m[3]) if m[3] else None
        return int(m[1]), int(m[2]), 2000 + year if year is not None and year < 100 else year
    return None


def _of_the_dateline(source: Values, day: int, month: int, year: int | None) -> bool:
    """"10 de fevereiro", for "no dia 10 passado" in a piece of 16 de fevereiro; "31 de agosto", for "quarta-feira (31)" in one of 1 de setembro."""
    on, its_month, its_year = source.dateline
    if day > on:                                                # the month before, or a day still to come
        before = (12, its_year - 1) if its_month == 1 else (its_month - 1, its_year)
        if (month, year or before[1]) not in (before, (its_month, its_year)):
            return False
    elif (month, year or its_year) != (its_month, its_year):
        return False
    return bool(re.search(rf"\(\s*(?:dia )?0?{day}\s*\)|\bdia 0?{day}(?![\d/,.]\d|\d| de [a-z])", source.plain)) or day == on - 1 and "ontem" in source.plain


_WEEK = ("segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo")
_FROM_TODAY = {"anteontem": -2, "ontem": -1, "hoje": 0, "amanha": 1}


def _weekday_of_the_dateline(source: Values, low: str) -> bool:
    """v0.83: "quinta-feira (18)", for "ontem (18)" in a piece of 19 de agosto de 2005; "hoje", for "nesta quarta-feira (15/09)" in one of that day."""
    try:
        top = date(source.dateline[2], source.dateline[1], source.dateline[0])
    except ValueError:
        return False
    told = {top + timedelta(days=n) for word, n in _FROM_TODAY.items() if re.search(rf"\b{word}\b", source.plain)}
    for m in re.finditer(r"\(\s*(?:dia )?(\d{1,2})\s*\)|\bdia (\d{1,2})(?![\d/,.]\d|\d| de [a-z])", source.plain):
        near = [d for n in range(-31, 8) if (d := top + timedelta(days=n)).day == int(m[1] or m[2])]
        told |= {min(near, key=lambda d: abs((d - top).days))} if near else set()
    name = low.split("-")[0].split()[0]
    if name in _WEEK:
        return any(_WEEK[d.weekday()] == name for d in told)
    day = _FROM_TODAY.get(name)
    return day is not None and bool(re.search(rf"\b{_WEEK[(top + timedelta(days=day)).weekday()]}\b", source.plain))


def _the_day_itself(told: Values, there: Values, low: str) -> bool:
    """"6 de dezembro de 2024" says the "hoje" of a piece of that day, and "1º de setembro" its "nesta quinta-feira"."""
    try:
        top = date(there.dateline[2], there.dateline[1], there.dateline[0])
    except ValueError:
        return False
    name = low.split("-")[0].split()[0]
    days = [_FROM_TODAY[name]] if name in _FROM_TODAY else [n for n in range(-6, 1) if _WEEK[(top + timedelta(days=n)).weekday()] == name] if name in _WEEK else []
    return any((how := _date(told, (top + timedelta(days=n)).strftime("%d/%m/%Y"))) and how[0] == "same" for n in days)


def _date(source: Values, raw: str, *_) -> tuple[str, int] | None:
    parts = _calendar(raw)
    if not parts:
        return None
    day, month, year = parts
    whole = lambda value, limit: [(v.start, v.end) for v in source.numbers if v.figure == value and v.end - v.start <= limit and source.text[v.start:v.end].isdigit()]
    days = whole(day, 2) if day else None
    years = whole(year, 4) if year else None
    months = [(a, b) for m, a, b in source.months if m == month] + [
        (m.start(1), m.end(1)) for m in re.finditer(r"(?<!\d)\d{1,2}[ºo°]?[/.-](\d{1,2})[/.-](?:\d{4}|\d{2})(?!\d)", source.text) if int(m[1]) == month]
    if source.dateline and day and _of_the_dateline(source, day, month, year):
        return "apart", 0
    if not months or days == [] or years == []:
        return None
    near = [(a, b) for a, b in months if days is None or any(0 <= a - y <= 6 or 0 <= x - b <= 3 for x, y in days)]
    if not near:
        return None                                             # a day of one sentence with the month of another says nothing
    far = 12 if days else 4
    for a, b in near:                                           # "7 de outubro, 2012", "June 6th, 2011", "setembro/2024"
        if years is None or any(0 <= x - b <= far for x, y in years):
            return "same", a
    return "apart", near[0][0]


_CLOCK = re.compile(r"(?<![\d:.,])(\d{1,2})\s?(?:hs?|:|horas?(?:\s+e)?)\s?(\d{2})?(?!\d)", re.I)


def _clock(source: Values, raw: str, candidate: Values, at: int) -> tuple[str, int] | None:
    """"8:30h", "8h30" and "8hs30min" are one hour of the day."""
    if not (m := re.fullmatch(_CLOCK.pattern + r"(?:\s?min(?:utos)?|\s?hs?)?", raw, re.I)):
        return None if re.search(r"\d", raw) else _amount(source, raw, candidate, at)
    asked = int(m[1]), int(m[2] or 0)
    return next((("same", t.start()) for t in _CLOCK.finditer(source.text) if not re.match(r"\s?(?:min\w*)?\s?\d+\s?s", source.text[t.end():]) and (int(t[1]), int(t[2] or 0)) == asked), None)


def _rounded(source: Values, candidate: Values, one: _Value, at: int) -> int | None:
    """"31 mil" for 31.199: the same number, cut or rounded to its thousands."""
    if one.worth[-1] == one.figure or not one.figure:
        return None
    asked, step = one.worth[-1], one.worth[-1] / one.figure / 10 ** max(0, -one.figure.as_tuple().exponent)
    words = candidate.around(at)
    return next((v.start for v in source.numbers if v.worth[-1] != asked and -step / 2 <= v.worth[-1] - asked < step and v.unit != "year"
                 and (v.unit[:1] in ("", "?") or v.unit == one.unit) and len(words & source.around(v.start)) >= 2), None)


def _amount(source: Values, raw: str, candidate: Values, at: int) -> tuple[str, int] | None:
    asked = [v for v in candidate.numbers if at <= v.start < at + len(raw)] or Values(raw).numbers      # with the unit it has where it stands
    if len(asked) != 1 or re.search(r"\bmei[oa]\b", raw, re.I) or re.search(r"\d\s?[x×]$", candidate.text[max(0, at - 5):at] + raw) or re.search(
            r"\d\s?[x×]\s?$", candidate.text[max(0, at - 5):at]):
        return None                                             # "duas horas e meia", either side of "1x0"
    one = asked[0]
    worth, measured = one.worth[0], one.unit[:1] not in ("", "?")      # the text is Portuguese: "50,995" is no fifty thousand
    apart, other = None, False
    for there in source.numbers + source.sets:
        if worth not in there.worth:
            continue
        its_measured = there.unit[:1] not in ("", "?")
        if measured and its_measured and there.unit != one.unit:
            other = True                                        # "18 anos" and "18 meses"
        if one.unit == there.unit or not (one.unit or there.unit) or not measured and not its_measured:
            return "same", there.start
        if apart is None and (not there.unit or not one.unit):  # "49" for "49 anos", or the reverse
            apart = there.start
    if other or apart is None:
        apart = _rounded(source, candidate, one, at)
    return None if apart is None else ("apart", apart)


def stated(source: Values, candidate: Values, kind: str, raw: str, starts: list[int]) -> str | None:
    """Does ``source`` state the value ``raw`` that ``candidate`` has at ``starts``?"""
    if kind not in KINDS:
        return None
    low = re.sub(r"\s+", " ", fold(raw))
    before, after = [fold(candidate.text[max(0, at - 12):at]) for at in starts], [fold(candidate.text[at + len(raw):at + len(raw) + 14]) for at in starts]
    if starts and all(low == "zero" and b.endswith("do ") or low == "19" and b.endswith("covid-") or low == "um segundo" and _A_SECOND.match(a)
                      or low == "um dia" and not re.match(r"\s+(?:antes|depois|apos|e|de|inteiro|so|apenas)\b", a) for b, a in zip(before, after)):
        return "same"                                           # "criar os meios do zero", "se um dia vai passar", "um segundo turno"
    if starts and low in _FEW and all(map(_THE_TWO.search, before)):
        return "counted"                                        # nobody but the reader counts them
    if low == "um dia" and all((m := re.match(r"\s+(antes|depois)\b", a)) and re.search(_THE_DAY[m[1]], source.plain) for a in after):
        return "same"
    literal = [m.start() for m in re.finditer(rf"(?<![\w.,]){re.escape(low)}(?!\w|[.,]\d)", source.plain)]
    if kind in ("weekday", "relative_time", "path", "identifier"):
        if literal:
            return "same"
        if kind in ("weekday", "relative_time") and source.dateline and _weekday_of_the_dateline(source, low):
            return "apart"
        if kind in ("weekday", "relative_time") and candidate.dateline and not source.dateline and _the_day_itself(source, candidate, low):
            return "same"
        if kind != "identifier" or not (m := re.fullmatch(r"(?:pl|pec|plp|mp|pls|plc)\s?(\d[\d./-]*)", low)):
            return "same" if kind == "path" and (when := _date(source, raw)) and when[0] == "same" else None
        return "same" if re.search(rf"(?<![\w./]){re.escape(m[1])}(?![\w/])", source.plain) else None      # "PL 370/21" for "o Projeto de Lei 370/21"
    answer = {"date": _date, "time": _clock}.get(kind, _amount)(source, raw, candidate, starts[0] if starts else 0)
    if not answer:
        return None
    how, _ = answer
    if how == "same" and kind not in ("date", "time") and starts:      # the same number may count another thing
        worth = [v for v in candidate.numbers if starts[0] <= v.start < starts[0] + len(raw)][:1] or Values(raw).numbers
        places = [v for v in source.numbers + source.sets if worth[0].worth[0] in v.worth]
        for at in starts:
            here = candidate.beside(at, at + len(raw))
            if any(here & source.beside(v.start, v.end) for v in places):
                continue
            here = candidate.around(at)
            if not any(len(here & source.around(v.start)) >= 2 for v in places):
                return None
            how = "apart"
    return how
