"""v0.39 (C9, docs/releases/v0.39/PLAN_FAITHFUL.md): a refusal needs proof that a value is gone or changed.

``compare`` counts what the original states and what the candidate states. Where the candidate itself shows that the value
is still there, said fewer times, in another form or by another word, the alert is a question (``major``) for the judge or a
person, never silence. ``rewording`` says which case it is. Two cases say exactly the same and are only recorded (``info``):
"1 mercado" / "um mercado", and the same quotation between single marks.
"""
from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

from . import signals
from .text import contains_word, fold

_DATA = Path(__file__).resolve().parent / "data" / "kept_values.json"
_WORD = re.compile(r"[^\W\d_]+")
_NAME = r"[A-ZÀ-Ý][\wÀ-ÿ]+"
_NAME_RUN = re.compile(rf"{_NAME}(?:\s+(?:d[eao]s?\s+)?{_NAME})+")
_DATE_KEY = re.compile(r"date:(?P<y>\d{4}|----)-(?P<m>\d{2})(?:-(?P<d>\d{2}))?$")


_CONTRACTED = (("de", "d(?:e|[oa]s?)"), ("em", "(?:em|n[oa]s?)"), ("por", "(?:por|pel[oa]s?)"), ("a", "(?:a|aos?|as)"))


@lru_cache(maxsize=1)
def _data() -> dict:
    return json.loads(_DATA.read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _pattern(name: str, label: str | None = None) -> re.Pattern:
    """The expressions of a list, folded; "*" at the end is a prefix."""
    items = _data()[name] if label is None else _data()[name].get(label, [])
    def written(e):
        e = re.escape(fold(e)).replace(r"\*", r"\w*")
        for preposition, forms in _CONTRACTED:                                          # "resulta de" ~ "resulta da"
            e = re.sub(rf"\\ {preposition}$", rf"\\ {forms}", e)
        return e
    alternatives = "|".join(written(e) for e in sorted(items, key=len, reverse=True))
    return re.compile(rf"(?<!\w)(?:{alternatives})(?!\w)" if items else r"(?!)")


# --- names -----------------------------------------------------------------------------------------------------------
def _singular(word: str) -> str:
    for plural, one in (("ais", "al"), ("eis", "el"), ("ois", "ol"), ("oes", "ao"), ("ns", "m"), ("s", "")):
        if word.endswith(plural) and len(word) > len(plural) + 2:
            return word[:-len(plural)] + one
    return word


def _respelled(name: str, other: str) -> bool:
    """One name written two ways: a place with two forms ("Iorque"/"York"), or its plural ("Forças"/"Força"). Letters that are
    only close make another person ("Mariana"/"Marina"), however often a rewrite mends a typing slip."""
    a, b = (re.sub(r"[cp](?=[tc])", "", _singular(fold(w))) for w in (name, other))              # "Actor" ~ "Ator"
    pairs = _data()["place_names"] + _data()["institution_words"]
    return a == b and fold(name) != fold(other) or any({a, b} <= set(pair) and a != b for pair in pairs)


def _same_people(name: str, other: str) -> bool:
    """A place and its adjective, either way: "Peru"/"peruana", "China"/"chinesa", "Holandês"/"Holanda", "Bernense"/"Bernês".
    Between two capitalised words only the endings of peoples count ("Silva"/"Silveira" are two families)."""
    a, b = fold(name), fold(other)
    common = next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    if a == b or common < 4:
        return False
    people, adjective = _pattern("people_endings"), _pattern("adjective_endings")
    for k in {common, max(4, common - 1)}:                                   # "venezuel|a" and "venezuel|ana" share the vowel
        x, y = a[k:], b[k:]
        if other[0].isupper():
            if len(x) <= 5 and len(y) <= 5 and (people.fullmatch(x) or people.fullmatch(y)):
                return True
        elif len(x) <= 2 and adjective.fullmatch(y):
            return True
    return False


def _name_kept(name: str, src: str, out: str, new_names: list[str], replaced: bool) -> str | None:
    if any(_respelled(name, other) for other in new_names):
        return "spelling_variant"
    joined = re.search(rf"(?<!\w){re.escape(name)}-(\w+)", src)
    if joined and contains_word(fold(out), fold(name + joined.group(1))):
        return "spelling_variant"
    known = {fold(w) for w in _WORD.findall(src)}
    fresh = sorted({w for w in _WORD.findall(out) if fold(w) not in known})
    if any(_singular(fold(w)) == _singular(fold(name)) for w in fresh):
        return "spelling_variant"                              # "República Socialista" -> "repúblicas socialistas"
    if any(_same_people(name, w) for w in fresh):
        return "name_as_adjective"
    if not replaced:
        for run in _NAME_RUN.finditer(src):
            tokens = re.findall(_NAME, run.group(0))
            if name in tokens and any(t != name and contains_word(out, t) for t in tokens):
                return "name_shortened"
    return None


# --- values ----------------------------------------------------------------------------------------------------------
def _date_parts(key: str) -> tuple | None:
    m = _DATE_KEY.match(key or "")
    return (m["y"], m["m"], m["d"]) if m else None


def _same_date(a: tuple, b: tuple, text_of_the_shorter: str) -> bool:
    """One date that gives fewer parts than the other, whose year the text says elsewhere."""
    (y, m, d), (y2, m2, d2) = a, b
    if (m, d) != (m2, d2) or "----" not in (y, y2) or y == y2:
        return False
    return contains_word(text_of_the_shorter, y if y2 == "----" else y2)


_MONTHS = "janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro".split()
_ORDINALS = "primeir segund terceir quart quint sext setim oitav non decim".split()


@lru_cache(maxsize=None)
def _ordinal_word(n: int) -> re.Pattern:
    return re.compile(rf"(?<!\w){_ORDINALS[n - 1]}[oa]s?(?!\w)" if 1 <= n <= 10 else r"(?!)")


def _digits(text: str) -> str:
    return re.sub(r"\D", "", text)


def _number(issue: dict) -> Decimal | None:
    m = re.match(r"(?:number|quantity|percent|money:[A-Z]+):(-?\d+(?:\.\d+)?)(?::|$)", issue.get("key") or "")
    try:
        return Decimal(m.group(1)) if m else None
    except InvalidOperation:
        return None


def _value_kept(issue: dict, issues: list[dict], src, out) -> tuple[str, str] | None:
    """(severity, case) when the value of a missing or added span is in the other text after all."""
    missing = issue["code"] == "span_missing"
    here, there = (src, out) if missing else (out, src)
    kind, text, key = issue.get("type"), issue.get("text") or "", issue.get("key") or ""
    if missing and issue.get("actual_count"):
        return "major", "fewer_mentions"
    others = [i for i in issues if i["code"] == ("span_added" if missing else "span_missing") and i.get("type") != "entity"]
    if kind == "number" and key == "number:1":
        after = re.search(rf"(?<!\w)1\s+(\w+)", here.text)
        if after and re.search(rf"(?<!\w)uma?\s+{re.escape(after.group(1))}(?!\w)", there.text, re.I):
            return "info", "one_or_article"
    if kind == "quote":
        inner = text[1:-1].strip("'’‘ ")
        words = r"\W+".join(re.escape(w) for w in re.findall(r"\w+", fold(inner)))
        if not words:
            return None
        if re.search(rf"[‘'’]\s*{words}\W?\s*[’']", fold(there.text)):
            return "info", "single_quotation_marks"
        if missing and len(inner.split()) <= 4 and not re.search(r"[.!?;:]", inner) and re.search(rf"(?<!\w){words}(?!\w)", fold(there.text)):
            return "major", "quote_marks_removed"
    if kind == "relative_time" and key == "relative_time:today" and _pattern("currently").search(fold(there.text)):
        return "major", "today_or_currently"
    if kind == "ordinal" and _ordinal_word(int(re.match(r"\d+", text).group(0))).search(fold(there.text)):
        return "major", "ordinal_in_words"
    if not missing and any(s.type == "quote" and contains_word(s.text, text) for s in src.spans):
        return "major", "quote_marks_removed"                  # the value was inside a quotation that lost its marks
    if kind == "date":
        mine = _date_parts(key)
        if mine and mine[0] != "----" and re.search(
                rf"(?<!\w){_MONTHS[int(mine[1]) - 1]}\s+(?:d[eo]|daquele|desse|deste)\s+(?:mesmo\s+|proprio\s+)?ano(?:\s+(?:seguinte|anterior))?(?!\w)",
                fold(there.text)):
            return "major", "date_in_parts"
        for other in others:
            theirs = _date_parts(other.get("key"))
            if mine and theirs and _same_date(mine, theirs, there.text if mine[0] != "----" else here.text):
                return "major", "date_in_parts"
    value = _number(issue)
    if value is None:
        return None
    if kind == "number" and missing and any(s.type in ("date", "identifier", "version") and re.search(
            rf"(?<!\d){re.escape(_digits(text))}(?!\d)", s.text) for s in out.spans) and _digits(text):
        return "major", "inside_another_value"
    if kind == "number" and value == 2 and missing and re.search(r"(?<!\w)amb[ao]s(?!\w)", out.text, re.I):
        return "major", "both"
    if kind == "number" and value == 2 and re.search(rf"(?<!\w)(?:[oa]s|[dn][oa]s|aos|às|pel[oa]s|ess[ea]s|est[ea]s)\s+{re.escape(text)}(?!\w)", here.text,
                                                     re.I):
        return "major", "definite_count"
    if kind in ("number", "quantity") and re.search(r":(?:times)$", key if kind == "quantity" else "") or kind == "number" and any(
            (o.get("key") or "").endswith(":times") and _number(o) == value for o in others):
        if any(_number(o) == value for o in others):
            return "major", "times_counted_otherwise"
    if kind == "quantity" and missing and re.match(r"(?:uma?)\s", text, re.I) and contains_word(out.text, text.split(None, 1)[1]):
        return "major", "one_or_article"
    for other in others:                                       # "42.233" and "42,233": the separator, or a thousand times more
        if other.get("type") == kind and _digits(other.get("text") or "") == _digits(text) and _number(other) != value and \
                re.search(r"\d[.,]\d", text) and re.search(r"\d[.,]\d", other["text"]):
            return "major", "decimal_mark"
    return None


# --- markers ---------------------------------------------------------------------------------------------------------
_PROOF_NOUN = re.compile(r"(?<!\w)(?:[ao]s?|uma?s?|[nd]as?|pelas?|numa|duma|cada|toda|esta|essa|aquela|sua|minha|[àa]s?|de|em)\s+provas?(?!\w)"
                         r"(?!\s+(?:d[eao]\s+que|d[oa]\s+contr|disso|disto|cabal|cabais|concret|cient|document|material|contra))")


def _said_near(text: str, label: str) -> int:
    """How many expressions of the text say something close to a marker class without being one of its markers."""
    for m in reversed(signals.markers(text)):
        if m.label == label:
            text = text[:m.start] + " | " + text[m.end:]
    return len(_pattern("near", label).findall(fold(text)))


def _proof_nouns(text: str) -> int:
    return len(_PROOF_NOUN.findall(fold(text)))


def _marker_kept(label: str, source: str, candidate: str, delta: int) -> str | None:
    """The marker one sentence has and the other lacks is said there by a close expression that the first one lacks. What
    changed may still be the strength of the claim, so it is a question."""
    has, lacks = (source, candidate) if delta < 0 else (candidate, source)
    if label == "modality.certainty" and _proof_nouns(has) - _proof_nouns(lacks) >= abs(delta):
        return "noun_not_a_marker"
    if label == "modality.certainty" and re.search(r"(?<!\w)(?:com)?prov(?:a|am|ou|aram)(?!\w)", fold(has)):
        return None                                            # "prova que" is stronger than "mostra que"
    if _said_near(lacks, label) - _said_near(has, label) >= abs(delta):
        return "close_expression"
    return None


def soften(issues: list[dict], src, out, counterpart=None, changed_pairs=None) -> list[dict]:
    """The issues, with the ``critical`` ones whose value the texts still share turned into questions. ``counterpart`` gives
    the source sentence aligned to a candidate sentence, and the reverse (moved markers); ``changed_pairs(label, sign)``, every
    aligned pair whose count of a marker moved in that direction, with by how much."""
    result = list(issues)
    new_names = [i["text"] for i in issues if i["code"] == "span_added" and i.get("type") == "entity"]
    lost_names = [i["text"] for i in issues if i["code"] == "span_missing" and i.get("type") == "entity"]
    swapped = {fold(i["source_value"]) for i in issues if i["code"] == "closed_value_changed"}   # "do Sul" -> "do Oeste"
    unexplained = [n for n in new_names if not any(_respelled(o, n) for o in lost_names)]
    first = {w for w in re.findall(rf"(?<!\w){_NAME}", out.text) if not contains_word(src.text, w)}   # a name may open a sentence
    for k, item in enumerate(issues):
        if item["severity"] != "critical" or item.get("rewording"):
            continue
        kept = None
        if item["code"] in ("span_missing", "span_added") and item.get("type") == "entity":
            case = _name_kept(item["text"], src.text, out.text, sorted(first), bool(unexplained) or fold(item["text"]) in swapped) if item["code"] == "span_missing" else None
            kept = ("major", case) if case else None
        elif item["code"] in ("span_missing", "span_added"):
            kept = _value_kept(item, issues, src, out)
        elif item["code"] in ("modality_changed", "causality_changed") and item.get("location") and changed_pairs:
            delta = item["after"] - item["before"]
            pairs = changed_pairs(item["label"], delta)
            cases = [_marker_kept(item["label"], a, b, local) for a, b, local in pairs]
            if cases and all(cases) and sum(abs(local) for *_, local in pairs) >= abs(delta):
                kept = ("major", cases[0])
        elif item["code"] == "causality_moved" and counterpart:
            pairs = ((item["removed_from"], counterpart(item["removed_from"], True), -1),
                     (counterpart(item["added_to"], False), item["added_to"], 1))
            case = next((c for a, b, d in pairs if a and b and (c := _marker_kept(item["label"], a, b, d))), None)
            kept = ("major", case) if case else None
        if kept:
            result[k] = dict(item, severity=kept[0], rewording=kept[1])
    return result
