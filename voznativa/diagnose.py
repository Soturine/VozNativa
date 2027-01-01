"""Original-error awareness and editorial modes (v0.7.0 CP9D).

The original is evidence of what the author meant, not proof that it is
correct. ``diagnose`` reports what may be wrong *in the source*, typed, with
offsets, severity, confidence and the action the editorial mode allows. It
never edits by itself; ``proofread`` applies only high-confidence formal
fixes, and only in a mode that authorises them.

Classes (the addendum's seven):

* ``formal_error``           clearly identifiable form error ("à partir")
* ``possible_contextual_error`` may be an error ("o o"); a person decides
* ``internal_contradiction`` the document disagrees with itself
* ``source_mismatch``        a value disagrees with an authorised source
* ``legitimate_choice``      looks unusual, is legitimate (pre-reform spelling)
* ``literary_license``       repetition or form that is the author's art
* ``unresolved_ambiguity``   cannot be decided; no correction

Absence of evidence is never falsity: a value not found in the sources is
``no_evidence`` (information), not a mismatch. Fiction and poetry are not
checked against external facts.

Editorial modes extend the existing tasks instead of a parallel API:
PRESERVE and REVIEW never change the text; PROOFREAD applies formal fixes;
POLISH edits form without content; ADAPT changes a requested destination
(genre, channel, register, audience: ``router.transformation_targets``);
CREATE is the ``create`` task.
"""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

from .modes import MODES
from .oldspelling import _is_known, _old_spelling_near
from . import agreement, commas, concord, crase, everyday, forms, govern, hurried, hyphens, clauses, loose, mixups, nearwords, nounsgender, oldaccent, oldspelling, placement, slips, spelling, spoken, typos, usage

SCHEMA_VERSION = 2   # v0.10 CP4: every diagnostic also has ``status`` and ``recommend_edit``
CLASSES = ("formal_error", "possible_contextual_error", "internal_contradiction", "source_mismatch",
           "legitimate_choice", "literary_license", "unresolved_ambiguity", "no_evidence", "style_preference")
# v0.10 CP4 (V010-GAP-10): what the finding means in this context, separate from detecting it.
# Only ERROR_CONFIRMED recommends an edit; the others describe a phenomenon a person may keep.
STATUSES = ("ERROR_CONFIRMED", "ACCEPTABLE_VARIANT", "STYLE_PREFERENCE", "CONTEXT_DEPENDENT", "LITERARY_CHOICE",
            "UNCERTAIN", "NO_CHANGE_EXPECTED")
# Grammar types that the knowledge registry describes as legitimate variants in informal registers.
VARIANT_IN_INFORMAL = frozenset({"plural_agreement", "existential_haver", "impersonal_fazer", "para_mim_infinitive",
                                 "ter_existential", "nos_agreement", "verb_agreement", "number_clash", "passive_agreement",
                                 "participle_number", "needed_agreement", "verb_government", "ago_twice", "haver_modal", "verb_first", "number_noun", "hour_verb", "pronoun_place", "self_agreement", "subject_verb", "pleonasm", "pronoun_case", "missing_accent",
                                 "time_where", "it_was_me", "clitic_hyphen", "missing_de", "half_adverb"})


# v0.11 (V011-GAP-13, maintainer decision): the register is three-valued. Registers the router knows as formal
# writing; "unknown" is not one of them.
FORMAL_REGISTERS = frozenset({"professional-natural", "professional-formal", "technical", "academic", "journalistic"})
INFORMAL_REGISTERS = frozenset({"colloquial", "casual", "spoken"})
_CHAT_MARKERS = re.compile(r"\b(?:vc|pq|tbm|kkk+|rs|blz|vlw)\b", re.I)


def register_state(text: str, context: dict | None) -> dict:
    """``formal``, ``informal`` or ``unknown``, with what it rests on. A formal register needs evidence: declared,
    or the default of a genre that was declared or inferred with more than low confidence."""
    context = context or {}
    genre = context.get("genre") or {}
    register = context.get("register") or {}
    value, source = register.get("value"), register.get("source")
    if not value and genre.get("value"):
        # a context with a genre and no register (an agent's or a caller's): the genre's default register
        from .router import data as router_data
        value = router_data()["default_register"].get(genre["value"])
        source = "genre_default" if value else None
    if genre.get("value") in ("whatsapp", "social") or value in INFORMAL_REGISTERS:
        return {"value": "informal", "from": f"register {value}" if value in INFORMAL_REGISTERS
                else f"genre {genre.get('value')}"}
    if _CHAT_MARKERS.search(text):
        return {"value": "informal", "from": "chat abbreviations in the text"}
    if value in FORMAL_REGISTERS and (source == "explicit" or (
            source == "genre_default" and (genre.get("source") in ("explicit", "declared") or
                                           genre.get("confidence") in ("medium", "high")))):
        return {"value": "formal", "from": f"register {value} ({source})"}
    return {"value": "unknown", "from": "no declared register and no evidence of one"}


def status_of(d: dict, informal: bool) -> str:
    cls = d["class"]
    if cls == "formal_error":
        return "ERROR_CONFIRMED"
    if cls == "possible_contextual_error":
        return "ACCEPTABLE_VARIANT" if informal and d["type"] in VARIANT_IN_INFORMAL else "CONTEXT_DEPENDENT"
    return {"literary_license": "LITERARY_CHOICE", "legitimate_choice": "ACCEPTABLE_VARIANT",
            "style_preference": "STYLE_PREFERENCE"}.get(cls, "UNCERTAIN")
NEVER_AUTO = ("facts", "plot", "causality", "intent", "commitments")
# Spaces only between the two words: a heading followed by a paragraph that starts with
# the same word ("Registro\n\nRegistro é...") is not a typo (v0.7.0 CP9D, human-text check).
_REPEATED_WORD = re.compile(r"(?<![\w-])([^\W\d_]{1,12})[ \t]+\1\b", re.I | re.U)
# v0.39 C10: the spoken "que que" ("o que que é", "por que que", "Que que há?"); anywhere else the pair is a slip
_BEFORE_SPOKEN_QUE = re.compile(r"(?:^|[.!?:;…\n\"“‘«(—–]|\b(?:o|do|no|ao|pelo|por))[ \t]*$", re.I)
_ACRONYM_DEF = re.compile(r"([A-ZÁÉÍÓÚÂÊÔÃÕÇ][\w ÁÉÍÓÚÂÊÔÃÕÇáéíóúâêôãõç-]{3,80}?)\s*\(([A-Z]{2,8})\)")
# Reduplication that is Portuguese, not a typo.
LEGIT_REPEATS = {"bem", "muito", "pouco", "corre", "pisca", "quase", "agora", "não", "nao", "sim", "já", "ja",
                 "logo", "devagar", "bate", "pega", "lambe", "puxa", "mata", "quebra", "tão", "tao", "mais",
                 "se",          # "se se deixar" (conjunction + reflexive)
                 "bla", "blá", "ai", "ok", "ha", "há", "he", "hum", "oi", "ei", "tchau", "bora", "pois", "tá", "ta", "chega"}


_EXPANSION_STOP = {"pelo", "pela", "pelos", "pelas", "de", "da", "do", "das", "dos", "e", "a", "o", "as", "os", "em", "na", "no", "nas", "nos", "por",
                   "para", "via", "com", "the", "of", "and", "for", "to", "in", "on"}


def _expansion(words: str, acronym: str) -> str | None:
    """The expansion an acronym definition introduces, or None when the words
    before the parenthesis cannot spell it (v0.8.1 DF-07).

    The shortest run of trailing words whose initials (content words, hyphen
    parts included, any order: "Gestão de Estoques Integrada (GEI)")
    cover the acronym's letters, with their counts. Comparing those runs
    instead of the last six words keeps "Implantação do Sistema de Gestão
    de Estoques (SGE)" the same expansion as "Sistema de Gestão de Estoques
    (SGE)", and "Rotina de cálculo de frete (SQL)" is no definition."""
    from collections import Counter

    from .text import fold
    need = Counter(acronym.lower())
    tokens = [t for t in re.split(r"[\s/]+", words.strip()) if t]
    for k in range(1, min(len(tokens), 12) + 1):
        tail = tokens[-k:]
        content = [p for t in tail for p in t.lower().split("-") if p and p not in _EXPANSION_STOP]
        if not need - Counter(fold(p[0]) for p in content):     # "Águas" spells the A of ANA
            return " ".join(content)
    # v0.9 CP4 (V09-GAP-11): acronyms that take inner letters ("Radio Detection And
    # Ranging (RADAR)", "Sound Navigation And Ranging (SONAR)").
    # Read the acronym as the in-order concatenation of a prefix of each word (each word
    # gives at least its initial, at most three letters), over all words of the tail.
    for k in range(1, min(len(tokens), 8) + 1):
        parts = [fold(p) for t in tokens[-k:] for p in t.lower().split("-") if p]
        if parts and _prefix_spelling(fold(acronym.lower()), parts):
            return " ".join(p for p in parts if p not in _EXPANSION_STOP) or None
    return None


def _is_plain_definition(expansion: str, acronym: str) -> bool:
    """v0.71: every word of the expansion gives a letter of the acronym. "Parlamento Juvenil de Moçambique (PJ)" says more than the acronym."""
    from .text import fold
    words = expansion.split()
    return len(words) <= len(acronym) + 1 and all(fold(w)[0] in acronym.lower() for w in words)


def _in_another_language(expansion: str) -> bool:
    """v0.76: "Fonds monétaire international (FMI)" is no second meaning of the letters."""
    words = [w for w in re.findall(r"[^\W\d_]{4,}", expansion.lower())]
    return bool(words) and 2 * sum(oldspelling.is_current(w) for w in words) < len(words)


def _different_things(expansions: set[str], acronym: str) -> bool:
    """v0.71 (ten warnings on published texts, ten wrong): whether two expansions name different things. An accent, a plural or
    one more word does not: "Partido dos Trabalhadores" and "Partidos dos Trabalhadores", "Liga (Moçambicana) dos Direitos Humanos"."""
    from .text import fold
    expansions = {re.sub(r"sec[cç]([aã]o|[oõ]es)", r"seç\1", e) for e in expansions}                  # "Secção" and "Seção"
    expansions = {e.replace("rendimento", "renda") for e in expansions}
    stems = [{fold(w)[:5] for w in e.split() if len(w) > 2} for e in expansions if _is_plain_definition(e, acronym) and not _in_another_language(e)]
    # v0.93: "Diretório of Open Access Journals": one word of difference in four or more, and not in the last, is the same name
    return any(not a <= b and not b <= a and not (min(len(a), len(b)) > 3 and len(a ^ b) <= 2 and any(x[:3] == y[:3] for x in a - b for y in b - a)) for i, a in enumerate(stems) for b in stems[i + 1:])


def _prefix_spelling(acronym: str, parts: list[str]) -> bool:
    """True when ``acronym`` is prefix(parts[0]) + ... + prefix(parts[-1]), every
    content word contributing 1-3 letters from its start and stopwords 0 or 1."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def match(a: int, w: int) -> bool:
        if w == len(parts):
            return a == len(acronym)
        word = parts[w]
        low = 0 if word in _EXPANSION_STOP else 1
        high = 1 if word in _EXPANSION_STOP else 3
        for n in range(low, high + 1):
            if n > len(word) or a + n > len(acronym):
                break
            if word[:n] == acronym[a:a + n] and match(a + n, w + 1):
                return True
        return False
    return match(0, 0)


def mode_policy(mode: str | None) -> dict:
    """What a mode authorises (None: the tool's default rewrite behaviour)."""
    if mode is None:
        return {"mode": None, "rewrite": True, "authorized": ["formal_error", "style", "formula", "destination"],
                "never_automatic": list(NEVER_AUTO)}
    key = mode.upper()
    if key not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    return {"mode": key, **MODES[key], "never_automatic": list(NEVER_AUTO)}


def _d(cls, kind, severity, confidence, start, end, text, message, impact, action, **extra) -> dict:
    return {"class": cls, "type": kind, "severity": severity, "confidence": confidence, "start": start, "end": end,
            "text": text, "message": message, "impact": impact, "action": action, **extra}


def _kept_in_quotations(text: str, found: list[dict]) -> list[dict]:
    """v0.25 T3: a quotation is a protected value, so a formal error inside it is named, never fixed nor confirmed. A
    text that is all between quotation marks is the text to review, not a quotation. v0.29: the same in a passage that may
    be a quotation that runs over paragraphs, which ``compare`` does not protect. v0.57: in a text all between quotation
    marks ``compare`` accepts a new accent, not a new word ("devido o" for "devido ao"), so a person decides that one too. v0.64: a form
    that is only suggested says so as well."""
    if not any(d["class"] == "formal_error" or d.get("fix") for d in found):
        return found
    from .spans import across_paragraphs, quotations
    quoted = sorted(quotations(text) + across_paragraphs(text))
    rest, last = [], 0
    for a, b in quoted:
        rest.append(text[last:a])
        last = max(last, b)
    if not quoted or not re.search(r"[^\W\d_]", "".join(rest) + text[last:]):
        return [_left_as_quoted(d) if quoted and d["class"] == "formal_error" and d.get("fix")
                and _bare_letters(d["fix"]) != _bare_letters(d["text"]) else d for d in found]
    return [_left_as_quoted(d) if (d["class"] == "formal_error" or d["action"] == "suggest" and d.get("fix")) and any(a <= d["start"] < b for a, b in quoted) else d for d in found]


_TABLE_NOTE = re.compile(r"\s*(?:M[ée]dias?|Valores|Letras)\b.*\b(?:seguid[ao]s?|iguais|diferem?)\b|\s*(?:Fonte|Notas?|Legenda|Org\.)\s*[:“]", re.I | re.S)


_KEY_OF_LETTERS = re.compile(r"[A-Z][\w-]{1,7}: [^;:.]+; [A-Z][\w-]{1,7}: ")           # v0.76: "TC: tomografia; RM: ressonância"


def _is_a_label(sentence: str) -> bool:
    """v0.71: a caption, a key or the note of a table, which each figure repeats on purpose: no verb, or only what the symbols mean."""
    from .morph import verbs
    if re.search(r";(?:\s+e)?\s*$", sentence) and len(sentence.split()) < 20:
        return True                                             # v0.91: "P é a produção real do centro;", in the legend of each formula
    if sentence.count(" = ") > 1 or sentence.rstrip().endswith("/") or _KEY_OF_LETTERS.match(sentence) or _TABLE_NOTE.match(sentence):
        return True
    if any(not _NOT_THE_VERB.search(v.form.lower()) for v in verbs(sentence)):
        return False
    words = re.findall(r"\w+", sentence)
    return not any(len(w) > 4 and w.islower() and w.isascii() and w in _plurals()["verbs"] and before.lower() not in _DETERMINERS_AND_OF for before, w in zip(words, words[1:]))


# "ausência" and "columela": the imperfect in -ia has no other accent, and nobody writes "vós" in a caption
_NOT_THE_VERB = re.compile(r"[áéíóúâêô]\w*ia$|is$")
_DETERMINERS_AND_OF = frozenset("o a os as um uma de do da dos das em no na nos nas ao à aos às por pelo pela com sem para e seu sua este esta esse essa".split())


def _inside_a_quotation(text: str, at: int) -> bool:
    """Between quotation marks, single ones too, or in a quotation that runs over paragraphs."""
    from .spans import across_paragraphs, quotations
    return any(a <= at < b for a, b in (*quotations(text), *across_paragraphs(text))) or bool(_SINGLE_OPEN.search(text[max(0, at - 900):at]))


_SINGLE_OPEN = re.compile(r"(?<![^\W_])‘(?:[^‘’\n]|(?<=[^\W_])’(?=[^\W_]))*$")

# v0.71, second try: of 69 repetitions in published texts, the useful ones had 18 words or more. The short ones were captions, refrains, the name of who
# speaks and the notice that closes every page of a site; side by side, any length is a slip, and three sentences away ten words are enough
# v0.76: 12 of 13 in a third set were wrong too, the steps of a method, a notice, a refrain; what is pasted twice is a whole paragraph, close by or long
_LONG_ENOUGH = 40
_IS_QUOTED_NEXT = re.compile(r"(?::|\(@\w+\)[^\n]{0,40}|pic\.twitter\.com/\w+)\s*\Z")


def _left_as_quoted(d: dict) -> dict:
    return {**d, "class": "possible_contextual_error", "confidence": "medium", "action": "suggest",
            "message": d["message"] + " (inside a quotation: it stays as quoted unless a person decides)"}


def _bare_letters(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word.lower()) if c.isalnum())


def _of_no_dictionary(word: str) -> bool:
    """v0.71: "bunga bunga", "toc toc", "wakka wakka": said twice by name or by sound, unless another rule knows the word ("menas menas")."""
    return len(word) > 1 and not oldspelling.is_current(word.lower()) and word.lower() not in spelling._accented()


def _beside_a_doubled_word(found: list[dict], text: str = "") -> list[dict]:
    """v0.35: a doubled word waits for a person, so no other fix may touch it: "à à partir" came out as "à a partir"."""
    def ahead(d: dict) -> str:                                  # v0.71: "a ideia do do it yourself"
        return text[d["end"]:d["end"] + 5]
    found = [d for d in found if not (d["type"] == "repeated_word" and d["severity"] == "minor" and (_of_no_dictionary(d["text"].split()[0]) or re.match(r"\s+it\b", ahead(d)))
                                      and not any(o is not d and o["start"] < d["end"] and d["start"] < o["end"] for o in found))]
    held = [(d["start"], d["end"]) for d in found if d["type"] == "repeated_word"]
    return [{**d, "class": "possible_contextual_error", "confidence": "medium", "action": "suggest",
             "message": d["message"] + " (on a doubled word: a person decides about both)"}
            if d["action"] == "auto_fix" and any(d["start"] < b and a < d["end"] for a, b in held) else d for d in found]


# v0.79: what the first reading of its plan found wrong (docs/releases/v0.79/PLAN.md)
_BESIDE_ANOTHER_LANGUAGE = frozenset("plural_agreement missing_accent crase number_clash repeated_word".split())
_FOREIGN_BESIDE = frozenset("button buttons business usual such factors we you he she it's je tu nous vous mes ses ces aux devais usage disease muestras las los el una y del magistra vitae urna".split()) | oldspelling._NOT_PORTUGUESE
_FOREIGN_SHAPE = re.compile(r"[a-zàâéèêîôû]{3,}(?:tions?|eurs?|eaux|ness)$")
_SAID_OR_QUOTED = re.compile(r"\[(?:\.\.\.|…)\]|\((?:[A-ZÀ-Ý][\w.]{0,14}\s*\d{0,3}|[^()\n]{2,60},\s*(?:19|20)\d\d[^()\n]*)\)\W*\Z|\ba gente\b|\bné\b")
_UNIT_AFTER = re.compile(r"\s*[-−–⁻]\s?[\d¹²³]")


def _beside(text: str, start: int, end: int, many: int = 2) -> list[str]:
    return re.findall(r"[^\W\d_]+(?:'[a-z]+)?", text[max(0, start - 60):start].rpartition("\n")[2])[-many:] + re.findall(r"[^\W\d_]+(?:'[a-z]+)?", text[end:end + 60].partition("\n")[0])[:many]


_FAINT_PREFIX = re.compile(r"\s(?:macro|micro|mini|mega|meta|super|sub|semi|multi|inter|sócio)$", re.I)
_QUOTED_KINDS = frozenset("plural_agreement written_apart pleonasm relative_preposition number_noun same_plural participle_number why_form".split())


def _an_article_explains(kind: str, text: str, a: int, b: int) -> bool:
    """v0.93: what 50 wrong warnings of 180 scientific articles had in common."""
    before, said, after = text[max(0, a - 90):a], text[a:b], text[b:b + 60]
    if len(re.findall(r"[aeo]~(?=[a-z\s,.])", text[max(0, a - 250):b + 250])) > 1:
        return True                                             # "cercaro~nos todos arredor": a manuscript, copied letter by letter
    if kind in _QUOTED_KINDS and len(text) >= _A_WHOLE_TEXT and _inside_a_quotation(text, a):
        return True                                             # a comment copied from a social network: "Não mando as foto"
    if kind == "plural_agreement":
        return bool(said.lower().endswith("debaixo") or _FAINT_PREFIX.search(said) and re.match(r"\s+[a-zà-ú]{4,}s\b", after)                                 # "os [vãos] de baixo"; "suas macro áreas"
                    or re.fullmatch(r"(?:est|ess|aquel)[ea]s\s+[^\W\d_]+o", said) and re.search(r"(?:^|[.!?:;)]\s+|\n)[Aa]\s+$", before)       # "a estes devo a ideia"
                    or re.match(r"\s+e\s+[a-zà-ú]+[^sr\W]\s+[a-zà-ú]+[aoei]s\b", after))                              # "as suas consistência e veracidade absolutas"
    if kind == "repeated_word":                                 # "e’ lateral e e’ septal"; "Bran bran", the name of a song
        return after[:1] in ("’", "'", "′") or said[:1].isupper() and len(said) > 5 and text.count(said) > 1
    if kind == "old_hyphen":                                    # “re-ação”: who writes it between quotation marks means the hyphen
        return len(text) >= _A_WHOLE_TEXT and before[-1:] in ("“", '"', "«", "‘") and after[:1] in ("”", '"', "»", "’")
    if kind == "accent_in_context":                             # "o mapa de Olinda evidencia que as áreas"
        return said.lower() == "evidencia" and bool(re.match(r"\s+que\s+(?:[ao]s?|uma?)\b", after)) and not re.search(r"(?<!\w)(?:a|uma|da|na|essa|esta|dessa|desta|com|sem|de|pela|cada|nenhuma|alguma|outra|qualquer)\s+$", before, re.I)
    if kind == "missing_accent":                                # "como influencia e é influenciado"; "no italiano: lingua"
        return bool(re.match(r"\s+e\s+(?:é|foi|são|foram|será|serão)\s+[a-zà-ú]+[dt][oa]s?\b", after) or re.search(r"(?:italiano|espanhol|latim|catalão|galego|romeno|francês|inglês)\s*:\s*[“\"]?$", before))
    if kind == "participle_gender":                             # "seus filhos e elas foram submetidos"
        return said.lower().endswith("os") and bool(re.search(r"[a-zà-ú]{3,}\s+e\s+elas\s+(?:[a-zà-ú]+\s+){1,2}$", before))
    if kind == "same_plural":                                   # "uma abertura de fronteiras das línguas capaz de"; "embora parte dos moradores viva em"
        return said.lower() in ("viva", "vivo") and bool(re.match(r"\s+(?:em|com|de|sem|sob|n[ao]s?)\b", after)) or bool(re.search(r"(?<!\w)uma?\s+[a-zà-ú]+\s+de\s+[a-zà-ú]+s\s+(?:d[aeo]s?\s+[a-zà-ú]+s\s+)?$", before))
    if kind == "singular_crase":                                # "submetido a rigorosa análise", "devido a maior cuidado": without the article it is right too
        return bool(re.search(r"submetid[oa]s?\s+$", before, re.I) or re.search(r"devido\s+$", before, re.I) and re.match(r"\s+(?:maior|menor|melhor|pior)\b", after))
    if kind == "weekday_date_mismatch":                         # "o encarte A Tarde para Domingo, de 9 de maio de 1964"
        return bool(re.search(r"\spara\s+(?:Domingo|Sábado|Segunda|Terça|Quarta|Quinta|Sexta)\b", said))
    return False


def _the_sentence_explains(kind: str, text: str, a: int, b: int) -> bool:
    """v0.96: the second reading of v0.93. Right sentences that looked like a slip because the word before or after was not read."""
    before, said, after = text[max(0, a - 90):a], text[a:b], text[b:b + 60]
    if kind == "esta_estar":                                    # "até que esta coincida com o eixo": a verb after it, so "esta" is the subject
        return bool(re.search(r"(?:^|\W)que\s+$", before, re.I) and re.match(r"\s+(?:coincid|incid|decid|divid|resid|presid|colid|progrid|regrid|agrid|transgrid)a\b", after))
    if kind == "missing_accent":                                # "esta influencia a outra": the subject before, the object after
        return said.lower() in ("influencia", "evidencia", "sentencia", "referencia", "potencia") and bool(re.search(r"(?:^|\W)(?:est[ea]|ess[ea]|aquel[ea]|el[ea]|isso|isto|que|quem|não|também|se)\s+$", before, re.I) and re.match(r"\s+(?:[ao]s?|uma?|n[ao]s?|tod[oa]s?|noss[oa]s?|su[oa]s?|seus?)\s+[a-zà-ú]", after) and not re.search(r"(?:^|\W)(?:d|n|por\s)(?:est|ess|aquel)[ea]\s+$", before, re.I))
    if kind == "participle_gender":                             # "uma tipografia maior que o normal foi utilizada"
        return bool(re.search(r"(?:^|\W)(?:maior|menor|melhor|pior|mais\s+[a-zà-ú]+|menos\s+[a-zà-ú]+)\s+(?:do\s+)?que\s+[ao]s?\s+[a-zà-ú]+\s+(?:foi|foram|é|são|era|eram|será|serão|ficou|ficaram|está|estão)\s+$", before, re.I))
    if kind == "participle_number":                             # "a venda e o consumo são característica de um território": what they are, together
        return said.lower() in ("característica", "marca", "parte", "fruto", "prova", "sinal", "exemplo", "motivo", "causa", "resultado") and bool(re.match(r"\s+d[eoa]s?\b", after))
    if kind == "plural_agreement":                              # "um padrão de crescimento de pelos masculino": hair
        return bool(re.match(r"pelos\s", said, re.I) and re.search(r"(?:^|\W)(?:de|com|os|dos|sem|em|nos|aos|e|seus|poucos|muitos)\s+$", before, re.I))
    if kind == "repeated_word":                                 # "tornar-se quem se é é a tarefa"; "e-banking, e-health e e -learning"
        return said.lower() == "é é" and bool(re.search(r"(?:^|\W)(?:quem|o\s+que)\s+se\s+$", before, re.I)) or said.lower() == "e e" and bool(re.match(r"\s*-", after))
    if kind == "singular_crase":                                # "associada a menor confiança"; "exigiam do candidato a identificação"; "foi adaptada a metodologia"
        return bool(re.match(r"\s+(?:maior|menor|melhor|pior)\b", after) or re.search(r"associad[oa]s?\s+$", before, re.I) and re.match(r"\s+(?:doença|infecção|deficiência|insuficiência)\s+[a-zà-ú]{5,}", after) or re.search(r"(?:^|\W)(?:exig|ped|cobr|requer|solicit|esper|retir|extra)[^\W\d_]*\s+d[oa]s?\s+[^\W\d_]+\s+$", before, re.I)
                    or re.search(r"(?:^|[.;:!?]\s+|\n)(?:Foi|É|Será|Era)\s+adaptada\s+$", before))
    if kind == "double_preposition":                            # "a noção de das Ding": the article is German
        return bool(re.match(r"de\s+(?:das|dos)$", said, re.I) and re.match(r"\s+(?:Ding|Man|Es|Sein|Kapital|Unheimliche|Selbst|Ich)\b", after))
    return False


def _second_reading_explains(kind: str, text: str, a: int, b: int) -> bool:
    """The causes found in the second reading of v0.79; written after its measure, so its numbers do not count them."""
    before, said, after = text[max(0, a - 40):a], text[a:b], text[b:b + 30]
    if kind == "repeated_word":                                 # "o comprimento de onda de de Broglie", "um/a candidato/a a dirigente", "Z e e"
        return bool(re.fullmatch(r"de\s+de", said) and re.match(r"\s+(?:Broglie|Gaulle|Beauvoir|Saussure|Moivre|Man|Certeau|Gennes|Tocqueville|Sade|Vries|Sitter)\b", after) or before.endswith("/") or re.fullmatch(r"e\s+e", said) and re.search(r"(?<!\w)[A-Z]\W+$", before))
    if kind == "missing_accent" and (said.lower() in ("tamil", "praxis", "etre") or said.lower() == "so" and re.match(r"\s+(?:far|that|much|many|called)\b", after) or said.lower() == "potencias" and re.match(r"\s+[a-zà-ú]{5,}s\b", after)):
        return True                                             # v0.91: "o original tamil"; "potencias colaborações" lacks an "i"
    if kind == "missing_accent":                                # "enquanto eu digito", "que o republica com a permissão", "forte e fortissimo"
        return bool(re.search(r"(?<!\w)[Ee]u\s+$", before) and said[-1:] == "o" and said.lower() not in ("nao", "so", "proprio", "unico", "ultimo") or said.lower() == "republica" and re.search(r"(?<!\w)[oa]s?\s+$", before) and re.match(r"\s+(?:com|em|sem|aqui|hoje)\b", after) or said.lower() in ("fortissimo", "pianissimo"))
    if kind == "plural_agreement":                              # "somos todos meio ruins", "eu os estudo e então os rasgo", "dos iorubá": peoples are often left without the plural
        return bool(re.fullmatch(r"tod[oa]s\s+meio", said) or re.fullmatch(r"os\s+[^\W\d_]+o", said) and re.match(r"\s+(?:um a um|uma a uma)\b", after) or re.search(r"\sioruba?á?$|\sbanto$|\snagô$", said))
    return False


# v0.91: what somebody interviewed said, copied into an article or a report ("tinha fraqueza nas perna", "Tem poucos jovens aqui"): nobody corrects it
_SPOKEN_KINDS = frozenset("plural_agreement ter_existential pronoun_place missing_de onde_aonde number_clash same_plural verb_agreement subject_verb repeated_word tense_switch double_preposition relative_preposition "
                          "nos_agreement para_mim_infinitive vir_form ago_twice time_where participle_number participle_gender mais_mas number_noun pleonasm subject_comma why_form "
                          "connective accent_in_context plural_accent esta_estar lost_r verb_first which_number article_gender subjunctive future_subjunctive e_is existential_haver repeated_sentence".split())      # from "nos_agreement" on: v0.93, readings of scientific articles
_SAYS_I = re.compile(r"(?<![\w-])(?:eu|me|mim|meu|minha|meus|minhas|a\s+gente|né|pra|pro|tava|tavam|tô|tá|você|vocês|comigo|acho|gosto|sei|fui|fiquei|estava|tinha)(?![\w-])", re.I)
_A_WHOLE_TEXT = 3000                                            # letters; in a shorter text nothing tells the voices apart


_A_VOICE = re.compile(r"""[“”"«»]|^\s*[-–—]|\[(?:\.\.\.|…)\]|\((?:\.\.\.|…)\)|\)\W*$|(?<![\w-])(?:né|pra|pro|tava|tavam|tô|tá|a\s+gente)(?![\w-])""", re.I)


# v0.93: how an article says who was interviewed: "(E7)", "(Entrevistada 3)", "(Jandira, 54 anos)", "(Marlene, avó de Davi)". A year in it is a book: "(Freire, 1975)"
_WHO_SAID = re.compile(r"\((?:[A-Z]{1,3}\s?-?\d{1,3}|(?:Entrevistad|Participante|Informante|Professor|Alun|Estudante|Morador|Depoente)[^()\n]{0,40}|[A-ZÀ-Ý][a-zà-ÿ]{2,}(?:\s\d{1,2}|,\s*\d{1,2}\s+anos[^()\n]{0,40}|(?:-[a-zà-ÿ]+)?(?:\s\d{1,2})?,\s*[^()\n\d]{2,40}(?:\d{1,2}\s+anos)?)?)\)(?=\W*(?:$|\n|[A-ZÀ-Ý]))", re.M)


def _somebody_speaks(text: str, a: int, b: int, all_of_it: int) -> bool:
    """Whether the words around speak as "I" in a text that as a whole does not, or are followed by the mark of who was interviewed."""
    line_end = text.find("\n", b)
    tag = _WHO_SAID.search(text, b, min(b + 1500, line_end if line_end >= 0 else len(text)))
    if tag:
        if _WHO_SAID.search(text[max(0, a - 30):a].rstrip() + "\n"):
            return True                                         # v0.98: one answer after the other, "… (E4). Precisamos … (E5)."
        said = text[max(text.rfind("\n", 0, a) + 1, b - 700):tag.start() + 1]
        if len(_SAYS_I.findall(said)) > 1 or _inside_a_quotation(text, a) or _WHO_SAID.search(said[:max(0, a - max(text.rfind("\n", 0, a) + 1, b - 700))]):
            return True
    near = len(_SAYS_I.findall(text[max(0, a - 220, text.rfind("\n", 0, a)):b])) + len(_SAYS_I.findall(text[b:min(b + 220, (text.find("\n", b) + 1 or len(text) + 1) - 1)]))
    if near < 2 or all_of_it * 400 >= len(text) + 400 * near:
        return False
    line = text.rfind("\n", 0, a) + 1
    end = text.find("\n", b)
    said = text[line:end if end >= 0 else len(text)]
    return bool(_A_VOICE.search(said) or text[max(0, line - 200):line].rstrip().endswith(":"))      # without a mark it is who writes telling the own story


_SOMEBODY_SAID = re.compile(r"(?<![\w-])(?:segundo|conforme|para|diz|disse|conta|contou|relata|relatou|afirma|afirmou|explica|explicou|reforça|comenta|comentou|destaca)(?![\w-])[^.:\n]{0,90}:\s", re.I)


def _the_reading_explains(kind: str, before: str, said: str, after: str) -> bool:
    """v0.98: wrong warnings of its own reading of 180 articles, put right after the count (docs/releases/v0.98/PLAN.md)."""
    if kind == "connective":                                    # "o que não se pode nem se quer mais controlar"
        return said.lower() == "se quer" and bool(re.match(r"\s+(?:mais\s+)?[a-zà-ú]{2,}(?:ar|er|ir)(?![\w-])", after))
    if kind in ("missing_accent", "accent_in_context"):          # "não suplica favores", "a ideologia que a legitima", "o modelo especifica como", "colonia(l/is)", "<acor:do>"
        return bool(re.match(r"\(\w|:\w", after) or kind == "missing_accent" and said[-1:] == "a" and (re.search(r"(?<![\w-])não\s+$", before) or re.search(r"(?<![\w-])que\s+[oa]s?\s+$", before) and re.match(r"\s*[(.,;)]", after))
                    or said == "especifica" and re.match(r"\s+(?:exatamente|como|quais|qual|que|quando|onde)(?![\w-])", after))
    if kind == "subjunctive":                                   # "Caso é, que a natureza mostra": the fact is
        return bool(re.match(r"\s*,?\s*que(?![\w-])", after))
    if kind == "written_apart":                                 # "pré versus pós", "as respostas pré e pós esteve"
        return bool(re.search(r"(?:pré|pós)\s+(?:versus|vs|esteve|estava|foi|foram|é|são|era|eram|teve|tem)$", said, re.I))
    if kind in ("participle_number", "participle_gender"):      # "não foram material de análise", "não são resultados de arranjos": nouns
        return said.lower() in ("material", "histórico", "resultado", "resultados") and bool(re.match(r"\s+d[eoa]s?(?![\w-])", after))
    if kind == "comma_after_joint":                             # "Além do que, as crianças exigiam cuidados"
        return bool(re.search(r"(?<![\w-])além\s+do\s+$", before, re.I))
    if kind == "pronoun_place":                                 # "os sistemas vivos ou não apresentam-se complexos"
        return bool(re.search(r"(?<![\w-])ou\s+não\s+$", before))
    if kind == "verb_agreement":                                # "mais importante que as instalações foi a equipe"
        return bool(re.search(r"(?<![\w-])(?:mais|menos)\s+[a-zà-ú]+\s+(?:do\s+)?que\s+[oa]s\s+[a-zà-ú]+\s+$", before, re.I))
    if kind == "repeated_word":                                 # "Par\ufeffa a modelagem": a mark nobody sees inside the word
        return before[-1:] in "\ufeff\u200b\u200c\u200d\u00ad" and bool(before)
    if kind == "plural_agreement":                              # "às minhas experiência e formação"
        return bool(re.match(r"(?:minhas|meus|suas|seus|nossas|nossos)\s", said, re.I) and re.match(r"\s+e\s+(?!(?:é|são|foi|foram|se|que|não|de|do|da|o|a|os|as)\s)[a-zà-ú]+(?<!s)(?![\w-])", after))
    return False


def _an_article_quotes(kind: str, text: str, a: int, b: int) -> bool:
    """v0.98: what was left of the wrong warnings in 360 scientific articles."""
    before, said, after = text[max(0, a - 160):a], text[a:b], text[b:b + 60]
    if _the_reading_explains(kind, before, said, after):
        return True
    if kind == "repeated_sentence":
        return bool(re.match(r"\s*\([A-ZÀ-Ý][\wÀ-ÿ]+[^()\n]{0,40},\s*(?:19|20)\d\d", after) or len(said.split()) < 16 and re.match(r"(?:Não\s+)?[Hh]ouve\s", said))      # the passage of a book, and its page; two results alike
    if kind == "plural_agreement":
        return bool(re.match(r"\s[sm](?![^\W\d_])", after)      # "dos anúncio s": the PDF broke the word
                    or re.match(r"[oa]s\s+[a-zà-ú]+[ae]$", said) and re.search(r"(?:[a-zà-ú]{3,}s\s+|[a-zà-ú]a,\s+)$", before) and re.match(r"\s*(?:\d{1,3}\s*)?[.;]|\s+e\s+(?:é|são|se)\s", after))      # "uma parte dos profissionais as pratica."; "ela os ilustra, os forma e é formada"
    if kind == "repeated_word":
        return bool(re.search(r"\((?:como|ex\.:?|p\. ex\.:?)\s+$", before)                        # "(como apenas apenas)": the example of a linguist
                    or re.fullmatch(r"([a-zà-ú]{1,2})\s+\1", said) and (before.rstrip()[-1:] in ("[", "(", "]") or after.lstrip()[:1] in ("]", ")") or said == "au au" or re.search(r"\([A-Z]\.\s?\d+\)", after))      # "[é é] (T.10)": speech copied out
                    or said == "ser ser" and re.search(r"(?<![\w-])(?:cada|o|um|do|ao|todo)\s+$", before))       # "melhor para cada ser ser o que é"
    if kind == "connective":
        return said.lower() == "em baixo" and bool(re.match(r",?\s+(?:e|ou|a|médio|moderado|regular)\s", after))
    if kind == "devido_a":                                      # "devido as variáveis serem qualitativas": "porque as variáveis são"
        return bool(re.match(r"\s+(?:[^\W\d_]+\s+){1,5}(?:serem|terem|estarem|haverem|ficarem)(?![\w-])", text[b:b + 120]))
    if kind == "number_noun":
        return bool(re.search(r"(?<![\w-])(?:nota|escala|zero)(?![\w-])", before, re.I)            # "zero significou nenhum incômodo e dez incômodo severo"
                    or said.lower().endswith(" taxa") and re.match(r"\s+[a-zà-ú]+[oe]s(?![\w-])", after))       # "oito taxa válidos": the plural of "táxon"
    if kind in ("missing_accent", "accent_in_context"):          # "ultima ratio", "historia peri phuseôs", "ante oculos"; "mas também o influencia": of "influência" it would be "a"
        return bool(re.match(r"\s+(?:magistra|ratio|peri|vitae|mundi|sacra|naturalis|animalium)(?![\w-])", after, re.I) or re.search(r"(?<![\w-])ante\s+$", before) and said == "oculos"
                    or re.fullmatch(r"(?:influ|experi|evid|refer|sent|pot|viv|silen|negoc)[a-z]*[ei]?ncia", said) and re.search(r"(?<![\w-])os?\s+$", before)
                    or said == "experiencia" and re.match(r"\s+(?:ou|e)\s+[a-zà-ú]+(?:ou|a|ava)(?![\w-])", after) and re.search(r"(?<![\w-])que\s+[oa]s?\s+$", before))
    if kind == "singular_crase":                                # "devido a junção delas não propiciarem": "porque a junção"
        return bool(re.search(r"devido\s+$", before) and re.match(r"\s+(?:[^\W\d_]+\s+){1,9}[a-zà-ú]{3,}(?:ar|er|ir)em(?![\w-])", text[b:b + 120]))
    if kind == "same_plural":                                   # "ela toma suas decisões influenciada pela posse": she
        return bool(re.search(r"(?<![\w-])(?:suas|seus)\s+[a-zà-ú]+s\s+$", before) and re.match(r"\s+(?:pel[oa]s?|por)(?![\w-])", after))
    if kind == "pronoun_place":                                 # "Você treinou? Me mostre": the questions that were asked
        return said[:1].isupper() and bool(re.search(r"(?<![\w-])[Vv]ocê(?![\w-])[^\n]*\?\s+$", before))
    return False


_OLD_IN_QUOTES = re.compile(r"(?<![^\W\d_])[a-zà-ÿ]*(?:aõ|oens|[aeiou]ct[aeiou]|[aeiou]p[çt][aeiouã]|ph[aeiou]|th[aeiou]|mm[aeiou]|nn[aeiou]|ll[aeiou]|oy|uy)[a-zà-ÿ]*(?![^\W\d_])")

_OF_THE_TIME = re.compile(r"(?<![^\W\d_])(?:[a-zà-ÿ]{2,}(?:aes|oens|eaes|çam|[aei]l-[oa]s?)|peor|h[ei]r[a-z]*mpt[a-z]*|elle|ella|elles|ellas|delle|della|aquelle|aquella|assucar|cousa|cousas)(?![^\W\d_])")


def _old_quotation(text: str, at: int) -> bool:
    """v0.93: in a quotation of an old book ("tão pouco satisfactoria a relação em que se acha o numero de escolares") the words are as they were printed.
    v0.98: with no quotation marks, when two or more words around are of the time ("catedraes", "convertel-os", "peor")."""
    from .spans import quotations
    if len(text) >= _A_WHOLE_TEXT:
        near = text[max(0, at - 400):at + 400]
        if len({m[0] for m in _OF_THE_TIME.finditer(near) if not oldspelling.is_current(m[0])}) > 1:
            return True
    for a, b in quotations(text):
        if a <= at < b:
            return any(not oldspelling.is_current(m[0]) and oldspelling.was_written_so(m[0]) for m in _OLD_IN_QUOTES.finditer(text[a:b]))
    return False


def _settled_by_the_text(found: list[dict], text: str) -> list[dict]:
    """Drops what the text itself explains: an expression it repeats ("os medida", 17 times in one article), a word of another language beside it,
    a letter written with the accent apart, a unit ("kg kg-1"), and preferences about how somebody spoke."""
    from collections import Counter

    from .text import fold
    says = Counter(fold(d["text"]).split()[-1] for d in found if d["type"] in ("plural_agreement", "number_clash") and d["text"].split())
    out, says_i = [], None
    for d in found:
        kind, a, b = d["type"], d["start"], d["end"]
        if len(text) >= _A_WHOLE_TEXT and kind in _SPOKEN_KINDS:
            says_i = len(_SAYS_I.findall(text)) if says_i is None else says_i
            if _somebody_speaks(text, a, b, says_i):
                continue
        if d["action"] == "preserve" or a == b:
            out.append(d)
            continue
        if text[b:b + 2] in ("[s", "[a", "[o", "[e") or "¿" in text[max(0, a - 120):a]:
            continue                                            # v0.91: "dos indígena[s]", an editor already put it right; "¿Y ahora? Ya os dije"
        if any(unicodedata.combining(c) for c in (text[max(0, a - 1):a] + text[b:b + 1])):
            continue
        if kind == "plural_agreement" and (d["text"].lower().split()[-1] in ("nao", "cada") or d["text"].lower().split()[-1] in ("mídia", "media") and re.search(r"os\s", d["text"])):
            continue                                            # "desde as cada vez mais raras vagas"
        if kind in ("plural_agreement", "number_clash") and says[fold(d["text"]).split()[-1]] > 2:
            continue
        if kind in _BESIDE_ANOTHER_LANGUAGE:
            near = [w for w in _beside(text, a, b) if w.islower()]
            if any(w in _FOREIGN_BESIDE or _FOREIGN_SHAPE.match(w) for w in near) and not (kind == "crase" and text[a - 2:a - 1].isdigit() or kind == "missing_accent" and spelling.surely_portuguese(text, a, b)):
                continue
        if kind == "repeated_word" and _UNIT_AFTER.match(text, b) or kind == "repeated_word" and d["text"].lower().split()[0] == "tanto" or kind == "missing_accent" and re.match(r"\s*[~=^]|_", text[b:]):
            continue
        if kind == "typo" and not typos.holds(text, a, b, _A_WHOLE_TEXT):
            continue
        if _second_reading_explains(kind, text, a, b) or _an_article_explains(kind, text, a, b) or _the_sentence_explains(kind, text, a, b):
            continue
        if kind in ("accent_in_context", "missing_accent", "esta_estar", "typo") and _old_quotation(text, a):
            continue
        if kind == "ter_existential" or kind == "pronoun_place" and d["text"][:1].isupper():
            line = text[text.rfind("\n", 0, a) + 1:(text.find("\n", b) + 1 or len(text) + 1) - 1]
            if _SAID_OR_QUOTED.search(line) or re.search(r"\([A-ZÀ-Ý][\w.]{0,14}\s*\d{0,3}\)\s*$", text[max(0, a - 24):a]):
                continue
            if kind == "ter_existential" and _SOMEBODY_SAID.search(line[:a - text.rfind("\n", 0, a) - 1]):
                continue                                        # v0.98: "Segundo a professora: Nós temos a disciplina. Tem aqueles que não gostam."
        if len(text) >= _A_WHOLE_TEXT and _an_article_quotes(kind, text, a, b):
            continue
        out.append(d)
    return out


# v0.71: on texts somebody had revised these were wrong in 10 of 24, 2 of 14 and 6 of 8 (docs/releases/v0.71/PLAN.md)
_NOTES = frozenset({"plural_agreement", "number_clash", "repeated_sentence", "missing_accent", "repeated_word"})


def _only_a_note(d: dict) -> dict:
    """A place to look at, with no form offered and nothing changed by itself."""
    return {**{k: v for k, v in d.items() if k != "fix"}, "class": "possible_contextual_error", "severity": "info", "confidence": "low", "action": "suggest",
            "message": d["message"] + "; a note only: this check is often wrong on revised text"}


def _artistic(context: dict | None, text: str) -> bool:
    from .longform import literary_policy
    from .router import genre_value
    genre = genre_value(context)
    conservative = bool(((context or {}).get("protections") or {}).get("conservative"))
    return literary_policy(text, genre, conservative=conservative)["policy"] != "default"


def _repeated_words(text: str, artistic: bool, informal: bool) -> list[dict]:
    """"O o": a doubled word that is no name, symbol, chant or label."""
    out = []
    for m in _REPEATED_WORD.finditer(text):
        word = m.group(1).lower()
        second = m.group(0).split()[-1]
        symbol = len(word) == 1 and word not in "oaeéà"
        # v0.8.1 DF-06: a one-letter label and the conjunction or article after it
        # ("os lotes C, E e G", "o lote A a ser enviado") differ in case; auto_fix
        # deleted the conjunction.
        label = len(word) == 1 and m.group(1) != second
        # integral round: a lower-case word before a capital mid-sentence is a word and the start of a name
        # ("são São Paulo", "é É Pequeno"); the other order ("Mas mas") is still a slip
        name_follows = m.group(1)[:1].islower() and second[:1].isupper()
        # v0.16 G3 (F1 of v0.15, published text): a capital mid-sentence before the same word in lower case is a
        # symbol or a name ("a razão Al/Na na pasta"); at the start of a sentence it is still a slip ("Mas mas")
        capital_first = m.group(1)[:1].isupper() and second[:1].islower()
        symbol_before = capital_first and _mid_sentence(text, m.start())
        # v0.23 T3 (v0.22 conference, "(Coturnix coturnix)"): a genus and its species may be the same word, and the
        # auto-fix cut the name. Inside a sentence a bracket opens in lower case, so the capital after it marks a name;
        # at the start of a sentence "Gallus gallus" and "Casa casa" look the same, and a person decides
        content = len(word) >= 4 and not _closed_class(word)
        name_in_bracket = capital_first and content and _bracket_inside_sentence(text, m.start())
        # v0.19 L4 (v0.18 conference, a quoted test message "teste teste teste"): a run of three or more is deliberate
        # (a test, a chant, an onomatopoeia); the doubled word is the slip
        same = re.escape(m.group(1))
        run = (re.match(r"[ \t]+" + same + r"\b", text[m.end():], re.I)
               or re.search(r"(?<![\w-])" + same + r"[ \t]+$", text[:m.start()], re.I))
        # v0.20 M4 (seventh conference set, "os telefones e e-mails"): the second word starts a hyphenated compound
        # ("e-mails", "pré-escola"), so it is a different word; the auto-fix would delete the conjunction
        compound = text[m.end():m.end() + 1] == "-"
        # v0.71: a subspecies ("A. sexdens sexdens"), the letter of a list ("integral; e e) percepções"), a name between quotation marks ("cação rola rola")
        ahead = text[m.end():m.end() + 1]
        named = (content and (re.search(r"(?<!\w)[A-Z]\.\s*$", text[:m.start()]) or ahead in ("”", '"', "»") and re.search(r"[“\"«][^”\"»\n]{0,25}$", text[:m.start()]))
                 or len(word) == 1 and (ahead == ")" or re.search(r"\d\s*$", text[:m.start()]) and re.match(r"\s*\d", text[m.end():]))      # "Figuras 1 e e 1f"
                 or len(word) == 1 and len(re.findall(r"(?<!\S)[^\W\d_](?!\S)", text[max(0, m.start() - 12):m.start()] + " " + text[m.end():m.end() + 12])) > 2       # v0.76: "A a e e a a e e", of a song
                 or word == "sapiens")
        spoken = word == "que" and (artistic or informal or _BEFORE_SPOKEN_QUE.search(text[:m.start()])
                                    or re.match(r"[^.!?…\n]*\?", text[m.end():]))
        if (word in LEGIT_REPEATS or spoken or symbol or label or name_follows or symbol_before or name_in_bracket or named or run or compound
                or (m.group(1)[:1].isupper() and second[:1].isupper())):
            # reduplicated names ("Dee Dee", "Boutros Boutros-Ghali"), grammatical pairs, symbols ("x x")
            continue
        if artistic:
            out.append(_d("literary_license", "repetition", "info", "medium", m.start(), m.end(), m.group(0),
                          "repeated word in literary or verse text: may be the author's choice", "none", "preserve"))
        elif informal:
            # "ruim ruim" in a review is emphasis as often as a slip: a person decides.
            out.append(_d("possible_contextual_error", "repeated_word", "info", "low", m.start(), m.end(), m.group(0),
                          f"'{m.group(1)}' repeated in informal text: emphasis or slip", "form only", "suggest"))
        elif capital_first and content:
            out.append(_d("possible_contextual_error", "repeated_word", "info", "low", m.start(), m.end(), m.group(0),
                          f"'{m.group(1)}' repeated: a slip or a scientific name (genus and species)", "form only",
                          "suggest"))
        else:
            # v0.35 T3 (decision of the maintainer): in published pages a third of the fixes made here spoiled the text ("a
            # densidade é o dobro da da Rússia", "a obra de de Momper"), and in v0.30 and v0.31 no sign told them apart
            out.append(_d("possible_contextual_error", "repeated_word", "minor", "medium", m.start(), m.end(), m.group(0),
                          f"'{m.group(1)}' repeated: usually a slip, but the sentence may need both ('o dobro da da Rússia')",
                          "form only", "suggest"))
    return out


def _redefined_acronyms(text: str) -> list[dict]:
    """One acronym with two expansions."""
    out = []
    defs: dict[str, set] = {}
    positions: dict[str, tuple] = {}
    for m in _ACRONYM_DEF.finditer(text):
        expansion = _expansion(m.group(1), m.group(2))
        if expansion is None:      # the words before the parenthesis do not spell the acronym
            continue
        defs.setdefault(m.group(2), set()).add(expansion)
        positions.setdefault(m.group(2), (m.start(), m.end()))
    if any(len(expansions) > 1 for expansions in defs.values()):        # v0.71: the name in the French quotation is no second definition
        from .ptbr import foreign_passages
        abroad = [(p["start"], p["end"]) for p in foreign_passages(text)]
        for m in _ACRONYM_DEF.finditer(text) if abroad else ():
            if any(a <= m.start() < b for a, b in abroad) and len(defs.get(m.group(2), ())) > 1:
                defs[m.group(2)].discard(_expansion(m.group(1), m.group(2)))
    for acronym, expansions in defs.items():
        if len(expansions) > 1 and _different_things(expansions, acronym):
            start, end = positions[acronym]
            out.append(_d("internal_contradiction", "acronym_redefined", "major", "medium", start, end, acronym,
                          f"{acronym} is introduced with different expansions: {sorted(expansions)}",
                          "terminology", "suggest"))
    return out


def _repeated_sentences(text: str, entries: list, artistic: bool) -> list[dict]:
    """A sentence, or a passage, that appears twice."""
    out = []
    seen: dict[str, int] = {}
    keys = [" ".join(entry.sentence.text.lower().split()) for entry in entries]
    again = None                    # v0.71: where the passage now being repeated goes on, and its warning: ten sentences in a row are one repetition
    for n, entry in enumerate(entries):
        key = keys[n]
        if len(key.split()) >= 6 and key in seen and not _is_a_label(entry.sentence.text):
            if again and again[:2] == (n, seen[key]):
                first = again[2]
                first.update(end=entry.sentence.end, text=text[first["start"]:entry.sentence.end], message="the same passage appears twice")
                again = (n + 1, seen[key] + 1, first)
                continue
            words, at, before = 0, n, seen[key]
            while at < len(keys) and before < n and keys[at] == keys[before] and words < _LONG_ENOUGH:
                words, at, before = words + len(keys[at].split()), at + 1, before + 1
            near, apart = n - seen[key] < 5, n - seen[key] > 1
            if (words < 10 if near else words < (18 if n - seen[key] < 7 else _LONG_ENOUGH) or text[:entry.sentence.start].rstrip(" ")[-1:] not in ("", "\n")) and apart and not artistic or keys[n - 2:n] == [key, key] or keys[n + 1:n + 3] == [key, key] or keys[n - 1:n] == keys[n + 1:n + 2] == [key] or not artistic and any(_inside_a_quotation(text, entries[k].sentence.start + 1) for k in (n, seen[key])):
                continue                # a passage and the place where it is quoted again
            if not artistic and _IS_QUOTED_NEXT.search(text[:entry.sentence.start]):
                continue                # v0.79: "Cury destaca que:", or the post before it, says that the passage is a quotation
            cls = "literary_license" if artistic else "possible_contextual_error"
            out.append(_d(cls, "repeated_sentence", "info" if artistic else "minor", "high", entry.sentence.start,
                          entry.sentence.end, entry.sentence.text, "the same sentence appears twice",
                          "none" if artistic else "redundancy", "preserve" if artistic else "suggest"))
            again = (n + 1, seen[key] + 1, out[-1])
        seen.setdefault(key, n)
    if len(out) >= _A_FORM and not artistic:                    # v0.100: a form gives the same instruction in each of its parts: one warning, and where the others are
        first, *others = out
        return [{**first, "message": f"{len(out)} passages appear twice: a form that repeats its instructions, or a part that was pasted twice",
                 "others": [[d["start"], d["end"]] for d in others]}]
    return out


_A_FORM = 4


def diagnose(text: str, context: dict | None = None, facts: list[str] | None = None) -> dict:
    """Typed diagnostics of the source. Each says what action is allowed:
    ``auto_fix`` (formal, high confidence; applied only by PROOFREAD and up),
    ``suggest`` (a person decides) or ``preserve``."""
    from . import ledger as ledger_mod
    from .router import infer_time_of_text
    artistic = _artistic(context, text)
    register_info = register_state(text, context)
    informal = register_info["value"] == "informal"
    unknown_register = register_info["value"] == "unknown"

    out = _repeated_words(text, artistic, informal)
    led = ledger_mod.build(text)
    for w in ledger_mod.weekday_conflicts(led):
        sentence = led.entries[w["sentence"]].sentence
        out.append(_d("internal_contradiction", "weekday_date_mismatch", "major", "high", sentence.start,
                      sentence.end, sentence.text, w.get("message", "weekday does not match the date"),
                      "facts", "suggest"))
    out += _redefined_acronyms(text)
    out += _repeated_sentences(text, led.entries, artistic)

    time_info = infer_time_of_text(text)
    if time_info["value"] == "pre_reform_orthography":
        out.append(_d("legitimate_choice", "historical_spelling", "info", "medium", 0, 0, ", ".join(time_info["evidence"]),
                      "pre-reform spelling: the text's time, not an error to modernise without a request",
                      "none", "preserve"))

    from .ptbr import foreign_passages, language_of
    language = language_of(text)
    foreign = []
    if language["value"] != "en":       # v0.10 CP11: Portuguese grammar is not checked on English text
        out += _grammar(text, informal, artistic, unknown_register)
        foreign = foreign_passages(text) if out else []
        out = [d for d in out if not any(p["start"] <= d["start"] < p["end"] for p in foreign)]
    out = _settled_by_the_text(out, text)
    out = [_only_a_note(d) if d["type"] in _NOTES and d["severity"] == "minor" and d["action"] != "preserve" else d for d in _kept_in_quotations(text, _beside_a_doubled_word(out, text))]
    seen_at = {}
    for d in out:                                                           # v0.77: "terminou a muito tempo", which two rules know
        seen_at.setdefault((d["type"], d["start"], d["end"], d.get("fix")), d)
    out = list(seen_at.values())
    out += _tense_mix(text, artistic)
    grounding = _grounding(text, facts, context)
    out += grounding["diagnostics"]
    out.sort(key=lambda d: (d["start"], d["class"]))
    for d in out:
        d["status"] = status_of(d, informal)
        d["recommend_edit"] = d["status"] == "ERROR_CONFIRMED"
        d["trust"], d["record"] = _trust(d["type"])
    counts = {c: sum(d["class"] == c for d in out) for c in CLASSES}
    return {"kind": "voznativa.diagnosis", "schema_version": SCHEMA_VERSION, "diagnostics": out,
            "register": register_info,
            "counts": {k: v for k, v in counts.items() if v},
            "statuses": {st: n for st in STATUSES if (n := sum(d["status"] == st for d in out))},
            "grounding": grounding["status"],
            "trust": {t: n for t in ("firm", "check", "unmeasured") if (n := sum(d["trust"] == t for d in out))},
            **({"language": language, "skipped": "Portuguese grammar checks: the text is in English"}
               if language["value"] == "en" else {}),
            "note": "diagnostics of the source; none is applied automatically except formal fixes in an "
                    "authorising mode. 'trust' says how the kind did in texts somebody had revised: 'firm' was wrong "
                    "in at most 8% of 10 readings or more, 'check' in more than that, 'unmeasured' was read fewer than 10 times; "
                    "read the sentence before passing on one that is not firm"}


# v0.100: three times the causes of the wrong warnings were put right one by one, and the rate of the next reading did not fall. What does carry over from
# one reading to the next is the kind: those that were right before are right again (docs/releases/v0.100/PLAN.md).
FIRM_WRONG, FIRM_READ = 0.08, 10


@lru_cache(maxsize=1)
def _record() -> dict[str, list[int]]:
    path = Path(__file__).resolve().parent / "data" / "diagnose_record.json"
    return json.loads(path.read_text(encoding="utf-8"))["types"]


def _trust(kind: str) -> tuple[str, dict]:
    """How far a kind of warning can be trusted, and the count behind it: how many were read, and how many of them were wrong."""
    wrong, read = _record().get(kind, (0, 0))
    return "unmeasured" if read < FIRM_READ else "firm" if wrong <= FIRM_WRONG * read else "check", {"read": read, "wrong": wrong}


# v0.9 CP4 (V09-GAP-08): grammar errors that standard Brazilian Portuguese grammars treat as
# errors in any formal text, detectable with high confidence from a few words around them.
# Each rule has controls in evals/v09/diagnose (clitic "os viu", invariable "os ônibus", numerals,
# "haviam chegado", "fazem dois trabalhos", "à mulher", "à vista"). In informal text they are
# suggestions; in literary text they are the author's choice.
_PLURAL_DETERMINERS = frozenset(
    "dos das nas aos às pelos pelas esses essas estes estas aqueles aquelas seus suas meus minhas nossos nossas "
    "teus tuas vários várias muitos muitas alguns algumas poucos poucas diversos diversas certos certas "
    "outros outras todos todas quaisquer tais".split())
_SENTENCE_START_ONLY = frozenset({"os", "as"})        # elsewhere they may be clitic pronouns ("ele os viu")
_CLITIC_ATTRACTORS = frozenset(
    "eu tu ele ela nós vós eles elas você vocês que não nunca jamais já se quem também só ainda sempre ninguém "
    "alguém tudo isso isto aquilo me te lhe nos vos lhes onde quando como porque".split())
# v0.17 K3: the imperfect with an accented hiatus (-ía, -íam: "os instruía", "as atraía") is a verb as much as -ia is.
# "baía" shares the ending, so "as baía" is no longer flagged: an accepted silent miss (docs/releases/v0.17/PLAN.md).
_VERB_ENDING = re.compile(r"(?:ou|eu|iu|aram|eram|iram|ava|avam|ia|iam|ía|íam|ará|erá|irá|arão|erão|irão|ei|amos|emos|"
                          r"imos)$")
# v0.10 CP7 (V010-GAP-15, real text: UD Portuguese-GSD test, 10 of 11 ERROR_CONFIRMED were false):
# a plural determiner that is a pronoun ("Outras estão", "muitos acharam", "esses foram", "outros
# tenham") or a clitic ("os ajudam") before a third-person plural verb or a form of ser/estar/ir.
_PLURAL_VERB = re.compile(r"(?:am|ram|vam|iam|rão|ão)$")
_VERB_FORMS = frozenset("foi é era será seria são estão vão dão têm vêm há tem vem pode podem deve devem "
                        "fica ficam ficou".split())
# Singular nouns in -em that a plural verb ending would hide ("muitos homem" must stay an error);
# -gem nouns (viagem, imagem, margem) are excluded by their ending.
_NOUN_IN_EM = frozenset("homem ordem jovem nuvem refém armazém desdém vintém harém item totem também alguém "
                        "ninguém bem trem".split())
_PRONOUN_DETERMINERS = frozenset("todos todas muitos muitas poucos poucas outros outras alguns algumas vários "
                                 "várias diversos diversas esses essas estes estas aqueles aquelas tais".split())
# v0.20 M3 (v0.19 conference, "tendo alguns assinalado"): in a compound tense with the subject after the auxiliary,
# the pronoun sits between a form of ter/haver (a closed list) and a masculine singular participle. Without the
# auxiliary the ending says nothing: many nouns end in -ado or -ido ("alguns resultado" stays an error).
_TER_HAVER = frozenset("ter tendo tido tem têm tinha tinham tive teve tivemos tiveram tiver tiverem tivesse tivessem "
                       "tenha tenham terá terão teria teriam terem haver havendo havia haviam há hão houve houveram "
                       "houver houverem houvesse houvessem haja hajam haverá haverão haveria haveriam haverem".split())
_MASCULINE_PARTICIPLE = re.compile(r"(?:ado|ido|ito|eito|osto|erto)$")
_NOUN_IN_AO = frozenset("mão irmão cidadão órgão órfão cão pão chão grão mamão limão sertão alemão "
                        "cristão pagão capitão escrivão".split())
_PREP_BEFORE_ARTICLE = frozenset("de em para com por sobre entre sem até após contra perante todos todas".split())
_NOT_A_NOUN = frozenset(
    "que quais quanto quantos quantas qual cujo cuja mesmo mesma demais seguinte próprio própria um uma dois duas três "
    "quatro cinco seis sete oito nove dez onze doze treze catorze quatorze quinze dezesseis dezessete dezoito dezenove "
    "vinte trinta quarenta cinquenta sessenta setenta oitenta noventa cem cento duzentos duzentas mil milhão milhões "
    "e ou nem mas de a o em por para com sem se não já ainda mais menos muito pouco bem mal quem onde quando como "
    "dele dela deles delas nele nela isso isto aquilo outro outra tal "
    # v0.10 CP7: adverbs after a determiner in edited text ("dos cerca de 60", "às quase", "as então")
    "cerca quase então apenas só somente ainda sempre também "
    # v0.18 K3: the closed class of adverbs of place ("todos acima", "todos ali")
    "acima abaixo adiante atrás aqui ali lá cá além aquém dentro fora perto longe "
    # v0.19 L3: the closed class of adverbs of time ("Esses agora terão", "todos hoje"); "tarde" and "logo" are
    # nouns too ("as tarde", "os logo") and stay out
    "agora hoje ontem amanhã outrora nunca jamais cedo enfim "
    # v0.20: the intensifier before an adverb or adjective ("outras bastante tardiamente"); plural "bastantes" agrees
    "bastante".split())
_NUMBER_WORDS = re.compile(r"\d")
# integral round (I-18, published texts of three corpora): what follows a plural determiner and is not a noun, by word
# class, never by a list of nouns or verbs. A closed class (pronouns, demonstratives, contractions, a few adverbs) by
# list; verb forms and adverbs by ending; "os"/"as" before an infinitive are the object pronoun ("para os apreciar").
_FUNCTION_WORDS = frozenset(
    "lhe lhes lho lha lhos lhas me te se nos vos o a lo la esse essa esses essas isso este esta isto aquele aquela "
    "aqueles aquelas aquilo naquele naquela neste nesta nesse nessa daquele daquela deste desta desse dessa della dellas "
    "delle delles nella nellas nelle aquelle aquella aquelles aquellas assim tão tanto pela pelo pelas pelos dentre "
    "entre mui muito muita ainda já dous cincoenta".split())
_INFINITIVE = re.compile(r"(?:ar|er|ir|or|êr|ôr)$")
_VERB_OR_ADVERB_END = re.compile(r"(?:sse|ssem|ára|êra|íra|aria|eria|iria|ariam|eriam|iriam|avão|ião|ndo)$")
# v0.18 K3: an adverb in -mente after any plural determiner ("dos aproximadamente"); a stem of four letters or more,
# so a noun with a short stem stays a noun ("as semente", "das semente")
_ADVERB_IN_MENTE = re.compile(r"^\w{4,}mente$")
# after "que", "não", "ele"... a following word that cannot be a verb makes "os"/"as" an article again ("que as
# aparência"): a nominal suffix only. A final -o is not one: the first person singular ends in -o ("que os amo", "os
# tenho"), and reading it as a noun made correct text an error (I-18, measured)
_NOMINAL_END = re.compile(r"(?:ência|ância|dade|agem|ismo)$")
# v0.16 G3 (F1 of v0.15, published text of the fresh conference set): by spelling, a word no Portuguese singular
# noun is. Letters and a digraph no native word has (k, w, y, "th": "as fake news", "dos think tanks", "aos advocacy")
# and the Latin plurals of scientific prose ("os loci"): a closed class of foreign plurals, not a list of nouns.
_FOREIGN_SPELLING = re.compile(r"[kwy]|th")
# v0.19 L3 (v0.18 conference, "as big techs"): a plural with a consonant other than "n" before the final "s" is one
# no Portuguese word has ("techs", "foods", "chips"); after it, the word before is the modifier of a foreign compound
_FOREIGN_PLURAL = re.compile(r"[^\Waeiouáéíóúâêôãõàns]s$")
# v0.20 C1 (historical stratum, "seus pseudo Irmãos"): a prefix written apart from its noun is invariable; the
# plural is on the next word. Only when that word is plural, so "os pseudo irmão" is still an error.
_SEPARATE_PREFIX = frozenset("pseudo ex vice recém pré pós pró semi neo anti auto mini multi ultra extra super".split())
_LATIN_PLURAL = frozenset("loci foci stimuli alumni nuclei radii fungi bacilli taxa genera corpora strata "
                          "amici".split())       # v0.20: "os amici curiae" (law abstracts)
# A paroxytone ending in an unstressed diphthong carries a written accent before it ("família", "prévia", "início",
# "água"); the imperfect in -ia never does ("fazia", "copia"). Such a word is a noun or an adjective, so "as prévia"
# after "que" is an article again (an F1 miss of v0.15: the -ia of the imperfect hid it).
_ACCENTED_DIPHTHONG = re.compile(r"[áéíóúâêô][^áéíóúâêôãõ]*[iu][aeo]$")
_ANGLICISM_END = re.compile(r"(?:ware|ing|er|ion|ment|ness|ity|ow|ay|ey|ck|sh|th)$")
_FAZER_TIME = re.compile(
    r"\b(fazem|faziam|fizeram|farão)\s+((?:\d+|um|uma|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|vinte|"
    r"trinta|alguns|algumas|muitos|muitas|vários|várias|poucos|poucas|uns|umas)\s+(?:anos?|meses|mês|dias?|semanas?|"
    r"horas?|minutos?|décadas?|séculos?))\b", re.I)
# v0.33 T3: a plural "fazer" with a length of time is wrong only when the time went by ("fazem dois anos que saiu"); with
# somebody doing it the plural is right ("as mulheres fazem 30 anos", "os deputados fizeram um minuto de silêncio")
_TIME_WENT_BY = re.compile(r"(?:\s+e\s+(?:mei[oa]|\w+\s+(?:anos?|mes(?:es)?|mês|dias?|semanas?|horas?|minutos?)))?,?\s+(?:que|desde)\b", re.I)
_TIME_DONE = re.compile(r"\s+(?:antes|depois|atrás|de\s+(?!que\b)\w+)", re.I)
_SOMEBODY_BEFORE = re.compile(r"(?:s|\b(?:que|quem|quando|ambos|gente))[ \t]+$", re.I)
_PRONOUN_BEFORE = re.compile(r"\b(?:eles|elas|vocês|ambos|ambas)[ \t]+$", re.I)
_CLAUSE_OPENS = re.compile(r"(?:^|[—–.!?:]\s*)(?:já[ \t]+)?$", re.I)
_HAVER_EXIST = re.compile(
    r"\b(houveram|haviam|haverão|haveriam|hajam)\s+((?:\d+|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|"
    r"muitos|muitas|vários|várias|poucos|poucas|alguns|algumas|diversos|diversas|inúmeros|inúmeras|tantos|tantas)\b)",
    re.I)
# v0.9 CP8 dogfood: "houveram/haverão/hajam" are existential before any noun phrase, not only before a
# quantifier ("Houveram atrasos"); the exceptions are "houveram de/por bem" and the auxiliary + participle.
_HAVER_ALWAYS = re.compile(r"\b(houveram|haverão|hajam)\s+(?!de\b|por\b)([^\W\d_]+)", re.I)
# v0.33 T3: "haver" that is not "existir": the wish "bem hajam", and the auxiliary, also with words between ("hajam concluído",
# "hajam legitimamente recusado", "haviam alguns alunos saído", "haverão te ouvir", "houveram os reis de partir")
_WISH_BEFORE = re.compile(r"\b(?:bem|mal)[ \t]+$", re.I)
_HAVER_AUXILIARY = re.compile(
    r"\s+(?:(?:me|te|se|lhes?|nos|vos)\s+[^\W\d_]+[aeio]r\b|d['’]"
    r"|(?:[oa]s\s+(?:[^\W\d_]+s\s+){1,4}|(?:já|sempre|também|ainda|então|logo)\s+)?(?:de|que)\s+[^\W\d_]+[aeio]r\b"
    r"|(?:[^\W\d_]+s\s+){0,3}(?:(?:[^\W\d_]+mente|já|sempre|também|ainda|nunca)\s+)?"
    r"(?!(?:devido|mercado|estado|lado|sentido)\b)(?:[^\W\d_]+(?:ado|[ií]do)|[^\W\d_]*vindo|visto|dito|feito|posto|escrito|aberto|"
    r"ganho|gasto|pago)\b)", re.I)
# A slip agrees with a plural ("houveram atrasos"). Before a singular the plural verb has a subject, and "haver" is to get or to
# have ("houveram vista da ilha", "que deste hajam privilégio"). These words say nothing about the number of what comes next.
_NO_NUMBER = frozenset("a à ao até bem cerca com como de desde do durante em entre foram já logo mais na nem no não nele nela para pela pelo por quase "
                       "que sem sempre sim sob sobre só tanto tão também um uma ainda aqui ali então hoje ontem agora lá nunca "
                       "nenhum nenhuma muito muita pouco pouca bastante".split())
_SINGULAR_GROUP = re.compile(r"\s+(?:a\s+(?!respeito\b|partir\b)|uma?\s+(?!s[ée]rie|por[çc][ãa]o|total|número|conjunto|punhado))[^\W\d_]+", re.I)


# What is a slip today and was how one wrote before the reforms
_OF_OLD_BOOKS = frozenset({"fixed_expression", "tras_traz", "word_division", "word_form", "male_crase", "why_form", "onde_aonde", "look_alike", "singular_accent",
                           "near_word", "connective", "haver_modal", "verb_first", "number_noun",
                           "written_apart", "old_hyphen", "old_accent", "article_gender", "typo", "lost_r", "comma_after_joint", "which_number", "pronoun_place", "self_agreement", "subject_comma", "half_adverb", "time_where", "singular_crase", "tampouco", "long_participle", "thousand_gender", "subjunctive", "relative_preposition", "whose_alone", "same_plural", "clitic_hyphen"})


# v0.70: the forms of these kinds are read by ``compare`` before anybody sees them. Mending the reading case by case left one form in
# 7,400 that ``compare`` took for another number, another name or a path ("semi-duplicados", "pré-/pós processador")
_READ_BEFORE_OFFERING = frozenset({"written_apart", "old_hyphen", "old_accent", "article_gender", "typo", "lost_r", "comma_after_joint", "which_number", "pronoun_place", "verb_form", "subject_verb", "self_agreement", "pleonasm", "subject_comma",
                                  "singular_crase", "distance_a", "tampouco", "long_participle",
                                  "owner_number", "bastante_plural", "thousand_gender", "subjunctive",
                                  "relative_preposition", "vir_form", "same_plural", "whose_alone", "sent_plural", "clitic_hyphen"})


def _reads_the_same(sentence: str, start: int, end: int, fix: str) -> bool:
    """Whether ``compare`` lets the sentence pass with the form in its place. A changed quotation does not count: the warning says that
    a person decides about it. The sentence is enough, and costs a tenth of the paragraph."""
    from .compare import compare
    a, b = 0, len(sentence)
    if b > 3000:                                                # a table read as one sentence: the words around are enough
        a, b = sentence.rfind(" ", 0, max(0, start - 1200)) + 1, sentence.find(" ", min(b - 1, end + 1200))
        b = len(sentence) if b < 0 else b
    report = compare(sentence[a:b], sentence[a:start] + fix + sentence[end:b])
    return not any(i["severity"] == "critical" and i.get("type") != "quote" for i in report["issues"])


_HAVER_FIX = {"houveram": "houve", "haviam": "havia", "haverão": "haverá", "haveriam": "haveria", "hajam": "haja"}
_FAZER_FIX = {"fazem": "faz", "faziam": "fazia", "fizeram": "fez", "farão": "fará"}
_CRASE = re.compile(r"\bà\s+(partir\b|pé\b|cavalo\b|prazo\b|ele\b|eles\b|você\b|vocês\b|"
                    r"[^\W\d_]+(?:ar|er|ir)\b)", re.I)
# v0.55: words that never take the feminine article "à" holds ("entregue à essa oficina", "acima de 20 kg" written "superior à 20 kg",
# "peças à serem trocadas"). Left out, because they are right: an hour ("à 1h", "à uma da tarde"), an ordinal ("à 12ª Vara"), a name
# that starts with a digit ("à 3M") and "saiu à toda".
_UNITS = r"(?-i:[kcmµnd]?[mgLlJWNVAK]|[kMG]?Hz|k?[Pp]a|kcal|cal|[mµ]?mol|ppm|rpm|min|seg|kWh|kDa|h?a)"
_NO_ARTICLE = re.compile(             # "às 10 horas" and "às 95 escolas" are right: a number rules out only the singular
    r"\b(?P<a>às?)\s+(?:"
    r"(?P<det>ess[ae]s?|est[ae]s?|isso|isto|elas?|quem|cada|qualquer|quaisquer|algu(?:ma|mas|ém)|nenhuma|ninguém|cuj[ao]s?|um|"
    r"tod[ao]s?(?=\s+(?!velocidade|pressa|força|prova|hora)[^\W\d_])|uma(?!\s*(?:e\s+(?:meia|quinze|vinte|dez|cinco|quarenta|trinta)|da\s|horas?\b|em\s+ponto|[^\w\s]|$)))\b"
    r"|(?P<verb>[^\W\d_]*[aei]rem)\b"
    r"|(?<=[àÀ]\s)(?P<num>\d+(?:[.,]\d+)*)(?=\s*(?:%|°|º\s?C)|" + _UNITS + r"\b(?!\s*ª)|\s+(?!hs?\b|horas?\b|º|°|ª)|[,;.)]?(?:\s|$)))", re.I)
_CRASE_PLURAL = re.compile(r"\bà\s+(?P<word>[a-zà-ú]{2,}(?:as|os|ns|[õã]es|[aeo]is|[dtr]es))\b")
_NOT_A_PLURAL = frozenset("communitas humanitas societas civitas mais das dos nas nos pelas pelos demais aids herpes diabetes pelvis pélvis bílis cútis íris práxis sífilis cannabis ônibus "
                          "trois antes depois três dois menos simples reis atrás através lápis".split())
# "compra-la": the infinitive that loses its "r" before "-lo" keeps the stress in writing. Not "devemo-lo" (nós), nor "ama-lo-á"
_LOST_ACCENT = re.compile(r"(?<![\w-])(?P<stem>[^\W\d_]*[^\W\d_aeiouAEIOU](?P<vowel>[aeAE]))-(?:l[ao]s?|L[AO]S?)\b(?!-)")
# v0.57: "devido as chuvas" asks for "às". Not "é devido o pagamento" (it is owed), nor "o devido"
_DEVIDO = re.compile(r"\bdevido\s+(?P<a>os?|as)\s+(?=[^\W\d_])", re.I)
_OWED = re.compile(r"(?:\b(?:é|são|foi|foram|era|eram|será|serão|seria|seriam|seja|sejam|fosse|ser|sendo|sido|for|fica|ficou|torna-se|tornou-se|considerad[oa]|julgad[oa]|reconhecid[oa]|não|ainda|"
                   r"também|o|do|ao|no|seu|valor|quem|que|somente|só)\s+(?:(?:n[ãa]o|ainda|também|só)\s+)?)$", re.I)
# "devido o preço subiu": a clause of its own ("porque", "já que"), where "ao" alone does not mend the sentence
_OWED_CLAUSE = re.compile(r"\s+(?:[^\W\d_]+\s+){1,2}[^\W\d_]{2,}(?:aram|eram|iram|avam|iam|ou|eu|iu)\b|[^.;:,()]{3,70}?\s(?:ser|serem|estar|estarem|ter|terem|haver|haverem|[^\W\d_]{2,}[aei]rem)\b", re.I)      # "devido as variáveis deste estudo serem": v0.93
_HOW_MANY = (r"(?:(?:cerca|mais|menos|pouco mais|aproximadamente)\s+(?:de\s+)?)?(?:\d+(?:[.,]\d+)?(?:\s+(?:mil|milhões\s+de|bilhões\s+de))?|uma?|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez|doze|quinze|"
             r"vinte|trinta|quarenta|cinquenta|cem|muit[oa]s?|pouc[oa]s?|algu(?:ns|mas)|vári[oa]s|tant[oa]s)")
_AGO = re.compile(rf"(?<![\w-])(?P<a>a)\s+{_HOW_MANY}\s+(?:anos?|m[eê]s(?:es)?|dias?|semanas?|décadas?|séculos?|milênios?|horas?|minutos?|tempo)\s+atrás\b", re.I)
_LONG_AGO = re.compile(r"(?<![\w-])(?P<a>a)\s+(?:muito tempo|muitos anos)\b(?!\s+(?:atrás|de\s+(?:pris|cade|recl|dist|dete|trabalho)))", re.I)
# "em relação a duas semanas atrás", "de 25 a 30 mil anos atrás", "remonta a alguns anos atrás": here "a" is right
_TO_THEN = re.compile(r"(?:\b(?:relação|comparad[oa]s?|comparação|comparando|compara-se|frente|igual|iguais|semelhantes?|similar(?:es)?|idêntic[oa]s?|equivalentes?|anterior(?:es)?|posterior(?:es)?|inferior(?:es)?|superior(?:es)?|"
                      r"remet\w+|remont\w+|cheg\w+|estimad[oa]s?|datad[oa]s?|volt\w+|retorn\w+|retroced\w+|regress\w+|viaj\w+|recu\w+|lev\w+|refer\w+|pertenc\w+|sobreviv\w+|resist\w+|devido|graças|condenad[oa]s?|daqui|daí|dali|até|e|ou|do que)|\d|%|\b(?:mil|milhões|bilhões|dois|três|quatro|"
                      r"cinco|seis|sete|oito|nove|dez|vinte|trinta|quarenta|cinquenta|cem|anos|meses|semanas|dias|horas|minutos))[\s…\u200b]*$", re.I)
# "os mesmo artigos", "as primeira notícias": the adjective lost its "s". Not "das outra será" nor "as primeira e segunda leis"
_LOST_S = re.compile(r"\b(?P<det>os|as|dos|das|aos|às|pelos|pelas)\s+(?P<adj>mesm[oa]|própri[oa]|outr[oa]|primeir[oa]|últim[oa]|nov[oa]|principal)\s+(?P<noun>[a-zà-ú]{3,}s)\b")
# "existe algumas diferenças"
_ONE_VERB = re.compile(r"\b(?P<verb>existe|existia|existiu|existirá)\s+(?P<many>dois|duas|três|quatro|cinco|muit[oa]s|vári[oa]s|algu(?:ns|mas)|divers[oa]s|inúmer[oa]s|pouc[oa]s)\s+(?!(?:vezes|anos|dias|meses|horas|semanas)\b)(?P<noun>[a-zà-ú]{3,}s)\b", re.I)
_THEY_EXIST = {"existe": "existem", "existia": "existiam", "existiu": "existiram", "existirá": "existirão"}
_TIME_WORDS = frozenset("anos meses dias semanas décadas séculos horas minutos tempos".split())
_TIME_AHEAD = re.compile(r"\s*(?:(?:bom|certo|longo)\s+tempo|tempo)\b|\s*(?:mil\s+|milhões\s+de\s+|bilhões\s+de\s+)?(?:anos?|m[eê]s(?:es)?|dias?|semanas?|décadas?|séculos?|minutos?|segundos?)\b", re.I)
_FRENCH_YEARS = re.compile(r"\s*(?:ans|mois|jours|heures|euros)\b")
_MONTH_AHEAD = re.compile(r"\s*(?:º\s*)?de\s+(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b", re.I)
_DATE_BEHIND = re.compile(r"\d(?:º|ª)?(?:\s+de\s+[^\W\d_]+)?(?:\s+de\s+\d{4})?\s*$")
_FROM_THE = re.compile(r"\bda\s+(?:[^\W\d_]+\s+)?\d+(?:[.,]\d+)?\s*$", re.I)
# "resumos anteriores à 1.3.0", "da 1.2.0 à 2.0.1": the version. Not a date ("de 1.3.2024 à 5.3.2024") nor thousands ("à 1.300.000")
_VERSION = re.compile(r"(?!\d\d?\.(?:0?[1-9]|1[0-2])\.(?:\d\d|\d{4})$)(?!\d{1,3}(?:\.\d{3})+$)\d+(?:\.\d+){2,}$")
# A number may stand for a feminine noun left unsaid ("a carreira 784 e à 786", "promovido à 3. Liga", "vinculado à 15a. Região"). It is
# certain only when it ends a range ("de 1912 à 1916"), carries a unit or a plural noun ("à 300 cópias"), or is a year.
_ORDINAL_AHEAD = re.compile(r"\s*(?:ª|º(?!\s?C\b)|a\b)")
_NUMBERED_NAME = re.compile(r"\.\s*[A-ZÀ-Ú]")
_RANGE_BEHIND = re.compile(r"(?:\d(?:\s*(?:%|°\s?C?|º\s?C?))?|\b(?:um|dois|duas|três|quatro|cinco|seis|sete|oito|nove|dez))(?:º?\s+de\s+[^\W\d_]+(?:\s+de\s+\d{4})?)?\s+$", re.I)
_LONE_YEAR = re.compile(r"(?:1[5-9]|20)\d\d$")
_COUNTED_AHEAD = re.compile(r"\s*(?:%|°)|\s*º\s?C|\s*" + _UNITS + r"\b|\s+(?:mil|milh(?:ão|ões)|bilh(?:ão|ões)|[^\W\d_]+s)\b(?!\s*ª)")
# "tentou reverte-la" is an infinitive; "Chuck tenta-lo" meant "tenta-o". Only what asks for an infinitive makes it certain
_ASKS_INFINITIVE = re.compile(
    r"(?:para|pra|de|em|sem|por|ao|após|até|como|onde|(?:te[nm]h?o?|têm|tinham?|tive(?:ram|r)?|teve|terá|teria|ter|temos|do)\s+(?:de|que)|"
    r"po(?:de|ss)\w*|pud[ei]\w*|pôde|dev[eio]\w*|quer\w*|quis\w*|queir\w*|vou|vais?|vão|vamos|ia[ms]?|ir|irei|irás?|irão|iremos|iria[ms]?|indo|foram|fui|"
    r"venho|vimos|consegu\w*|consig\w*|tent(?:ar|ou|ei|o|am|aram|e|em|amos|ando|ava|avam|aria|ará|arei)|pretend\w*|precis(?:ar?|o|am|amos|ou|ava|avam|as|ará|aria|aremos)|"
    r"decid\w*|resolv\w*|procur\w*|busc\w*|sei|sab\w*|costum\w*|basta(?:va)?|conv[ée]m|cabe|vale|adianta|sugiro|recomendo|promet\w*|é|era|seria|desej\w*|prefer\w*|prefir\w*|cogit\w*|ous\w*|"
    r"(?:im)?possível|(?:des)?necessário|(?:in)?conveniente|difícil|fácil|melhor|inviável|(?:in)?correto|(?:in)?justo|bom|importante)$", re.I)
_BETWEEN = re.compile(r"(?:não|nunca|também|só|apenas|somente|sempre|mesmo|mais|já|sim|então|logo|\w+mente)$", re.I)
_INFINITIVE_NEAR = re.compile(r"(?!(?:mulher|lugar|qualquer|sequer|militar|popular|\w*familiar|singular|escolar|titular|similar|celular|exemplar|"
                              r"açúcar|caráter|líder|câncer|prazer|repórter|regular|particular|hambúrguer)$)(?:\w{2,}[aei]r|pôr|\w*[áêí]-l[ao]s?|\w+[aei]r-\w+)$", re.I)


def _infinitive_expected(before: str) -> bool:
    """What comes before "compra-la": does it ask for an infinitive ("quero", "para", "comprar e")?"""
    words = re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*|[^\w\s]", re.split(r"[.!?;:]\s", before)[-1])
    while words and _BETWEEN.match(words[-1]):
        words.pop()
    if not words:
        return False
    if words[-1].lower() == "a":                                        # "a ajudá-lo", but "Rigby a ignora-la" says the pronoun twice
        return len(words) > 1 and not words[-2][0].isupper() and words[-2].lower() not in ("ele", "ela", "eles", "elas", "que", "não", "eu", "você")
    if words[-1].lower() in ("e", "ou", ","):
        return any(_INFINITIVE_NEAR.match(w) for w in words[-13:-1])
    return bool(_ASKS_INFINITIVE.match(" ".join(words[-2:])) or _ASKS_INFINITIVE.match(words[-1]))


_TU_BEFORE = re.compile(r"\btu\s+(?:\S+\s+)?$", re.I)
# v0.24 T3 (v0.23 conference, "relacionadas à escolar"): with these endings the infinitive is the open class; the
# adjectives in -ar and the nouns a feminine article may take are a small one, listed here. Until then every word was
# a verb and the auto-fix removed a correct crase ("entregue à líder").
_CRASE_NOMINAL = frozenset(
    # feminine nouns and nouns of two genders
    "mulher colher líder repórter mártir chanceler prócer chofer liminar preliminar influencer youtuber streamer "
    "gamer rapper trader manager freelancer promoter popstar superstar newsletter outsider insider stakeholder "
    "cheerleader bartender performer premier dealer "
    # prefixes written apart before a feminine noun ("à super terça-feira": first conference of v0.24)
    "super hiper inter "
    # adjectives in -ar (some are nouns too); no usual verb has the form
    "escolar familiar popular particular singular irregular similar peculiar exemplar espetacular vulgar secular "
    "milenar basilar elementar rudimentar salutar titular parlamentar consular hospitalar domiciliar curricular "
    "vestibular cautelar nuclear linear solar lunar polar bipolar estelar insular peninsular perpendicular angular "
    "retangular quadrangular ímpar díspar celular molecular muscular vascular valvar pulmonar ocular lombar medular "
    "ganglionar glandular foliar radicular axilar mamilar testicular jugular maxilar alveolar capilar patelar "
    "escapular clavicular cerebelar ventricular auricular vesicular folicular orbicular fascicular tubular nodular "
    "globular acicular lacunar tegumentar crepuscular ciliar cupular asilar molar colunar apolar coclear panicular "
    "ligamentar palmar valvular biliar subliminar corpuscular pendular lenticular trabecular balnear lamelar "
    "ulnar".split())
# endings of English nouns ("designer", "speaker", "trainer", "blogger") that no Portuguese verb has
_FOREIGN_ER = re.compile(r"(?:[kwy]er|nner|gger|gner|sher|iner)$")
# the same adjectives behind a prefix ("cardiovascular", "multidisciplinar"); a closed list of prefixes, so a verb with
# the same ending stays a verb ("assimilar", "consolar", "delinear")
_CRASE_PREFIXED = re.compile(
    r"^(?:inter|multi|pluri|trans|extra|intra|peri|cardio|cerebro|neuro|osteo|micro|macro|uni|tri|mono|bi|sub|supra|"
    r"infra|semi|anti|atrio|bio|foto|dorso|poli|peridomi|agro|socio|para|pre|pos)"
    r"(?:escolar|familiar|curricular|disciplinar|celular|molecular|muscular|vascular|ventricular|articular|ocular|"
    r"nuclear|linear|lunar|solar|domiciliar|hospitalar|parlamentar|consular|lombar|angular|alimentar|capsular|pulmonar|"
    r"valvar|coclear|ligamentar)$")
# an adjective or noun that is an infinitive as well: alone it is read as the noun ("dado à auxiliar de cozinha");
# before what may be an object ("à regular o preço") a person decides
_CRASE_HOMOGRAPH = frozenset("auxiliar militar regular alimentar complementar suplementar disciplinar tutelar "
                             "cultivar".split())
# homographs that are verbs more often ("voltou a circular", six of seven in the read texts): always a suggestion
_CRASE_MOSTLY_VERB = frozenset("circular articular modular regulamentar veicular sedimentar protocolar laminar "
                               "granular salivar".split())


def infinitive_after_accent(word: str) -> bool:
    """Whether the word after "à" can only be a verb ("à falar"): not an adjective or noun with that ending, a prefix
    written apart, a foreign noun or a word that is both."""
    word = word.lower()
    return bool(re.search(r"(?:[aei]r|por)$", word)) and not (
        word in _CRASE_NOMINAL or word in _CRASE_HOMOGRAPH or word in _CRASE_MOSTLY_VERB
        or _CRASE_PREFIXED.search(word) or _FOREIGN_ER.search(word))


_OBJECT_START = frozenset(
    "o a os as um uma uns umas meu minha meus minhas teu tua teus tuas seu sua seus suas nosso nossa nossos nossas este "
    "esta estes estas esse essa esses essas aquele aquela aqueles aquelas isso isto aquilo todo toda todos todas cada "
    "outro outra outros outras algum alguma alguns algumas".split())
# v0.22 P3 (v0.21 conference, "refere-se à regular participação"): a word in -ar/-er/-ir before a feminine noun is an
# adjective ("à singular moléstia"); crase before an adjective exists only with a feminine noun after it
_FEMININE_NOUN_END = re.compile(r"(?:a|ção|são|dade|gem|ude|ice|ie|ez|ise)$")
# a determiner after the infinitive is its object ("à usar a", "à fazer uma", "à ver nossa")
_FEMININE_DETERMINERS = frozenset("a à da na pela uma numa duma sua minha tua nossa vossa dela esta essa aquela desta "
                                  "dessa daquela nesta nessa naquela toda cada outra alguma nenhuma certa qualquer tal "
                                  "mesma própria".split())
# v0.10 CP4 (V010-GAP-09). "daqui há" mixes the future preposition with the past "há": a spelling
# error in any written register (controls: "daqui a dois dias", "há doze anos").
_DAQUI_HA = re.compile(r"\b(daqui)\s+(há)\b", re.I)
_SUBJUNCTIVE = re.compile(r"\b(seje|sejem|esteje|estejem)\b", re.I)
_SUBJUNCTIVE_FIX = {"seje": "seja", "sejem": "sejam", "esteje": "esteja", "estejem": "estejam"}
_MENAS = re.compile(r"\b(menas)\b", re.I)
# "pra mim fazer": the standard asks "para eu fazer", but "difícil para mim aceitar" is grammatical
# (for me, to accept): never formal_error, only context-dependent or an informal variant.
_PARA_MIM = re.compile(r"\b(pr?a(?:ra)?\s+mim)\s+([^\W\d_]+(?:ar|er|ir|or))\b", re.I)
# v0.36 T3 (v0.34: 162 of 192 warnings were false): "para mim por e-mail" has no verb; "para mim, apagar isso é um absurdo" is
# an opinion, with or without the comma; and after a judgement the infinitive is what is judged ("é difícil para mim aceitar").
_NOT_INFINITIVE = frozenset("por qualquer quer sequer prazer lugar lazer par lar ar mar bar caráter regular".split())
_VERB_IN_POR = re.compile(r"^(?:com|decom|recom|pro|ex|dis|indis|su|pressu|im|o|contra|re|trans|inter|de|sobre|justa|ante|pre)por$")
_OPINION = re.compile(r"(?:^|[^\w\s%)\]]|[:;=]-?\)|\bpelo\s+menos|\b(?:e|mas|que|porque|pois|pq|enfim|ou|se|como|assim|já|então|porém|logo|embora|ainda|apesar\s+de|"
                      r"contanto|isso|quando|enquanto))\s*$", re.I)
_JUDGEMENT = (r"\b(?:d?if[ií]c(?:il|eis)|dificílim[oa]|f[áa]c(?:il|eis)|(?:im)?poss[ií]ve(?:l|is)|important\w+|necess\w+|in[úu]til|[úu]til|boa|bom|"
              r"ótim[oa]|melhor|pior|ruim|chat[oa]|trist\w+|dur[oa]|penos[oa]|dolor\w+|\w*agrad[áa]vel|estranh[oa]|natural|normal|comum|"
              r"especial\w*|essencial|fundamental|crucial|interessante|\w+ificante|emocionante|indiferente|diferença|complicad[oa]|simples|"
              r"honr\w+|prazer\w*|sonho|milagre|surpresa|desafi\w+|alegria|al[íi]vio|privil[ée]gio|orgulho|vergonh\w+|crime|tortura|"
              r"sofrimento|felicidade|perfeit[oa]|suficiente|conveniente|cansativ[oa]|constrangedor\w*|repugnante|absurd[oa]|hilári[oa]|"
              r"inviável|engraçad[oa]|arriscad[oa]|delicad[oa]|pesad[oa]|sofrid[oa]|adequad[oa]|apropriad[oa]|incrível|divertid[oa]|bacana|legal|clar[oa]|sentido|cabimento|produtiv[oa]|jornada|prioridade|necessidade|"
              r"novidade|questão|problema|tanto\s+faz|importância|nov[oa]|desonest[oa]|amarg[oa]|inapropriad[oa]|esperanços[oa])\b")
_JUDGED = re.compile(_JUDGEMENT, re.I)
_SAYS_HOW = re.compile(r"\b(?:é|foi|era|eram|foram|são|será|serão|seria|seriam|fosse|for|ser|sendo|sido|está|estava|parec\w+|so[ao]\w*|fic\w+|"
                       r"torn\w+|afigur\w+|faz|fez|fazia|faria|tem|ter|tinha|teria|ach[eoa]\w*|consider\w+|admiti\w+)\b", re.I)
_WORD = r"[^\W\d_]+(?:-[^\W\d_]+)*"
# "foi libertador para mim escrever": any adjective, close to the verb; not a participle ("fosse desbloqueada para mim recuperar"),
# unless something measures it, as only an adjective can be ("era muito arriscado para mim sair", second attempt)
_MEASURED = r"\b(?:muito|tão|bem|mais|menos|bastante|pouco|meio|demasiado|extremamente|realmente)\s+"
_IS_SO = re.compile(rf"\b(?:(?:é|são|era|eram|foi|foram|será|serão|seria|seriam|fosse|for|ser|sendo|sido|fic\w+|torn\w+|parec\w+|so[ao]\w*|signific\w+|represent\w+|"
                    rf"afigur\w+)(?:-\w+)?\s+(?:(?!que\b){_WORD}\s+){{0,3}}(?!que\b)(?:(?!{_WORD}[ai]d[oa]s?\b)|{_MEASURED}){_WORD}|foi|sido|parec\w+)\s*$", re.I)
_TOO = re.compile(rf"({_WORD})\s+demais\s*$", re.I)


def _stands_for_para_eu(before: str, word: str) -> bool:
    """Whether "para mim" + ``word``, after ``before`` in its sentence, may be "para eu" + infinitive."""
    word = word.lower()
    if (word in _NOT_INFINITIVE or word in _CRASE_NOMINAL or word.endswith("or") and not _VERB_IN_POR.match(word)
            or _OPINION.search(before[-40:]) or re.search(r"\b(?:facilit|dificult)[a-zà-ú]+\s+$", before, re.I)):
        return False
    clause = re.split(r"[,;:()]", before[-300:])[-1]
    too = _TOO.search(clause[-60:])
    if too and not _JUDGED.search(too.group(1)):          # "grande demais para mim ler" asks for "eu"
        return True
    judged = _JUDGED.search(clause)
    return not (judged and (_SAYS_HOW.search(clause) or _JUDGED.search(" ".join(clause.split()[-3:]))) or _IS_SO.search(clause[-120:]))


# sentence-initial existential "ter" ("Tem muita gente na fila"); not "tem que/de", "tem razão".
_TER_EXIST = re.compile(r"^(Tem|Tinha|Teve)\s+(?!que\b|de\b|razão\b|certeza\b|como\b|sido\b)([^\W\d_]+)")
# v0.35 T3 (rule of v0.34, adopted by the maintainer): at the start of a sentence "Tem" is nearly always somebody having something
# ("Tem uma licenciatura em Direito."). It is "haver" when what follows shows it: people, a bare noun with "que", something going
# on, or a place that ends the sentence.
_TER_SHOWS = re.compile(
    r"^(?:Tem|Tinha|Teve)\s+(?!(?:[^\W\d_]*[ai]d(?:o|os|as)|visto|dito|feito|posto|escrito|vindo|aberto|coberto|descoberto|estado)\b)(?:"
    r"(?:(?:muit|tant|pouc|algum|cert|out?r)[oa]s?\s+|(?:mais|bastante|até|também|ainda|só|sempre|aí|umas?|uns)\s+){0,2}"
    r"(?:(?:gente|pessoas|algu[ée]m|ningu[ée]m|quem)\b|(?:vez(?:es)?|dias?|horas?|momentos?|lugar(?:es)?|casos?)\s+(?:que|em\s+que|onde)\b)"
    r"|(?!(?:medo|receio|esperanças?|impressão|sensação|certeza|vontade|consciência|noção|ideia|mais|menos|muit[oa]|pouc[oa]|tudo|algo|direito|fé|"
    r"tant[oa]|prova|cuidado|sorte|pena|ainda|também|agora|hoje|mesmo|então|inclusive|sempre|[oa]s?)\b)[^\W\d_]+\s+(?:que|querendo|achando|"
    r"dizendo|falando|reclamando)\b"
    r"|algo\s+(?:(?:de\s+|muito\s+)?(?:errado|estranho|diferente)|acontecendo|rolando|que)\b"
    r"|(?:[^\W\d_]+\s+){1,5}?(?:aí|ali|aqui|lá|rolando|acontecendo)\s*(?:[,.!?…]|$))", re.I)
_A_GENTE = re.compile(r"\b(a gente)\s+([^\W\d_]+mos)\b", re.I)
_A_GENTE_NOT_VERB = frozenset({"mesmos", "todos", "ramos", "anos", "mesmas"})
# v0.11 CP5 (V011-GAP-01): stressed 'nós'/'nóis' as subject with a third-person singular verb.
# A closed list of frequent singular forms, not a conjugator: a missed form is a silent miss, never
# a false error. 'é/foi/era que' is the invariable cleft ("Nós é que pagamos"), and 'nós' after a
# preposition is not a subject ("Para nós é difícil", "A nós cabe decidir").
_NOS_SUBJECT = re.compile(
    r"(?:(?<![^\W\d_])(?P<before>[^\W\d_]+)\s+)?\b(?P<nos>n[óo]is|nós)\s+(?P<verb>vai|foi|é|era|está|tá|estava|tava|tem|tinha|"
    r"teve|fica|ficou|volta|voltou|chega|chegou|faz|fez|pode|podia|deve|quer|queria|sabe|sabia|precisa|precisou|"
    r"veio|gosta|mora|trabalha|fala|falou|diz|disse|viu|entrega|entregou|compra|comprou|pega|pegou|come|comeu|"
    r"anda|andou|sai|saiu|acha|achou|ganha|ganhou|perde|perdeu|joga|jogou|leva|levou|manda|mandou|passa|passou)\b"
    r"(?!\s+que\b)", re.I)
_PREPOSITIONS = frozenset("a em para pra entre de por com sem sobre contra perante até após ante desde trás".split())
_PREPOSITION_NOT_NOUN = _PREPOSITIONS | {"durante", "mediante", "exceto", "sob"}     # v0.19 L3: "estagiárias/os sob"
# v0.17 K3 (G6 of v0.16, "que os oprime e os explora"): after "e"/"ou"/"nem", an "os"/"as" whose clause began with the
# same pronoun three or four words before is that pronoun again, before a third-person singular verb (-a, -e). A
# plural verb right after the word, with no punctuation between, makes it a subject noun phrase instead ("os chamou e
# as menina vieram"); after a comma it starts the next clause ("que os oprime e os explora, incorporam").
_COORDINATORS = frozenset({"e", "ou", "nem"})
# v0.22 P4 (v0.21 conference, "e os coloca na condição", "e as transforma em agressoras"): after "e"/"mas"/"ou", an
# "os"/"as" before a word in -a/-e followed by a preposition of place or goal is the clitic. "de", "com", "para",
# "por" and "sobre" stay out: in the development corpora a noun is what precedes them ("e as falhas com"). No verb
# ends in -çõe/-sõe, the stem of a noun ("as variaçõe em")
_P4_COORDINATORS = frozenset({"e", "mas", "ou"})
_PLACE_PREPOSITION = frozenset("em na no nas nos ao aos à às".split())
_NOUN_STEM_IN_OE = re.compile(r"[çstx]õe$")
_THIRD_SINGULAR_END = re.compile(r"[ae]$")
_DIVINE_NAME = frozenset({"Deus", "Senhor", "Senhora", "Jesus", "Cristo"})
# v0.21 N3 (v0.20 conference, "a superação das dificuldades ... as qualifica"): the derivational verbal suffixes
# -ificar and -izar in the third singular, unaccented; adjectives with this spelling carry an accent ("específica")
_DERIVED_VERB = re.compile(r"(?:ifica|iza)$")


# v0.38 T5: a plural determiner before a singular word is a slip when that word is a noun that makes a plural in -s in the gender of the
# determiner. Which words do is counted from use (scripts/experiments/v038_plurals.py), not listed by hand.
def _plain(word: str) -> str:
    """The spelling the counts are compared in: no accents, single consonants, and the old spellings of the same sounds."""
    from .text import fold
    word = fold(word).replace("ph", "f").replace("th", "t").replace("y", "i")
    return re.sub(r"ae(s?)$", r"ai\1", re.sub(r"([bcdfglmnprst])\1", r"\1", word))


@lru_cache(maxsize=1)
def _plurals() -> dict[str, frozenset]:
    data = json.loads((Path(__file__).resolve().parent / "data" / "plurals_pt_br.json").read_text(encoding="utf-8"))
    return {gender: frozenset(data[gender].split()) for gender in ("masculine", "feminine", "verbs", "verb_after_os", "verb_after_as")}


def _has_plural(word: str, gender: str) -> bool:
    word, known = _plain(word), _plurals()[gender]
    ends = {"l": ("is", "eis", "s"), "m": ("ns",), "r": ("es", "s"), "n": ("s", "es")}
    stem = word[:-1] if word[-1] in "lm" else word
    return (any(stem + end in known for end in ends.get(word[-1], ("s",)))
            or word.endswith("l") and (word[:-2] + "is" in known or word[:-2] + "eis" in known or word + "s" in known)
            or word.endswith("ao") and (word[:-2] + "oes" in known or word[:-2] + "aes" in known))


def _genders(det: str) -> tuple[str, ...]:
    """The gender a plural determiner says; "tais" and "quaisquer" say none."""
    return (("masculine",) if det.endswith(("os", "us")) else ("feminine",) if det.endswith(("as", "às")) else ("masculine", "feminine"))


_ORDINAL = re.compile(r"^(?:primeir|segund|terceir|quart|quint|sext|sétim|oitav|non|décim|últim)[oa]$")
_AND_ORDINAL = re.compile(r"\s*(?:,|e|ou)\s+(?:a\s+|o\s+)?(?:primeir|segund|terceir|quart|quint|sext|sétim|oitav|non|décim|últim)[oa]s?\b", re.I)
_PARTICIPLE = re.compile(r"[ai]d[oa]$|^(?:vist|dit|tid|aceit|feit|escrit|descrit)[oa]$")
_BARE_CONSTRUCTS = frozenset("caça limpa porta guarda salva para quebra conta lança bate beija saca".split())
# after a determiner that can stand alone, a verb or an adverb that is spelled like a noun
_NOT_AFTER_PRONOUN = frozenset("ele ela tudo nada algo logo sim vale merece porém inclusive conforme segundo contudo todavia portanto "
                               "sobretudo acerca convosco conosco vai vou está estava são porque enquanto devido exceto excepto adentro num numa "
                               "parte corre rumo independente consta".split())
_NO_PLURAL_IN_S = frozenset("online offline premium top media maria sumo homo roma daqui dali acerca art ref".split())
# a word the counts do not have is still taken for a noun when its ending is one of a noun of that gender
_NOUN_SHAPE = {"masculine": re.compile(r"(?:(?<!çã)o|vel|dor)$"), "feminine": re.compile(r"(?:ção|são|[çs]õe|dade|tude|ase|ose|ite|pole)$")}


# v0.55: verbs in -e (and "tenho") that no noun is spelled like; "a solda os une" had been told to take an "s"
_VERB_AFTER_PRONOUN = frozenset(
    "tenho une reúne prende surpreende compreende defende ofende atende vende estende imprime define divide exprime oprime reprime dirige "
    "exige atinge finge protege elege rege aflige corrige compõe dispõe expõe impõe opõe supõe propõe põe contrapõe decompõe recompõe "
    "constrange restringe distingue segue persegue consegue impede despede pede mede serve ferve despe repete compete reflete "
    "promete submete remete comete mete derrete bate abate rebate recebe percebe concebe sabe cabe move comove remove promove "
    "resolve envolve devolve absolve dissolve revolve escreve descreve inscreve deve vive revive cobre descobre encobre recobre sofre "
    "abre rompe corrompe interrompe cumpre assiste persiste resiste insiste admite permite emite omite transmite demite discute cose "
    "conhece reconhece oferece fornece aquece esquece enfraquece favorece merece estabelece enriquece enlouquece aborrece entristece "
    "vence convence tece torce exerce percorre socorre acolhe escolhe recolhe encolhe tolhe enche preenche".split())


_HAS_ASIDE = re.compile(r"\b(?:te(?:m|r|nha|nham|ria|riam|rá|rão|ndo)|têm|tinham?|hav(?:er|ia|iam|eria|eriam))\s*,[^,.;:]{2,40},\s+$", re.I)


# v0.91: "tem assustado os vizinhos e os levado a refletir"
_HAS_DONE = re.compile(r"\b(?:te(?:m|r|nha|nham|ria|riam|rá|rão|ndo)|têm|tinham?|hav(?:er|ia|iam|eria|eriam))\s+[a-zà-ú]+[ai]do\b", re.I)


def _not_a_slip(det: str, previous: str, word: str, ahead: str) -> bool:
    """Whether ``word`` (lower case) after the plural determiner ``det`` is not a noun that lacks its plural: a verb, a word with no
    plural in -s, a cut word. ``previous`` is the word before the determiner and ``ahead`` the rest of the sentence."""
    if word in _NO_PLURAL_IN_S or re.match(r"['’]\w|\s['’]em\b", ahead):
        return True
    if word in ("zero", "one") or ahead[:1] == "$" or previous in ("o", "a", "do", "da", "no", "na") and det[0] == "s":
        return True                                                     # v0.71: "das zero horas"; "As one says"; "privilégio$"; "o Suas", the social service
    if det in _SENTENCE_START_ONLY and (previous.endswith("mente") or re.search(r"[aei]ra$", word) and oldspelling.is_current(word[:-1])):
        return True                                                     # v0.71: "embora certamente as nutra", "ao sumir, as interrompera"
    genders = _genders(det)
    if word == "média" and "masculine" in genders:
        return True                                                     # "os média", the European name of the press
    if _ORDINAL.match(word) and _AND_ORDINAL.match(ahead):
        return True                                                     # "as primeira e segunda curvas" agrees
    if word in _BARE_CONSTRUCTS and "masculine" in genders and re.match(r"\s+[^\W\d_]+s\b", ahead):
        return True                                                     # "os limpa vidros"
    if word in ("video", "vídeo") and re.match(r"\s+(?:games|clips|clipes|aulas)\b", ahead):
        return True
    if det == "poucos" and previous in ("aos", "uns"):
        return True                                                     # "aos poucos transformado"
    if det in _PRONOUN_DETERMINERS and (word in _NOT_AFTER_PRONOUN
                                        or previous in ("por", "para", "segundo") and _PARTICIPLE.search(word)):
        return True                                                     # "por muitos vista como"
    if previous in _TER_HAVER and _PARTICIPLE.search(word):
        return True                                                     # "tinha os contatado"
    if word in ("micro", "macro") and re.match(r"\s*(?:,|e\b|ou\b)\s*[^\W\d_]+s\b", ahead):
        return True                                                     # "as micro e pequenas empresas"
    if not _is_known(word) and not any(_is_known(word + end) for end in ("s", "es")):
        return True                                                     # v0.71: a word of another language ("os izibongo"); "as informaçõe" lacks only its s
    if previous == "e" and det in _SENTENCE_START_ONLY and word.endswith("e") and not any(_has_plural(word, g) for g in genders):
        return True                                                     # "congela os bens e os proíbe de entrar"; v0.91: "não separa os grupos e os agride"
    if det in _SENTENCE_START_ONLY and previous in ("mesmo", "mesma", "eu") and word.endswith("o") and _plain(word) in _plurals()["verbs"]:
        return True                                                     # v0.91: "eu mesma os preparo"
    if (after := re.match(r"\s+(?:micro\s+)?([a-zà-ú]{3,}s)(?![\w-])", ahead)) and not _is_known(after[1]) and (re.search(r"(?:[^aeiou]ers|ings|[^aeiou]ys|[kpt]s)$", after[1]) or not any(_has_plural(word, g) for g in ("masculine", "feminine"))):
        return True                                                     # v0.91: "as due dates"
    if previous == "e" and det in _SENTENCE_START_ONLY and re.search(r"[ae]$", word) and re.match(r"\s+a\s+[^\W\d_]+[aei]r\b", ahead):
        return True                                                     # "entrega as passagens e as ajuda a fugir"
    article, pronoun = det in _SENTENCE_START_ONLY, det in _PRONOUN_DETERMINERS
    if article and previous and previous not in _PREP_BEFORE_ARTICLE and _plain(word) in _plurals()[f"verb_after_{det}"]:
        return True                                                     # "a filha as ajuda", but "muitas ajuda" is a slip
    if any(_has_plural(word, g) for g in genders):
        return False
    if article and word in _VERB_AFTER_PRONOUN:
        return True                                                     # v0.55: "a solda os une", "a natureza as compõe"
    if (article or pronoun) and _plain(word) in _plurals()["verbs"]:
        return True                                                     # "a guia os abriga", "todos quero"
    if any(_NOUN_SHAPE[g].search(word) for g in genders):
        return False
    if pronoun:
        return True
    if any(_has_plural(word, g) for g in ("masculine", "feminine")):
        return False                                                    # a noun of the other gender: "seus parasita", "os maioria"
    if article:                                                         # "as cangalha"; "os putti" and "as villae" are foreign
        return word.endswith("ae") or not word.endswith(("a", "e") if det == "as" else "e")
    return not (word.endswith("a") and genders == ("feminine",))        # "das antocianina"


def _mid_sentence(text: str, i: int) -> bool:
    before = text[:i]
    stripped = before.rstrip()
    if not stripped or "\n" in before[len(stripped):]:
        return False
    return stripped[-1] not in ".!?…:;\"“”«»—–(["


def _bracket_inside_sentence(text: str, i: int) -> bool:
    before = text[:i].rstrip(" \t")
    return before[-1:] in {"(", "["} and _mid_sentence(text, len(before) - 1)


def _closed_class(word: str) -> bool:
    from .text import fold
    return word in _FUNCTION_WORDS or word in _PREPOSITION_NOT_NOUN or fold(word) in _NOT_A_NOUN


def _verb_in_em(word: str) -> bool:
    """v0.19 L3 (v0.18 conference, "ao receberem as doses, as utilizem"): the present subjunctive of -ar verbs and the
    present of -er/-ir verbs end in -em; the nouns in -gem and those of ``_NOUN_IN_EM`` do not count."""
    return (len(word) >= 5 and word.endswith("em") and not word.endswith("gem") and word not in _NOUN_IN_EM
            and not _nominal(word))


def _nominal(word: str) -> bool:
    return bool(_NOMINAL_END.search(word) or _ACCENTED_DIPHTHONG.search(word))


def _looks_plural_verb(word: str) -> bool:
    if word in _VERB_FORMS:
        return True
    if word.endswith("ão"):
        return word not in _NOUN_IN_AO and (word.endswith("rão") or word in {"estão", "são", "vão", "dão"})
    return bool(_PLURAL_VERB.search(word)) and not word.endswith(("ão",))


class _Reading:
    """One sentence under the grammar rules: the text, what was found so far, and what the register makes of a finding."""
    __slots__ = ("text", "s", "out", "informal", "artistic", "unknown_register")

    def __init__(self, text, out, informal, artistic, unknown_register):
        self.text, self.s, self.out = text, None, out
        self.informal, self.artistic, self.unknown_register = informal, artistic, unknown_register

    def add(self, kind, start, end, found, message, fix=None):
        if self.artistic:
            self.out.append(_d("literary_license", kind, "info", "medium", start, end, found,
                          message + " (literary text: may be the author's choice)", "none", "preserve"))
        elif self.unknown_register and kind in VARIANT_IN_INFORMAL:
            # V011-GAP-13: a variant of informal registers is an error only in formal writing; the register is
            # not known, so it is a suggestion that says so, with the standard form when there is one.
            self.out.append(_d("possible_contextual_error", kind, "minor", "medium", start, end, found,
                          message + " (register unknown: an error in formal writing, a legitimate variant in "
                          "informal speech; declare the register or read the request)", "form only", "suggest",
                          **({"fix": fix} if fix else {})))
        elif self.informal:
            self.out.append(_d("possible_contextual_error", kind, "info", "medium", start, end, found,
                          message + " (informal register: a person decides)", "form only", "suggest"))
        else:
            self.out.append(_d("formal_error", kind, "minor", "high", start, end, found, message, "form only",
                          "auto_fix" if fix else "suggest", **({"fix": fix} if fix else {})))

    def hint(self, kind, start, end, message, fix):
        self.out.append(_d("literary_license" if self.artistic else "possible_contextual_error", kind, "minor", "medium", self.s.start + start, self.s.start + end, self.s.text[start:end], message,
                      "form only", "preserve" if self.artistic else "suggest", **({} if self.artistic or fix is None else {"fix": fix})))


def _is_object_pronoun(sentence: str, tokens: list, k: int, clitic_at: set[int]) -> bool:
    """True when the "os" or "as" at ``k`` is a pronoun ("eu as levei"), not an article."""
    low = tokens[k].group(0).lower()
    # "os"/"as" are also clitic pronouns: before a verb ("eu as levei", "a diretora as
    # recebeu") or after a word that attracts the pronoun ("ele", "que", "não").
    previous = tokens[k - 1].group(0).lower() if k else None
    verb_next = _VERB_ENDING.search(tokens[k + 1].group(0).lower()) or \
        _looks_plural_verb(tokens[k + 1].group(0).lower()) or _verb_in_em(tokens[k + 1].group(0).lower()) \
        or _DERIVED_VERB.search(tokens[k + 1].group(0).lower())
    nominal = _nominal(tokens[k + 1].group(0).lower())
    verb_next = verb_next and not nominal       # "aparência" ends in -ia without being an imperfect
    attracted = previous in _CLITIC_ATTRACTORS and not nominal
    if k and previous not in _PREP_BEFORE_ARTICLE and (attracted or verb_next):
        return True
    if (previous in {"todos", "todas"} and previous[-2] != low[0] and not nominal
            and not sentence[tokens[k - 1].end():tokens[k].start()].strip()):
        return True        # v0.20 C1: "todos as observem": "todos os" is an article, "todos as" is not
    if _INFINITIVE.search(tokens[k + 1].group(0).lower()):
        return True        # the object pronoun before an infinitive ("para os apreciar", "as unir")
    after = (tokens[k + 2].group(0).lower() if k + 2 < len(tokens)
             and not sentence[tokens[k + 1].end():tokens[k + 2].start()].strip() else "")
    if (previous in _COORDINATORS and clitic_at & {k - 3, k - 4} and not nominal
            and _THIRD_SINGULAR_END.search(tokens[k + 1].group(0).lower())
            and not _looks_plural_verb(after)):
        return True        # v0.17 K3: the coordinated pronoun ("que os oprime e os explora")
    if (previous in _P4_COORDINATORS and not nominal and after in _PLACE_PREPOSITION
            and _THIRD_SINGULAR_END.search(tokens[k + 1].group(0).lower())
            and not _NOUN_STEM_IN_OE.search(tokens[k + 1].group(0).lower())):
        return True        # v0.22 P4: "e os coloca na condição", "e as transforma em agressoras"
    if (k and tokens[k - 1].group(0) in _DIVINE_NAME and not nominal
            and _THIRD_SINGULAR_END.search(tokens[k + 1].group(0).lower())
            and not sentence[tokens[k - 1].end():tokens[k].start()].strip()):
        return True        # v0.23 T5: the wish ("Deus os abençoe", "o Senhor as proteja")
    verb = tokens[k + 1].group(0).lower()
    if (previous in ("e", "enquanto", "quando", "se", "também", "já", "logo", "depois") and low in ("os", "as") and _THIRD_SINGULAR_END.search(verb) and oldspelling.is_current(verb + "r")
            and (verb in ("dispersa", "expressa") and after in ("a", "ao", "em", "no", "na", "pelo", "pela", "por", "para") or not _has_plural(verb, "feminine" if low == "as" else "masculine"))):
        return True        # v0.93: "enquanto as dificulta para o lobo", "junta as folhas e as dispersa a cada manhã"
    return False


def _no_noun_to_agree(sentence: str, tokens: list, k: int, low: str, fold) -> bool:
    """True when the word after the determiner at ``k`` is not a singular noun or adjective out of agreement."""
    noun = tokens[k + 1].group(0)
    word = noun.lower()
    if word in _FUNCTION_WORDS or fold(word) in _NOT_A_NOUN:
        return True        # "todos lhe", "todas naquela", "seus cinqüenta", "os della"
    if word in _PREPOSITION_NOT_NOUN or word in _LATIN_PLURAL or _FOREIGN_SPELLING.search(word):
        return True        # v0.16 G3: "impactos diversos sobre", "os até então", "as fake news", "os loci"
    if k + 2 < len(tokens) and (_FOREIGN_SPELLING.search(tokens[k + 2].group(0).lower())
                                or _FOREIGN_PLURAL.search(tokens[k + 2].group(0).lower())) and \
            not sentence[tokens[k + 1].end():tokens[k + 2].start()].strip():
        return True        # v0.17 K3: the modifier of a foreign compound ("dos serial killers", "os smart watches")
    if (word in _SEPARATE_PREFIX and k + 2 < len(tokens)
            and tokens[k + 2].group(0).lower().endswith("s")
            and not sentence[tokens[k + 1].end():tokens[k + 2].start()].strip()):
        return True        # v0.20 C1: a separate prefix before a plural ("seus pseudo Irmãos", "os ex alunos")
    if _ADVERB_IN_MENTE.match(word):
        return True        # v0.18 K3: "dos aproximadamente", "as simplesmente"
    if (low in _SENTENCE_START_ONLY or low in _PRONOUN_DETERMINERS) and (
            _VERB_OR_ADVERB_END.search(word)
            or (low in _PRONOUN_DETERMINERS and _VERB_ENDING.search(word) and not _nominal(word))):
        return True        # a verb, a gerund or an adverb: "as trouxesse", "todos merecia", "outras simplesmente"
    if low not in _SENTENCE_START_ONLY and (_looks_plural_verb(word) or word in _VERB_FORMS):
        return True        # the determiner is a pronoun subject: "outros tenham", "esses foram"
    if low in _PRONOUN_DETERMINERS and (word.endswith("ndo") or (
            word.endswith("em") and not word.endswith("gem") and word not in _NOUN_IN_EM)):
        return True        # "Muitos aprendem", "todos desliguem", "muitas sendo" (GSD dev, v0.10 CP7)
    if re.match(r"\s*-", sentence[tokens[k + 1].end():]):
        return True        # hyphenated compound split by spaces ("rubro - negros")
    # v0.17 K3: a capital anywhere (not only the first letter) is a name, an acronym or a brand ("as eSF")
    if (not noun.isalpha() or not noun.islower() or len(word) < 3 or word in _NOT_A_NOUN
            or word.endswith(("s", "x", "z")) or _NUMBER_WORDS.search(word) or _ANGLICISM_END.search(word)
            or sentence[tokens[k].end():tokens[k + 1].start()].strip()):
        return True
    if (tokens[k].group(0)[:1].isupper() and k and tokens[k - 1].group(0)[:1].isupper() and not sentence[tokens[k - 1].end():tokens[k].start()].strip()
            or word.endswith("do") and (_HAS_ASIDE.search(sentence[:tokens[k].start()]) or low in ("os", "as") and k and tokens[k - 1].group(0) == "e" and _HAS_DONE.search(sentence[:tokens[k].start()]))):
        return True        # "Pritom Das comenta", a name; "teriam, provavelmente, os responsabilizado"
    if low.startswith("divers") and _PARTICIPLE.search(word) and k and re.search(r"[ao]s$", tokens[k - 1].group(0)):
        return True        # v0.71: "o setor de indústrias diversas usado no cálculo"
    if low in ("outros", "outras") and word in ("melhor", "pior") or low in ("todos", "todas") and word in ("algum", "alguma", "algo") or re.match(r",\s+[a-zà-ú]+\s+e\s+[a-zà-ú]+mente\b", sentence[tokens[k + 1].end():]):
        return True        # v0.76: "entenderiam uns aos outros melhor"; "somos todos alguma coisa"; "diversos cultural, política e socialmente"
    if _not_a_slip(low, tokens[k - 1].group(0).lower() if k else "", word, sentence[tokens[k + 1].end():]):
        return True
    return False


def _plural_group(c: _Reading) -> None:
    """A plural determiner with a singular word ("os menino")."""
    from .text import fold
    s, text = c.s, c.text
    tokens = list(re.finditer(r"[^\W\d_]+(?:-[^\W\d_]+)*|\d+", s.text))
    clitic_at: set[int] = set()     # positions of "os"/"as" read as a pronoun in this sentence
    for k in range(len(tokens) - 1):
        det, noun = tokens[k].group(0), tokens[k + 1].group(0)
        low = det.lower()
        if len(det) > 1 and det.isupper() and not noun.isupper():
            continue        # v0.18 K3: an acronym spelled like a determiner ("SUAS alterou")
        if tokens[k].start() and s.text[tokens[k].start() - 1] == "/":
            continue        # v0.19 L3: an inclusive ending glued by a slash ("estagiárias/os sob"), not an article
        if low in _SENTENCE_START_ONLY:
            if _is_object_pronoun(s.text, tokens, k, clitic_at):
                clitic_at.add(k)
                continue
        elif low not in _PLURAL_DETERMINERS:
            continue
        elif (low in {"todos", "todas"} and k and tokens[k - 1].group(0).lower() in {"a", "para"}
                and not s.text[tokens[k - 1].end():tokens[k].start()].strip()):
            continue        # v0.19 L3: the object pronoun ("que tanto emocionaram a todos trouxe")
        elif (low in _PRONOUN_DETERMINERS and k and tokens[k - 1].group(0).lower() in _TER_HAVER
                and _MASCULINE_PARTICIPLE.search(noun.lower())
                and not s.text[tokens[k - 1].end():tokens[k].start()].strip()):
            continue        # v0.20 M3: the subject of a compound tense ("tendo alguns assinalado")
        if _no_noun_to_agree(s.text, tokens, k, low, fold):
            continue
        start, end = s.start + tokens[k].start(), s.start + tokens[k + 1].end()
        c.add("plural_agreement", start, end, text[start:end],
            f"'{det} {noun}': plural determiner with a singular word (concordância nominal)")


def _impersonal_fazer(c: _Reading) -> None:
    """"Fazem dois anos": time that went by."""
    s, text = c.s, c.text
    for m in _FAZER_TIME.finditer(s.text):
        verb = m.group(1)
        before, after = text[max(0, s.start + m.start() - 60):s.start + m.start()], text[s.start + m.end():s.start + m.end() + 60]
        went_by = _TIME_WENT_BY.match(after) and not _PRONOUN_BEFORE.search(before)
        opens = bool(_CLAUSE_OPENS.search(s.text[:m.start()])) and verb.lower() in ("fazem", "faziam")
        alone = opens and re.match(r"\s*(?:[.!?;]|$)", after)
        one = m.group(2).split()[0].lower() in ("um", "uma", "1")       # a plural verb with a singular time has a subject
        if not went_by and (one or not opens and (_TIME_DONE.match(after) or _SOMEBODY_BEFORE.search(before))):
            continue
        if not went_by and not alone and not c.artistic:
            c.out.append(_d("possible_contextual_error", "impersonal_fazer", "minor", "medium", s.start + m.start(1),
                          s.start + m.end(1), verb, f"'{verb} {m.group(2)}': if this is time that went by, 'fazer' stays in "
                          "the singular; if somebody did it, the plural is right", "form only", "suggest"))
            continue
        fix = _FAZER_FIX[verb.lower()]
        fix = fix.capitalize() if verb[:1].isupper() else fix
        c.add("impersonal_fazer", s.start + m.start(1), s.start + m.end(1), verb,
            f"'{verb} {m.group(2)}': 'fazer' indicating elapsed time is impersonal (singular)", fix)


def _existential_haver(c: _Reading) -> None:
    """"Haviam problemas": 'haver' meaning 'existir'."""
    s, text = c.s, c.text
    seen_haver = set()
    for m in list(_HAVER_EXIST.finditer(s.text)) + [m for m in _HAVER_ALWAYS.finditer(s.text)
                                                     if not _PARTICIPLE.search(m.group(2))]:
        if m.start(1) in seen_haver:
            continue
        if re.search(r"\b[Ss]e\s+$", s.text[:m.start(1)]):
            continue        # v0.20 C1: pronominal "haver-se" (behave): "com que se houveram os Ministros"
        rest, following = s.text[m.end(1):], m.group(2).lower()
        if _WISH_BEFORE.search(s.text[:m.start(1)]) or _HAVER_AUXILIARY.match(rest):
            continue
        if not _HAVER_EXIST.match(m.group(0)) and (
                not following.endswith("s") and following not in _NO_NUMBER or _SINGULAR_GROUP.match(rest)):
            continue
        seen_haver.add(m.start(1))
        verb = m.group(1)
        fix = _HAVER_FIX[verb.lower()]
        fix = fix.capitalize() if verb[:1].isupper() else fix
        old = None if c.artistic else _old_spelling_near(text, s.start + m.start(1))
        if old:
            c.out.append(_d("possible_contextual_error", "existential_haver", "minor", "medium", s.start + m.start(1),
                          s.start + m.end(1), verb, f"'{verb} {m.group(2)}' next to old spelling ('{old}'): 'haver' meaning "
                          "'existir' stays in the singular; meaning to get or to have, the plural is right", "form only", "suggest"))
            continue
        c.add("existential_haver", s.start + m.start(1), s.start + m.end(1), verb,
            f"'{verb} {m.group(2)}': 'haver' meaning 'existir' is impersonal (singular)", fix)


def _daqui_ha(c: _Reading) -> None:
    """"Daqui há dois dias"."""
    s = c.s
    for m in _DAQUI_HA.finditer(s.text):
        start, end = s.start + m.start(), s.start + m.end()
        fix = m.group(1) + " a"
        if c.artistic:
            c.out.append(_d("literary_license", "daqui_ha", "info", "medium", start, end, m.group(0),
                          "'daqui há': future time takes 'a' (literary text: may be the author's choice)",
                          "none", "preserve"))
        else:
            # spelling, not register: wrong in a chat message too
            c.out.append(_d("formal_error", "daqui_ha", "minor", "high", start, end, m.group(0),
                          "'daqui há': future time takes the preposition ('daqui a'); 'há' marks the past",
                          "form only", "auto_fix", fix=fix))


def _single_words(c: _Reading) -> None:
    """"Seje", "esteje", "menas"."""
    s = c.s
    for m in _SUBJUNCTIVE.finditer(s.text):
        word = m.group(1)
        fix = _SUBJUNCTIVE_FIX[word.lower()]
        c.add("nonstandard_subjunctive", s.start + m.start(1), s.start + m.end(1), word,
            f"'{word}': the subjunctive of ser/estar is '{fix}'", fix.capitalize() if word[:1].isupper() else fix)
    for m in _MENAS.finditer(s.text):
        word = m.group(1)
        c.add("menas", s.start + m.start(1), s.start + m.end(1), word, "'menas': 'menos' is invariable",
            "Menos" if word[:1].isupper() else "menos")


def _para_mim(c: _Reading) -> None:
    """"Para mim fazer"."""
    s = c.s
    for m in _PARA_MIM.finditer(s.text):
        start, end = s.start + m.start(), s.start + m.end()
        if c.artistic or not _stands_for_para_eu(s.text[:m.start()], m.group(2)):
            continue
        cls = "legitimate_choice" if c.informal else "possible_contextual_error"
        c.out.append(_d(cls, "para_mim_infinitive", "info", "medium", start, end, m.group(0),
                      f"'{m.group(1)} {m.group(2)}': before an infinitive the standard uses 'eu' as its subject; "
                      "'pra mim' is a widespread spoken form",
                      "form only", "suggest" if not c.informal else "preserve"))


def _existential_ter(c: _Reading) -> None:
    """"Tem gente que", which formal writing tends to avoid."""
    s, text = c.s, c.text
    m = _TER_EXIST.match(s.text)
    if m and not c.artistic and _TER_SHOWS.match(s.text) and not _inside_a_quotation(text, s.start + m.start(1)):     # v0.71: how a person spoke is not a preference to discuss
        cls = "legitimate_choice" if c.informal else "style_preference"
        c.out.append(_d(cls, "ter_existential", "info", "medium", s.start + m.start(1), s.start + m.end(1),
                      m.group(1), "existential 'ter': common Brazilian Portuguese; formal writing tends to "
                      "prefer 'haver' (an editorial preference, not an error)", "none",
                      "preserve" if c.informal else "suggest"))


def _we_agreement(c: _Reading) -> None:
    """"A gente vamos", "nós vai"."""
    s, text = c.s, c.text
    for m in _A_GENTE.finditer(s.text):
        if m.group(2).lower() in _A_GENTE_NOT_VERB:
            continue
        c.add("a_gente_plural", s.start + m.start(), s.start + m.end(), m.group(0),
            f"'{m.group(0)}': 'a gente' takes the verb in the third person singular")
    for m in _NOS_SUBJECT.finditer(s.text):
        if (m.group("before") or "").lower() in _PREPOSITIONS or re.search(r"\b(?:para|pra|de|a|por|com|sem|sobre|entre|contra|ante|perante)\s+(?:todos|ambos)\s+$", s.text[:m.start("nos")], re.I) or _inside_a_quotation(text, s.start + m.start("nos")):
            continue                # "para todos nós era um exemplo"; how a person spoke
        start, end = s.start + m.start("nos"), s.start + m.end("verb")
        found_text = text[start:end]
        c.add("nos_agreement", start, end, found_text,
            f"'{found_text}': with 'nós' as subject the standard uses the first person plural "
            "(a representation of speech may keep it on purpose)")


def _crase_before_verb(c: _Reading) -> set:
    """"À partir": the places it speaks of, for the next rule not to repeat them."""
    s = c.s
    crase_said = set()
    for m in _CRASE.finditer(s.text):
        target = m.group(1).lower()
        if target in _CRASE_NOMINAL or _CRASE_PREFIXED.search(target) or _FOREIGN_ER.search(target):
            continue
        if target != "partir" and m.group(1)[:1].isupper() and m.group(0)[0] == "à":
            continue        # v0.22 P3: a name mid-sentence ("à Guiomar")
        after = re.match(r"[ \t]+([^\W\d_]+)", s.text[m.end():])
        next_word = after.group(1) if after else ""
        # v0.22 P3: an adjective before a feminine noun ("à regular participação"). v0.24 T3: only -ar has adjectives,
        # and "para"/"contra" are not nouns, so "à ser usada" and "à olhar para a janela" are errors again
        noun_follows = (target.endswith("ar") and next_word.islower() and _FEMININE_NOUN_END.search(next_word)
                        and next_word not in _FUNCTION_WORDS and next_word not in _FEMININE_DETERMINERS
                        and next_word not in ("para", "contra"))
        homograph = target in _CRASE_HOMOGRAPH or target in _CRASE_MOSTLY_VERB
        if homograph and (noun_follows or (target in _CRASE_HOMOGRAPH
                                           and next_word.lower() not in _OBJECT_START)):
            continue
        grave = m.group(0)[0]
        start, plain = s.start + m.start(), "A" if grave == "À" else "a"
        crase_said.add(start)
        if (homograph or noun_follows) and not c.artistic:
            c.out.append(_d("possible_contextual_error", "crase", "minor", "medium", start, start + 1, grave,
                          f"'{grave} {m.group(1)}': no crase if '{m.group(1)}' is a verb; correct if it is an "
                          "adjective or a noun", "form only", "suggest", fix=plain))
            continue
        c.add("crase", start, start + 1, grave,
            f"'{grave} {m.group(1)}': no crase before a masculine word, a pronoun or a verb", plain)
    return crase_said


def _crase_without_article(c: _Reading, crase_said: set) -> None:
    """"À cada", "à 200 metros"."""
    s, text = c.s, c.text
    why = "no crase before a number, a verb or a word that takes no article"
    for m in _NO_ARTICLE.finditer(s.text):
        grave, start, ahead, before = m.group("a"), s.start + m.start(), s.text[m.end():], s.text[:m.start()]
        if start in crase_said:
            continue                                                # "à qualquer": the rule above read the "-er" already
        fix = "A" if grave[0] == "À" else "a"
        if (m.group("det") or "").lower() == "cada" and re.match(r"\s+vez\s+(?:mais|menos|maior|menor|melhor|pior)", ahead):
            continue                                                # "às cada vez mais claras diferenças"
        certain = True
        if (m.group("det") or "").lower() in ("um", "uma") and _TIME_AHEAD.match(ahead):
            certain, why_not = False, "'há' for time gone by, 'a' for the rest; never 'à'"
        if m.group("num"):
            if m.group("num") in ("0", "1") or _VERSION.match(m.group("num")) or _FRENCH_YEARS.match(ahead) or oldspelling.in_another_language(
                    re.findall(r"[^\W\d_]+", s.text[:m.start()])[-5:] + re.findall(r"[^\W\d_]+", ahead)[:4]):
                continue
            if _MONTH_AHEAD.match(ahead) and not _DATE_BEHIND.search(s.text[:m.start()]):
                continue                                            # "foi à 25 de Março": a street; "de 7 à 14 de outubro" is a slip
            if _FROM_THE.search(s.text[:m.start()]):
                continue                                            # "da página 137 à 141": "à (página) 141"
            ranged = _RANGE_BEHIND.search(before)
            if _ORDINAL_AHEAD.match(ahead) or not ranged and len(m.group("num")) < 3 and _NUMBERED_NAME.match(text, s.start + m.end()):
                continue                                            # "à 3. Liga", "à 15a. Região", "à 4a feira"
            if _TIME_AHEAD.match(ahead):                            # "surgiram à 600 mil anos" asks for "há", "condenado à 2 anos" for "a"
                certain, why_not = False, "'há' for time gone by, 'a' for the rest; never 'à'"
            elif not (ranged or _COUNTED_AHEAD.match(ahead) or _LONE_YEAR.match(m.group("num"))):
                certain, why_not = False, "'a' before a number, unless a feminine noun is left unsaid ('a linha 7 e à 8')"
        if not certain:
            c.hint("crase", m.start(), m.start() + len(grave), f"'{m.group(0)}': {why_not}", None)
            continue
        # suggested, not corrected: in two conferences 11 of 150 and 5 of 150 of these were wrong, and the limit was 2%
        there_is = "; 'há' if it means 'there is'" if (m.group("det") or "").lower() in ("um", "uma") else ""
        c.hint("crase", m.start(), m.start() + len(grave), f"'{m.group(0)}': {why}{there_is}", fix)


def _crase_before_plural(c: _Reading) -> None:
    """"À pessoas", "à anos"."""
    s = c.s
    for m in _CRASE_PLURAL.finditer(s.text):
        if m.group("word") in _TIME_WORDS:
            c.hint("crase", m.start(), m.start() + 1, f"'{m.group(0)}': 'há' for time gone by, 'às' or 'a' for the rest", None)
        elif m.group("word") not in _NOT_A_PLURAL and not _NO_ARTICLE.match(s.text, m.start()):
            c.hint("crase", m.start(), m.start() + 1,
                   f"'{m.group(0)}': before a plural it is 'às' (with the article) or 'a' (without it)", None)


def _devido(c: _Reading) -> None:
    """"Devido o atraso"."""
    s, text = c.s, c.text
    for m in _DEVIDO.finditer(s.text):
        if not _OWED.search(s.text[:m.start()]):
            word = {"o": "ao", "os": "aos", "as": "às"}[m.group("a").lower()]
            start, end, why = s.start + m.start("a"), s.start + m.end("a"), f"'devido {m.group('a')}': 'devido' asks for 'a' ('devido {word}')"
            if not c.artistic and _old_spelling_near(text, start):
                c.hint("devido_a", m.start("a"), m.end("a"), why + "; the text has old spelling, so a person decides", word)
            elif _OWED_CLAUSE.match(s.text[m.end("a"):]):
                c.hint("devido_a", m.start("a"), m.end("a"), why + "; with a verb of its own after it, 'porque' may be what is meant", word)
            else:
                c.add("devido_a", start, end, m.group("a"), why, word)


def _time_gone_by(c: _Reading) -> None:
    """"A muito tempo"."""
    s = c.s
    for m in [*_AGO.finditer(s.text), *_LONG_AGO.finditer(s.text)]:
        if not _TO_THEN.search(s.text[:m.start()]):
            c.hint("ha_time", m.start("a"), m.end("a"), f"'{m.group(0)}': time gone by is written with 'há'", "Há" if m.group("a") == "A" else "há")


def _group_and_verb(c: _Reading) -> None:
    """"As primeira casas", "existe problemas"."""
    s = c.s
    for m in _LOST_S.finditer(s.text):
        word, at = m.group("adj"), s.start + m.start("adj")
        c.out[:] = [d for d in c.out if not (d["type"] == "plural_agreement" and d["start"] <= at < d["end"])]      # "as primeira", said without the form
        c.hint("plural_agreement", m.start("adj"), m.end("adj"), f"'{m.group(0)}': the plural goes through the whole group", "principais" if word == "principal" else word + "s")
    for m in _ONE_VERB.finditer(s.text):
        c.hint("verb_agreement", m.start("verb"), m.end("verb"), f"'{m.group(0)}': the verb agrees with what exists",
             (lambda w: w.capitalize() if m.group("verb")[0].isupper() else w)(_THEY_EXIST[m.group("verb").lower()]))


def _listed_slips(c: _Reading) -> None:
    """The slips each lexicon module knows, one sentence at a time."""
    s, text = c.s, c.text
    older = (*slips.find(s.text), *mixups.find(s.text), *forms.find(s.text), *nearwords.find(s.text), *hyphens.find(s.text), *placement.find(s.text), *commas.find(s.text), *usage.find(s.text), *crase.find(s.text), *concord.find(s.text), *govern.find(s.text))
    new = [found for found in (*everyday.find(s.text), *hurried.find(s.text), *spoken.find(s.text), *agreement.find(s.text), *loose.find(s.text), *clauses.find(s.text), *oldaccent.find(s.text), *nounsgender.find(s.text), *typos.find(s.text)) if found not in older]
    for kind, start, end, message, fix in (*older, *new):
        if kind in _OF_OLD_BOOKS and _old_spelling_near(text, s.start + start) or (kind, start, end, message, fix) in new and oldspelling.old_book_near(text, s.start + start):
            continue                                                    # "afim de ver", "olhou para traz": how old books wrote them
        if kind == "pronoun_place" and "does not open" in message and _inside_a_quotation(text, s.start + start):
            continue                                                    # "Me ajudou", somebody said
        if kind in ("subject_verb", "verb_form") and any(d["start"] < s.start + end and s.start + start < d["end"] for d in c.out):
            continue                                                    # an older rule already says it
        if kind == "same_plural" and fix:                               # v0.77: the note without a form gives way to the form
            c.out[:] = [d for d in c.out if not (d["type"] == "plural_agreement" and d["start"] < s.start + end and s.start + start < d["end"])]
        if (kind, start, end, message, fix) in new and any(d["start"] < s.start + end and s.start + start < d["end"] and d["type"] != "repeated_word" for d in c.out):
            continue                                                    # v0.87: another rule already says it
        if fix and fix.lower() == "embaixo" and (spoken.OF_PORTUGAL.search(text) or (kind, start, end, message, fix) in new and not spoken.OF_BRAZIL.search(text)):
            continue                                                    # v0.90: "lá em baixo", as it is written in Portugal
        if kind == "accent_in_context" and any(a < end and start < b for _, a, b, *_ in spelling.find(s.text)):
            continue                                                    # the spelling rule says it further on
        if kind in ("near_word", "number_noun"):
            same = [d for d in c.out if d["start"] == s.start + start and d["end"] == s.start + end]
            if same:                                                    # "risco eminente", "alguns trecho": an older rule says it already
                if fix and not c.artistic and not same[0].get("fix"):
                    same[0]["fix"] = fix
                continue
        if fix is not None and (kind in _READ_BEFORE_OFFERING or (kind, start, end, message, fix) in new) and not c.artistic and not _reads_the_same(s.text, start, end, fix):
            fix, message = None, message + "; no form is offered here, because the check of meaning would read another thing in it"
        c.hint(kind, start, end, message, fix)


def _lost_accent(c: _Reading) -> None:
    """"Reporta-lo"."""
    s = c.s
    for m in _LOST_ACCENT.finditer(s.text):
        if _TU_BEFORE.search(s.text[:m.start()]):
            continue
        stem = m.group("stem")
        fix = stem[:-1] + {"a": "á", "e": "ê", "A": "Á", "E": "Ê"}[m.group("vowel")]
        if re.search(r"[^\W\d_]-$", s.text[:m.start()]) or re.search(r"[^\W\d_]- $", s.text[:m.start()]):
            continue                                                # "ca-va-lo", a word cut in syllables
        if m.group("vowel") in "eE" and not oldspelling.is_current(stem + "r"):
            c.hint("infinitive_accent", m.start("stem"), m.end("stem"),
                   f"'{m.group(0)}': an order ('{stem}-o') or an infinitive that lost its accent", None)   # "por favor, reporte-los"
            continue
        certain = _infinitive_expected(s.text[:m.start()])
        why = f"an infinitive before '-lo' keeps its accent ('{fix}')" if certain else f"'{fix}-lo' if it is the infinitive, '{stem}-o' if it is what someone does"
        c.hint("infinitive_accent", m.start("stem"), m.end("stem"), f"'{m.group(0)}': {why}", fix if certain else None)


_RULES_BEFORE_CRASE = (_plural_group, _impersonal_fazer, _existential_haver, _daqui_ha, _single_words, _para_mim, _existential_ter, _we_agreement)
_RULES_AFTER_CRASE = (_crase_before_plural, _devido, _time_gone_by, _group_and_verb, _listed_slips, _lost_accent)


def _grammar(text: str, informal: bool, artistic: bool, unknown_register: bool = False) -> list[dict]:
    from .text import sentences
    out: list[dict] = []
    c = _Reading(text, out, informal, artistic, unknown_register)
    for sentence in sentences(text):
        if sentence.kind != "prose":
            continue
        c.s = sentence
        for rule in _RULES_BEFORE_CRASE:
            rule(c)
        _crase_without_article(c, _crase_before_verb(c))
        for rule in _RULES_AFTER_CRASE:
            rule(c)
    taken = [(d["start"], d["end"]) for d in out]
    for kind, start, end, message, fix in spelling.find(text):
        if oldspelling.old_book_near(text, start) or any(a < end and start < b for a, b in taken) or oldspelling.was_written_so(text[start:end]) and oldspelling.has_old_spelling(text):
            continue                                            # "a historia do theatro": how it was written then
        out.append(_d("literary_license" if artistic else "possible_contextual_error", kind, "minor", "medium", start, end, text[start:end], message,
                      "form only", "preserve" if artistic else "suggest", **({} if artistic or fix is None else {"fix": fix})))
    return out


# v0.37 T3: in published text nearly every "tense switch" was a word the endings make look like a verb ("durante", "não") or a
# present that only describes ("faz limite com", "possui"). A switch tells an event: these verbs, a present passive with a date.
_EVENT_VERBS = """abandonar aceitar acordar adotar agarrar alcançar alistar anunciar apagar aposentar aprovar arrancar assassinar assinar
    atacar atirar atravessar avançar beijar cancelar capturar casar cercar chegar chorar começar comprar condenar conquistar contratar
    convidar convocar criar culminar decidir declarar deitar derrotar derrubar desembarcar disparar disputar divorciar embarcar empatar
    encerrar encontrar enfrentar enterrar entrar entregar enviar escapar estrear expulsar fechar fundar ganhar gravar gritar inaugurar
    iniciar instalar jurar lançar levantar levar mandar matar matricular mudar nomear olhar ordenar passar pegar perguntar proclamar
    publicar puxar recusar regressar renunciar resgatar retirar retornar roubar saltar salvar sentar separar soltar tentar terminar
    tirar tomar tornar trocar viajar virar visitar voltar
    abrir acontecer adquirir aparecer aprender assumir bater ceder conceder conhecer converter correr decidir desaparecer desistir
    devolver eleger escolher escrever esconder explodir falecer ingressar invadir morrer nascer partir perceber perder prender receber
    reconhecer responder romper sofrer surgir vencer vender""".split()
_EVENT_FORMS = frozenset(
    {v[:-2] + end for v in _EVENT_VERBS for end in (("a", "am") if v.endswith("ar") else ("e", "em"))}
    | set("vai vão vem vêm dá dão põe põem sai saem cai caem foge fogem sobe sobem pede pedem descobre descobrem fere ferem obtém "
          "obtêm constrói constroem destrói destroem faz fazem vê veem transfere transferem adoece adoecem".split()))
# with a date in front, also these: alone they often describe ("o museu integra a rede", "o livro apresenta")
_DATED_VERBS = """ampliar anexar anular apresentar atuar ceder celebrar completar compor construir contrair demitir destituir divulgar doar
    emprestar estabelecer estender exibir garantir herdar incorporar instituir integrar interpretar liderar marcar migrar negociar
    ocorrer ocupar organizar participar pintar produzir promover propor realizar reabrir refugiar registrar relançar remover restaurar
    retomar reunir sagrar solicitar substituir suceder suicidar suspender trabalhar unir ligar situar mover""".split()
_DATED_FORMS = _EVENT_FORMS | {v[:-2] + end for v in _DATED_VERBS for end in (("a", "am") if v.endswith("ar") else ("e", "em"))} | {
    "compõe", "compõem", "propõe", "propõem"}
_EVENT_OR_NOUN = frozenset("casa casam parte volta visita passa compra muda vira leva disputa cerca toma entrega marca conquista "
                           "lidera liga produz registra".split())
_NO_VERB_AFTER = frozenset("""o a os as um uma uns umas do da dos das no na nos nas ao à aos às pelo pela pelos pelas de em por para com
    sem sob sobre entre este esta esse essa aquele aquela seu sua seus suas cada toda todo outra outro mesma primeira segunda última
    nova grande boa maior e ou como""".split())
_VERB_WORD = r"[^\W\d_]+(?:-[^\W\d_]+)*"
_YEAR = r"(?<!\()(?:1\d{3}|20[0-2]\d)(?!\))"                                   # "(1922)" dates a work, not the scene
_MONTH = r"(?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)"
_DATE = (rf"\b{_YEAR}\b|\b\d{{1,2}}º?\s+de\s+{_MONTH}\b|\bem\s+{_MONTH}\b|"
         r"\b(?:n[oa]|nes[st][ea]|naquel[ea])\s+(?:mesm[oa]\s+)?(?:ano|mês|dia|noite|tarde|manhã|semana|temporada|década|século)\b|"
         r"\b(?:pouco|logo|anos?|dias?|mes(?:es)?|semanas?|horas?)\s+(?:depois|após|mais\s+tarde)\b|"
         r"\b(?:mais\s+tarde|em\s+seguida|de\s+repente|depois\s+disso)\b")
_THEN = re.compile(_DATE, re.I)
_THEN_OR_SO = re.compile(_DATE + r"|(?<!ou\s)\bentão\b", re.I)
_THEN_AFTER = re.compile(rf"\s+(?:{_VERB_WORD},?\s+){{0,3}}?em\s+(?:{_VERB_WORD}\s+de\s+)?{_YEAR}\b", re.I)
_DATE_OF_ANOTHER = re.compile(r"[^\W\d_](?:d|t)[oa]s?\s+(?:em|no|na)\s", re.I)             # "descoberto em 1988, é classificado"
_TIMELESS = re.compile(r"\b(?:a\s+partir\s+d[eoa](?!\s+ontem)|atualmente|actualmente|hoje|desde|agora|ainda|sempre|geralmente|normalmente|costumam?|anualmente|"
                       r"todos\s+os|todas\s+as|cada)\b|^\W*(?:se|quando|caso|embora|para)\b", re.I)
_DESCRIBES = re.compile(r"\s+(?:parte|limites?|fronteira|referências?|uso|jus|sentido)\b", re.I)                     # after "faz"
_STANDS = re.compile(r"\s+(?:sepultad\w+|enterrad\w+|localizad\w+|situad\w+|disponíve\w+|a(?:os|té)?\s+\d+)\b", re.I)
_SETS_IN = re.compile(rf"\s+a\s+{_VERB_WORD}(?:ar|er|ir)(?:-se)?\b", re.I)                       # "começa a ser", "passa a oferecer"
_PRETERITE = re.compile(r"\b(?:foi|foram|era|eram|estava|estavam|tinham?|haviam?|teve|tiveram|fez|fizeram|deu|disse|pôs|quis|pôde|obteve|obtiveram|veio|vieram|"
                        r"trouxe|[^\W\d_]{2,}(?:ou|aram|eram|iram|eu|iu|ava|avam))\b", re.I)
_IS_DONE = re.compile(r"\b(?:é|são)\s+(?:[^\W\d_]+mente\s+)?(?!(?:consider|conhecid|situad|localizad|dividid|constituíd|compost|formad|"
                      r"chamad|denominad|usad|utilizad|basead|cercad|limitad|dedicad|ligad|habitad|banhad)[^\W\d_]*)"
                      r"[^\W\d_]{3,}(?:ad|id)[oa]s?\b|\b(?:é|são)\s+(?:pres|mort|eleit|expuls|aceit)[oa]s?\b", re.I)
_IN_A_CLAUSE = re.compile(r"\b(?:que|quem|onde|quando|qual|quais|cuj[oa]s?|se)\s[^,;.]*$", re.I)
_OPENS_WITH = re.compile(rf"\W*({_VERB_WORD})")
_THEY = ("ele", "ela", "eles", "elas")
_OF_A_PARTICIPLE = re.compile(r"\b(?!(?:temporad|décad|cidad|estad|chegad|entrad|partid|mercad|tratad)[oa])[^\W\d_]{2,}(?:ad|id)[oa]s?\s+"
                              r"(?:em|n[oa]s?|por|pel[oa]s?|a|com)\s[^,]*,", re.I)   # "fundado em 1988, realiza": the date is not the scene's
_ALREADY_DESCRIBES = re.compile(r"\b(?:é|são|está|estão|tem|têm)\b", re.I)


def _present_events(sentence: str):
    """(start, end, form) of each word of ``sentence`` that is, by its place, the present of a verb that tells an event."""
    for m in re.finditer(_VERB_WORD, sentence):
        word, start = m.group(0), m.start()
        form = word.lower().split("-")[0]
        if form not in _DATED_FORMS or word[0].isupper() and start:
            continue
        near = sentence[max(0, start - 60):start]
        last = re.search(rf"({_VERB_WORD})\s+$", near)
        previous = last.group(1) if last else ""
        reflexive = "-" in word or previous.lower() == "se"
        if not reflexive and previous.lower() in _NO_VERB_AFTER:
            continue
        rest = sentence[m.end():m.end() + 60]
        if form in _EVENT_OR_NOUN and not reflexive and not (
                previous[:1].isupper() or previous.lower() in _THEY or re.match(r"\s+(?:a|o|os|as|em|para|por|com|ao|à)\b", rest)):
            continue
        clause = near[:last.start()] if last and previous.lower() == "se" else near
        if _IN_A_CLAUSE.search(clause) or _STANDS.match(rest) or form in ("faz", "fazem") and _DESCRIBES.match(rest):
            continue
        yield start, m.end(), form


def _tells_event(before: str, sentence: str) -> bool:
    """Whether ``sentence``, right after the narration ``before``, tells an event of that past scene in the present tense."""
    if _TIMELESS.search(sentence):
        return False
    if not _PRETERITE.search(before) or any(form in _EVENT_FORMS for _, _, form in _present_events(before)):
        return False                                                    # the present was already there: nothing switches
    done = _IS_DONE.search(sentence)
    if done:
        lead = sentence[:done.start()]
        if _THEN.search(lead) and not (_DATE_OF_ANOTHER.search(lead) or _PRETERITE.search(lead) or _ALREADY_DESCRIBES.search(lead)
                                       or _IN_A_CLAUSE.search(lead[-60:])):
            return True
    opening = _OPENS_WITH.match(sentence)
    who = opening.group(1) if opening else ""
    same = who.lower() in _THEY or (
        who[:1].isupper() and len(who) > 2 and who.lower() not in _NO_VERB_AFTER and re.search(rf"\b{re.escape(who)}\b", before))
    for start, end, form in _present_events(sentence):
        lead = _OF_A_PARTICIPLE.sub(",", sentence[:start])
        if _PRETERITE.search(lead) or _ALREADY_DESCRIBES.search(lead):
            return False                                                # the scene is told in the past; what follows comments it
        rest = sentence[end:end + 60]
        if _THEN.search(lead):
            return True
        if form in _EVENT_FORMS and (_THEN_OR_SO.search(lead) or _THEN_AFTER.match(rest) or same and start <= 40
                                     or form in ("começa", "começam", "passa", "passam", "volta", "voltam") and _SETS_IN.match(rest)):
            return True
    return False


def _tense_mix(text: str, artistic: bool) -> list[dict]:
    """Adjacent narrative sentences switching between preterite and present
    may be a slip or a historical present: always an unresolved ambiguity."""
    from .morph import tense_profile
    from .text import sentences
    out = []
    labels = []
    for s in sentences(text):
        tenses = {next(iter(v)) for v in tense_profile(s.text, prefer_indicative=True).values() if len(v) == 1}
        labels.append((s, tenses))
    if len(text) >= _A_WHOLE_TEXT and sum(t == {"pret_perf"} for _, t in labels) < 3 * sum(t == {"pres_ind"} for _, t in labels):
        return []       # v0.91: an article that is not a story; in six draws of published texts all four were a present chosen on purpose
    for (a, ta), (b, tb) in zip(labels, labels[1:]):
        if ta == {"pret_perf"} and tb == {"pres_ind"} and not artistic and _tells_event(a.text, b.text) and _inside_a_quotation(text, a.start + 1) == _inside_a_quotation(text, b.start + 1) \
                and not b.text[:1].islower() and not b.text.rstrip().endswith(":") and not a.text.rstrip().endswith(":") and not re.match(r"então,", b.text, re.I):                              # v0.71: from what is told to what somebody says, nothing switches
            out.append(_d("unresolved_ambiguity", "tense_switch", "info", "low", b.start, b.end, b.text,
                          "narration switches from preterite to present: a slip or a historical present",
                          "time of events", "suggest"))
    return out


def _grounding(text: str, facts: list[str] | None, context: dict | None) -> dict:
    """Values of the text against authorised sources. A value whose context
    words match a source value of the same type with another key is a
    mismatch; a value absent from every source is no_evidence (never false)."""
    if not facts:
        return {"status": "not_requested", "diagnostics": []}
    from .router import genre_value
    if genre_value(context) == "literary":
        return {"status": "skipped_fiction", "diagnostics": []}
    from .spans import HARD_TYPES, extract
    source_spans = [s for f in facts for s in extract(f) if s.type in HARD_TYPES]
    keys = {s.key for s in source_spans}
    out = []
    for span in extract(text):
        if span.type not in HARD_TYPES or span.key in keys:
            continue
        rivals = [s for s in source_spans if s.type == span.type and set(s.anchors) & set(span.anchors)]
        if rivals:
            out.append(_d("source_mismatch", f"{span.type}_differs", "major", "medium", span.start, span.end,
                          span.text, f"the source gives {rivals[0].text} in the same context", "facts", "suggest",
                          source_value=rivals[0].text))
        else:
            out.append(_d("no_evidence", f"{span.type}_not_in_sources", "info", "high", span.start, span.end,
                          span.text, "not found in the authorised sources (absence is not falsity)", "none",
                          "suggest"))
    return {"status": "checked", "diagnostics": out}


def proofread(text: str, diagnosis: dict, mode: str | None) -> dict:
    """Apply the fixes the mode authorises (formal, high confidence, auto_fix).
    Everything else stays as a suggestion. Returns the text and what changed."""
    policy = mode_policy(mode)
    if "formal_error" not in policy["authorized"]:
        return {"text": text, "applied": [], "mode": policy["mode"], "reason": "mode does not authorise edits"}
    fixes = [d for d in diagnosis["diagnostics"] if d["class"] == "formal_error" and d["action"] == "auto_fix"
             and d["confidence"] == "high" and "fix" in d]
    out, last, applied = [], 0, []
    for d in sorted(fixes, key=lambda d: d["start"]):
        if d["start"] < last:
            continue
        out.append(text[last:d["start"]] + d["fix"])
        last = d["end"]
        applied.append({"type": d["type"], "before": d["text"], "after": d["fix"], "start": d["start"]})
    out.append(text[last:])
    return {"text": "".join(out), "applied": applied, "mode": policy["mode"]}
