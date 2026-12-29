"""Text primitives shared by every VozNativa component.

Everything here is deterministic and stdlib-only so the semantic layer runs in
any agent sandbox without installing packages.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

import yaml

# v0.70: the same safe reader, written in C where PyYAML brings it: ten times faster on the tables every command reads
YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

WORD_RE = re.compile(r"\w+(?:[-'’]\w+)*", re.UNICODE)

# Abbreviations that end with a period but rarely end a sentence.
ABBREVIATIONS = frozenset({
    "dr", "dra", "drs", "sr", "sra", "srta", "srs", "prof", "profa", "eng", "adv",
    "jr", "sto", "sta", "av", "r", "art", "arts", "inc", "cap", "fig", "tab", "vol",
    "pág", "pag", "pp", "p", "ex", "obs", "aprox", "máx", "max", "mín", "min", "nº",
    "n", "no", "ltda", "cia", "vs", "séc", "sec", "ed", "op", "cit", "tel", "cel",
})

STOPWORDS = frozenset({
    "a", "à", "às", "ao", "aos", "as", "o", "os", "um", "uma", "uns", "umas", "de", "da",
    "das", "do", "dos", "em", "na", "nas", "no", "nos", "num", "numa", "por", "pela",
    "pelas", "pelo", "pelos", "para", "pra", "pro", "com", "e", "ou", "que", "se", "é",
    "ser", "foi", "são", "era", "está", "estão", "estar", "ter", "tem", "têm", "isso",
    "isto", "esse", "essa", "este", "esta", "aquele", "aquela", "eu", "tu", "ele", "ela",
    "nós", "vocês", "eles", "elas", "você", "lhe", "me", "te", "nos", "vos", "seu", "sua",
    "seus", "suas", "meu", "minha", "nosso", "nossa", "já", "também", "mas", "como",
    "mais", "muito", "bem", "lá", "aqui", "então", "quando", "onde", "qual", "quais",
    "há", "vai", "vão", "ainda", "sobre", "entre", "até", "sem", "após", "depois", "antes",
    # auxiliaries: grammatical, not content ("sai" -> "será publicado" adds no claim)
    "será", "serão", "seria", "seriam", "sendo", "sido", "foram", "fosse", "fossem", "estava",
    "estavam", "estará", "estarão", "esteve", "estiveram", "tinha", "tinham", "teve", "tiveram",
    "terá", "terão", "haverá", "havia", "houve", "vamos", "vou", "iria", "iriam",
})


_SPACE_SEPARATORS = re.compile(r"[   -   　]")
_ZERO_WIDTH = re.compile(r"[​‌‍⁠﻿]")


def canonical(text: str) -> str:
    """The form every analysis runs on: NFC, Unicode spaces as plain spaces,
    zero-width characters removed. Decomposed accents (NFD, common in text
    pasted from macOS) split "não" into "na" + "o" and the negation vanished;
    a no-break space hid "fim do mês" from the time spans (CP7 metamorphic
    tests). Only analysis copies are canonical: the user's text is returned
    as given."""
    return _ZERO_WIDTH.sub("", _SPACE_SEPARATORS.sub(" ", unicodedata.normalize("NFC", text)))


def fold(text: str) -> str:
    """Lower-case and strip diacritics ("Não" -> "nao") for robust matching."""
    if text.isascii():
        return text.lower()
    return _fold_word(text) if len(text) < 40 else _folded(text)


@lru_cache(maxsize=1 << 15)
def _fold_word(text: str) -> str:
    return _folded(text)


def _folded(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def normalize_surface(text: str) -> str:
    """Normalize differences that change neither meaning nor rendering: quote
    glyphs, NBSP, CRLF, runs of spaces inside a line, trailing spaces and
    repeated blank lines.

    Line breaks are kept: collapsing them would merge paragraphs and turn a
    Markdown list into one line, which is a real change.
    """
    text = unicodedata.normalize("NFC", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace(" ", " ").replace(" ", " ")
    text = re.sub(r"[“”«»„]", '"', text)
    text = re.sub(r"[‘’‚]", "'", text)
    lines = [re.sub(r"[ \t]+", " ", line).rstrip() for line in text.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


# The letters that a search without case takes for another one, beyond capital and small: the pairs of CPython's
# ``re._casefix._EXTRA_CASES``, each led to one of its class, and İ, whose ``lower()`` has two characters. Until v0.84 one of
# them anywhere in the text ("µ", a Greek letter in a thesis) sent every name to a scan of the whole text: minutes in a book.
_SAME_LETTER = str.maketrans("ıſµ\u1fd3\u1fe3ϐϵϑ\u1fbeϰϖϱςϕ\u1c80\u1c81\u1c82\u1c83\u1c84\u1c85\u1c86\u1c87\u1c88ẛ\ufb06",
                             "isμ\u0390\u03b0βεθικπρσφвдосттъѣ\ua64bṡ\ufb05")
_NO_KEY = "\u0345"                                  # matches "ι" without being a letter: the scan answers for it


def _letters_key(text: str) -> str:
    """``text`` with one form for each letter: two texts match without case exactly when their keys are equal."""
    return text.replace("İ", "i").lower().translate(_SAME_LETTER)


@lru_cache(maxsize=8)
def _key_and_words(text: str) -> tuple[str, frozenset[str]]:
    key = _letters_key(text)
    return key, frozenset(re.findall(r"\w+", key))


def contains_word(text: str, phrase: str) -> bool:
    """Whole-word, case-insensitive containment ("Ana" is not in "banana")."""
    if not phrase:
        return False
    if _NO_KEY not in phrase and _NO_KEY not in text:           # a look at the words of the text, not a search for each name
        wanted, (key, found) = _letters_key(phrase), _key_and_words(text)
        if re.fullmatch(r"\w+", phrase):
            return wanted in found
        if wanted not in key:
            return False                                        # most phrases looked for are not there at all
    return re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text, re.IGNORECASE) is not None


def words(text: str) -> list[str]:
    return WORD_RE.findall(text)


_SUFFIXES = ("amente", "mente", "ções", "coes", "ção", "cao", "ando", "endo", "indo", "ados", "idos",
             "adas", "idas", "ado", "ido", "ada", "ida", "ar", "er", "ir", "s")


@lru_cache(maxsize=1 << 16)
def stem(token: str) -> str:
    """Crude stem used only for overlap estimates, never for meaning: strip one
    common inflectional/derivational suffix, then keep a 5-letter prefix
    ("validação"/"validar" -> "valid", "causar"/"causa" -> "causa")."""
    folded = fold(token)
    for suffix in _SUFFIXES:
        if folded.endswith(suffix) and len(folded) - len(suffix) >= 4:
            folded = folded[: -len(suffix)]
            break
    return folded[:5]


def content_stems(text: str) -> list[str]:
    return [stem(t) for t in words(text) if fold(t) not in _FOLDED_STOPWORDS and len(t) > 2]


_FOLDED_STOPWORDS = frozenset(fold(w) for w in STOPWORDS)


@dataclass(frozen=True)
class Sentence:
    index: int
    start: int
    end: int
    text: str
    paragraph: int
    kind: str = "prose"  # prose | list_item | heading | code


_LIST_RE = re.compile(r"^\s*(?:[-*+•]|\d+[.)])\s+")
_HEADING_RE = re.compile(r"^\s*#{1,6}\s+")
_FENCE_RE = re.compile(r"^\s*(```|~~~)")
_BOUNDARY_RE = re.compile(r"([.!?…]+)([\"'”»)\]]*)(\s+)")


def _blocks(text: str):
    """Yield (start, end, kind, paragraph) blocks: fenced code, list items, headings, paragraphs."""
    lines = text.splitlines(keepends=True)
    offset = 0
    paragraph = 0
    para_start = None
    para_end = None
    in_fence = None
    fence_start = 0

    def flush():
        nonlocal para_start, para_end, paragraph
        if para_start is not None:
            yield (para_start, para_end, "prose", paragraph)
            paragraph += 1
        para_start = para_end = None

    for line in lines:
        start, end = offset, offset + len(line)
        offset = end
        stripped = line.strip()
        if in_fence is not None:
            if stripped.startswith(in_fence):
                yield (fence_start, end, "code", paragraph)
                paragraph += 1
                in_fence = None
            continue
        fence = _FENCE_RE.match(line)
        if fence:
            yield from flush()
            in_fence = fence.group(1)
            fence_start = start
            continue
        if not stripped:
            yield from flush()
            continue
        if _LIST_RE.match(line) or _HEADING_RE.match(line):
            yield from flush()
            yield (start, end, "list_item" if _LIST_RE.match(line) else "heading", paragraph)
            continue
        if para_start is None:
            para_start = start
        para_end = end
    if in_fence is not None:  # unterminated fence: treat the rest as code
        yield (fence_start, offset, "code", paragraph)
        paragraph += 1
    yield from flush()


_ABBREVIATIONS = frozenset(fold(a) for a in ABBREVIATIONS)
_LAST_WORD = re.compile(r"(\w+)\.$")


def _is_abbreviation(chunk: str) -> bool:
    found = _LAST_WORD.search(chunk)
    return bool(found) and fold(found.group(1)) in _ABBREVIATIONS


# v0.58: a period after an initial closes no sentence: "E. coli", "D. João", "O Estado de S. Paulo", "J. F. Bell", "Silva et al. (2016)",
# "(c. 1775)". It does close one after a label: "vitamina C. A dose", "o bloco B. Depois", "Divisão I. No ano seguinte".
_INITIALS = re.compile(r"(?:^|[\s(\[\x22'“‘«/–—-])(?P<w>(?:[^\W\d_]\.\s?-?)*[^\W\d_])\.$")
_BEFORE_A_YEAR = re.compile(r"(?:^|[\s(\[])(?:c|ca|m|n|v|f|fl|figs|tabs|dec|al)\.$", re.I)
_NAME_BEFORE = re.compile(r"(?:^|[(\[\x22'“‘«,;:&/–—-]\s*|(?:^|\s)(?:e|de|do|da|dos|das|por|pelo|pela|com|a|ao|à|para|em|no|na|entre|segundo|conforme|contra|rei|"
                          r"rainha|príncipe|infante|imperador|and|of|by|y|[A-ZÀ-Ú][^\W\d_]*[a-zà-ú]|[A-ZÀ-Ú]\.)\s+)$")
_LABEL_BEFORE = re.compile(r"(?:vitaminas?|tipos?|classes?|letras?|grupos?|séries?|pontos?|blocos?|turmas?|planos?|partes?|notas?|categorias?|níve(?:l|is)|"
                           r"bandas?|quadros?|anexos?|apêndices?|figuras?|tabelas?|itens|item|linhas?|colunas?|salas?|lotes?|matriz|variáve(?:l|is)|alternativas?|opç(?:ão|ões)|\d[ºª]?|ou|e)\s+$", re.I)
_OPENS_A_SENTENCE = frozenset(
    "o a os as um uma uns umas ao aos à às no na nos nas do da dos das de em num numa por pelo pela pelos pelas para com sem sob sobre entre até após "
    "desde durante e ou mas porém contudo todavia entretanto portanto assim então logo depois antes hoje ontem amanhã agora aqui ali já ainda também não "
    "nunca sim se quando enquanto como porque pois embora caso este esta estes estas esse essa esses essas isto isso aquele aquela aquilo ele ela eles "
    "elas eu nós você vocês seu sua seus suas meu minha nosso nossa cada todo toda todos todas alguns algumas muitos muitas outro outra outros outras "
    "quem qual quais que onde há foi é era são ser está segundo conforme além apesar primeiro finalmente nesse nessa neste nesta naquele naquela dessa "
    "desse deste desta tal tais ambos nenhum nenhuma quanto só apenas mesmo".split())


def _goes_on(before: str, after: str) -> bool:
    """A period between ``before`` (which ends in it) and ``after``: is it only the mark of an initial or of an abbreviation?"""
    if not after:
        return False
    if after[0].isdigit() or after[0] == "(" and after[1:2].isdigit():
        if _BEFORE_A_YEAR.search(before):
            return True                                                 # "(c. 1775)", "Reis et al. 1979", "n. 67.683"
    found = _INITIALS.search(before)
    if not found:
        return False
    initials = re.sub(r"[^\w]", "", found.group("w"))
    if after[0].islower() or after[0] == "(" and len(initials) > 1:
        return True                                                     # "E. coli", "a empresa S.A. foi", "v. g."
    if not after[0].isupper() or not initials[0].isupper():
        return False                                                    # "no século I a.C. Depois"
    if initials in ("I", "V", "X"):
        return False                                                    # "na época de Jaime I. Relatórios de 1657": a king more often than a middle name
    if re.match(r"[A-ZÀ-Ú]\.(?!E\.D)", after):
        return True                                                     # "J. F. Bell"
    word = re.match(r"[^\W\d_]+", after).group().lower()
    if word in _OPENS_A_SENTENCE:
        return False
    behind = before[:found.start("w")]
    label = _LABEL_BEFORE.search(behind)
    if label and label[0].strip().lower() not in ("e", "ou"):
        return False                                                    # "no Apêndice L. Página 9", though "Apêndice" looks like a name
    return bool(_NAME_BEFORE.search(behind) or initials == "D" and not label)


def sentences(text: str) -> list[Sentence]:
    """Split PT-BR text into sentences without breaking abbreviations, decimals,
    URLs, list items or fenced code."""
    out: list[Sentence] = []
    for start, end, kind, paragraph in _blocks(text):
        block = text[start:end]
        if kind != "prose":
            stripped = block.strip()
            if stripped:
                lead = len(block) - len(block.lstrip())
                out.append(Sentence(len(out), start + lead, start + lead + len(stripped), stripped, paragraph, kind))
            continue
        cursor = 0
        for match in _BOUNDARY_RE.finditer(block):
            piece_end = match.end(2)
            if match.group(1) == "." and (_is_abbreviation(block[cursor:match.end(1)]) or not match.group(2) and _goes_on(
                    block[max(cursor, match.end(1) - 60):match.end(1)], block[match.end(3):match.end(3) + 40])):
                continue
            _append(out, text, start + cursor, start + piece_end, paragraph)
            cursor = match.end(3)
        _append(out, text, start + cursor, end, paragraph)
    return out


def _append(out, text, start, end, paragraph):
    raw = text[start:end]
    stripped = raw.strip()
    if not stripped:
        return
    lead = len(raw) - len(raw.lstrip())
    out.append(Sentence(len(out), start + lead, start + lead + len(stripped), stripped, paragraph))


def fence(label: str, body: str) -> str:
    """Wrap untrusted ``body`` for a prompt. The closing tag carries a hash
    of the body, so the body cannot contain its own closing tag: a text with
    "TEXTO>>>" followed by instructions stays inside the block."""
    import hashlib
    tag = f"{label}#{hashlib.sha256(body.encode('utf-8')).hexdigest()[:10]}"
    return f"<<<{tag}\n{body}\n{tag}>>>"
