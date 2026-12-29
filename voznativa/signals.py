"""Closed-class semantic markers: negation, modality, quantifiers, conditions,
causality, commitments and attribution.

The marker lexicon lives in ``data/markers_pt_br.json`` with its evidence level
and known gaps. Matching is accent-folded and longest-phrase-first, so "a não
ser que" counts as a condition and does not also count as a negation.
"""
from __future__ import annotations

import json
from bisect import bisect_left
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .text import fold

DATA = Path(__file__).resolve().parent / "data" / "markers_pt_br.json"
_TOKEN_RE = re.compile(r"\w+(?:-\w+)*|[,;:()]", re.UNICODE)
_CLAUSE_OPENERS = frozenset({"e", "mas", "ou", "so", "somente", "apenas", "porem", ",", ";", ":", "("})


@dataclass(frozen=True)
class Marker:
    category: str
    cls: str
    phrase: str
    start: int
    end: int

    @property
    def label(self) -> str:
        return f"{self.category}.{self.cls}"


@lru_cache(maxsize=1)
def lexicon() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _phrases() -> list[tuple[tuple[str, ...], str, str]]:
    items = []
    for category, classes in lexicon()["categories"].items():
        for cls, phrases in classes.items():
            for phrase in phrases:
                items.append((tuple(fold(phrase).split()), category, cls))
    # Longest phrases first so multiword expressions win over their parts;
    # among equal lengths, exact entries win over prefix (*) entries.
    items.sort(key=lambda item: (len(item[0]), not item[0][-1].endswith("*")), reverse=True)
    return items


@lru_cache(maxsize=1)
def _compounds() -> dict[str, list[tuple[str, str]]]:
    raw = lexicon().get("compounds", {})
    return {fold(word): [tuple(label.split(".", 1)) for label in labels]
            for word, labels in raw.items() if not word.startswith("_")}


@lru_cache(maxsize=1)
def _patterns() -> list[tuple[re.Pattern, str, str]]:
    return [(re.compile(p["regex"], re.I), *p["label"].split(".", 1)) for p in lexicon().get("patterns", [])]


@lru_cache(maxsize=1)
def _backward_causal() -> list[tuple[str, ...]]:
    return [tuple(fold(p).split()) for p in lexicon().get("causal_orientation", {}).get("backward", [])]


def causal_orientation(phrase: str) -> str:
    """'backward' when the cause follows the marker (X porque Y), else 'forward'."""
    tokens = [("a+" if t.startswith("àqu") else "") + fold(t) for t in _TOKEN_RE.findall(phrase)]
    for candidate in _backward_causal():
        if len(candidate) == len(tokens) and _phrase_matches(candidate, tokens):
            return "backward"
    return "forward"


@lru_cache(maxsize=1)
def polarity_antonyms() -> list[tuple[str, str]]:
    return [tuple(pair) for pair in lexicon().get("polarity_antonyms", [])]


@lru_cache(maxsize=1)
def severity_rules() -> dict[str, frozenset[str]]:
    raw = lexicon().get("comparison", {}).get("severity", {})
    return {key: frozenset(raw.get(key, [])) for key in
            ("critical_when_localized", "review_only_on_addition", "informational")}


@lru_cache(maxsize=1)
def category_level() -> frozenset[str]:
    return frozenset(lexicon().get("comparison", {}).get("category_level", []))


_AFTER_IF = frozenset("chover for forem houver tiver tiverem puder puderem vier quiser fizer der estiver fosse fossem tivesse houvesse".split())


_PRONOUN_INSIDE = re.compile(r"(\w+r)-(?:se|me|te|lhes?|nos|l?[oa]s?)-(ei|as|a|emos|ao|ia|iam|iamos)")
_WITH_PRONOUN = re.compile(r"(.+)-(?:se|me|te|lhes?|nos|[oa]s?)")


@lru_cache(maxsize=1)
def _modal_words() -> frozenset[str]:
    """The one-word marks of possibility, duty and cause, and the verbs that open a longer one ("fez com que")."""
    marks = [p for name in ("modality", "causality") for phrases in lexicon()["categories"][name].values() for p in phrases if not p.endswith("*")]
    return frozenset(fold(p.split()[0]) for p in marks if " " not in p or p.split()[0] in ("faz", "fazem", "fez", "fizeram", "leva", "levam", "levou", "levaram"))


def _without_pronoun(token: str, after: str) -> str:
    """v0.70: "pode-se ver" and "se pode ver" say the same, and only the second was read as a possibility. "Deve-se à fome" tells a cause."""
    if token.startswith("recem-"):
        return token[6:]                                        # "recém-garantida" is still "garantida"
    if token.endswith("-mos") and token[:-4] + "mos" in _modal_words():
        return token[:-4] + "mos"                                # "poderia-mos", the end of the verb cut off
    middle = _PRONOUN_INSIDE.fullmatch(token)                   # "poder-se-ia" is "poderia"
    if middle:
        whole = middle[1] + middle[2]
        return whole if whole in _modal_words() else token
    m = _WITH_PRONOUN.fullmatch(token)
    if not m or m[1] not in _modal_words() or m[1].startswith("dev") and after in ("a", "ao", "aos", "as"):
        return token
    return m[1]


def markers(text: str) -> list[Marker]:
    tokens = [(fold(m.group(0)), m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]
    folded = [t[0] for t in tokens]
    if "-" in text:
        folded = [_without_pronoun(t, folded[i + 1] if i + 1 < len(folded) else "") if "-" in t else t for i, t in enumerate(folded)]
    if "àqu" in text:                                           # v0.66: "devido àquela obra" is "devido a" + "aquela"; "levou aquela" is not
        folded = ["a+" + w if text.startswith("àqu", t[1]) else w for w, t in zip(folded, tokens)]
    used = [False] * len(tokens)
    found: list[Marker] = []

    starts = [t[1] for t in tokens]

    # 1. Constructions (regex) consume their tokens first.
    for pattern, category, cls in _patterns():
        for m in pattern.finditer(text):
            if category == "aspect" and _noun_after_accent(m.group(0)):
                continue
            # Tokens wholly inside the match; bisect instead of a scan per match (H5).
            first = bisect_left(starts, m.start())
            idx = []
            for i in range(first, len(tokens)):
                if tokens[i][1] >= m.end():
                    break
                if tokens[i][2] <= m.end():
                    idx.append(i)
            if not idx or any(used[i] for i in idx):
                continue
            for i in idx:
                used[i] = True
            found.append(Marker(category, cls, m.group(0), m.start(), m.end()))

    # 2. Compound words that carry two meanings (im+possível).
    compounds = _compounds()
    for i, token in enumerate(folded):
        if not used[i] and token in compounds:
            used[i] = True
            for category, cls in compounds[token]:
                found.append(Marker(category, cls, text[tokens[i][1]:tokens[i][2]], tokens[i][1], tokens[i][2]))

    for i in range(len(tokens) - 1):                             # v0.68: "senão houver verba" is "se não houver verba", written together
        if folded[i] == "senao" and not used[i] and (folded[i + 1] in _AFTER_IF or folded[i + 1:i + 3] == ["me", "engano"]):
            used[i] = True
            found += [Marker(category, cls, text[tokens[i][1]:tokens[i][2]], tokens[i][1], tokens[i][2]) for category, cls in (("condition", "conditional"), ("negation", "explicit"))]

    # 3. Closed-class phrases, longest first. Prepositions inside a phrase
    #    also match their article contractions ("leva a" ~ "leva à/ao").
    #    Same phrase order and claiming as a scan of every position, but only
    #    positions whose token can start the phrase are tried (H5), and only
    #    the phrases that some token of the text can start (v0.64).
    where: dict[int, list[int]] = {}
    for i, token in enumerate(folded):
        for k in _started_by(token):
            where.setdefault(k, []).append(i)
    for k in sorted(where):
        phrase, category, cls = _phrases()[k]
        n = len(phrase)
        for i in where[k]:
            if i > len(tokens) - n:
                break
            if any(used[i:i + n]) or not _phrase_matches(phrase, folded[i:i + n]):
                continue
            if phrase == ("se",) and not _clause_initial(folded, i):
                continue
            if n == 1 and _other_reading(text, tokens, folded, i):
                continue
            for j in range(i, i + n):
                used[j] = True
            found.append(Marker(category, cls, text[tokens[i][1]:tokens[i + n - 1][2]],
                                tokens[i][1], tokens[i + n - 1][2]))
    return _negative_concord(sorted(found, key=lambda m: m.start))


def _noun_after_accent(phrase: str) -> bool:
    """v0.24: "começou à falar" is "começou a falar" with a wrong accent; in "voltou à melhor fase" the accent is right
    and the word is not a verb. The same word classes that ``diagnose`` uses for the accent itself."""
    accented = re.search(r"\sà\s+(?:se\s+)?(\w+)$", phrase, re.I)
    if not accented:
        return False
    from .diagnose import infinitive_after_accent
    return not infinitive_after_accent(accented.group(1))


_CONTRACTIONS = {
    "a": frozenset({"a", "ao", "aos", "as"}),
    "de": frozenset({"de", "do", "da", "dos", "das"}),
    "em": frozenset({"em", "no", "na", "nos", "nas", "num", "numa"}),
    "por": frozenset({"por", "pelo", "pela", "pelos", "pelas"}),
}


@lru_cache(maxsize=65536)
def _started_by(token: str) -> tuple[int, ...]:
    """The phrases, by their place in ``_phrases()``, whose first entry is this word or a prefix of it."""
    exact, prefixes = _first_entries()
    return (*exact.get(token, ()), *(k for stem, k in prefixes if token.startswith(stem) and len(token) > len(stem)))


@lru_cache(maxsize=1)
def _first_entries() -> tuple[dict[str, list[int]], list[tuple[str, int]]]:
    exact, prefixes = {}, []
    for k, (phrase, _, _) in enumerate(_phrases()):
        if phrase[0].endswith("*"):
            prefixes.append((phrase[0][:-1], k))
        else:
            exact.setdefault(phrase[0], []).append(k)
    return exact, prefixes


def _token_matches(pattern: str, token: str) -> bool:
    if pattern.endswith("*"):  # prefix entry ("aument*" ~ aumentou, aumento)
        return token.startswith(pattern[:-1]) and len(token) > len(pattern) - 1
    return pattern == token


def _phrase_matches(phrase: tuple[str, ...], window: list[str]) -> bool:
    if len(phrase) == 1:
        return _token_matches(phrase[0], window[0])
    # Contractions only after the first word ("leva a" ~ "leva ao"): in the
    # first slot they turned "na função de gerente" (in the role of) into "em
    # função de" (because of) and "pela conta de luz" into "por conta de".
    return phrase[0] == window[0] and all(
        p == w or p == "a" and w.startswith("a+") or (p in _CONTRACTIONS and w in _CONTRACTIONS[p]) for p, w in zip(phrase[1:], window[1:]))


_HEAD_NEGATORS = frozenset({"nao", "nn", "senao"})                      # "senao" is counted only where it stands for "se não"


def _negative_concord(found: list[Marker]) -> list[Marker]:
    """PT-BR negative concord: in "não afetou nenhum cliente" the n-word after
    "não" repeats the same negation. Relabel it so negation is counted once."""
    out, seen_head = [], False
    for m in found:
        if m.category == "negation" and m.cls == "explicit":
            if fold(m.phrase) in _HEAD_NEGATORS:
                seen_head = True
            elif seen_head:
                m = Marker("negation_concord", "n_word", m.phrase, m.start, m.end)
        out.append(m)
    return out


def _clause_initial(folded: list[str], i: int) -> bool:
    return i == 0 or folded[i - 1] in _CLAUSE_OPENERS


@lru_cache(maxsize=1)
def _homographs() -> dict[str, frozenset[str]]:
    data = lexicon().get("homographs", {})
    return {k: frozenset(fold(w) for w in v) for k, v in data.items() if not k.startswith("_")}


def _sentence_initial(text: str, tokens: list, i: int) -> bool:
    # look back only over the characters between the previous token and this one (no slice of the text).
    # v0.12: a single line break is wrapping, not a sentence start; only sentence punctuation or a blank line
    # (paragraph break) is. Wrapping changed the reading of a homograph in rc1 (evals/test_v012_wrap_invariance).
    stop = tokens[i - 1][2] if i else 0
    breaks = 0
    for k in range(tokens[i][1] - 1, stop - 1, -1):
        if text[k] in ".!?":
            return True
        if text[k] == "\n":
            breaks += 1
            if breaks == 2:
                return True
    return i == 0


@lru_cache(maxsize=64)
def _told_questions(text: str) -> frozenset[int]:
    from .govern import asked_reasons
    return frozenset(asked_reasons(text))


_ASKS_WHY = re.compile(r"[^.!?\n]*\?")


def _other_reading(text: str, tokens: list, folded: list[str], i: int) -> bool:
    """True when a one-word marker is, here, a homograph that never carries its meaning (V011-GAP-31): the
    ordinal after a determiner, the adjective "preciso" outside the verb's contexts, the participle "salvo"
    after a copula.
    Decided by the grammatical context only; see ``homographs`` in the marker data."""
    h = _homographs()
    word = folded[i]
    if word == "porque" and "?" in text and _ASKS_WHY.match(text, tokens[i][2]):
        # v0.66: "você saiu porque?" and "Porque a loja fechou?" ask for a cause; they do not state one
        if _sentence_initial(text, tokens, i) or text[:tokens[i][1]].rstrip()[-1:] == ":" or text[tokens[i][2]:].lstrip()[:1] == "?":
            return True
    if word == "porque" and tokens[i][1] in _told_questions(text):
        return True                                             # v0.77: "não sei porque a loja fechou", which is "por que"
    prev = folded[i - 1] if i and not _sentence_initial(text, tokens, i) else None
    nxt = folded[i + 1] if i + 1 < len(folded) else None
    if word == "estima" and (prev == "auto" or prev in h.get("determiners", ())):
        return True                                             # "a autoestima", "a auto estima": the noun
    if word.startswith("associad") and prev == "ex":
        return True                                             # "um ex associado", "um ex-associado": who left the club
    if word in ("deve", "devem", "devera", "deverao", "devia", "deviam", "deveria", "deveriam", "deva", "devam") and prev == "se" and nxt in ("a", "ao", "aos", "as"):
        return True                                             # "se deve à fome" tells a cause, like "deve-se à fome"
    if word in ("caso", "prova"):
        # v0.83: "o caso ocorreu", "estudo de caso", "a prova do concurso". "No caso de chuva" is still a condition; "no caso de Ana" is not
        if word == "caso" and prev == "no" and nxt == "de" and i + 2 < len(tokens) and text[tokens[i + 2][1]].islower():
            return False
        if word == "prova" and nxt == "de" and i + 2 < len(tokens) and folded[i + 2] == "que":
            return False                                        # "a prova de que o réu mentiu"
        return prev in h.get("determiners", ()) or prev in h.get("before_the_noun", ())
    if word in h.get("noun_after_determiner", ()):
        return prev in h.get("determiners", ())
    if word in h.get("participle_after_copula", ()):
        return prev in h.get("copulas", ())
    if word in h.get("verb_unless_adjective", ()):
        if prev is None or prev in h.get("verb_heads", ()):
            return False
        if nxt and (nxt in h.get("verb_complements", ()) or re.fullmatch(r"\w*(?:ar|er|ir|or)", nxt)):
            return False
        return True
    return False


def profile(text: str) -> Counter:
    """Counter of ``category.class`` labels."""
    return Counter(m.label for m in markers(text))
