"""Compare a candidate rewrite against its source through the Semantic Ledger.

Verdict policy (conservative by design):

* ``identical``: same text after whitespace/quote normalization. The only
  case where equivalence is proven deterministically.
* ``fail``: a deterministic check found a violation (protected value lost,
  changed, swapped or added; a negation/modality flip in an aligned sentence).
* ``review_required``: a heuristic found a change that may alter meaning.
* ``no_deterministic_issues``: nothing was found, which is *not* proof of
  equivalence. ``semantic_equivalence`` stays ``"unverified"`` until a judge
  (LLM or human) records a verdict through :func:`apply_judgment`.
"""
from __future__ import annotations

import json
import re
from bisect import bisect_left
from collections import Counter
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

from . import allegations
from . import hyphens
from . import ledger as ledger_mod
from . import morph
from . import oldspelling
from . import opposites
from . import otherlanguage
from . import spans as spans_mod
from . import signals
from . import stated as stated_mod
from . import whichnumber
from . import whose
from .spans import HARD_TYPES, UNITS, across_paragraphs, quotations
from .text import canonical, contains_word, content_stems, fold, _letters_key, _NO_KEY, normalize_surface, stem, STOPWORDS, words

_STOP_FOLDED = frozenset(fold(w) for w in STOPWORDS)

SCHEMA_VERSION = 1

# Thresholds are heuristic and uncalibrated; evals pin their behavior.
ALIGN_MIN_SIMILARITY = 0.5
OMISSION_MAX_COVERAGE = 0.4
ADDITION_MIN_NOVELTY = 0.6
MIN_STEMS_FOR_COVERAGE = 3
LENGTH_RATIO_BOUNDS = (0.5, 1.8)

INLINE_ADDITION_MIN_NEW_STEMS = 4
CLAUSE_MIN_NEW_STEMS = 2
CLAUSE_MIN_NOVELTY = 0.66

LIMITATIONS = [
    "Marker counts cannot see lexical antonyms (aumentou/diminuiu) or morphological negation (impossível).",
    "Sentence alignment uses crude stem overlap; heavy restructuring produces review flags, not proof.",
    "Entity detection relies on capitalization and misses lower-case names.",
    "Lost actions are found only when the source verb leaves no stem behind and the candidate keeps "
    "only light verbs (predicate_missing); a different content verb is reported, not judged (predicate_replaced).",
    "No deterministic result proves semantic equivalence; only identity does.",
]


GENERATOR_RELATIONS = {"same_agent", "same_model", "same_vendor", "different_model", "different_provider",
                       "independence_verified", "unknown"}
# v0.10 CP6 (V010-GAP-01/02, decision D-02): only a relation that shows independence lets an
# LLM "equivalent" accept a candidate. "unknown" no longer does: two commands can run the same
# model. same_vendor (another model of the same vendor) accepts with independence "partial",
# stated in the report. independence_verified needs evidence in the judgment itself.
ACCEPTING_RELATIONS = {"different_model", "different_provider", "independence_verified", "same_vendor"}
PARTIAL_INDEPENDENCE = {"same_vendor", "different_model"}


def _jaccard(a: set, b: set) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _issue(code: str, severity: str, message: str, **extra) -> dict:
    return {"code": code, "severity": severity, "message": message, **extra}


def compare(original: str, candidate: str, protect: list[str] | tuple = (), omission_allowed: bool = False) -> dict:
    """``omission_allowed`` (v0.11, V011-GAP-22) is the caller's mode contract (the engine's judge request): a
    requested condensation may leave spans out, so a pure omission becomes a question for the judge."""
    original, candidate = canonical(original), canonical(candidate)
    if normalize_surface(original) == normalize_surface(candidate):
        return _report("identical", [], original, candidate)

    written, updated, back = original, None, []
    if oldspelling.has_old_spelling(original):
        original, updated, back = _updated_spelling(original, candidate, protect)
    else:
        original, updated, back = _mended_slips(original, candidate, protect)
    src = ledger_mod.build(original, protect)
    out = ledger_mod.build(candidate, protect)
    issues: list[dict] = []
    issues += _span_issues(src, out)
    issues += _binding_issues(src, out)
    alignment = _align(src, out)
    issues += _signal_issues(src, out, alignment)
    issues += _causal_direction_issues(src, out, alignment)
    issues += _negation_head_issues(src, out, alignment)
    issues += _negation_role_issues(src, out, alignment)
    issues += _crossing_issues(src, out, alignment)
    issues += _order_issues(src, out, alignment)
    issues += _referent_issues(src, out, alignment)
    issues += _tense_issues(src, out, alignment)
    issues += _predicate_issues(src, out, alignment)
    issues += _class_issues(src, out, alignment)
    issues += _event_issues(src, out, alignment)
    issues += _coordination_issues(src, out, alignment)
    issues += _polarity_issues(src, out, alignment)
    issues += _opposite_issues(src, out, alignment, issues)
    issues += _attribution_issues(src, out)
    issues += _allegation_issues(src, out, alignment)
    issues += _coverage_issues(src, out)
    issues += _omitted_clause_issues(src, out, alignment, issues)
    issues += _length_issues(original, candidate)
    issues += _structure_issues(src, out)
    issues += _regional_referent_issues(original, candidate)
    issues += [i for i in _spelling_regime_issues(written, candidate) if i["code"] != "spelling_modernized" or all(u["code"] != i["code"] for u in updated or [])]
    issues = _discourse_issues(original, candidate, issues)
    issues += _lookalike_issues(written, candidate)
    issues += _name_issues(original, candidate) + _number_issues(original, candidate, issues)
    if omission_allowed and len(candidate.split()) < len(original.split()):
        issues = _told_in_another_language(_precision_reduced(_without_list_numbers(issues, out), original, candidate), src)
        issues = _omission_under_request(issues, src, out)
        issues = _words_followed_their_clause(issues, src, out)
        issues = _left_with_their_sentence(issues, src, out)
        issues += _inverted_claims(original, candidate)
    if back:
        issues = [_as_written(i, original, written, back, candidate) for i in issues]
    issues += updated or []

    if any(i["severity"] == "critical" for i in issues):
        status = "fail"
    elif any(i["severity"] == "major" for i in issues):
        status = "review_required"
    else:
        status = "no_deterministic_issues"
    report = _report(status, issues, original, candidate, src=src, out=out)
    unread = [p for p in otherlanguage.passages(original) if len(p.split()) > 5] if omission_allowed else []
    if sum(len(p.split()) for p in unread) >= 20:                # v0.56: only the dates, amounts and denials of these were read
        report["other_language"] = unread
    if omission_allowed and (told := allegations.open_claims([e.sentence.text for e in src.entries], candidate)):
        report["open_claims"] = told                            # v0.82: suspicions and accusations a summary may tell as facts; whoever reads decides
    return report


_REDUCIBLE = {"number", "money", "percent", "quantity"}


def _key_value(issue: dict) -> tuple[str, Decimal] | None:
    """(type and unit, value) of a numeric span from its ledger key ("money:BRL:3200000" ->
    ("money:BRL", 3200000), "quantity:3:mo" -> ("quantity:mo", 3)); None for any other span."""
    parts = (issue.get("key") or "").split(":")
    if issue.get("type") not in _REDUCIBLE or len(parts) < 2:
        return None
    at = 2 if parts[0] == "money" and len(parts) > 2 else 1
    try:
        return ":".join(parts[:at] + parts[at + 1:]), Decimal(parts[at])
    except InvalidOperation:
        return None


def _coarsens(value: Decimal, reduced: Decimal) -> bool:
    """``reduced`` is ``value`` rounded to the nearest, or truncated, at a coarser place than ``value``
    has: 1247 -> 1200, 1000 or 1250; 3.2 -> 3; 12.4 -> 12. Not 1300 (neither), 1248 (as precise), nor
    9 -> 10 (v0.47: one figure has nothing to round)."""
    if reduced == value or reduced <= 0 or value <= 0 or len(value.normalize().as_tuple().digits) < 2:
        return False
    place = Decimal(1).scaleb(reduced.normalize().as_tuple().exponent)
    if value % place == 0:      # the original is already as coarse: another value, not a reduction
        return False
    return reduced in {(value / place).quantize(Decimal(1), rounding=ROUND_HALF_UP) * place,
                       (value / place).to_integral_value(rounding=ROUND_FLOOR) * place}


def _counted(text: str, span: str) -> set[str]:
    """The word right after each occurrence of a number: what it counts ("1.247 famílias" -> famílias)."""
    return {fold(m.group(1)) for m in re.finditer(re.escape(span) + r"\s+(\w+)", text)}


def _precision_reduced(issues: list[dict], original: str, candidate: str) -> list[dict]:
    """v0.11 condensation contract: under an authorized omission, a value left out and replaced by its
    rounded or truncated form, same type and unit ("1.247 famílias" -> "mais de mil famílias", "R$ 3,2
    milhões" -> "R$ 3 milhões"), paired one to one, is a question for the judge (major
    ``precision_reduced_under_request``): whether the wording around it ("mais de", "cerca de") is true and
    the request allows it is the judge's reading (``generalized_by_request``). Any other replaced value is
    still a change. Protected spans have another type and are never reduced. A plain number has its unit in
    the word it counts: both must count the same thing ("1.247 famílias" / "2 mil famílias"), so a year
    ("em 2024") is not paired with a rounded count that happens to truncate it."""
    result = list(issues)
    added = [j for j, it in enumerate(result) if it["code"] == "span_added" and it["severity"] == "critical"]
    used = set()
    for i, item in enumerate(result):
        if item["code"] != "span_missing" or item["severity"] != "critical":
            continue
        source = _key_value(item)
        for j in added:
            target = None if j in used else _key_value(result[j])
            if source and target and source[0] == target[0] and _coarsens(source[1], target[1]) and \
                    (item.get("type") != "number" or
                     _counted(original, item["text"]) & _counted(candidate, result[j]["text"])):
                used.add(j)
                for k in (i, j):
                    result[k] = dict(result[k], severity="major", rewording="precision_reduced_under_request")
                break
    return result


def _value_took_its_place(lost: dict, src, out) -> bool:
    """Whether another value of the source now stands among the words of the one that left: "2 milhões chegaram ontem" ->
    "3 milhões chegaram ontem", when the source also says "3 milhões de doses" (v0.47)."""
    kind = next((k for k in (_AMOUNTS, _MOMENTS) if lost.get("type") in k), None)
    if kind is None:
        return False
    was = [_words_beside(src.text, s) for s in src.spans if s.key == lost.get("key")]
    for s in out.spans:
        own = [_words_beside(src.text, t) for t in src.spans if t.key == s.key]
        if s.type in kind and own and was:
            here = _words_beside(out.text, s)
            there = max(len(here & w) for w in was)
            if there > 1 and there > max(len(here & w) for w in own):
                return True
    return False


def _abbreviates(short: str, source: str) -> bool:
    """Whether the letters are the beginnings of the words of one name: "STF", "ABIN" for "Agência Brasileira de Inteligência". The abbreviation of
    a state is not read letter by letter: "SP" is no trace of "Silva (PL-PB)"."""
    def spelled(letters: str, names: list[str]) -> bool:
        return not letters or bool(names) and any(names[0][:n] == letters[:n] and spelled(letters[n:], names[1:]) for n in range(1, 4))
    runs = [[fold(w) for w in m.group().split() if w[0].isupper()] for m in _NAME_RUN.finditer(source)]
    return len(short) > 2 and short not in _STATES and any(spelled(fold(short), run[i:]) for run in runs for i in range(len(run)))


def _new_names(issues: list[dict], src, out) -> tuple[set[str], set[str]]:
    """v0.53: the new names that nothing in the source explains, and the lost names whose place an explained one took ("aprovado na Câmara" ->
    "aprovado no Senado", in a source that also cites a senator): it stands beside the same words. Explained: a short form of its names ("STF", "RJ") or the name a short form
    stands for, another form of a word it has ("Senado" for "os senadores"), and the heading or the signature of a notice or an e-mail."""
    new = {i["text"] for i in issues if i["code"] == "span_added" and i.get("type") == "entity" and i["severity"] != "info" and not i.get("rewording")}
    if not new:
        return set(), set()
    words = re.findall(r"[^\W\d_]+", src.text)
    known = {fold(w)[:5] for w in words if w.islower()}
    names = {fold(w) for w in words if not w.islower()}         # "COP" for "COP30", and not "Conasems" for "Conass"
    known |= {fold(w)[:5] for short, long in _STATES.items() if short in words for w in long.split()}      # "do Rio de Janeiro" for "(PT-RJ)"
    lines = [line for line in out.text.split("\n") if line.strip()]
    frame = [line for line in lines if line.isupper()] + [line for line in lines[:3] + lines[-3:] if len(line.split()) < 8 and not re.search(r"\d|[.!?;]\s*$", line)
                                                          and not any(fold(w)[:5] in known or fold(w) in names for w in re.findall(r"[^\W\d_]{4,}", line))]

    def framed(name: str) -> bool:
        there = re.compile(rf"\b{re.escape(name)}\b")
        titled = name.isupper() and out.text.lstrip("*_# \n\t").startswith(name)      # "AVISO: ...", "**AVISO**"
        return sum(len(there.findall(line)) for line in dict.fromkeys(frame)) + titled >= len(there.findall(out.text))
    explained = {n for n in new if sum(c.isupper() for c in n) > 1 and _abbreviates(n, src.text) or framed(n) or otherlanguage.names(src.text, n)}
    joined = {fold(a + b) for a, b in zip(words, words[1:])}     # "YouTube" for "You Tube"
    strange = {n for n in new - explained if fold(n) not in joined and fold(n) != "segundo" and fold(n)[:5] not in known and not any(w.startswith(fold(n)) or fold(n).startswith(w) and len(w) > 3 for w in names)}
    lost = {i["text"] for i in issues if i["code"] == "span_missing" and i.get("type") == "entity"}
    beside = [_words_beside(out.text, s) for s in out.spans if s.type == "entity" and s.text in new - explained - strange]
    return strange, {s.text for s in src.spans if s.type == "entity" and s.text in lost
                     and any(len(here & _words_beside(src.text, s)) > 1 and not here & set(content_stems(s.text)) for here in beside)}


_LIST_NUMBER = re.compile(r"^[ \t]*(\d{1,2})[.)][ \t]+(?=\S)", re.M)


def _without_list_numbers(issues: list[dict], out) -> list[dict]:
    """v0.56: a summary in topics numbers them, and the "1." was a number the source did not have. Only a list that counts from one, and
    only when the number stands nowhere else in the text."""
    marks = [(m.start(1), m.end(1), int(m[1])) for m in _LIST_NUMBER.finditer(out.text)]
    if [n for _, _, n in marks][:2] != [1, 2] or any(b not in (a + 1, 1) for (_, _, a), (_, _, b) in zip(marks, marks[1:])):
        return issues
    placed = {(a, b) for a, b, _ in marks}
    long = str(max(n for _, _, n in marks))                     # "Dois avisos:" counts the list itself

    def of_the_list(span) -> bool:
        rest = out.text[span.end:].split("\n", 1)[0].rstrip()
        return (span.start, span.end) in placed or span.key == f"number:{long}" and rest.endswith(":")
    return [i for i in issues if not (i["code"] == "span_added" and i.get("type") == "number"
                                      and all(of_the_list(s) for s in out.spans if s.key == i.get("key")))]


def _told_in_another_language(issues: list[dict], src) -> list[dict]:
    """v0.56: "May 3, 2008" inside an English quotation of the source is where the "3 de maio de 2008" of the summary comes from. The value is
    a question, since only a reader of both knows whether it says the same there."""
    added = [i for i in issues if i["code"] == "span_added" and i["severity"] == "critical" and i.get("key")]
    if not added or not (otherlanguage.passages(src.text) or otherlanguage.dates(src.text)):
        return issues
    def values(pieces) -> set[str]:
        return {s.key for p in pieces for s in spans_mod.extract(p.strip("\"“”«» "), include_entities=False)}
    abroad = [*otherlanguage.passages(src.text), *otherlanguage.dates(src.text)]
    keys = values(map(otherlanguage.in_portuguese, abroad))
    if not any(i["key"] in keys for i in added):
        return issues
    misread = values(abroad) - keys                             # the 1.5 of an English "1,500", the "3" and the "2008" of "May 3, 2008"
    issues = [dict(i, severity="major", rewording="omission_under_request") if i["code"] == "span_missing" and i["severity"] == "critical" and i.get("key") in misread else i for i in issues]
    return [dict(i, severity="major", rewording="told_in_another_language", message=f"{i['type']} '{i['text']}' is in the source only in another language; check that it says the same")
            if i in added and i["key"] in keys else i for i in issues]


def _omission_under_request(issues: list[dict], src, out) -> list[dict]:
    """v0.11 (V011-GAP-22, prospective P11): under a mode contract that allows omission, a span left out is a
    question (does the request cover it?), not a proven violation. When the candidate adds or changes an amount or
    a moment ("1931" -> "1932", "3 anos" -> "4 anos"), a lost span of the same kind may have been replaced and keeps
    its severity (v0.47: before, every lost span did, and one new number made the names left out failures). Beside
    a name that nothing in the source explains, the failure is that name (v0.53: before, any new name, as "Senado" for "os
    senadores", made every name and number left out a failure, and the new name was only a question). Anything else added (a quotation, an address) is not a condensation and every lost span keeps its severity; nor is
    a text that is not shorter a condensation (the caller checks: a value
    replaced by a word the ledger does not extract leaves only a "missing" span). The judge must still justify
    each omission with a quoted basis in the request (judge.validate); without a judge the result is review."""
    def kind(issue):
        return next((k for k in (_AMOUNTS, _MOMENTS) if issue.get("type") in k), None)
    changed = {kind(i) for i in issues if i["code"] == "span_added" and i["severity"] != "info" and not i.get("rewording") and i.get("type") != "entity"}
    if None in changed:
        return issues
    # beside something new, a value said once more than in the source ("2023 e 2024" -> "2024 e 2024") may also stand for another
    news = bool(changed) or any(i.get("rewording") in ("value_from_a_quotation", "told_in_another_language", "name_in_another_form", "blank_to_fill") for i in issues)
    if news:
        changed |= {kind(i) for i in issues if i["code"] == "span_repeated" or i.get("rewording") == "repeated_source_value"} - {None}
    def on_top(issue) -> bool:
        """v0.83: the date over a news item, not repeated in it, is left out like the title. One put in its place is a failure by itself."""
        top = stated_mod.dateline(src.text)
        return bool(top) and next((s.start for s in src.spans if s.key == issue.get("key")), 1200) < 200 and stated_mod.dateline(issue["text"]) == top
    replaced: set[str] = set()
    if any(i["code"] == "span_missing" and i["severity"] == "critical" for i in issues):
        strange, replaced = _new_names(issues, src, out)
        issues = [dict(i, severity="critical") if i["code"] == "span_added" and i.get("type") == "entity" and i["text"] in strange else i for i in issues]
    return [dict(i, severity="major", rewording="omission_under_request")
            if i["code"] == "span_missing" and i["severity"] == "critical" and (kind(i) not in changed or i.get("type") == "date" and i.get("expected_count") == 1 and on_top(i)) and not (i.get("type") == "entity" and i["text"] in replaced)
            and not (news and _value_took_its_place(i, src, out)) else i for i in issues]


# v0.51: words that look alike and mean different or opposite things. Only a person or the context says which one was meant.
_LOOKALIKES = tuple((re.compile(rf"\b(?:{a})", re.I), re.compile(rf"\b(?:{b})", re.I)) for a, b in (
    (r"de encontro (?:ao?s?|às?|àquel\w+)\b", r"ao encontro d(?:[aeo]s?|aquel\w+)\b"), (r"ratific\w+", r"retific\w+"), (r"infr[ií]n[gj]\w+|infração\b|infrações\b", r"infl[ií][gj]\w+"),
    (r"iminen\w+|iminên\w+", r"eminen\w+|eminên\w+"), (r"emigr\w+", r"imigr\w+"), (r"mandatos?\b", r"mandados?\b"), (r"absolv\w+", r"absorv\w+"),
    (r"prescr[ei]\w+", r"proscr[ei]\w+"), (r"tráfegos?\b", r"tráficos?\b"), (r"descrimin\w+", r"discrimin\w+"), (r"sess(?:ão|ões)\b", r"cess(?:ão|ões)\b"),
    (r"deferi(?:r|u|ram|d[ao]s?|mento)\b", r"diferi(?:r|u|ram|d[ao]s?|mento)\b"), (r"cass(?:a[rd]\w*|ou|aram|ação|ações)\b", r"caç(?:a[rd]\w*|ou|aram|a)\b"),
    (r"descriç(?:ão|ões)\b", r"discriç(?:ão|ões)\b"), (r"aprend\w+", r"apreend\w+"), (r"acend\w+", r"ascend\w+"), (r"delat\w+", r"dilat\w+")))


def _lookalike_issues(original: str, candidate: str) -> list[dict]:
    """v0.51: "vai de encontro ao que" -> "vai ao encontro do que", "ratificou" -> "retificou", between the same words. Major: the
    swap may be the right correction ("mandatos de busca" -> "mandados de busca")."""
    issues = []

    def uses(text: str, pattern) -> list[tuple[str, set[str], str]]:
        return [(m.group(0), set(content_stems(text[max(0, m.start() - 60):m.start()])[-3:] + content_stems(text[m.end():m.end() + 60])[:3]),
                 text[max(0, m.start() - 80):m.end() + 80]) for m in pattern.finditer(text)]
    for pair in _LOOKALIKES:
        for one, other in (pair, pair[::-1]):
            if len(one.findall(candidate)) >= len(one.findall(original)) or len(other.findall(candidate)) <= len(other.findall(original)):
                continue
            had = [beside for _, beside, _ in uses(original, other)]
            for word, beside, passage in uses(original, one):
                new = next((u for u in uses(candidate, other) if len(u[1] & beside) >= min(2, len(beside)) and u[1] not in had), None)
                if new:
                    issues.append(_issue("lookalike_swapped", "major", f"'{word}' became '{new[0]}': the two look alike and mean different things",
                                         before=word, after=new[0], source_sentence=passage, candidate_sentence=new[2]))
                    break
    return issues


_FOLLOWS = frozenset(f"{c}_{how}" for c in ("negation", "modality", "causality") for how in ("changed", "moved"))
# What a source may say with a noun or an impersonal verb and a summary with "deve" or "pode": "a previsão é que chova" -> "deve chover"
_FORECAST = re.compile(r"\b(?:previs(?:ão|ões|to|ta|tos|tas)|prevê(?:em)?|estimativas?|estima(?:-se|m)?|expectativas?|espera(?:-se|m)?|projeç(?:ão|ões)|tendência)\b", re.I)
_POSSIBLE = re.compile(r"\b(?:possibilidades?|chances?|hipóteses?|capaz(?:es)?|permite[m]?|permitir)\b", re.I)
_CLAUSE_END = re.compile(r"[;:.!?()\[\]\n]|,\s+(?:mas|porém|e|enquanto|embora)\b", re.I)


def _said_of(text: str, start: int, end: int, size: int = 4) -> list[str]:
    """Stems of what a marker is said of: the first content words after it in its clause or, when nothing follows, the last before it."""
    after = _CLAUSE_END.split(text[end:], maxsplit=1)[0]
    before = _CLAUSE_END.split(text[:start])[-1]
    return content_stems(after)[:size] or content_stems(before)[-size:]


def _sense(category: str, label: str, phrase: str) -> str:
    """Markers that say the same in a summary: "deve" (not "precisa", not "pode") and "provavelmente" are both a forecast."""
    if category != "modality":
        return label if category == "causality" else category
    return "forecast" if fold(phrase).startswith("dev") or label == "modality.probability" else label


# A "não" or a "nunca" that denies nothing
_DENIES_NOTHING = re.compile(r"\bn[ãa]o (?:só|apenas|somente)\b|\bdo que nunca\b|\bcomo se não bastass\w+|\bsem (?:esquecer|contar|falar)\b", re.I)
# What a summary says of the text it was given, and not of the news: "o texto não informa a data nem o local", "a data não aparece na notícia"
_REMARKS = (re.compile(r"\b(?P<it>texto|notícia|matéria|reportagem|artigo|trecho|arquivo|original)\b(?:(?!\bn[ãa]o\b)[^.;:]){0,60}?"
                       r"(?P<no>\bn[ãa]o (?:\w+ )?(?:informa|diz|traz|identifica|cita|menciona|detalha|explica|especifica|esclarece|indica|aponta|conta|contém|revela|registra|dá)m?\b(?:[^.;:]*?\bnem\b)?)", re.I),
            re.compile(r"(?P<no>\b(?:n[ãa]o|nenhum\w*)\b)(?:(?!\bn[ãa]o\b)[^.;:])*?\b(?:aparece\w*|consta\w*|está|estão|há|(?:informad|citad|identificad)[oa]s?)\b(?:(?!\bn[ãa]o\b)[^.;:])*?"
                       r"\bn(?:o|a|este|esta) (?P<it>texto|notícia|matéria|reportagem|artigo|trecho|arquivo|original)\b", re.I))


def _idle(text: str, source: str | None) -> list[tuple[int, int]]:
    """v0.54: where the "não" of a sentence says nothing of the facts. ``source`` is given for the candidate only; when the source itself speaks
    of a text ("o texto do acordo cita o prazo"), "o texto não cita o prazo" is about it, and counts."""
    spans = [m.span() for m in _DENIES_NOTHING.finditer(text)]
    if source is not None:
        spans += [m.span("no") for pattern in _REMARKS for m in pattern.finditer(text) if not contains_word(source, m["it"])]
    return spans


def _uses(led, category: str, source: str | None = None) -> list[tuple[str, str, list[str], set[str], str, str]]:
    """(label, sense, what it is said of, its sentence, the sentence as written, the word) of each marker of a category, and of the words that say the same without counting: nouns
    and verbs, and what stands inside a quotation, which the ledger does not mark (v0.54: the summary may tell it without the marks)."""
    uses = []
    for entry in led.entries:
        text, around = entry.sentence.text, set(content_stems(entry.sentence.text))
        idle = _idle(text, source) if category == "negation" else []
        uses += [(m.label, _sense(category, m.label, m.phrase), _said_of(text, m.start, m.end), around, text, m.phrase)
                 for m in entry.markers if m.category == category and not any(a <= m.start < b for a, b in idle)]
        for quote in (s for s in entry.spans if s.type == "quote"):
            at = quote.start - entry.sentence.start
            uses += [("", _sense(category, m.label, m.phrase), _said_of(text, at + m.start, at + m.end), around, text, m.phrase)
                     for m in signals.markers(text[at:at + quote.end - quote.start]) if m.category == category]
        if category == "modality":
            for sense, pattern in (("forecast", _FORECAST), ("modality.possibility", _POSSIBLE)):
                uses += [("", sense, _said_of(text, m.start(), m.end(), 8), around, text, m.group()) for m in pattern.finditer(text)]
    return uses


def _same_use(one: list[str], other: list[str]) -> bool:
    """Said of the same thing: the word right after both is the same, or two words are shared."""
    return bool(one and other) and (one[0] == other[0] or len(set(one) & set(other)) > 1)


# A summary that no longer says "confirmou" says less, not the contrary
_SAYS_LESS = frozenset({"modality.certainty"})
_CONCESSION = re.compile(r"\b(?:embora|apesar d[aeo]s?|mesmo com|ainda que|não obstante|a despeito d[aeo]s?)\b", re.I)


def _same_but_for(word: str, sentence: str, other: str) -> bool:
    """v0.80: the words around ``word`` stand together in the other text, without it: "a ponte não foi aberta em" x "a ponte foi aberta em".
    The count is enough there: nothing was reworded that could say the same."""
    words, there = re.findall(r"\w+", sentence.lower()), " " + " ".join(re.findall(r"\w+", other.lower())) + " "
    mark = re.findall(r"\w+", word.lower())
    for i in range(len(words) - len(mark) + 1):
        if mark and words[i:i + len(mark)] == mark:
            before, after = words[max(0, i - 2):i], words[i + len(mark):i + len(mark) + 4]
            after = after[:4 - len(before)]
            if after and len(before) + len(after) == 4 and " " + " ".join(before + after) + " " in there:
                return True
    return False


def _words_followed_their_clause(issues: list[dict], src, out) -> list[dict]:
    """v0.51: a summary joins sentences and leaves clauses out, and the "não", "pode" or "devido a" of a clause goes with it. Under a requested
    cut the alert becomes a question when every such word that left was said of something that also left, and every one that came is
    in the source, said of the same thing. A word gone from what stayed ("não pode viajar" -> "pode viajar"), or put on what the
    source says without it, is a failure when something else shows it (``_inverted_claims``). A cause may leave alone (the summary says less), unless a concession came.

    v0.80: of 136 right summaries that failed by the count alone, nobody could tell by the count which were wrong. A "não" or a "pode" the count
    cannot place is now a decision for whoever reads, with the sentences it came from or left (``counted``), unless the
    sentence is the same but for that word (``_same_but_for``)."""
    held: dict[tuple[str, str], bool] = {}
    placed: dict[tuple[str, str], list[dict]] = {}
    def starts(stems) -> set[str]:                              # "chegar" and "chegam" have different stems
        return {s[:4] for s in stems}
    sentences = [starts(content_stems(e.sentence.text)) for e in out.entries]

    def concessions(led) -> list[list[str]]:
        return [_said_of(e.sentence.text, m.start(), m.end()) for e in led.entries for m in _CONCESSION.finditer(e.sentence.text)]
    granted = concessions(src)
    conceded = any(not any(_same_use(said, g) for g in granted) for said in concessions(out))

    def stayed(said: list[str], around: set[str]) -> bool:
        return not said or any(sum(s[:4] in kept for s in said) * 2 >= len(said) or (said[0][:4] in kept and len(kept & starts(around)) > 3)
                               for kept in sentences)

    def ours_too(said: list[str]) -> bool:                      # what the word is said of, in a passage of the source in Portuguese
        abroad = otherlanguage.passages(src.text)
        return not said or any(said[0] in stems and sum(s in stems for s in said) * 2 >= len(said) for stems in
                               (set(content_stems(e.sentence.text)) for e in src.entries if not any(p in e.sentence.text or e.sentence.text in p for p in abroad)))

    def follows(category: str, label: str) -> bool:
        ours, theirs = _uses(src, category), _uses(out, category, src.text)
        pairs: list[tuple[int, int]] = []                       # each word of the source answers for one of the text: like with like first
        for alike in (True, False):
            for j, (mine, sense, said, *_) in enumerate(theirs):
                if j not in {p[1] for p in pairs}:
                    i = next((i for i, u in enumerate(ours) if i not in {p[0] for p in pairs} and u[1] == sense
                              and (bool(u[0]) == bool(mine)) == alike and _same_use(said, u[2])), None)
                    if i is not None:
                        pairs.append((i, j))
        left = [u for i, u in enumerate(ours) if i not in {p[0] for p in pairs} and u[0] and label in (u[0], category)]
        came = [u for j, u in enumerate(theirs) if j not in {p[1] for p in pairs} and u[0] and label in (u[0], category)]
        if came and len(came) <= len(abroad := otherlanguage.said(src.text, label)) and all(
                not ours_too(said) and any(otherlanguage.share(p, around) >= 2 for p in abroad) for _, _, said, around, *_ in came):
            came = []                                           # v0.56: "no one was allowed" is the source's own "não"
        placed[category, label] = ([{"side": "candidate", "sentence": u[4], "word": u[5]} for u in came]
                                   + [{"side": "source", "sentence": u[4], "word": u[5]} for u in left if stayed(u[2], u[3])])
        if came or (category == "causality" and conceded):
            return False
        if category == "causality" or label in _SAYS_LESS:
            return True
        return not any(stayed(said, around) for _, _, said, around, *_ in left)
    result = []
    for issue in issues:
        if issue["severity"] == "critical" and issue["code"] in _FOLLOWS and (label := issue.get("label")):
            key = (label.split(".")[0], label)
            if key not in held:
                held[key] = follows(*key)
            if held[key]:
                issue = dict(issue, severity="major", rewording="word_followed_its_clause")
            elif placed[key] and not (key[0] == "causality" and conceded) and not any(   # v0.83: a cause too, but not one that became an "apesar de"
                    _same_but_for(c["word"], c["sentence"], src.text if c["side"] == "candidate" else out.text) for c in placed[key]):
                issue = dict(issue, severity="major", rewording="reader_decides", counted=placed[key])
        result.append(issue)
    return result


_TRADED = {"office": "the source gives this office to another name", "around": "the source says this of another name", "sentence": "two names of the sentence may have traded places"}


def _name_issues(original: str, candidate: str) -> list[dict]:
    """v0.62: a person who stands where the source has another. A question: only the reader knows if the text is right."""
    return [_issue("name_traded", "major", f"{_TRADED[t['how']]}: {t['name']!r} here, {t['other']!r} there", how=t["how"], name=t["name"], other=t["other"], office=t["office"],
                   location={"source_sentence": t["source_sentence"], "candidate_sentence": t["sentence"]}) for t in whose.traded(original, candidate)]


def _number_issues(original: str, candidate: str, issues: list[dict]) -> list[dict]:
    """v0.61: a number of the source beside the words of another. Not said twice of a number another alert already names."""
    named = " ".join(i["message"] for i in issues if i["code"] in ("span_added", "binding_changed"))
    return [_issue("number_traded", "major", f"the source has {t['other']!r} beside these words, and the text has {t['number']!r}", number=t["number"], other=t["other"],
                   location={"source_sentence": t["source_sentence"], "candidate_sentence": t["sentence"]})
            for t in whichnumber.misplaced(original, candidate) + whichnumber.scores(original, candidate) if f"'{t['number']}'" not in named]


_COUNTED = frozenset({"quantifier", "condition", "aspect", "modality", "causality"})    # not who said it; and a "não" that is gone is always asked


_BRACKETS = r"\[[^\]\d]{2,40}\]"
_READERS = (r"(?:(?:pessoal|gente|turma|equipe|galera|todos|todas|tod[oa]s\ e\ tod[oa]s|colegas?|alun[oa]s?|estudantes|professor(?:a|es|as)?|coordenação|diretoria|coordenador(?:a|es|as)?"
            r"|diretor(?:a|es|as)?|pais|mães|responsáveis|famílias|clientes?|fornecedor(?:a|es|as)?|colaborador(?:a|es|as)?|funcionári[oa]s|voluntári[oa]s|vizinh[oa]s?|morador(?:a|es|as)?|condôminos"
            r"|síndic[oa]|chefe|membros|leitor(?:a|es|as)?|ouvintes|associad[oa]s|sindicalizad[oa]s|amig[oa]s?|ti[oa]|prim[oa]|vó|vô|mãe|pai|quadro)(?:\((?:a|as|es)\))?"
            rf"(?:\ d[aeo]s?\ (?:{_BRACKETS}|[^\W\d]+)){{0,2}}(?:\ escolar)?|{_BRACKETS})")
# What a message carries around the text: whom it greets, how it ends, what it is. Whole sentence, no figure and no claim: "Olá, o prefeito saiu" is none.
_AROUND_THE_TEXT = re.compile(
    rf"""(?:ol[áa]|oi|bom\ dia|boa\ tarde|boa\ noite|(?:car|prezad)[oa]s?(?:\(as?\))?)(?:[\s,]+{_READERS}(?:(?:,|\ e)\ {_READERS})*)?(?:,?\ tudo\ bem\?)?[\s,.!:]*
    |(?:atenciosamente|cordialmente|respeitosamente|(?:um\ )?abraços?|(?:um\ )?beijos?|obrigad[oa])[\s,.!]*(?:{_BRACKETS}[\s,.–-]*)*
    |(?:equipe\ |coordenação\ |diretoria\ )?(?:{_BRACKETS}[\s,.–-]*)+
    |(?:fico|ficamos|estou|estamos)\ à\ disposição(?:\ para\ (?:(?:qualquer|quaisquer|eventuais|mais|tirar|esclarecer)\ )?(?:dúvidas?|perguntas?|esclarecimentos?))?[\s.!]*
    |(?:resumo|aviso|recado|comunicado|mensagem|nota)(?:\ (?:do\ texto|da\ notícia|em\ tópicos|(?:para(?:\ [ao]s?)?|à|ao|aos|às)\ {_READERS}(?:\ e\ {_READERS})?
        |para\ (?:discussão|leitura|(?:a\ )?abertura\ da\ reunião|abrir\ a\ reunião)))?[\s.:]*""",
    re.IGNORECASE | re.VERBOSE)


def _left_with_their_sentence(issues: list[dict], src, out) -> list[dict]:
    """v0.59: "4 'cerca de' before, 3 now" was a question in half of the summaries people asked for, and the word had left with the sentence that
    was cut. It stays a question when what the word was said of is still in the text ("até 4 meses" -> "4 meses"), or when something else
    of the same kind came. The length is what the request asked for."""
    def same(marker, label: str) -> bool:
        category = label.split(".")[0]
        return marker.label == label or category == "negation" and marker.category == category
    texts = [(set(content_stems(e.sentence.text)), {v.key for v in e.spans}, e.markers) for e in out.entries]

    def where(entry, marker) -> list[int]:
        """The sentences that still say what the marker was said of, the closest first."""
        at = entry.sentence.start + marker.end
        said, stems = _said_of(entry.sentence.text, marker.start, marker.end), set(content_stems(entry.sentence.text))
        near = {v.key for v in entry.spans if 0 <= v.start - at < 25 and v.type != "entity"}
        close = [((len(near & values), sum(s in theirs for s in said), len(stems & theirs)), n) for n, (theirs, values, _) in enumerate(texts)
                 if near & values or len(stems & theirs) * 3 >= len(stems)
                 or said and (sum(s in theirs for s in said) * 2 > len(said) or said[0] in theirs and len(stems & theirs) > 2)]
        return [n for _, n in sorted(close, key=lambda c: (-c[0][0], -c[0][1], -c[0][2], c[1]))]

    def left(label: str) -> bool:
        """Every marker of the source either went with what it was said of or has one of its own where that is said now."""
        free = [sum(same(m, label) for m in markers) for _, _, markers in texts]
        for entry in src.entries:
            for marker in entry.markers:
                if same(marker, label) and (there := where(entry, marker)):
                    if not free[there[0]]:
                        return False
                    free[there[0]] -= 1
        return True
    quoted = [(m.label, m.category, _said_of(e.sentence.text, at + m.start, at + m.end)) for e in src.entries for q in e.spans if q.type == "quote"
              for at in [q.start - e.sentence.start] for m in signals.markers(e.sentence.text[at:at + q.end - q.start])]

    def from_a_quotation(label: str) -> bool:
        """What came is in a quotation of the source, said of the same: the ledger does not count what is between quotation marks."""
        ours = [_said_of(e.sentence.text, m.start, m.end) for e in src.entries for m in e.markers if same(m, label)]
        theirs = [_said_of(e.sentence.text, m.start, m.end) for e in out.entries for m in e.markers if same(m, label)]
        for said in list(theirs):
            if (pair := next((o for o in ours if _same_use(said, o)), None)) is not None:
                ours.remove(pair)
                theirs.remove(said)
        inside = [said for name, category, said in quoted if name == label or label == "negation" and category == label]
        return bool(theirs) and all(any(_same_use(said, q) for q in inside) for said in theirs)
    result = []
    for issue in issues:
        label = issue.get("label") or ""
        counted = label.split(".")[0] in _COUNTED | {"negation"} and issue["code"].endswith("_changed")
        fewer = counted and issue.get("after", 0) < issue.get("before", 0)
        if counted and issue["severity"] == "major" and not issue.get("rewording") and not (fewer and label.startswith("negation")):
            if left(label) if fewer else from_a_quotation(label):
                issue = dict(issue, severity="info", rewording="left_with_its_sentence" if fewer else "said_in_a_quotation")
        elif issue["code"] == "length_ratio" and issue["ratio"] < 1:
            issue = dict(issue, severity="info", rewording="length_asked_for")
        elif issue["code"] == "possible_addition" and _AROUND_THE_TEXT.fullmatch(" ".join(issue["sentence"].replace("*", "").strip("#- ").split())):
            issue = dict(issue, severity="info", rewording="around_the_text")
        result.append(issue)
    return result


# A "não" that denies a claim: not "não só", not "mais do que nunca", not the "ou não" of a question, not "não por isso" nor "não superior a"; and "negou ser", "recusou-se a assinar"
_DENIES = re.compile(r"(?<!\bou )(?<!\bque )\b(?:nunca|jamais)\b|(?<!\bou )\bn[ãa]o\b(?!\s+(?:só|apenas|somente|necessariamente|em|n[ao]s?|por|com|de|deix\w+ de|superior|inferior)\b)(?!-)"
                     r"|\b(?:neg(?:a|am|ou|aram|ando)|recus(?:a|am|ou|aram)(?:-se)?(?: a)?)\b(?=\s+(?:que\b|\w+r\b))", re.I)
# "se não", "se dissesse que não": a condition denies nothing
_IF = re.compile(r"\b(?:se|caso)\s+(?:\w+\s+){0,2}$", re.I)
# "não e", and "não para e o primeiro-ministro…": what comes next belongs to another claim
_DENIES_ALONE = re.compile(r"\s*(?:(?:e|ou)\b|$)|\s+\w+\s+e\s+[oa]s?\b", re.I)
# Whatever already denies: "não", and the words that do without it
_ANY_DENIAL = re.compile(r"\b(?:n[ãa]o|nunca|jamais|nem|sem|sequer|tampouco|ninguém|nada|nenhum\w*|nega\w*|negou|evit\w+|ausência|dificuldades?|impossív\w+|incapa\w+|"
                         r"deix\w+ de|descart\w+|recus\w+|imped\w+|falt\w+|desconhe\w+|disco\w+|rechaç\w+|rejeit\w+|refut\w+|desment\w+|sai|saiu|saíram|deix(?:a|am|ou|aram))\b", re.I)
_NOBODY = re.compile(r"\b(?:nenhum\w*|ninguém)\b", re.I)
_CLAIM_WORD = re.compile(r"[^\W\d_]{3,}(?:-[^\W\d_]+)*")


def _claims(text: str) -> list[tuple[str, list[tuple[int, str]]]]:
    """Each clause with the place and the beginning of its content words ("chegar" and "chegam" have different stems)."""
    return [(clause, [(m.start(), content_stems(m.group())[0][:5]) for m in _CLAIM_WORD.finditer(clause) if content_stems(m.group())])
            for clause in re.split(rf"{_CLAUSE_END.pattern}|\s[–—-]\s", text, flags=re.I) if clause.strip()]


def _said_and_denied(says: str, denies: str) -> list[tuple[str, str]]:
    """(denial, statement) for each claim that one text denies with a "não" and the other states and never denies. The same claim: the word
    right after the "não", or the next, is there, and so are the words around it."""
    found, stated = [], _claims(says)
    for clause, words in _claims(denies):
        for no in _DENIES.finditer(clause):
            before, after = [w for at, w in words if at < no.start()][-3:], [w for at, w in words if no.end() <= at < (clause.find(",", no.end()) + 1 or len(clause))][:5]
            if not after or _DENIES_ALONE.match(clause[no.end():]) or _IF.search(clause[:no.start()]):
                continue
            statement, denied = "", False
            for other, theirs in stated:
                stems = [w for _, w in theirs]
                k = next((k for k in (0, 1) if len(after) > k and after[k] in stems), None)
                if k is None:
                    continue
                i = stems.index(after[k])
                follow, lead = len(set(after[k + 1:]) & set(stems[i + 1:i + 7])), len(set(before) & set(stems[max(0, i - 6):i]))
                if not (follow >= 2 + k or (follow == len(after) - 1 - k and follow + lead >= 2) or (follow and lead >= 2)):
                    continue
                head = other[:theirs[i][0]]
                near = other[theirs[i - 3][0] if i > 2 else 0:theirs[min(len(theirs) - 1, i + 2)][0]]
                # "a falta de argila" in both texts is what the claim is about, not a denial of it
                own = {w.lower() for w in _CLAIM_WORD.findall(clause[no.end():])} - {"não", "nao", "nunca", "jamais", "nem", "sem"}
                if any(m.group().lower() not in own for m in _ANY_DENIAL.finditer(_DENIES_NOTHING.sub(" ", near))) or _DENIES.search(head[-60:]) or _NOBODY.search(head):
                    denied = True
                else:
                    statement = other.strip()
            if statement and not denied:
                found.append((clause.strip(), statement))
    return found


def _inverted_claims(original: str, candidate: str) -> list[dict]:
    """v0.52: under a requested cut, a claim of the source that the text turns into its contrary. The markers are counted, and the "não" that
    left with the clauses cut hides the one that came: "será necessário" -> "não será necessário" passed without an alert.

    v0.83: a denial can also be said without "não" ("longe de ser", "carece de", "a única saída era"), and most of these alerts were on
    right summaries. Only the sentence that is the same but for the "não" fails by itself; the others go to whoever reads, side by side."""
    def told(denial: str, stated: str) -> dict:
        if any(_same_but_for(m.group(), denial, stated) for m in _DENIES.finditer(denial)):
            return {"severity": "critical"}
        return {"severity": "major", "rewording": "reader_decides", "counted": []}
    issues = [_issue("claim_denied", message="the text denies what the source states", source_sentence=stated, candidate_sentence=denial, **told(denial, stated))
              for denial, stated in _said_and_denied(original, candidate) if not otherlanguage.passages(stated)]
    return issues + [_issue("denial_dropped", message="the text states what the source denies", source_sentence=denial, candidate_sentence=stated, **told(denial, stated))
                     for denial, stated in _said_and_denied(candidate, original)]


# v0.10 CP6 (V010-GAP-05, rest of V09-GAP-07): two coordinated actions, "foi revisado e enviado",
# "recolheu e pesou"; dropping one leaves every value intact and passed as no_deterministic_issues.
_COORD_PARTICIPLE = re.compile(r"\b([^\W\d_]{3,}(?:ado|ada|ados|adas|ido|ida|idos|idas))\s+e\s+"
                               r"(?:(?:depois|em seguida|logo|também)\s*,?\s+)?"
                               r"([^\W\d_]{3,}(?:ado|ada|ados|adas|ido|ida|idos|idas))\b", re.I)
_COORD_PRETERITE = re.compile(r"\b([^\W\d_]{3,}(?:ou|eu|iu|aram|eram|iram))\s+e\s+"
                              r"([^\W\d_]{3,}(?:ou|eu|iu|aram|eram|iram))\b", re.I)
_COORD_NOT_VERB = frozenset({"seu", "meu", "teu", "ateu", "europeu", "museu", "chapéu", "céu", "réu", "troféu",
                             "pneu", "judeu", "plebeu", "liceu", "apogeu"})


def _stem_present(word: str, text: str) -> bool:
    stem = word.lower()[:max(4, len(word) - 3)]
    return re.search(rf"\b{re.escape(stem)}", text.lower()) is not None


def _coordination_issues(src, out, alignment) -> list[dict]:
    issues = []
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        sentence = src.entries[i].sentence.text
        target = out.entries[j].sentence.text
        for pattern in (_COORD_PARTICIPLE, _COORD_PRETERITE):
            for m in pattern.finditer(sentence):
                a, b = m.group(1), m.group(2)
                if a.lower() in _COORD_NOT_VERB or b.lower() in _COORD_NOT_VERB:
                    continue
                missing = [w for w in (a, b) if not _stem_present(w, target) and not _stem_present(w, out.text)]
                if len(missing) == 1:
                    issues.append(_issue("coordinated_action_dropped", "major",
                                         f"'{m.group(0)}': the action '{missing[0]}' is no longer stated",
                                         source_sentence=sentence, candidate_sentence=target,
                                         dropped=missing[0]))
    return issues


def _discourse_issues(original: str, candidate: str, issues: list[dict]) -> list[dict]:
    """v0.10 CP5 (V010-GAP-03/08): relations between facts, by family (voznativa.discourse).

    Adds ``relation_changed``/``relation_invented``/``relation_dropped``. When the causal
    family is kept with another connective ("porque" -> "Como ..., "), a
    ``causality_changed`` raised by the marker swap is demoted to info: the cause is
    still stated. Direction of the cause keeps its own check (``causal_direction_reversed``)."""
    from . import discourse
    found = discourse.issues(original, candidate)
    already_causal = any(i["code"] in ("causality_changed", "causality_moved") and i["severity"] != "info"
                         and "added" in i["message"] for i in issues)
    out = list(issues)
    for item in found:
        if item["code"] == "relation_invented" and already_causal:
            continue                # the causal marker check already says it, with its location
        out.append(_issue(item["code"], item["severity"], item["message"],
                          **{k: v for k, v in item.items() if k not in ("code", "severity", "message")}))
    if not any(i["code"] == "relation_changed" for i in found) and discourse.preserved(original, candidate, "causal"):
        for i, item in enumerate(out):
            if item["code"] == "causality_changed" and item["severity"] != "info":
                out[i] = dict(item, severity="info", demoted="causal relation kept with another connective "
                                                             "(voznativa.discourse)")
    return out


# v0.10.5 (V105-GAP-05, fire trial on real text): negative concord let a polarity change pass as info.
# "Atualmente não tinha nenhum" -> "Atualmente tinha nenhum" and "Eu era apenas um servo" -> "Eu não era
# apenas um servo" (with a later "nem" in the sentence) kept the negation count: the head "não" and the
# n-word trade labels. A head added that absorbs an n-word, or a head removed that leaves an n-word after
# the verb, is a change of what is negated. Moving the n-word before the verb ("Nenhum cliente foi afetado")
# is the usual paraphrase and is not reported.
_NEG_HEADS = frozenset({"nao", "nn"})
_CLAUSE_BREAK = re.compile(r"[,;:—–()\[\]\n]|\s-\s")


def _negation_shape(entry) -> tuple[int, int, list[int], bool, bool]:
    """(heads, concord n-words, standalone n-words after something in their clause, a standalone n-word that
    does not open the sentence, an n-word labelled concord that sits in another clause than every head before
    it)."""
    from .text import fold
    heads = sum(1 for m in entry.markers if m.category == "negation" and fold(m.phrase) in _NEG_HEADS)
    concord = sum(1 for m in entry.markers if m.category == "negation_concord")
    text = entry.sentence.text
    late, inner = [], False
    for m in entry.markers:
        if m.category == "negation" and fold(m.phrase) not in _NEG_HEADS:
            clause = _CLAUSE_BREAK.split(text[:m.start])[-1]
            if clause.strip():            # something (a verb, a subject) comes before it in its clause
                late.append(m.start)
            if text[:m.start].strip(" \"'“«(—-"):
                inner = True              # the sentence does not open with it ("Nunca vi" opens with it)
    # integral round (CP5, literary fire trial): concord is labelled per sentence, so in "Se não tivesse X, por
    # mais que tentasse, nada conseguiria" the "nada" counts as agreeing with a "não" of another clause; it
    # negates its own clause, and removing that "não" kept the count equal
    head_ends = [m.end for m in entry.markers if m.category == "negation" and fold(m.phrase) in _NEG_HEADS]
    cross = any(m.category == "negation_concord" and head_ends and
                all(_CLAUSE_BREAK.search(text[end:m.start]) for end in head_ends if end <= m.start)
                for m in entry.markers)
    return heads, concord, late, inner, cross


# v0.11 (maintainer's contrast, "Não, espere." / "Não espere."): the same "não" is an answer when
# punctuation follows it and negates the predicate when a word follows it. The marker count is the same,
# so no negation check saw the change (also in v0.10.5). Major: adding the comma a text lacked
# ("Não eu não vou" -> "Não, eu não vou") can be the right correction, and only a reader of the context
# can say which "não" was meant.
_NAO_ANSWER = re.compile(r"(?<!\w)nao(?=\s*(?:[,.!?;:…—–)\"'”»]|$))")
_NAO_PREDICATE = re.compile(r"(?<!\w)nao(?=\s+\w)")


def _negation_role_issues(src, out, alignment) -> list[dict]:
    issues = []
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        a, b = fold(src.entries[i].sentence.text), fold(out.entries[j].sentence.text)
        roles_a = (len(_NAO_ANSWER.findall(a)), len(_NAO_PREDICATE.findall(a)))
        roles_b = (len(_NAO_ANSWER.findall(b)), len(_NAO_PREDICATE.findall(b)))
        if sum(roles_a) == sum(roles_b) and roles_a != roles_b:
            issues.append(_issue("negation_role_changed", "major",
                                 "a 'não' changed role between an answer ('Não, ...') and the negation of "
                                 "the verb ('Não espere'): same count, other meaning",
                                 source_sentence=src.entries[i].sentence.text,
                                 candidate_sentence=out.entries[j].sentence.text))
    return issues


def _negation_head_issues(src, out, alignment) -> list[dict]:
    issues = []
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        sh, sc, _, src_inner, src_cross = _negation_shape(src.entries[i])
        oh, oc, late, _, _ = _negation_shape(out.entries[j])
        # added: the new head absorbs an n-word that negated on its own inside the sentence; when the n-word
        # opened the sentence ("Nunca vi isso" -> "Não vi isso nunca") it is the usual paraphrase
        added = oh > sh and oc > sc and src_inner
        removed = oh < sh and oc < sc and (late or src_cross)
        if added or removed:
            issues.append(_issue("negation_head_changed", "major",
                                 "a negation head ('não') was " + ("added" if added else "removed") +
                                 " next to a negative word that " + ("negated on its own before" if added else
                                                                    "is now left after the verb without it"),
                                 source_sentence=src.entries[i].sentence.text,
                                 candidate_sentence=out.entries[j].sentence.text))
    return issues


# v0.11 audit A-11: the per-family precision audit found no confirmed violation among the critical
# negation_changed alerts of the live campaign (0 of 15), all of one of three kinds: the negation went to a
# new neighbouring sentence (a split), an implicitly negative predicate was made explicit ("obstam" ->
# "não deixam", "desaconselharem" -> "não recomendarem"), or a negation was added inside an explanatory
# gloss ("ou seja, não cabe mais recurso"). The class lives in markers_pt_br.json
# (comparison.implicit_negation). Each case keeps its alert, as major, so the judge must answer it; a
# localized flip with none of these explanations stays critical.
@lru_cache(maxsize=1)
def _implicit_negation() -> tuple[tuple[str, ...], tuple[str, ...], frozenset[str], tuple[str, ...]]:
    raw = signals.lexicon().get("comparison", {}).get("implicit_negation", {})
    return (tuple(raw.get("stems", [])), tuple(raw.get("phrases", [])), frozenset(raw.get("poles", [])),
            tuple(raw.get("glosses", [])))


def _implicit_negatives(entry) -> set[str]:
    """Implicitly negative items of a sentence: class stems and phrases, and negative polarity poles."""
    stems, phrases, poles, _ = _implicit_negation()
    # what is already a negation marker (cessative "deixou de passar", privative "sem") is the negation
    # itself, never a second, implicit one
    negated = {fold(w) for m in entry.markers if m.category == "negation" for w in words(m.phrase)}
    tokens = [t for t in (fold(w) for w in words(entry.sentence.text)) if t not in negated]
    found = {p for p in stems for t in tokens
             if (t.startswith(p[:-1]) and len(t) > len(p) - 1 if p.endswith("*") else t == p)}
    joined = f" {' '.join(tokens)} "
    found |= {p for p in phrases if f" {p} " in joined}
    found |= {f"polarity.{m.cls}" for m in entry.markers if m.category == "polarity" and m.cls in poles}
    return found


def _negations_after_gloss(entry) -> int:
    """Negation markers that come after the first explanatory gloss ("ou seja", "isto é") of a sentence."""
    *_, glosses = _implicit_negation()
    text = fold(entry.sentence.text)
    starts = [m.start() for g in glosses for m in re.finditer(rf"\b{re.escape(g)}\b", text)]
    if not starts:
        return 0
    return sum(1 for m in entry.markers if m.category == "negation" and m.start >= min(starts))


def _exceptive(entry) -> tuple[int, int]:
    """(negated exceptives "não ... senão", restrictive adverbs "apenas"): "não trata senão de X" and
    "trata apenas de X" say the same."""
    raw = signals.lexicon().get("comparison", {}).get("implicit_negation", {})
    joined = f" {' '.join(fold(w) for w in words(entry.sentence.text))} "
    return (sum(joined.count(f" {p} ") for p in raw.get("exceptive", [])),
            sum(joined.count(f" {p} ") for p in raw.get("restrictive", [])))


def _negated_anchors(entry) -> list[str]:
    """Stem of the first content word after each negation head: what the head negates."""
    tokens = words(entry.sentence.text)
    anchors = []
    for k, token in enumerate(tokens):
        if fold(token) in _NEG_HEADS:
            nxt = next((t for t in tokens[k + 1:k + 4] if t.lower() not in STOPWORDS and fold(t) not in STOPWORDS
                        and fold(t) not in _NEG_HEADS and len(t) > 2), None)
            if nxt:
                anchors.append(stem(nxt))
    return anchors


def _kept_anchor_flipped(s_entry, c_entry, delta: int) -> bool:
    """A negation added to (or removed from) a word both sentences keep: "não duráveis" -> "duráveis",
    "pode" -> "não pode". A rewording changes the anchor itself ("obstam" -> "não deixam", "não ignoro" ->
    "sei"); a flip on a kept word stays critical whatever else the sentence traded."""
    negated_from, negated_to = (s_entry, c_entry) if delta < 0 else (c_entry, s_entry)
    other_stems = set(content_stems(negated_to.sentence.text))
    still_negated = Counter(_negated_anchors(negated_to))
    for anchor in _negated_anchors(negated_from):
        if anchor in other_stems and not still_negated[anchor]:
            return True
        still_negated[anchor] -= 1
    return False


def _negation_rewording(s_entry, c_entry, delta: int, local_delta: int) -> dict | None:
    s_items, c_items = _implicit_negatives(s_entry), _implicit_negatives(c_entry)
    (s_exc, s_res), (c_exc, c_res) = _exceptive(s_entry), _exceptive(c_entry)
    if (delta < 0 and s_exc > c_exc and c_res > s_res) or (delta > 0 and c_exc > s_exc and s_res > c_res):
        return {"kind": "exceptive_restrictive"}
    if _kept_anchor_flipped(s_entry, c_entry, delta):
        return None
    if delta > 0 and s_items - c_items:
        return {"kind": "implicit_made_explicit", "items": sorted(s_items - c_items)}
    if delta < 0 and c_items - s_items:
        return {"kind": "explicit_made_implicit", "items": sorted(c_items - s_items)}
    if delta < 0 and s_items - c_items and _negation_shape(s_entry)[0] > _negation_shape(c_entry)[0]:
        # "não ignoro" -> "sei": an explicit head and the negative predicate leave together
        return {"kind": "double_negation_resolved", "items": sorted(s_items - c_items)}
    if delta > 0 and local_delta > 0 and _negations_after_gloss(c_entry) >= local_delta:
        return {"kind": "added_in_gloss"}
    return None


def _absorbed_neighbours(out, alignment) -> tuple[dict[int, int], dict[int, list[int]]]:
    """For each aligned candidate sentence, its first source pair and the unaligned candidate neighbours
    it absorbs (a split sends part of a sentence to a new one no source aligns to; v0.8.1 DF-09)."""
    valid = [(i, j) for i, j, sim in alignment if j is not None and sim >= ALIGN_MIN_SIMILARITY]
    aligned_out = {j for _, j in valid}
    first_pair: dict[int, int] = {}
    for i, j in valid:
        first_pair.setdefault(j, i)
    absorbed: dict[int, list[int]] = {}
    for k in range(len(out.entries)):
        if k in aligned_out:
            continue
        owner = k - 1 if k - 1 in aligned_out else k + 1 if k + 1 in aligned_out else None
        if owner is not None:
            absorbed.setdefault(owner, []).append(k)
    return first_pair, absorbed


def _split_sources(src, out, alignment) -> dict[int, list[int]]:
    """Source sentence -> unaligned candidate sentences next to its own candidate that came from it: each
    unaligned sentence goes to the aligned neighbour (before or after) whose source sentence shares more
    of its content words, so one split sentence is never counted for two sources."""
    first_pair, _ = _absorbed_neighbours(out, alignment)
    owners: dict[int, list[int]] = {}
    for k in range(len(out.entries)):
        if k in first_pair:
            continue
        stems_k = set(content_stems(out.entries[k].sentence.text))
        best = None
        for j in (k - 1, k + 1):
            if j in first_pair:
                overlap = len(stems_k & set(content_stems(src.entries[first_pair[j]].sentence.text)))
                if overlap and (best is None or overlap > best[0]):
                    best = (overlap, first_pair[j])
        if best:
            owners.setdefault(best[1], []).append(k)
    return owners


def _report(status, issues, original, candidate, src=None, out=None) -> dict:
    equivalence = {"identical": "identical", "fail": "violated"}.get(status, "unverified")
    requires = []
    if status == "review_required":
        requires = ["human_review"]
    elif status == "no_deterministic_issues":
        requires = ["semantic_judgment"]
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "voznativa.comparison",
        "status": status,
        "semantic_equivalence": equivalence,
        "safe_to_auto_accept": status == "identical",
        "requires": requires,
        "issues": issues,
        "summary": {
            "critical": sum(i["severity"] == "critical" for i in issues),
            "major": sum(i["severity"] == "major" for i in issues),
            "info": sum(i["severity"] == "info" for i in issues),
            "protected_in_original": len(src.spans) if src else None,
            "words_original": len(original.split()),
            "words_candidate": len(candidate.split()),
        },
        "evidence": {"deterministic": True, "judgments": []},
        "limitations": LIMITATIONS,
    }


def _span_issues(src, out) -> list[dict]:
    issues = []
    before = Counter(s.key for s in src.spans)
    after = Counter(s.key for s in out.spans)
    sample = {s.key: s for s in src.spans}
    sample_out = {s.key: s for s in out.spans}

    for key, expected in before.items():
        span = sample[key]
        actual = after.get(key, 0)
        if span.type == "entity":
            # Entities are checked by presence: rewrites legitimately drop repeats
            # and move names to sentence start, where extraction skips them.
            # v0.8.1 DF-08: an entity extracted inside a token ("×n" in "Rm×n") is
            # never a whole word; the same extraction on the candidate also counts.
            if not contains_word(out.text, span.text) and not actual:
                issues.append(_issue("span_missing", "critical", f"entity lost: {span.text}",
                                     type="entity", text=span.text, expected_count=expected, actual_count=0))
            continue
        if actual < expected:
            issues.append(_issue(
                "span_missing", "critical",
                f"{span.type} '{span.text}' expected {expected}x, found {actual}x",
                type=span.type, text=span.text, key=key, expected_count=expected, actual_count=actual))

    for key, count in after.items():
        span = sample_out[key]
        if span.type == "entity":
            if not contains_word(src.text, span.text) and key not in before:
                issues.append(_issue("span_added", "major", f"entity not in source: {span.text}",
                                     type="entity", text=span.text))
            continue
        if key not in before:
            inner = span.text.strip("`").strip()
            if span.type == "inline_code" and inner and contains_word(src.text, inner) and \
                    not any(s.type == "inline_code" and s.text.strip("`").strip() == inner for s in src.spans):
                # v0.10 CP6 (V010-GAP-06, v0.9 arms a-09): "pasta data" -> "pasta `data`" only marks
                # as code a word the source already has; content changes still fail below.
                issues.append(_issue("code_marking_added", "info", f"'{inner}' is now marked as code",
                                     type=span.type, text=span.text))
                continue
            severity = "critical" if span.type in HARD_TYPES else "major"
            issues.append(_issue("span_added", severity, f"{span.type} '{span.text}' is not in the source",
                                 type=span.type, text=span.text, key=key, actual_count=count))
        elif count > before[key]:
            issues.append(_issue("span_repeated", "major",
                                 f"{span.type} '{span.text}' appears {count}x, source has {before[key]}x",
                                 type=span.type, text=span.text, key=key))
    issues = _span_forms(issues, src, out) + _quote_form_issues(src, out)
    return _across_paragraphs_issues(src, out, issues)


# v0.11 A-19 (labelled live outputs, AUDIT): a critical span alert is also raised when the
# same content changes only in form. Each class below names the change; content changes
# keep their severity. ``rewording`` says which class demoted an alert.
_AMOUNTS = frozenset({"number", "quantity", "money", "percent", "ordinal", "version"})
_MOMENTS = frozenset({"date", "time", "weekday", "relative_time"})
_VALUES = _AMOUNTS | _MOMENTS
_ROMAN = re.compile(r"M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})")
_ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def _roman_value(text: str) -> int | None:
    """Value of an upper-case roman numeral with at least two letters ("IV" -> 4); one letter
    ("I", "V", "C") is too often a pronoun, an initial or a grade."""
    if len(text) < 2 or not _ROMAN.fullmatch(text):
        return None
    total = 0
    for a, b in zip(text, text[1:] + " "):
        value = _ROMAN_VALUES[a]
        total += -value if b != " " and _ROMAN_VALUES[b] > value else value
    return total


def _number_value(issue: dict) -> int | None:
    key = issue.get("key") or ""
    if issue.get("type") == "number" and re.fullmatch(r"number:\d{1,18}", key):     # it is set against a Roman numeral, never a longer one
        return int(key.split(":")[1])
    if issue.get("type") == "entity":
        return _roman_value(issue.get("text") or "")
    return None


def _text_values(text: str) -> set:
    """Every numeric value written in ``text``, in words or digits ("oito anos", "aos 8" -> {8})."""
    from . import numerals
    values = {v.normalize() for _, _, v in numerals.find(text)}
    for m in re.finditer(spans_mod._NUM, text):
        try:
            values.add(Decimal(spans_mod._dec(m.group(0))).normalize())
        except (InvalidOperation, ValueError):
            pass
    return values


_BEFORE_A_WORD = hyphens.PREFIXES | {"mal"}                     # v0.72: "mal sucedida" is "malsucedida"
_BEGINS_WITH_PREFIX = re.compile(r"\b(\w+)[- ](?=(\w{3,}))")


def _put_together(text: str, other: str) -> set[tuple[str, str]]:
    """("semi", "semifinal") when this text writes "Semi-final" or "Semi final" and the other one "Semifinal"."""
    pairs = {(fold(m[1]), whole) for m in _BEGINS_WITH_PREFIX.finditer(text) if m[1].lower() in _BEFORE_A_WORD
             and "-" not in (whole := fold(hyphens.joined(m[1], m[2])))}
    plain = fold(other) if pairs else ""
    return {(prefix, whole) for prefix, whole in pairs if contains_word(plain, whole)}


_TWO_WORDS = re.compile(r"\b([^\W\d_]+) (?=([^\W\d_]{3,}))")


def _stems_put_together(text: str, other: str) -> frozenset[str]:
    """The stems of "sul americano", "bem estar" and "anti social" when the other text has "sul-americano", "bem-estar" and "antissocial":
    two words that became one are not a clause that was left out."""
    compounds = {w.lower() for w in words(other) if "-" in w}
    whole = {w for _, w in _put_together(text, other)}
    if not compounds and not whole:
        return frozenset()
    return frozenset(stem(part) for m in _TWO_WORDS.finditer(text) for part in m.groups()
                     if f"{m[1]}-{m[2]}".lower() in compounds or m[1].lower() in _BEFORE_A_WORD and fold(hyphens.joined(m[1], m[2])) in whole)


def _spelling_key(name: str) -> str:
    """Orthographic key of a name: folded, with historical digraphs and doubled letters
    simplified ("Annunciada" ~ "Anunciada", "Theodoro" ~ "Teodoro", "Shiva" ~ "Siva").
    Another letter ("Maria" ~ "Mario") is another name."""
    key = fold(name)
    for old, new in (("ph", "f"), ("th", "t"), ("rh", "r"), ("sh", "s"), ("y", "i")):
        key = key.replace(old, new)
    return re.sub(r"(\w)\1+", r"\1", key)


_NAME_RUN = re.compile(r"[A-ZÀ-Ý][\wÀ-ÿ]+(?:\s+(?:(?:de|da|do|das|dos|em|e|para)\s+)?[A-ZÀ-Ý][\wÀ-ÿ]+)+")


def _acronym_runs(text: str) -> set[str]:
    """Initials of each run of capitalised words, connectors skipped
    ("Biblioteca Virtual em Saúde" -> "BVS")."""
    runs = set()
    for run in _NAME_RUN.finditer(text):
        initials = "".join(w[0] for w in run.group(0).split() if w[0].isupper())
        runs.add(fold(initials))
    return runs


def _acronym_words(text: str, acronym: str) -> set[str]:
    """Folded words of the capitalised runs of ``text`` whose initials spell ``acronym``."""
    found = set()
    for run in _NAME_RUN.finditer(text):
        if fold("".join(w[0] for w in run.group(0).split() if w[0].isupper())) == fold(acronym):
            found |= {fold(w) for w in run.group(0).split()}
    return found


def _quote_tokens(text: str) -> list[str]:
    """Words (lower-case, accents kept) and inner punctuation of a passage; the closing mark
    (. ! ? …) and quote glyphs are not compared, a comma or a dash inside is."""
    return re.findall(r"\w+|[,;:()—–-]", text.lower())


def _contains_run(haystack: str, needle: str) -> bool:
    return needle in haystack and re.search(r"(?<![\w,;:()—–-])" + re.escape(needle) + r"(?![\w,;:()—–-])",
                     haystack) is not None


def _quote_form_issues(src, out) -> list[dict]:
    """A quote kept under the same folded key but with other accents or inner punctuation
    ("já é dia" -> "ja e dia", "Não, espere." -> "Não espere."): the key folds them, the reader does not."""
    issues = []
    # v0.26: the source may quote the same words in two forms ("já é dia", "ja e dia"); each is matched once, so a text
    # that keeps both raises nothing and one that writes both alike is reported
    def form(s):
        return _quote_tokens(s.text[1:-1])

    source: dict[str, list] = {}
    for s in src.spans:
        if s.type == "quote":
            source.setdefault(s.key, []).append(s)
    unmatched = {key: list(forms) for key, forms in source.items()}
    left = []
    for span in out.spans:
        if span.type == "quote" and span.key in source:
            same = next((s for s in unmatched[span.key] if form(s) == form(span)), None)
            unmatched[span.key].remove(same) if same else left.append(span)
    for span in left:
        lost, known = unmatched[span.key], source[span.key]
        kept = lost.pop(0) if lost else known[0] if form(span) not in map(form, known) else None
        if kept:
            issues.append(_issue("quote_form_changed", "major",
                                 f"quote {kept.text} now reads {span.text}: accents or inner punctuation changed",
                                 type="quote", text=span.text))
    return issues


def _marked(passage: str) -> str:
    """The words of a quotation with the marks inside it, whatever their design; a mark that only opens a paragraph again is left out."""
    inner = re.sub(r"(\n[ \t]*\n\s*)[“«\"]", r"\1", passage[1:-1])
    return " ".join('"' if t in "“”«»\"" else t for t in re.findall(r"\w+|[,;:()—–-]|[“”«»\"]", inner.lower()))


def _across_paragraphs_issues(src, out, known: list[dict]) -> list[dict]:
    """v0.39: a quotation that runs over paragraphs ("“Um. / “Dois.”, disse") is no protected value, since a mark somebody
    forgot to close reads the same. The words of the passage are looked for in the other text instead: when they are not
    there in the same order, or are there without the marks, that is a question for the reviewer, never a failure.

    The last paragraph of such a passage opens and closes, so it is a protected value by itself, and the numbers and dates
    of the others are values too. When the paragraphs are joined, one quotation holds them all: none of them is lost."""
    passages = across_paragraphs(src.text)
    if not passages:
        return known
    said = [fold(i["text"]) for i in known if i.get("type") == "quote" and i["severity"] in ("major", "critical")]
    words = " ".join(_quote_tokens(out.text))
    quoted = [out.text[a:b] for a, b in across_paragraphs(out.text) + quotations(out.text)]
    unmarked, marked = [" ".join(_quote_tokens(q)) for q in quoted], [_marked(q) for q in quoted]
    issues = list(known)
    for a, b in passages:
        passage, tokens = src.text[a:b], _quote_tokens(src.text[a:b])
        whole = " ".join(tokens)
        if whole and any(_contains_run(q, whole) for q in unmarked):
            if not any(_marked(passage) in q for q in marked):
                continue                                # a quotation inside it lost its marks: what is lost stays lost
            # its values are now inside one quotation, whose words were just checked
            inside = Counter(s.key for s in src.spans if a <= s.start < b
                             and (s.type != "quote" or re.search(r"\n[ \t]*\n\s*$", src.text[a:s.start])))
            issues = [dict(i, severity="info", rewording="paragraphs_of_a_quotation_joined")
                      if i["code"] == "span_missing" and "key" in i and i["expected_count"] - i["actual_count"] <= inside[i["key"]]
                      else i for i in issues]
            continue
        if not tokens or any(s in fold(passage) for s in said):
            continue
        start = " ".join(passage.split()[:8])
        if _contains_run(words, whole):
            issues.append(_issue("maybe_quotation_unmarked", "major", f"passage that may be a quotation over paragraphs lost its marks: {start}…",
                                 type="quote", text=start, rewording="maybe_quotation"))
            continue
        low, high = 0, len(tokens)                      # the longest start of the passage the other text still has
        while high - low > 1:
            middle = (low + high) // 2
            low, high = (middle, high) if _contains_run(words, " ".join(tokens[:middle])) else (low, middle)
        issues.append(_issue("maybe_quotation_changed", "major",
                             f"passage that may be a quotation over paragraphs changed near '{' '.join(tokens[max(0, low - 3):low + 3])}': {start}…",
                             type="quote", text=start, near=" ".join(tokens[max(0, low - 3):low + 3]), rewording="maybe_quotation"))
    return issues


_ORDINALS = "primeir segund terceir quart quint sext setim oitav non decim".split()
_STATES = dict(p.split(":") for p in (
    "AC:Acre,AL:Alagoas,AP:Amapá,AM:Amazonas,BA:Bahia,CE:Ceará,DF:Distrito Federal,ES:Espírito Santo,GO:Goiás,MA:Maranhão,MT:Mato Grosso,"
    "MS:Mato Grosso do Sul,MG:Minas Gerais,PA:Pará,PB:Paraíba,PR:Paraná,PE:Pernambuco,PI:Piauí,RJ:Rio de Janeiro,RN:Rio Grande do Norte,"
    "RS:Rio Grande do Sul,RO:Rondônia,RR:Roraima,SC:Santa Catarina,SP:São Paulo,SE:Sergipe,TO:Tocantins,EUA:Estados Unidos,"
    "ONU:Nações Unidas").split(","))
_OF_A_PLACE = r"(?:an[oa]|en[oa]|in[oa]|ens[e]|[eê]s|es[ae]|eir[oa])s?"


def _one_letter_apart(a: str, b: str) -> bool:
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    return a[n + 1:] == b[n + 1:] if len(a) == len(b) else a[n + 1:] == b[n:] if len(a) > len(b) else a[n:] == b[n + 1:]


def _name_said_otherwise(name: str, source: str) -> str | None:
    """What the source has in the place of a name it does not have: the full form of an acronym ("SP": "São Paulo", "PF":
    "Polícia Federal"), another spelling ("Ancelotti": "Ancelloti") or the word for who comes from there ("Chile": "chileno")."""
    if name.isupper():
        if name in _STATES:
            return _STATES[name] if contains_word(source, _STATES[name]) else None
        return next((run for run in (m.group(0) for m in _NAME_RUN.finditer(source))
                     if fold("".join(w[0] for w in run.split() if w[0].isupper())) == fold(name)), None)
    words = re.findall(r"(?<!\w)[A-ZÀ-Ý][^\W\d_]+", source)
    if same := next((w for w in words if len(w) > 4 and _spelling_key(w) == _spelling_key(name)), None):
        return same
    if re.fullmatch(r"[A-Z]{2,}s", name):                       # v0.83: "LDOs" for "LDO"
        return name[:-1] if name[:-1] in words else None
    if len(name) > 3 and (handle := next((h for h in re.findall(r"(?<!\w)[@#]\w+", source) if fold(name) in fold(h)), None)):
        return handle                                           # v0.83: "Oltra" for "@monicaoltra"
    if len(name) > 5 and (near := next((w for w in words if _one_letter_apart(fold(w), fold(name))), None)):
        return near                                             # v0.83: "Deutsche" for "Deutche": the right spelling, or another person
    root = fold(name).rstrip("aeo")
    if len(root) < 4 or " " in name:
        return None
    return next((m.group(0) for m in re.finditer(r"(?<!\w)[^\W\d_]+", source)
                 if m.group(0).islower() and re.fullmatch(re.escape(root) + "i?" + _OF_A_PLACE, fold(m.group(0)))), None)


def _in_brackets(text: str, at: int) -> bool:
    line = text[text.rfind("\n", 0, at) + 1:at]
    return line.rfind("[") > line.rfind("]") and "]" in text[at:].split("\n", 1)[0]


# v0.56: "art. 53" beside the source's "artigo 53"; its full stop also looked like the end of a sentence
_LONG = {"art": "artigo", "arts": "artigo", "nº": "número", "n": "número", "p": "página", "pp": "página", "cap": "capítulo", "inc": "inciso", "séc": "século"}
_SHORT = re.compile(r"(?<!\w)(arts?|nº|n|pp?|cap|inc|séc)(?:\.\s*|(?<=º)\s*)$", re.I)


def _words_beside(text: str, span) -> set[str]:
    """The content words and the other numbers within four words of a value, on either side of it, in the same sentence."""
    before = re.split(r"[.!?;]\s", _SHORT.sub(lambda m: _LONG[m[1].lower()] + " ", text[max(0, span.start - 200):span.start]))[-1].split()[-4:]
    after = re.split(r"[.!?;](?:\s|$)", text[span.end:])[0].split()[:4]
    near = " ".join(before + after)
    return set(content_stems(near)) | set(re.findall(r"\d[\d.,]*\d|[a-zµ]+/[a-z]+", near))


def _took_the_place(item: dict, starts: list[int], here, there, issues: list[dict], missing: list[int], src) -> bool:
    """Is this value where the source has another one that is gone? "São oito por mês", of a contract of eight years that costs 300 a month."""
    if item["type"] not in _AMOUNTS:
        return False
    around = [here.beside(at, at + len(item["text"])) for at in starts]
    mine = {n.worth[0] for at in starts for n in here.numbers if at <= n.start < at + len(item["text"])}
    lost = {issues[k]["key"] for k in missing if issues[k].get("type") in _AMOUNTS and not issues[k]["actual_count"] and issues[k].get("rewording") != "value_in_another_form"
            and not any(n.worth[0] in mine for n in stated_mod.Values(issues[k]["text"]).numbers)}
    return any(near & there.beside(s.start, s.end) for s in src.spans if s.key in lost for near in around)


_NOW = re.compile(r"\b(?:ac?tualmente|agora|n(?:o|este) momento|nos dias (?:de hoje|ac?tuais))\b", re.I)
_OF_NOW = re.compile(r"\b(?:ac?tua(?:l|is)|ac?tualidade|contemporane\w+)\b", re.I)
_STILL_NOW = re.compile(r"\b(?:ac?tualmente|nos dias ac?tuais)\b", re.I)
_PIECES = re.compile(r"(?<=[.!?;:])\s+|\n+")


# v0.83: "hoje está ratificada por 67 países", "Hoje, mais de 15% têm 60 anos": the present state, no day. Not "a reunião é hoje"
_STATE_NOW = re.compile(r"\bhoje\b(?!\s*(?:[àa]s\b|cedo\b|de manh|[àa] (?:tarde|noite)|\())[^.;:!?]{0,60}\b(?:é|são|está|estão|tem|têm|há|existem?|continuam?|integram?|depende|vive|vivem)\b(?!\s+(?:previst|marcad|agendad|programad))"
                        r"|\b(?:está|estão|tem|têm|há|existem?|vive|vivem)\b[^.;:!?]{0,40}\bhoje\b(?!\s*(?:[àa]s\b|cedo\b|de manh|[àa] (?:tarde|noite)|\())", re.I)
_HAPPENED = re.compile(r"\b(?:foi|foram|fez|disse|será|serão|vai|vão|\w{3,}(?:ou|aram|eram|iram|eu|iu))\b", re.I)


def _now_said_otherwise(src, out, gone: bool, lost: set) -> str | None:
    """Whether every sentence with "hoje" says "atualmente" on the other side: "info" for the adverb, "major" for "o atual". The sentence it is
    read against is the one with most words in common, and it may not name a day the new text lost: "a reunião é na sexta" is not "hoje"."""
    one, other = (src.text, out.text) if gone else (out.text, src.text)
    there = [(set(content_stems(p)), p) for p in _PIECES.split(other) if p.strip()]
    found = set()
    for piece in _PIECES.split(one):
        if not re.search(r"\bhoje\b", piece, re.I):
            continue
        stems = set(content_stems(piece))
        near = max(there, key=lambda t: len(stems & t[0]), default=None)
        state = not gone and (m := _STATE_NOW.search(piece)) and not _HAPPENED.search(m[0])
        if state and (near is None or not _NOW.search(near[1])):
            found.add("major")
            continue
        if near is None or len(stems & near[0]) < 2 or not gone and any(s.type in _MOMENTS and s.key in lost for s in spans_mod.extract(near[1], include_entities=False)):
            return None
        if gone:
            found.add("info" if _STILL_NOW.search(near[1]) else None)
        else:
            found.add("info" if _NOW.search(near[1]) else "major" if _OF_NOW.search(fold(near[1])) else None)
    return None if None in found or not found else "major" if "major" in found else "info"


def _span_forms(issues: list[dict], src, out) -> list[dict]:
    """Demote span alerts whose content is kept in another form:

    * quote marks put on words the source has in the same order, with the same accents and inner
      punctuation (direct speech moved from a dash to quotes, a term set off) -> info
      ``quote_marks_on_source_words``; the same words with other accents or commas -> major;
    * a roman numeral written in digits, or the reverse, paired one to one ("IV" -> "4") -> major
      ``numeral_form`` (same value; the convention may matter: "Pio IX");
    * the words of a name replaced by its acronym, or the reverse ("Biblioteca Virtual em Saúde"
      -> "BVS") -> info when the source defines the acronym, else major ``acronym``;
    * a name respelled with the same orthographic key ("Annunciada" -> "Anunciada") -> major
      ``spelling_variant`` (an editorial choice for the reviewer, not a lost entity)."""
    result = list(issues)
    source_words = " ".join(re.findall(r"\w+", fold(src.text)))
    source_exact = " ".join(_quote_tokens(src.text))

    def demote(i, severity, rewording, **extra):
        result[i] = dict(result[i], severity=severity, rewording=rewording, **extra)

    for i, item in enumerate(result):
        if item["code"] == "span_added" and item.get("type") == "quote":
            inner = " ".join(re.findall(r"\w+", fold(item["text"])))
            exact = " ".join(_quote_tokens(item["text"][1:-1]))
            if exact and _contains_run(source_exact, exact):
                demote(i, "info", "quote_marks_on_source_words")
                # v0.39: the values among those words are still there, now inside the quotation
                inside = Counter(s.key for s in spans_mod.extract(item["text"][1:-1]))
                for k, lost in enumerate(result):
                    if lost["code"] == "span_missing" and "key" in lost and \
                            lost["expected_count"] - lost["actual_count"] <= inside[lost["key"]]:
                        demote(k, "info", "quote_marks_on_source_words")
            elif inner and _contains_run(source_words, inner):
                # same words, other accents or inner punctuation ("Não, espere." / "Não espere."):
                # the form of the speech changed, which can change what it says
                demote(i, "major", "quote_marks_on_source_words", form_differs=True)

    missing = [i for i, it in enumerate(result) if it["code"] == "span_missing"]
    added = [i for i, it in enumerate(result) if it["code"] == "span_added"]
    used = set()
    for i in missing:
        value = _number_value(result[i])
        if value is None:
            continue
        for j in added:
            if j not in used and _number_value(result[j]) == value and \
                    {result[i].get("type"), result[j].get("type")} == {"number", "entity"}:
                used.add(j)
                # same value, another convention ("Pio IX" -> "Pio 9"): a question, not equivalence
                demote(i, "major", "numeral_form")
                demote(j, "major", "numeral_form")
                break

    # v0.47: "1ª rodada" for "primeira rodada", or the reverse: the same place in the order, in figures or in words
    for k in missing + added:
        item = result[k]
        if item.get("type") != "ordinal" or not (m := re.fullmatch(r"(\d{1,2})([ºª°oa])", item.get("text") or "")) or not 1 <= int(m.group(1)) <= 10:
            continue
        word = _ORDINALS[int(m.group(1)) - 1] + ("a" if m.group(2) in "ªa" else "o")
        more, less = (out.text, src.text) if item["code"] == "span_missing" else (src.text, out.text)
        if len(re.findall(rf"(?<!\w){word}(?!\w)", fold(more))) > len(re.findall(rf"(?<!\w){word}(?!\w)", fold(less))):
            demote(k, "major", "numeral_form")

    # v0.47: a quotation is one span, so a value it states ("Pelo menos 58 famílias esperam") was "not in the source" when the
    # candidate tells it in its own words. It is there, if some word next to it came along ("340 vagas" -> "58 vagas" is a
    # change, whatever is quoted elsewhere): whether it still says the same is the question.
    fresh = {result[j]["key"] for j in added if result[j].get("type") in _VALUES and "key" in result[j] and not result[j].get("rewording")}
    quoted = [(s.key, _words_beside(src.text[a + 1:b - 1], s)) for a, b in quotations(src.text) if fresh
              for s in spans_mod.extract(src.text[a + 1:b - 1], include_entities=False) if s.key in fresh]
    elsewhere = set()  # a value quoted about something else
    for j in added:
        key = result[j].get("key")
        beside = [stems for k, stems in quoted if k == key]
        if key not in fresh or not beside:
            continue
        if not all(any(stems & _words_beside(out.text, s) for stems in beside) for s in out.spans if s.key == key):
            if re.search(r"\d", result[j]["text"]):  # "os dois" may only refer back to two people
                elsewhere.add(j)
        else:
            demote(j, "major", "value_from_a_quotation",
                   message=f"{result[j]['type']} '{result[j]['text']}' is in the source only inside a quotation; check that it says the same here")

    # v0.47: "SP" for the source's "São Paulo", "Chile" for its "chileno" and "[Cargo]", a blank left for the person, are not
    # names somebody made up, so they do not keep every cut a failure. They are still questions.
    for j in added:
        if result[j].get("type") != "entity" or result[j].get("rewording"):
            continue
        name = result[j]["text"]
        if said := _name_said_otherwise(name, src.text):
            demote(j, "major", "name_in_another_form", message=f"'{name}' is not in the source, which has '{said}'; check that it is the same")
        elif all(_in_brackets(out.text, a) for a, _ in _whole_word_matches(out.text, name)):
            demote(j, "major", "blank_to_fill", message=f"'{name}' is in a blank between brackets; it has to be filled in before the text is used")

    # v0.11 (prospective P16): "Chegando o filho a esta idade" -> "Aos oito": the candidate repeats a value
    # the source states ("oito anos"), resolving a reference. A number added with a value the source has is
    # a question, not a new fact, unless another value went missing (then it may be a substitution).
    source_values = _text_values(src.text)
    numeric = ("number", "quantity", "money", "percent")
    for j in added:
        item = result[j]
        if item.get("type") != "number" or item.get("rewording") or item["severity"] != "critical" or j in elsewhere:
            continue
        value = _text_values(item.get("text") or "")
        lost = set().union(*[_text_values(result[i].get("text") or "") for i in missing
                             if result[i].get("type") in numeric]) if missing else set()
        if len(value) == 1 and value <= source_values and lost <= value:
            demote(j, "major", "repeated_source_value", items=[item.get("text")])

    # v0.63: "8 outubro de 2008", "setembro/2024", "23,3/100.000", "Eduardo Campos, 49,": the source states the value, written otherwise
    open_ = [k for k in missing + added if result[k]["severity"] == "critical" and not result[k].get("rewording") and result[k].get("type") in stated_mod.KINDS
             and not result[k].get("actual_count" if result[k]["code"] == "span_missing" else "rewording")]
    if open_:
        there, here, home = stated_mod.Values(src.text), stated_mod.Values(out.text), src.text
        for passage in sorted({*otherlanguage.passages(src.text), *otherlanguage.dates(src.text)}, key=lambda p: (-len(p), p)):   # v0.73: the longest first; a date inside a passage broke it up
            home = home.replace(passage, " " * len(passage))
        at_home = there if home == src.text else stated_mod.Values(home)
        for k in open_:
            item, gone = result[k], result[k]["code"] == "span_missing"
            one, other, spans = (here, there, src.spans) if gone else (at_home, here, out.spans)
            starts = [s.start for s in spans if s.key == item["key"]]
            if gone and item["expected_count"] > max(1, here.times(item["text"])):
                continue                                        # one of the two "30 reais" is really gone
            how = stated_mod.stated(one, other, item["type"], item["text"], starts)
            if not how and not gone and at_home is not there and stated_mod.stated(there, here, item["type"], item["text"], starts):
                demote(k, "major", "told_in_another_language", message=f"{item['type']} '{item['text']}' is in the source only in another language; check that it says the same")
            elif how == "same":
                demote(k, "info", "value_in_another_form")
            elif how == "counted" and not gone or how == "apart" and not gone and not _took_the_place(item, starts, here, there, result, missing, src):
                demote(k, "major", "value_put_together", message=f"{item['type']} '{item['text']}' is not written like this in the source, which has its parts; "
                       "check that they go together")

    for k in missing + added:                                   # v0.83: "hoje" for "atualmente" gives no day
        item = result[k]
        if item.get("key") == "relative_time:today" and not item.get("rewording") and not item.get("actual_count" if item["code"] == "span_missing" else "rewording"):
            if how := _now_said_otherwise(src, out, item["code"] == "span_missing", {result[i].get("key") for i in missing}):
                demote(k, how, "now_said_otherwise")

    # v0.70: "Semi-final" -> "Semifinal", "Anti Vandalismo" -> "Antivandalismo": the same word, with or without its hyphen
    names = [k for k in missing + added if result[k].get("type") == "entity" and not result[k].get("rewording")]
    if names:
        apart, together = _put_together(src.text, out.text), _put_together(out.text, src.text)
        for k in names:
            gone = result[k]["code"] == "span_missing"
            if fold(result[k]["text"]) in {p for p, _ in (apart if gone else together)} | {w for _, w in (together if gone else apart)}:
                demote(k, "info", "hyphenation")

    for i in missing:
        item = result[i]
        if item.get("type") != "entity" or item.get("rewording"):
            continue
        name = item["text"]
        # name -> acronym: the lost word belongs to a source run whose initials the candidate has
        if any(fold(name) in _acronym_words(src.text, a.text) for a in out.spans
               if a.type == "entity" and a.text.isupper() and contains_word(out.text, a.text)):
            defined = any(a.type == "entity" and a.text.isupper() and fold(name) in _acronym_words(src.text, a.text)
                          and contains_word(src.text, a.text) for a in out.spans)
            demote(i, "info" if defined else "major", "acronym")
            continue
        # acronym -> name
        if name.isupper() and fold(name) in _acronym_runs(out.text):
            demote(i, "info", "acronym")
            continue
        for j in added:
            other = result[j]
            if other.get("type") == "entity" and other["text"] != name and \
                    _spelling_key(other["text"]) == _spelling_key(name):
                demote(i, "major", "spelling_variant")
                break
    return result


def _mutual_swaps(a_src: dict, a_out: dict) -> list[tuple[str, str]]:
    """Keys A and B such that A now sits where B was AND B where A was.
    Requiring both directions keeps plain reordering from firing."""
    swaps, seen = [], set()
    for key_a, src_a in a_src.items():
        out_a = a_out.get(key_a)
        if not out_a or src_a & out_a:
            continue
        for key_b, src_b in a_src.items():
            if key_b == key_a or (key_b, key_a) in seen:
                continue
            out_b = a_out.get(key_b)
            if out_b and not (src_b & out_b) and (out_a & src_b) and (out_b & src_a):
                seen.add((key_a, key_b))
                swaps.append((key_a, key_b))
    return swaps


_WORD_RUN = re.compile(r"\w+")


def _whole_word_matches(text: str, name: str) -> list[tuple[int, int]]:
    """``(start, end)`` of every ``(?<!\\w)name(?!\\w)`` match, case-insensitive:
    the same list as ``re.finditer`` over the whole text (v0.8, V08-GAP-12).
    Candidates come from an index of the text's words (the name's first word
    must be a whole word there) and each one is confirmed letter by letter, so
    nothing is guessed; names or texts the index cannot handle exactly fall
    back to the full scan."""
    first = _WORD_RUN.match(name)
    found = _word_index(text)
    if first is None or found is None or _NO_KEY in name:
        return [m.span() for m in re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.IGNORECASE)]
    key, index = found
    wanted = _letters_key(name)
    out = []
    for pos in index.get(_letters_key(first.group(0)), ()):
        end = pos + len(name)
        if key.startswith(wanted, pos) and not (end < len(text) and name[-1:] and (text[end].isalnum() or text[end] == "_")):
            out.append((pos, end))
    return out


_INDEX_CACHE: dict[int, tuple[str, tuple[str, dict] | None]] = {}


def _word_index(text: str) -> tuple[str, dict[str, list[int]]] | None:
    """The key of the text and the start of every word run, by its key (one entry per text, reused while
    ``compare`` looks up many names in the same text). ``None`` when the text has the one character whose
    case-insensitive matching the index cannot reproduce; callers then scan."""
    cached = _INDEX_CACHE.get(id(text))
    if cached is not None and cached[0] is text:
        return cached[1]
    found = None
    key = _letters_key(text)
    if _NO_KEY not in text and len(key) == len(text):
        index: dict[str, list[int]] = {}
        for m in _WORD_RUN.finditer(text):
            index.setdefault(key[m.start():m.end()], []).append(m.start())
        found = key, index
    if len(_INDEX_CACHE) > 8:
        _INDEX_CACHE.clear()
    _INDEX_CACHE[id(text)] = (text, found)
    return found


@lru_cache(maxsize=4)
def _exact_words(text: str) -> frozenset[str]:
    return frozenset(_WORD_RUN.findall(text))


def _has_word(text: str, word: str) -> bool:
    """Whether ``word`` is there as a whole word, with these very capitals."""
    if _WORD_RUN.fullmatch(word):
        return word in _exact_words(text)
    return re.search(r"(?<!\w)" + re.escape(word) + r"(?!\w)", text) is not None


def _entity_anchors(led, entity_texts: dict[str, str]) -> dict[str, set]:
    """Anchors of each source entity wherever it occurs (by whole word), so a
    name moved to sentence start, where extraction skips it, is still found."""
    table: dict[str, set] = {}
    for key, text in entity_texts.items():
        for start, end in _whole_word_matches(led.text, text):
            table.setdefault(key, set()).update(spans_mod._anchors(led.text, start, end))
    return table


def _binding_issues(src, out) -> list[dict]:
    """Detect values and entities that kept their presence but swapped the
    words they attach to: "17 casos e 71 erros" -> "71 casos e 17 erros",
    "a Ana revisa e o Bruno assina" -> "o Bruno revisa e a Ana assina"."""
    def anchors_by_key(led):
        table: dict[str, set] = {}
        for s in led.spans:
            if s.type in HARD_TYPES and s.anchors:
                table.setdefault(s.key, set()).update(s.anchors)
        return table

    issues = []
    for key_a, key_b in _mutual_swaps(anchors_by_key(src), anchors_by_key(out)):
        texts = [next(s.text for s in src.spans if s.key == k) for k in (key_a, key_b)]
        issues.append(_issue("binding_changed", "critical",
                             f"'{texts[0]}' and '{texts[1]}' swapped the words they qualify",
                             key=key_a, text=texts[0], swapped_with=texts[1]))

    entities = {s.key: s.text for s in src.spans if s.type == "entity"}
    if len(entities) >= 2:
        names = list(entities.values())
        role_issues, preserved = _role_issues(src, out, names)
        issues += role_issues
        for key_a, key_b in _mutual_swaps(_entity_anchors(src, entities), _entity_anchors(out, entities)):
            pair = frozenset({entities[key_a].casefold(), entities[key_b].casefold()})
            if pair in preserved:
                continue  # active <-> passive rewrite that keeps who did what to whom
            issues.append(_issue("entity_binding_changed", "critical",
                                 f"'{entities[key_a]}' and '{entities[key_b]}' swapped roles "
                                 "(each now attaches to the other's words)",
                                 text=entities[key_a], swapped_with=entities[key_b]))
    issues += _initial_name_swaps(src, out, entities)
    return issues


_LEAD_PUNCT = "—–-\"“'«( \t"
_INITIAL_WORD = re.compile(r"[^\W\d_]+")


def _initial_names(src, out, known: dict[str, str]) -> dict[str, str]:
    """v0.11 CP5 (VN-L07): capitalized words that open a sentence and look like names. Extraction skips
    sentence-initial capitals (PT-BR capitalizes every sentence), so "Ana aprovou... Bruno revisou..."
    had no entities at all. A word counts only when it is not a function word, never appears in lower
    case in either text, and opens or appears capitalized on both sides."""
    known_folded = {fold(t) for t in known.values()}
    found: dict[str, str] = {}
    for entry in src.entries:
        m = _INITIAL_WORD.match(entry.sentence.text.lstrip(_LEAD_PUNCT))
        if not m:
            continue
        word = m.group(0)
        folded = fold(word)
        if (len(word) < 3 or not (word[0].isupper() and word[1:].islower()) or folded in _STOP_FOLDED
                or folded in known_folded or folded in found):
            continue
        if _has_word(src.text, word.lower()) or _has_word(out.text, word.lower()) or not _has_word(out.text, word):
            continue
        found["initial:" + folded] = word
    return found


def _initial_name_swaps(src, out, entities: dict[str, str]) -> list[dict]:
    """Mutual swaps where at least one side is a sentence-initial name candidate. Major, not critical:
    the evidence that both words are names is weaker than for extracted entities."""
    initial = _initial_names(src, out, entities)
    if not initial:
        return []
    union = {**entities, **initial}
    issues = []
    for key_a, key_b in _mutual_swaps(_entity_anchors(src, union), _entity_anchors(out, union)):
        if key_a in entities and key_b in entities:
            continue        # reported above with the extracted entities
        issues.append(_issue("entity_binding_changed", "major",
                             f"'{union[key_a]}' and '{union[key_b]}' seem to have swapped roles across "
                             "sentences (each now attaches to the other's words); confirm who did what",
                             text=union[key_a], swapped_with=union[key_b], evidence="sentence_initial_name"))
    return issues


# v0.11 CP5 (VN-L07): a subject pronoun opening a sentence, replaced in the candidate by a noun phrase.
_SUBJECT_PRONOUN = re.compile(r"(Ele|Ela|Eles|Elas)\b")
_NP_AT_START = re.compile(r"(?:(O|A|Os|As|Esse|Essa|Esses|Essas|Este|Esta|Estes|Estas|Aquele|Aquela|Aqueles|"
                          r"Aquelas)\s+)?([^\W\d_]+)")
_NP_IN_TEXT = re.compile(r"(?<!\w)(o|a|os|as|um|uma|O|A|Os|As|Um|Uma)\s+([^\W\d_]{2,})")
_DET_GENDER = {"o": ("m", "sg"), "a": ("f", "sg"), "os": ("m", "pl"), "as": ("f", "pl"), "um": ("m", "sg"),
               "uma": ("f", "sg"), "esse": ("m", "sg"), "essa": ("f", "sg"), "esses": ("m", "pl"),
               "essas": ("f", "pl"), "este": ("m", "sg"), "esta": ("f", "sg"), "estes": ("m", "pl"),
               "estas": ("f", "pl"), "aquele": ("m", "sg"), "aquela": ("f", "sg"), "aqueles": ("m", "pl"),
               "aquelas": ("f", "pl")}
_PRONOUN_FEATURES = {"ele": ("m", "sg"), "ela": ("f", "sg"), "eles": ("m", "pl"), "elas": ("f", "pl")}


def _noun_phrases(sentence: str) -> list[tuple[str, str | None, str | None]]:
    """(folded head, gender, number) of determiner + word phrases, in order."""
    out = []
    for m in _NP_IN_TEXT.finditer(sentence):
        if fold(m.group(2)) in _STOP_FOLDED:
            continue
        gender, number = _DET_GENDER[m.group(1).lower()]
        out.append((fold(m.group(2)), gender, number))
    return out


def _referent_issues(src, out, alignment) -> list[dict]:
    issues = []
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        source_sentence = src.entries[i].sentence.text.lstrip(_LEAD_PUNCT)
        pronoun = _SUBJECT_PRONOUN.match(source_sentence)
        if not pronoun:
            continue
        candidate_sentence = out.entries[j].sentence.text.lstrip(_LEAD_PUNCT)
        head = _NP_AT_START.match(candidate_sentence)
        if not head or _SUBJECT_PRONOUN.match(candidate_sentence):
            continue
        determiner, word = head.group(1), head.group(2)
        if determiner is None and not (word[0].isupper() and word[1:].islower()):
            continue                  # null subject or another construction: out of scope
        if determiner is None and fold(word) in _STOP_FOLDED:
            continue
        chosen = fold(word)
        if not contains_word(src.text, word):
            issues.append(_issue("referent_introduced", "major",
                                 f"'{pronoun.group(1)}' became '{candidate_sentence[:head.end()]}', a referent the "
                                 "original never mentions", sentence=src.entries[i].sentence.text))
            continue
        if i == 0:
            continue
        gender, number = _PRONOUN_FEATURES[pronoun.group(1).lower()]
        previous = _noun_phrases(src.entries[i - 1].sentence.text)
        compatible = [h for h, g, n in previous if g == gender and n == number]
        if chosen not in compatible:
            if chosen in {h for h, _, _ in previous}:
                issues.append(_issue("referent_changed", "major",
                                     f"'{pronoun.group(1)}' was replaced by '{word}', which does not agree with it: "
                                     "the referent may have changed", sentence=src.entries[i].sentence.text))
            continue
        subject = compatible[0] if previous and previous[0][0] == compatible[0] else None
        if len(compatible) >= 2 and chosen != subject:
            issues.append(_issue("ambiguous_referent_resolved", "major",
                                 f"'{pronoun.group(1)}' could refer to {', '.join(compatible)}; the candidate chose "
                                 f"'{word}', not the subject of the previous sentence. Confirm the referent",
                                 sentence=src.entries[i].sentence.text))
    return issues


_PASSIVE = re.compile(
    r"^\s*(?:foi|foram|é|são|será|serão|era|eram|seria|seriam|seja|sejam|fosse|fossem|"
    r"tinha sido|tinham sido|tem sido|têm sido|está sendo|estava sendo)\s+(\w+)\s+(?:\w+\s+){0,2}?"
    r"(?:por|pelo|pela|pelos|pelas)\s*$", re.I)
_ACTIVE = re.compile(r"^\s*(?:\w+\s+){0,2}?(\w+)\s+(?:o|a|os|as|ao|à|aos|às)?\s*$", re.I)
_LINKERS = re.compile(r"[,;:]|\s(?:e|ou|mas|que)\s", re.I)


def _role_triples(text: str, names: list[str]) -> set[tuple[str, str, str]]:
    """(agent, verb stem, patient) between two named entities in one clause.
    Passive: "A XP foi adquirida pelo Itaú" -> (itaú, adqui, xp).
    Active: "O Itaú adquiriu a XP" -> (itaú, adqui, xp). Coordinated or
    longer stretches are skipped rather than guessed."""
    hits = sorted((start, end, name.casefold()) for name in names for start, end in _whole_word_matches(text, name))
    triples = set()
    for (s1, e1, a), (s2, e2, b) in zip(hits, hits[1:]):
        between = text[e1:s2]
        if a == b or _LINKERS.search(between) or len(between.split()) > 6:
            continue
        passive = _PASSIVE.match(between)
        if passive:
            triples.add((b, stem(passive.group(1)), a))
            continue
        active = _ACTIVE.match(between)
        if active and fold(active.group(1)) not in _STOP_FOLDED:
            triples.add((a, stem(active.group(1)), b))
    return triples


def _role_issues(src, out, names: list[str]) -> tuple[list[dict], set]:
    issues, preserved = [], set()
    out_triples = _role_triples(out.text, names)
    for agent, verb, patient in _role_triples(src.text, names):
        pair = frozenset({agent, patient})
        if (agent, verb, patient) in out_triples:
            preserved.add(pair)
        elif (patient, verb, agent) in out_triples:
            issues.append(_issue("role_reversed", "critical",
                                 f"'{agent}' and '{patient}' swapped agent and patient of the same action",
                                 text=agent, swapped_with=patient, verb=verb))
    return issues, preserved


# Words around which an exchange of content changes who does what or what
# comes first. Most are stopwords, so they are added back to the sequence.
_PIVOT_WORDS = frozenset({"antes", "depois", "apos", "entao", "primeiro", "ate", "desde"})
_VOICE_MARK = re.compile(r"\b(?:pel[oa]s?|por)\b|\b(?:foi|foram|é|são|será|serão)\s+\w+(?:d[oa]s?)\b", re.I)


_BESIDE, _SAME_SENTENCE = 2, 0.9
_WHY = stem("porque")


def _ordered_units(text: str) -> list[str]:
    units = []
    for word in words(text):
        folded = fold(word)
        if folded in _PIVOT_WORDS:
            units.append(folded)
        elif folded not in _STOP_FOLDED and len(word) > 2:
            units.append(stem(word))
    return units


def _project(units: list[str], shared: Counter) -> list[str]:
    left, out = Counter(shared), []
    for unit in units:
        if left[unit] > 0:
            out.append(unit)
            left[unit] -= 1
    return out


def _an_action(unit: str, sentence: str) -> bool:
    return any(stem(v.form) == unit for v in morph.verbs(sentence))


_SAID_AFTER = re.compile(r"[\"”»]\s*[,–—-]?\s*([^\W\d_]+)")            # the word after a quotation: who says it may come before or after


def _crossing_issues(src, out, alignment) -> list[dict]:
    """Same words, exchanged across a pivot: "o cliente processou a empresa" ->
    "a empresa processou o cliente", "teste antes de publicar" -> "publique antes
    de testar". The named-entity role check misses common nouns and actions;
    this catches an exchange when the aligned sentences use exactly the same
    content words and some move left-to-right across a word that occurs once
    while others move right-to-left. Fronting a clause moves words one way only
    ("antes de virar X, trabalhei" keeps every word on its side of "antes"), and
    a change of voice ("foi processada pelo") is left to the role check."""
    issues = []
    for i, j, _ in alignment:
        if j is None:
            continue
        a_text, b_text = src.entries[i].sentence.text, out.entries[j].sentence.text
        a, b = _ordered_units(a_text), _ordered_units(b_text)
        if a.count(_WHY) != b.count(_WHY):                      # v0.77: one "porque" of two put right as "por que"
            a, b = [u for u in a if u != _WHY], [u for u in b if u != _WHY]
        # Project both onto the words they share: a rewrite that also drops a
        # formula ("vale ressaltar que") and swaps the roles must still be seen
        # (false green found by the v0.5.0 demo). Each unit keeps at most the
        # count both sentences have.
        shared = Counter(a) & Counter(b)
        whole = sum(shared.values()) >= _SAME_SENTENCE * max(len(a), len(b))
        a, b = _project(a, shared), _project(b, shared)
        if a == b or len(a) < 3:
            continue
        if bool(_VOICE_MARK.search(a_text)) != bool(_VOICE_MARK.search(b_text)):
            continue
        counts = Counter(a)
        said = {u for t in (a_text, b_text) for m in _SAID_AFTER.finditer(t) for u in _ordered_units(m[1])}      # "…", opinou o oleiro
        for ia, pivot in enumerate(a):
            # v0.58: the old rule, any two words that cross the pivot, is kept for a sentence that came whole. In 3,586 texts delivered for
            # real requests it spoke in 38%, and none of the 77 read was an exchange: a summary moves "no sábado" or a name, and that is
            # all. There it takes the words beside the pivot, each said once, around an action or "antes"/"depois"
            if counts[pivot] > 1 or pivot in said:
                continue
            ib, reach = b.index(pivot), len(a) + len(b) if whole else _BESIDE
            once = set(a) if whole else {u for u in a if counts[u] == 1}
            to_right = once & set(a[max(0, ia - reach):ia]) & set(b[ib + 1:ib + 1 + reach])
            to_left = once & set(a[ia + 1:ia + 1 + reach]) & set(b[max(0, ib - reach):ib])
            if to_right and to_left and (whole or pivot in _PIVOT_WORDS or _an_action(pivot, a_text) and _an_action(pivot, b_text)):
                issues.append(_issue("role_or_order_swapped", "major",
                                     f"the same words traded sides around '{pivot}': who does what, or what comes "
                                     "first, may have changed",
                                     location={"source_sentence": a_text, "candidate_sentence": b_text},
                                     pivot=pivot, moved=sorted(to_right | to_left)))
                break
    return issues


def _regional_referent_issues(original: str, candidate: str) -> list[dict]:
    """A regional variant replaced by another form that a Regional Evidence Pack
    records as a different referent in its scope ("macaxeira" -> "mandioca" in the
    North, where "mandioca" is mostly the wild, inedible root). Major: a person
    decides, since the swap is harmless in other regions."""
    from .regional import referent_swaps
    return [_issue("regional_referent_changed", "major",
                   f"'{s['from']}' became '{s['to']}': {s['risk']} (pack {s['pack']})",
                   text=s["from"], replacement=s["to"], pack=s["pack"]) for s in referent_swaps(original, candidate)]


def _letters_that_stay(original: str, protect) -> list[tuple[int, int]]:
    """A quotation, a protected term, code and addresses keep their letters."""
    keep = quotations(original) + across_paragraphs(original) + [m.span() for p in protect if p for m in re.finditer(re.escape(p), original)]
    return keep + [(s.start, s.end) for s in spans_mod.extract(original, include_entities=False)
                   if s.type in ("code_block", "inline_code", "command", "path", "identifier", "version", "email", "url")]


def _mended_slips(original: str, candidate: str, protect) -> tuple[str, list[dict], list[tuple[int, int, int]]]:
    """v0.45: the same for a text of today: a slip the candidate put right ("julho de de 2020", "provavlemente") is not a change of
    meaning. What was put right is listed, and every other check runs as before."""
    text, pairs, back = oldspelling.mended(original, candidate, lambda: _letters_that_stay(original, protect))
    if not pairs:
        return original, [], []
    pairs = list(dict.fromkeys(pairs))
    return text, [_issue("slip_mended", "info", "slips put right (" + ", ".join(f"{a} -> {b}" for a, b in pairs[:12]) + ")",
                         pairs=[list(p) for p in pairs])], back


def _updated_spelling(original: str, candidate: str, protect) -> tuple[str, list[dict], list[tuple[int, int, int]]]:
    """v0.40: ``original`` with the old spellings the candidate only updated spelled as there, so that every check below compares one
    word with itself; the question that lists them; and the way back to the original's offsets."""
    text, pairs, back = oldspelling.respelled(original, candidate, _letters_that_stay(original, protect))
    if not pairs:
        return original, [], []
    pairs = list(dict.fromkeys(pairs))
    shown = ", ".join(f"{a} -> {b}" for a, b in pairs[:12]) + (f" and {len(pairs) - 12} more" if len(pairs) > 12 else "")
    return text, [_issue("spelling_modernized", "major",
                         f"the spelling of an old text was updated ({shown}): restore it, unless the request asks to update "
                         "the spelling or the word was a slip",
                         words=sorted({a for a, _ in pairs}), pairs=[list(p) for p in pairs], rewording="spelling_updated")], back


def _as_written(value, text: str, written: str, back: list[tuple[int, int, int]], candidate: str):
    """The passages of ``text`` (the original with its spelling updated) an issue cites, as they are ``written``."""
    if isinstance(value, dict):
        return {k: _as_written(v, text, written, back, candidate) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_as_written(v, text, written, back, candidate) for v in value]
    if not isinstance(value, str) or " " not in value or value in candidate or value in written or (at := text.find(value)) < 0:
        return value

    def offset(i: int) -> int:
        start, first, length = max((b for b in back if b[0] <= i), default=(0, 0, 0))
        nxt = next((b for b in back if b[0] > i), None)
        size = len(text) if nxt is None else nxt[0]
        after = (len(written) if nxt is None else nxt[1]) - (size - i)      # what follows a word is the same in both texts
        return max(after, first + length) if i > start or not length else first
    return written[offset(at):offset(at + len(value))]


def _regime_key(word: str) -> str:
    """One key for the spellings of a word across regimes: 'Pharmacia', 'idéia', 'freqüente' -> their modern forms."""
    w = fold(word).lower()
    for old, new in (("ph", "f"), ("th", "t"), ("y", "i")):
        w = w.replace(old, new)
    return re.sub(r"(.)\1", r"\1", w)


def _spelling_regime_issues(original: str, candidate: str) -> list[dict]:
    """v0.14 (B2): the candidate changed the spelling of a period (dated markers of the atlas) without the gate
    knowing whether that was asked. Info: modernizing is a legitimate request ("atualize a ortografia") and so
    is keeping a period's spelling; the agent checks the request, never the gate."""
    from .atlas import orthography

    def old_forms(text):
        return {w for h in orthography(text) if h["valid_until"] is not None for w in h["words"]}

    def keys(text):
        return {_regime_key(t) for t in re.findall(r"[^\W\d_]+", text)}

    before, after = old_forms(original), old_forms(candidate)
    if not before and not after:
        return []
    low_before, low_after = {w.lower() for w in before}, {w.lower() for w in after}
    modernized = sorted({w for w in before if w.lower() not in low_after and _regime_key(w) in keys(candidate)})
    archaized = sorted({w for w in after if w.lower() not in low_before and _regime_key(w) in keys(original)})
    issues = []
    if modernized:
        issues.append(_issue("spelling_modernized", "info",
                             f"period spelling modernized ({', '.join(modernized[:6])}): keep it unless the request "
                             "asks to update the spelling; quotations and titles keep theirs", words=modernized))
    if archaized:
        issues.append(_issue("spelling_archaized", "info",
                             f"older spelling introduced ({', '.join(archaized[:6])}): only for a requested period "
                             "stylization, and call it stylization", words=archaized))
    return issues


def _align(src, out) -> list[tuple[int, int | None, float]]:
    """Best candidate sentence for each source sentence by content-stem
    Jaccard. Ties (v0.8, V08-GAP-13) go to the candidate sentence nearest
    the source sentence's relative position. Before, the first of the tied
    sentences won: "O orçamento não pode passar..." and "O orçamento pode
    passar..." have the same stems, so in a long document quoting both, the
    negated one aligned to the other and its negation looked moved (a false
    critical). A higher similarity always wins; only ties are decided
    differently. Preferring an identical surface text instead was tried and
    rejected: an unchanged copy elsewhere then took the alignment and hid a
    negation removed from the other copy (test_v08_alignment).

    Indexed (v0.8, V08-GAP-12): a similarity is above zero only when the
    stem sets (or, for short sentences, the token sets) intersect, so only
    those candidates are scored, in ascending order like the full scan; the
    hard-value fallback looks values up instead of rescanning both texts.
    ``_align_reference`` keeps the full scan; a test checks they agree."""
    pairs = []
    n_src, n_out = len(src.entries), len(out.entries)
    scale = (n_out - 1) / (n_src - 1) if n_src > 1 else 0.0
    stem_index: dict[str, list[int]] = {}
    token_index: dict[str, list[int]] = {}
    out_stems, out_tokens = [], []
    for j, cand in enumerate(out.entries):
        stems_j, tokens_j = set(cand.stems), set(cand.tokens)
        out_stems.append(stems_j)
        out_tokens.append(tokens_j)
        for s in stems_j:
            stem_index.setdefault(s, []).append(j)
        for t in tokens_j:
            token_index.setdefault(t, []).append(j)
    out_hard = [{s.key for s in cand.spans if s.type in HARD_TYPES} for cand in out.entries]
    src_hard = [{s.key for s in entry.spans if s.type in HARD_TYPES} for entry in src.entries]
    hard_out_index: dict[str, set[int]] = {}
    hard_src_index: dict[str, set[int]] = {}
    for j, keys in enumerate(out_hard):
        for k in keys:
            hard_out_index.setdefault(k, set()).add(j)
    for k_, keys in enumerate(src_hard):
        for k in keys:
            hard_src_index.setdefault(k, set()).add(k_)
    # Exact-match buckets: Jaccard never exceeds 1.0, so when some candidate has the
    # same stem set (or, for a short pair, the same token set) the best similarity is
    # 1.0 and only those candidates can win; the nearest one does, as in the full scan.
    same_stems: dict[frozenset, list[int]] = {}
    same_tokens: dict[frozenset, list[int]] = {}          # every candidate
    same_tokens_short: dict[frozenset, list[int]] = {}    # candidates with fewer than 2 stems
    for j in range(n_out):                                # ascending: every bucket is sorted
        if out_stems[j]:
            same_stems.setdefault(frozenset(out_stems[j]), []).append(j)
        if out_tokens[j]:
            same_tokens.setdefault(frozenset(out_tokens[j]), []).append(j)
            if len(out.entries[j].stems) < 2:
                same_tokens_short.setdefault(frozenset(out_tokens[j]), []).append(j)

    def nearest(bucket: list[int], expected: float) -> int | None:
        """Lowest index among those nearest to ``expected`` in a sorted bucket."""
        if not bucket:
            return None
        k = bisect_left(bucket, expected)
        options = [bucket[x] for x in (k - 1, k) if 0 <= x < len(bucket)]
        return min(options, key=lambda j: (abs(j - expected), j))

    for i, entry in enumerate(src.entries):
        a = set(entry.stems)
        tokens_i = set(entry.tokens)
        best, best_sim, best_key = None, 0.0, None
        expected = i * scale
        perfect = []
        if a:
            perfect.append(nearest(same_stems.get(frozenset(a), []), expected))
        if tokens_i:
            buckets = same_tokens if len(a) < 2 else same_tokens_short
            perfect.append(nearest(buckets.get(frozenset(tokens_i), []), expected))
        if not tokens_i and n_src == n_out and i < n_out and not out_tokens[i] \
                and (len(a) < 2 or len(out.entries[i].stems) < 2):
            perfect.append(i)
        perfect = [j for j in perfect if j is not None]
        if perfect:
            j = min(perfect, key=lambda j: (abs(j - expected), j))     # ties: the lowest index
            pairs.append((i, j, 1.0))
            continue
        candidates = {j for s in a for j in stem_index.get(s, ())}
        short_source = len(a) < 2
        for t in tokens_i:
            for j in token_index.get(t, ()):
                if short_source or len(out.entries[j].stems) < 2:
                    candidates.add(j)
        if not tokens_i and n_src == n_out and i < n_out and not out_tokens[i] \
                and (short_source or len(out.entries[i].stems) < 2):
            candidates.add(i)
        for j in sorted(candidates):
            cand = out.entries[j]
            sim = _jaccard(a, out_stems[j])
            if len(a) < 2 or len(cand.stems) < 2:
                sim = max(sim, _jaccard(tokens_i, out_tokens[j]))
                if not tokens_i and not out_tokens[j] and i == j and n_src == n_out:
                    sim = 1.0
            if sim <= 0.0:
                continue
            key = (sim, -abs(j - expected))
            if best_key is None or key > best_key:
                best, best_sim, best_key = j, sim, key
        if best_sim < ALIGN_MIN_SIMILARITY:
            mine = src_hard[i]
            if mine:
                sharing = sorted({j for k in mine for j in hard_out_index.get(k, ())})
                owners = sorted({k_ for k in mine for k_ in hard_src_index.get(k, ())})
                if len(sharing) == 1 and owners == [i]:      # unambiguous: one sentence on each side
                    best, best_sim = sharing[0], ALIGN_MIN_SIMILARITY
        pairs.append((i, best, round(best_sim, 3)))
    return pairs


def _align_reference(src, out) -> list[tuple[int, int | None, float]]:
    """The full O(n*m) scan that ``_align`` must agree with (kept for tests)."""
    pairs = []
    n_out = len(out.entries)
    scale = (n_out - 1) / (len(src.entries) - 1) if len(src.entries) > 1 else 0.0
    for i, entry in enumerate(src.entries):
        a = set(entry.stems)
        best, best_sim, best_key = None, 0.0, None
        expected = i * scale
        for j, cand in enumerate(out.entries):
            sim = _jaccard(a, set(cand.stems))
            if len(a) < 2 or len(cand.stems) < 2:
                # Short sentences ("Não vou." -> "Vou.") have no content stems;
                # compare every non-marker word instead.
                sim = max(sim, _jaccard(set(entry.tokens), set(cand.tokens)))
                if (not entry.tokens and not cand.tokens and i == j
                        and len(src.entries) == len(out.entries)):
                    # Both sentences are made only of markers ("nn posso" -> "posso");
                    # with the same sentence count, position is the best alignment.
                    sim = 1.0
            if sim <= 0.0:
                continue
            key = (sim, -abs(j - expected))
            if best_key is None or key > best_key:
                best, best_sim, best_key = j, sim, key
        # v0.7.0: a rewrite that rephrases a sentence but keeps its hard protected
        # values (money, dates, versions...) is still that sentence. Without this, a
        # negation dropped from "Vale ressaltar que o orçamento não pode ultrapassar
        # R$ 12.000,00" -> "O orçamento pode passar de R$ 12.000,00" was not localized
        # and came out as review_required instead of fail.
        if best_sim < ALIGN_MIN_SIMILARITY:
            mine = {s.key for s in entry.spans if s.type in HARD_TYPES}
            if mine:
                sharing = [j for j, cand in enumerate(out.entries)
                           if mine & {s.key for s in cand.spans if s.type in HARD_TYPES}]
                owners = [k for k, other in enumerate(src.entries)
                          if mine & {s.key for s in other.spans if s.type in HARD_TYPES}]
                if len(sharing) == 1 and owners == [i]:      # unambiguous: one sentence on each side
                    best, best_sim = sharing[0], ALIGN_MIN_SIMILARITY
        pairs.append((i, best, round(best_sim, 3)))
    return pairs


def _bucket(counts: Counter) -> Counter:
    """Collapse category-level categories (negation) into one bucket so that
    "não é possível" and "é impossível" count as the same negation."""
    merged = Counter()
    level = signals.category_level()
    for label, n in counts.items():
        category = label.split(".")[0]
        merged[category if category in level else label] += n
    return merged


_EMPHATIC_PRIVATIVE = re.compile(r"\b(sem)[ \t]+(nenhum(?:a?s?))[ \t]+(?=[^\W\d_])", re.I)


def _privative_form(entry):
    text = entry.sentence.text
    positions = {m.start(2) for m in _EMPHATIC_PRIVATIVE.finditer(text)}
    count = sum(m.category == "negation" and m.start in positions for m in entry.markers)
    return normalize_surface(_EMPHATIC_PRIVATIVE.sub(r"\1 ", text)), count


def _privative_offsets(src, out, alignment) -> dict[tuple[int, int], int]:
    """Discount the emphatic determiner only when the rest of an aligned sentence agrees."""
    targets = Counter(j for _, j, sim in alignment if j is not None and sim >= ALIGN_MIN_SIMILARITY)
    offsets = {}
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY or targets[j] != 1:
            continue
        left, right = src.entries[i], out.entries[j]
        if left.sentence.text == right.sentence.text:
            continue
        if not (_EMPHATIC_PRIVATIVE.search(left.sentence.text) or _EMPHATIC_PRIVATIVE.search(right.sentence.text)):
            continue
        a, old = _privative_form(left)
        b, new = _privative_form(right)
        if a == b and old != new:
            offsets[i, j] = new - old
    return offsets


_TOKEN = re.compile(r"\w+", re.UNICODE)


def _marker_replaces_a_word(src_entry, out_entry, label: str) -> bool:
    """V011-GAP-36 (v0.12): every new occurrence of ``label`` in the candidate sentence stands exactly where one
    source word stood, and that word was not itself a marker: a respelling or a word swap ("concerteza" ->
    "com certeza"), as opposed to an insertion where no source word stood ("suporta" -> "provavelmente
    suporta", frozen case mod-006). Token alignment only: no list, no distance threshold. A replacement can
    still add modality ("vai" -> "deve"), so it is never accepted here; it becomes a question."""
    from difflib import SequenceMatcher
    s_tok = [(m.group(0).lower(), m.start(), m.end()) for m in _TOKEN.finditer(src_entry.sentence.text)]
    c_tok = [(m.group(0).lower(), m.start(), m.end()) for m in _TOKEN.finditer(out_entry.sentence.text)]
    s_marked = {k for k, (_, a, b) in enumerate(s_tok) if any(mk.start < b and a < mk.end for mk in src_entry.markers)}
    ops = SequenceMatcher(None, [t for t, _, _ in s_tok], [t for t, _, _ in c_tok], autojunk=False).get_opcodes()
    new = 0
    for mk in out_entry.markers:
        if mk.label != label:
            continue
        idx = [k for k, (_, a, b) in enumerate(c_tok) if a < mk.end and mk.start < b]
        op = next((o for o in ops if idx and o[3] <= idx[0] < o[4]), None)
        if op is None:
            return False
        tag, i1, i2, j1, j2 = op
        if tag == "equal":
            continue
        if tag != "replace" or i2 - i1 != 1 or list(range(j1, j2)) != idx or i1 in s_marked:
            return False
        new += 1
    return new > 0


def _added_marker_only_replaces_words(src, out, alignment, label: str, delta: int) -> bool:
    """Every aligned sentence that gains ``label`` gains it by replacement, and those gains are the whole
    increase (a gain in a sentence no source aligns to keeps the alert critical)."""
    gained = 0
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        local = (_bucket(out.entries[j].signal_counts()).get(label, 0)
                 - _bucket(src.entries[i].signal_counts()).get(label, 0))
        if local <= 0:
            continue
        if not _marker_replaces_a_word(src.entries[i], out.entries[j], label):
            return False
        gained += local
    return gained == delta


# v0.15 (F2): the labels whose one-word replacement becomes a question. Only the evidential hedge, where the
# measured false failures were ("sugerem" -> "apontam", "parecem" -> "aparentam"); necessity ("preciso" ->
# "quero") or possibility ("pode" -> "consegue") replaced by another word still changes the claim and fails.
EVIDENTIAL_REWORDING = frozenset({"modality.evidential"})


def _marker_replaced_by_a_word(src_entry, out_entry, label: str) -> bool:
    """v0.15 (F2): every lost occurrence of ``label`` in the source sentence is a one-word marker whose place in the
    candidate holds exactly one word that is not a marker of the same category ("sugerem que" -> "apontam que", "parecem ser" ->
    "aparentam ser"). The mirror of ``_marker_replaces_a_word``. A deletion ("provavelmente" dropped), a phrase
    collapsed ("pode ser" -> "é") or a swap to another marker ("sugerem" -> "demonstram") does not qualify. Token
    alignment only: no list. The replacement word may be weaker, equal or stronger, so this is never an acceptance;
    it becomes a question."""
    from difflib import SequenceMatcher
    s_tok = [(m.group(0).lower(), m.start(), m.end()) for m in _TOKEN.finditer(src_entry.sentence.text)]
    c_tok = [(m.group(0).lower(), m.start(), m.end()) for m in _TOKEN.finditer(out_entry.sentence.text)]
    category = label.split(".")[0]  # a word that is a marker of another category (attribution) may stand there
    c_marked = {k for k, (_, a, b) in enumerate(c_tok)
                if any(mk.start < b and a < mk.end and mk.category == category for mk in out_entry.markers)}
    ops = SequenceMatcher(None, [t for t, _, _ in s_tok], [t for t, _, _ in c_tok], autojunk=False).get_opcodes()
    lost = 0
    for mk in src_entry.markers:
        if mk.label != label:
            continue
        idx = [k for k, (_, a, b) in enumerate(s_tok) if a < mk.end and mk.start < b]
        if len(idx) != 1:
            return False
        op = next((o for o in ops if o[1] <= idx[0] < o[2]), None)
        if op is None:
            return False
        tag, i1, i2, j1, j2 = op
        if tag == "equal":
            continue
        if tag != "replace" or i2 - i1 != 1 or j2 - j1 != 1 or j1 in c_marked:
            return False
        lost += 1
    return lost > 0


def _removed_marker_only_replaced_by_words(src, out, alignment, label: str, delta: int) -> bool:
    """Every aligned sentence that loses ``label`` loses it to a one-word replacement (see
    ``_marker_replaced_by_a_word``), and those losses are the whole decrease (a marker lost from a sentence no
    candidate aligns to keeps the alert critical)."""
    lost = 0
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        local = (_bucket(src.entries[i].signal_counts()).get(label, 0)
                 - _bucket(out.entries[j].signal_counts()).get(label, 0))
        if local <= 0:
            continue
        if not _marker_replaced_by_a_word(src.entries[i], out.entries[j], label):
            return False
        lost += local
    return lost == -delta


def _signal_issues(src, out, alignment) -> list[dict]:
    issues = []
    before, after = _bucket(src.signal_counts()), _bucket(out.signal_counts())
    # GAP-29: "sem nenhum argumento" and "sem argumento" express the same absence.
    offsets = {}
    if (before["negation"] and after["negation"]
            and (_EMPHATIC_PRIVATIVE.search(src.text) or _EMPHATIC_PRIVATIVE.search(out.text))):
        offsets = _privative_offsets(src, out, alignment)
    if offsets:
        before["negation"] -= sum(-n for n in offsets.values() if n < 0)
        after["negation"] -= sum(n for n in offsets.values() if n > 0)
    split_from = _split_sources(src, out, alignment)
    for label in sorted(set(before) | set(after)):
        delta = after.get(label, 0) - before.get(label, 0)
        if delta == 0:
            continue
        category = label.split(".")[0]
        located = None
        located_pair = None
        for i, j, sim in alignment:
            if j is None or sim < ALIGN_MIN_SIMILARITY:
                continue
            s_count = _bucket(src.entries[i].signal_counts()).get(label, 0)
            c_count = _bucket(out.entries[j].signal_counts()).get(label, 0)
            if label == "negation":
                # A-11: a negation sent by a split to a new neighbouring sentence (one no source aligns to,
                # before or after) did not leave the claim; the change is then not localized here
                c_count += sum(_bucket(out.entries[k].signal_counts()).get(label, 0)
                               for k in split_from.get(i, []))
            local_delta = c_count - s_count
            if label == "negation":
                local_delta -= offsets.get((i, j), 0)
            if local_delta * delta > 0:
                located = {"source_sentence": src.entries[i].sentence.text,
                           "candidate_sentence": out.entries[j].sentence.text, "similarity": sim}
                located_pair = (i, j, local_delta)
                break
        rules = signals.severity_rules()
        if category in rules["informational"] or label in rules["informational"]:
            severity = "info"
        elif located and category in rules["critical_when_localized"] and not (
                delta > 0 and (label in rules["review_only_on_addition"]
                                        or category in rules["review_only_on_addition"])):
            severity = "critical"
        else:
            severity = "major"
        direction = "added" if delta > 0 else "removed"
        extra = {}
        if (severity == "critical" and category == "modality" and delta > 0
                and _added_marker_only_replaces_words(src, out, alignment, label, delta)):
            severity = "major"              # a question for the judge or a person, never an acceptance
            extra["rewording"] = "word_replaced_by_marker"
        if (severity == "critical" and label in EVIDENTIAL_REWORDING and delta < 0
                and _removed_marker_only_replaced_by_words(src, out, alignment, label, delta)):
            severity = "major"              # v0.15 F2: the same question, from the other side
            extra["rewording"] = "marker_replaced_by_word"
        if severity == "critical" and label == "negation" and located_pair:
            i, j, local_delta = located_pair
            rewording = _negation_rewording(src.entries[i], out.entries[j], delta, local_delta)
            if rewording:
                severity = "major"          # the alert stays; the judge answers it (A-02 contextual alerts)
                extra["rewording"] = rewording
        if located is None:
            # v0.11 audit A-04: in a heavy rewrite no aligned pair localises the change; say at least
            # which sentences hold the marker, so the judge or a person can contest the signal.
            # Evidence only: the severity above still depends on ``location``.
            side = out if delta > 0 else src
            holders = [e.sentence.text for e in side.entries
                       if _bucket(e.signal_counts()).get(label, 0)][:3]
            if holders:
                extra["where"] = {"side": "candidate" if delta > 0 else "source", "sentences": holders}
        issues.append(_issue(
            f"{category}_changed", severity,
            f"{label} marker {direction} ({before.get(label, 0)} -> {after.get(label, 0)})",
            label=label, before=before.get(label, 0), after=after.get(label, 0),
            location=located,
            examples=_marker_examples(src if delta < 0 else out, label), **extra))
    issues += _moved_signal_issues(src, out, alignment, before, after, offsets)
    return issues


def _moved_signal_issues(src, out, alignment, before, after, offsets=None) -> list[dict]:
    """A marker removed from one aligned sentence and added to another keeps
    the document's total unchanged ("A não contratou... O contrato prevê"):
    v0.7.0 CP9 found it passing as no_deterministic_issues."""
    issues = []
    offsets = offsets or {}
    rules = signals.severity_rules()
    # v0.8.1 DF-09: two artefacts made legitimate edits far apart in a long document
    # look like one marker moved between sentences: (a) a source "sentence" with no
    # content word (a citation left after the period, ". [17].") is aligned by its
    # number to a candidate sentence and "gains" that sentence's markers; (b) a split
    # sends the marker to a new candidate sentence no source aligns to, so the aligned
    # half "loses" it. (a) is skipped; in (b) the new neighbour counts with the first
    # pair aligned to its sentence. Pairs are otherwise counted as before.
    valid = [(i, j) for i, j, sim in alignment if j is not None and sim >= ALIGN_MIN_SIMILARITY]
    first_pair, absorbed = _absorbed_neighbours(out, alignment)
    # v0.11 (V011-GAP-24, prospective P13): with the same words in the same order only punctuation and
    # sentence limits changed ("- E porque ...? quis" -> "— E porque ...? — quis" splits after "?"). That can
    # still reattach a claim ("Ele saiu porque chovia. Ela não ficou." -> "Ele saiu. Porque chovia, ela não
    # ficou."), so it is a question, not a proven violation.
    from .text import fold
    same_words = re.findall(r"\w+", fold(src.text)) == re.findall(r"\w+", fold(out.text))
    for label in sorted(set(before) & set(after)):
        if before[label] != after[label]:
            continue        # a net change is reported above
        category = label.split(".")[0]
        if category in rules["informational"] or label in rules["informational"]:
            continue
        lost, gained = [], []
        for i, j in valid:
            if not src.entries[i].stems:
                continue
            extra = absorbed.get(j, []) if first_pair[j] == i else []
            delta = sum(_bucket(out.entries[k].signal_counts()).get(label, 0) for k in [j, *extra]) \
                - _bucket(src.entries[i].signal_counts()).get(label, 0)
            if label == "negation":
                delta -= offsets.get((i, j), 0)
            (lost if delta < 0 else gained if delta > 0 else []).append((i, j))
        if lost and gained:
            critical = category in rules["critical_when_localized"] and not same_words
            issues.append(_issue(f"{category}_moved", "critical" if critical else "major",
                                 f"{label} marker moved between sentences (same total, different claims)",
                                 label=label, removed_from=src.entries[lost[0][0]].sentence.text,
                                 added_to=out.entries[gained[0][1]].sentence.text,
                                 **({"rewording": "boundary_only"} if same_words else {})))
    return issues


# "vai depositar" and "depositará" name the same time; "ia depositar" and "depositaria" too
# (v0.7.0.dev1, VN07-DISC-041). Aspect-bearing constructions (progressive, compound
# perfect) keep their own label.
_SAME_TIME = {"periphrastic_future@pres_ind": "fut_pres", "periphrastic_future@pret_imp": "fut_pret"}
_NON_FINITE = {"inf", "ger", "part"}


def _time_reference(label: str) -> str | None:
    """A comparable time label, or None when the form carries no tense of its
    own (an infinitive, gerund or participle left over by the analysis; v0.10:
    also a compound whose auxiliary is non-finite, "ter começado")."""
    if any(part in _NON_FINITE for part in label.split("@")):
        return None
    return _SAME_TIME.get(label, label)


# v0.10 CP6 (V010-GAP-06): "vai ser no sábado" -> "é no sábado" is the scheduled present, not a
# change of time, when the sentence anchors the event in the future (weekday, date, "amanhã"...).
_FUTURE_ANCHOR = re.compile(
    r"\b(?:amanhã|depois de amanhã|próxim[oa]s?|semana que vem|mês que vem|ano que vem|"
    r"(?:no|na|neste|nesta|nesse|nessa) (?:segunda|terça|quarta|quinta|sexta|sábado|domingo)(?:-feira)?|"
    r"(?:segunda|terça|quarta|quinta|sexta)(?:-feira)?|sábado|domingo|"
    r"(?:no )?dia \d{1,2}|\d{1,2}/\d{1,2}|às \d{1,2}h|em (?:janeiro|fevereiro|março|abril|maio|junho|julho|agosto|"
    r"setembro|outubro|novembro|dezembro))\b", re.I)
_FUTURES = {"fut_pres", "periphrastic_future@pres_ind"}
# "foi/foram/fui/fomos" are the preterite of both "ser" and "ir": past either way, so the
# morphology's abstention on the lemma must not hide a future turned into a past (V010-GAP-04).
_SER_IR_PRETERITE = re.compile(r"\b(?:foi|foram|fui|fomos|fora|foras)\b", re.I)


_PLURAL_FORMS = (("avam", "am"), ("iam", "em"), ("iam", "am"))


def _plural_verb_changes(source: str, candidate: str):
    """Require a shared adjacent token to anchor a related form in the same local context."""
    before, after = re.findall(r"\w+", source.lower()), re.findall(r"\w+", candidate.lower())
    if before == after:
        return
    gone, added = set(before) - set(after), set(after) - set(before)
    if not gone or not added:
        return
    left = {(word, before[i - 1] if i else "", before[i + 1] if i + 1 < len(before) else "")
            for i, word in enumerate(before) if word in gone}
    previous = {(word, prev) for word, prev, _ in left if prev}
    following = {(word, nxt) for word, _, nxt in left if nxt}
    seen = set()
    for i, word in enumerate(after):
        if word not in added or word in seen:
            continue
        for suffix, short in _PLURAL_FORMS:
            if not word.endswith(suffix) or len(word) < len(suffix) + 2:
                continue
            base = word[:-len(suffix)] + short
            if ((i and (base, after[i - 1]) in previous)
                    or (i + 1 < len(after) and (base, after[i + 1]) in following)):
                seen.add(word)
                yield base, word
                break


def _mood_put_right(source: str, candidate: str, before: str, after_: str) -> bool:
    """v0.75: "embora ele é" -> "embora ele seja", "caso está saindo" -> "caso esteja saindo": the mood the sentence asks for, not another time."""
    from . import concord
    if "pres_ind" not in before or before.replace("pres_ind", "pres_sub") != after_:
        return False
    after = set(re.findall(r"[^\W\d_]+", candidate.lower()))
    return any(kind == "subjunctive" and fix and fix.lower() in after for kind, _, _, _, fix in concord.find(source))


def _tense_issues(src, out, alignment) -> list[dict]:
    """Tense, mood or periphrasis of the same verb changed between aligned
    sentences ("contratou" -> "contratará", "terminou" -> "está terminando").
    A review signal from rule-based morphology (voznativa.morph, measured in
    evals/linguistics/runs/): only when both sides are unambiguous; never
    critical, never a proof of equivalence when absent (v0.7.0 CP9L)."""
    from .morph import TENSES, tense_profile
    issues = []
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        source_text, candidate_text = src.entries[i].sentence.text, out.entries[j].sentence.text
        if source_text == candidate_text:
            continue
        before, after = tense_profile(source_text), tense_profile(candidate_text)
        # GAP-22: the short form may be present ("falam") or a homograph ("criam", from crer).
        for short, long in _plural_verb_changes(source_text, candidate_text):
            issues.append(_issue("verb_form_changed", "major",
                                 f"'{short}' -> '{long}': check tense and verb sense",
                                 before=short, after=long, source_sentence=source_text))
        for lemma in sorted(set(before) - set(after)):
            a = before[lemma]
            if lemma in ("ser", "ir") and len(a) == 1 and next(iter(a)) in _FUTURES | {"pres_ind"} and \
                    _SER_IR_PRETERITE.search(out.entries[j].sentence.text) and \
                    not _SER_IR_PRETERITE.search(src.entries[i].sentence.text):
                issues.append(_issue("tense_changed", "major", f"verb '{lemma}': {next(iter(a))} -> pretérito",
                                     lemma=lemma, before=sorted(a), after=["pret_perf"],
                                     source_sentence=src.entries[i].sentence.text,
                                     analyzer="voznativa.morph-rules@1"))
        for lemma in sorted(set(before) & set(after)):
            a, b = before[lemma], after[lemma]
            pair = {next(iter(a)), next(iter(b))} if len(a) == 1 and len(b) == 1 else set()
            if len(pair) == 2 and pair <= _FUTURES | {"pres_ind"} and "pres_ind" in pair and (
                    _FUTURE_ANCHOR.search(src.entries[i].sentence.text) or
                    _FUTURE_ANCHOR.search(out.entries[j].sentence.text)):
                continue            # scheduled present with a future anchor: same time
            if len(a) == 1 and len(b) == 1 and _time_reference(next(iter(a))) != _time_reference(next(iter(b))) \
                    and None not in (_time_reference(next(iter(a))), _time_reference(next(iter(b)))):
                if _mood_put_right(source_text, candidate_text, next(iter(a)), next(iter(b))):
                    continue

                def name(label):
                    base = label.split("@")[0]
                    return TENSES[base][0] if base in TENSES else label
                issues.append(_issue("tense_changed", "major",
                                     f"verb '{lemma}': {name(next(iter(a)))} -> {name(next(iter(b)))}",
                                     lemma=lemma, before=sorted(a), after=sorted(b),
                                     source_sentence=src.entries[i].sentence.text,
                                     analyzer="voznativa.morph-rules@1"))
    return issues


# Verbs that carry no event of their own here: copulas, auxiliaries, support verbs
# ("fazer a revisão") and modals (modality has its own signal). A source action that
# survives only as one of these ("será enviado" -> "vai até") has lost its predicate.
LIGHT_VERBS = frozenset("ser estar ir ter haver ficar fazer dar vir poder dever precisar querer conseguir".split())
_ASPECTUAL = frozenset("deixar parar passar começar voltar tornar".split())
_ASPECT_TAIL = re.compile(r"\s+(?:de|a)\s+[^\W\d_]+(?:ar|er|ir|ôr|or)\b", re.I)
PREDICATE_MIN_STEM = 4


def _event_anchors(text: str) -> dict[str, set]:
    """Content-verb anchors of a sentence: stem -> lemmas. Only confident
    analyses (voznativa.morph): the main verb of an auxiliary construction, or
    a token whose analyses agree on one tense and one stem. Light verbs,
    stopwords ("para" read as "parar") and short stems are left out: the check
    abstains instead of guessing."""
    from .morph import WEAK_ENDINGS, constructions, verbs
    anchors: dict[str, set] = {}
    covered = set()

    def add(lemmas):
        content = {lemma for lemma in lemmas if lemma not in LIGHT_VERBS}
        stems = {lemma[:-2] for lemma in content}
        if len(stems) == 1 and len(next(iter(stems))) >= PREDICATE_MIN_STEM and content == set(lemmas):
            anchors.setdefault(fold(next(iter(stems))), set()).update(content)

    for c in constructions(text):
        add(c["main_lemmas"])
        covered |= {c["start"], c["end"]}
    for v in verbs(text):
        # Tense ambiguity ("cancelaram": perfect or pluperfect) says nothing about whether
        # the token is this verb; one shared stem is what `add` requires.
        if v.start in covered or v.end in covered or fold(v.form) in _STOP_FOLDED:
            continue
        # v0.39 (C3): "mensais" and "hectares" end like verbs; a unit or a frequency is a value, compared as one
        if fold(v.form) in UNITS or _semantic_classes()["qualifier_words"].get(fold(v.form), ("",))[0] == "frequency":
            continue
        # A weak ending ("-o", "-e", "-a") accepted only from context reads "durante" as
        # "durantar" and "prazo" as "prazar": not an anchor.
        if all(a["source"] == "regular" and a["ending"] in WEAK_ENDINGS for a in v.analyses):
            continue
        # v0.9 CP4: in an aspectual periphrasis ("deixou de enviar", "passou a permitir",
        # "voltou a abrir") the infinitive is the event; the auxiliary is aspect, which
        # the marker categories compare (aspect.*, negation.cessative).
        if set(v.lemmas) & _ASPECTUAL and _ASPECT_TAIL.match(text, v.end):
            continue
        add(v.lemmas)
    return anchors


def _predicate_issues(src, out, alignment) -> list[dict]:
    """The source sentence's action has no counterpart in its aligned candidate
    sentence (v0.7.0.dev1, H07-006). Preserved when the verb's stem is still
    there in any form ("enviado" -> "envio", "foi enviado pela") or the same
    lemma is. Otherwise:

    * the candidate has only light verbs or none ("vai até", "fica para",
      "é em março"): ``predicate_missing`` (major: a person decides);
    * the candidate has another content verb ("enviado" -> "encaminhado",
      "assinou" -> "recebeu"): ``predicate_replaced`` (info). A synonym and a
      different event look the same to rules; the judge decides.

    Never critical, and never evidence of equivalence when absent."""
    issues = []
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        source_text = src.entries[i].sentence.text
        before = _event_anchors(source_text)
        if not before:
            continue
        # The aligned sentence and its neighbours: a rewrite may split or merge sentences.
        near = [out.entries[k].sentence.text for k in (j - 1, j, j + 1) if 0 <= k < len(out.entries)]
        near_words = {fold(w) for text in near for w in words(text)}
        after = _event_anchors(out.entries[j].sentence.text)
        after_lemmas = {lemma for text in near for lemmas in _event_anchors(text).values() for lemma in lemmas}
        events = _semantic_classes()["events"]
        near_classes = _verb_classes(" ".join(near), events)
        for stem_, lemmas in sorted(before.items()):
            if any(w.startswith(stem_) for w in near_words) or lemmas & after_lemmas:
                continue
            # v0.9 CP4: a verb of the same listed event class is the same action ("solicitou" -> "pediu").
            if {events.get(lemma) for lemma in lemmas} & near_classes:
                continue
            lemma = sorted(lemmas)[0]
            common = {"lemma": lemma, "source_sentence": source_text,
                      "candidate_sentence": out.entries[j].sentence.text, "analyzer": "voznativa.morph-rules@1"}
            if after:
                issues.append(_issue("predicate_replaced", "info",
                                     f"verb '{lemma}' became {sorted(l for ls in after.values() for l in ls)}: "
                                     "same action or another event? needs judgment",
                                     candidate_verbs=sorted(l for ls in after.values() for l in ls), **common))
            else:
                issues.append(_issue("predicate_missing", "major",
                                     f"the action '{lemma}' has no counterpart in the candidate sentence "
                                     "(only a light verb or none): an action or commitment may be lost",
                                     **common))
    return issues


@lru_cache(maxsize=1)
def _semantic_classes() -> dict:
    """voznativa/data/semantic_classes.json, indexed for lookup (v0.9 CP4)."""
    data = json.loads((Path(__file__).resolve().parent / "data" / "semantic_classes.json").read_text(encoding="utf-8"))
    words, phrases = {}, []
    for name, groups in data["qualifier_sets"].items():
        for g, members in enumerate(groups):
            for member in members:
                key = fold(member)
                if " " in key:
                    phrases.append((re.compile(rf"(?<!\w){re.escape(key)}(?!\w)"), (name, g)))
                else:
                    words[key] = (name, g)
    count, rates = len(data["qualifier_sets"]["frequency"]), []
    for word, units in data["rates"].items():
        if word == "_doc":
            continue
        hit = words.get(fold(word)) or ("frequency", count)
        count += word.startswith("_")
        # "ao dia 5", "ao mês de maio", "a cada dia mais" and "em segundo plano" are not rates; "por hora de voo" is
        counted = "por" if "dia" in units else "por|a cada"
        after = r"(?!\w)(?!\s(?:\d|mais\b|menos\b|que\b|seguinte|anterior|passad|inteir|tod[oa]\b))"
        said = "|".join(re.escape(u) for u in units)
        rate = rf"(?:{counted})\s(?:{said}){after}"
        if not word.startswith("_"):
            rate += rf"|(?:tod[oa]|tod[oa]s [oa]s|ao)\s(?:{said}){after}(?!\sde\s(?:\d|hoje|ontem|jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez))"
        phrases.append((re.compile(rf"(?<!\w)(?:{fold(rate)})"), hit))
        rates.append("|".join([rate, *(re.escape(w) for g in data["qualifier_sets"]["frequency"] if word in g for w in g)]))
    closed = {name: [re.compile(rf"(?<![\w-])(?:{member})(?!\w)") for member in members]
              for name, members in {**data["closed_values"], "rate": rates + data["closed_values"]["rate"]}.items() if name != "_doc"}
    events = {lemma: name for name, lemmas in data["event_classes"].items() for lemma in lemmas}
    governors = {lemma: name for name, lemmas in data["status_governors"].items() if not name.startswith("_")
                 for lemma in lemmas}
    forms = {fold(form): lemma for lemma, items in data["irregular_forms"].items() if not lemma.startswith("_")
             for form in items}
    return {"qualifier_words": words, "qualifier_phrases": phrases, "events": events, "governors": governors,
            "forms": forms,
            "closed": closed,
            "noun_readings": frozenset(fold(w) for w in data["noun_readings"]["words"])}


_NOUN_CUES = frozenset(fold(w) for w in "o a os as um uma uns umas no na nos nas do da dos das ao aos à às pelo pela "
                       "pelos pelas este esta esse essa aquele aquela seu sua meu minha nosso nossa num numa".split())


# v0.39: the bar of a rate, after a unit or a value ("R$ 30/mês", "80 km/h", "5 mg/kg/dia"); "e/ou" and "9/6" are not one
_BAR_RATE = re.compile(r"(?<=[\w²³%])\s?/\s?((?:h|hora|min|minuto|s|seg|segundo|dia|semana|m[eê]s|ano|kg|g|mg|ml|l|ha|hectare|tonelada|t|"
                       r"[kc]?m[²³23]?|habitante|pessoa)(?![\w-]))", re.I)
_BAR_SAID = r" por \1 "
# a month inside a date is already a value, compared there
_DATED_MONTH = re.compile(r"\d{1,2}[º°]?\s+de\s+[^\W\d_]+|[^\W\d_]+\s+de\s+\d{4}", re.I)


@lru_cache(maxsize=4096)
def _closed_values(text: str) -> dict[str, dict[int, tuple[int, str]]]:
    """The members of closed sets a passage names: ``{set: {member: (how many times, how it is written)}}`` (v0.39)."""
    low = " ".join(_BAR_RATE.sub(_BAR_SAID, text).lower().split())
    undated = _DATED_MONTH.sub(" ", low)
    found = {}
    for name, members in _semantic_classes()["closed"].items():
        hits = {}
        for g, pattern in enumerate(members):
            said = pattern.findall(undated if name == "month" else low)
            if said:
                hits[g] = (len(said), said[0])
        if hits:
            found[name] = hits
    return found


def _closed_value_issues(s_text: str, o_text: str, original: str, candidate: str) -> list[dict]:
    """``closed_value_changed`` (v0.39 C3): a month, a season, an ordinal, a rate... gave its place to another one of its set.
    "em agosto" -> "em maio" and "R$ 30 por mês" -> "por ano" passed in silence. The sentence names a member that the text as a
    whole now names fewer times, and its counterpart one that the text names more times: two members that were both there
    ("a Primeira e a Segunda Guerra") hide nothing, and a loss or an addition alone is not a swap."""
    said, says = _closed_values(s_text), _closed_values(o_text)
    issues = []
    for name in sorted(said.keys() & says.keys()):
        before, after = _closed_values(original).get(name, {}), _closed_values(candidate).get(name, {})   # none: "maio de / 1860" cut in two
        gone = [word for g, (_, word) in said[name].items() if after.get(g, (0,))[0] < before.get(g, (0,))[0]]
        new = [word for g, (_, word) in says[name].items() if after.get(g, (0,))[0] > before.get(g, (0,))[0]]
        if gone and new:
            issues.append(_issue("closed_value_changed", "major",
                                 f"'{gone[0]}' gave its place to '{new[0]}', another value of the same kind ({name})",
                                 value_set=name, source_value=gone[0], candidate_value=new[0], source_sentence=s_text,
                                 candidate_sentence=o_text))
    return issues


def _qualifiers(text: str) -> set[tuple[str, int]]:
    """(set, group) of the operational qualifiers in a sentence; a word that is
    also a noun is skipped after a determiner, a preposition or a number."""
    table = _semantic_classes()
    tokens = [fold(t) for t in re.findall(r"[^\W_]+(?:-[^\W_]+)*", _BAR_RATE.sub(_BAR_SAID, text))]
    found = set()
    for k, token in enumerate(tokens):
        hit = table["qualifier_words"].get(token)
        if hit is None:
            continue
        if token in table["noun_readings"] and k and (tokens[k - 1] in _NOUN_CUES or tokens[k - 1].isdigit()):
            continue
        found.add(hit)
    folded = " ".join(tokens)
    for pattern, hit in table["qualifier_phrases"]:
        if pattern.search(folded):
            found.add(hit)
    return found


def _verb_classes(text: str, table: dict) -> set[str]:
    """Classes of the verbs in ``table`` that a sentence uses in any form
    (``voznativa.morph`` analyses; a word whose analyses name no listed lemma
    adds nothing)."""
    from .morph import analyse_word
    forms = _semantic_classes()["forms"]
    out = set()
    for token in re.findall(r"[^\W\d_]{2,}", text):
        irregular = forms.get(fold(token))
        if irregular and table.get(irregular):
            out.add(table[irregular])
        if len(token) < 3:
            continue
        for analysis in analyse_word(token.lower()):
            name = table.get(analysis.get("lemma"))
            if name:
                out.add(name)
    return out


def _class_issues(src, out, alignment) -> list[dict]:
    """Meaning changes with every value intact (v0.9 CP4, V09-GAP-01/02/03):

    * ``qualifier_dropped`` / ``qualifier_changed`` / ``qualifier_added``: an
      operational qualifier with a contrast (automático/manual,
      obrigatório/opcional, parcial/total, estimado/confirmado, real/simulado,
      presencial/online, a frequency...) disappears, flips or appears.
      Ornamental adjectives ("rápido", "excelente") are not listed and never
      count;
    * ``event_changed``: the source verb's event class is gone and the
      candidate brings a different class ("assinou" -> "recebeu", "aprovou" ->
      "analisou"); a synonym in the same class is not a change, and a verb
      outside the classes abstains (``predicate_replaced`` stays info);
    * ``closed_value_changed`` (v0.39): see ``_closed_value_issues``;
    * ``fact_status_changed``: the candidate adds a verb that turns the event
      into an intention, attempt, request or proposal ("concluiu" ->
      "pretende concluir", "pagou" -> "solicitou o pagamento").

    All major: a person decides; none is critical and none proves anything
    when absent. Sentences next to the aligned one count, so a split or merged
    sentence is not a loss."""
    table = _semantic_classes()
    issues = []
    same_shape = len(src.entries) == len(out.entries)
    for i, j, sim in alignment:
        # A pair below the alignment threshold is still compared when both texts have the same
        # number of sentences and it sits at the same position: a sentence with most words
        # replaced is where a meaning change hides ("presencial na sede" -> "online pela plataforma").
        if j is None or (sim < ALIGN_MIN_SIMILARITY and not (same_shape and i == j and sim >= 0.25)):
            continue
        s_text = src.entries[i].sentence.text
        o_text = out.entries[j].sentence.text
        s_near = " ".join(src.entries[k].sentence.text for k in (i - 1, i, i + 1) if 0 <= k < len(src.entries))
        o_near = " ".join(out.entries[k].sentence.text for k in (j - 1, j, j + 1) if 0 <= k < len(out.entries))
        common = {"source_sentence": s_text, "candidate_sentence": o_text}

        # v0.107: sentence by sentence; joined, "por semana. 3 As feiras" was no longer "por semana"
        q_src, q_out = _qualifiers(s_text), _qualifiers(o_text)
        q_out_near, q_src_near = (set().union(*(_qualifiers(entries[k].sentence.text) for k in (at - 1, at, at + 1) if 0 <= k < len(entries)))
                                  for entries, at in ((out.entries, j), (src.entries, i)))
        sets_out_near = {name for name, _ in q_out_near}
        for name, group in sorted(q_src):
            if (name, group) in q_out_near:
                continue
            others = sorted(g for n, g in q_out if n == name and g != group)
            if others:
                issues.append(_issue("qualifier_changed", "major",
                                     f"the qualifier of kind '{name}' changed to its contrast in the candidate",
                                     qualifier_set=name, **common))
            elif name not in sets_out_near:
                issues.append(_issue("qualifier_dropped", "major",
                                     f"a qualifier of kind '{name}' is gone (an operational or factual property, "
                                     "not an ornament): the statement may now say more or less", qualifier_set=name,
                                     **common))
        for name in sorted({n for n, _ in q_out} - {n for n, _ in q_src_near}):
            issues.append(_issue("qualifier_added", "major",
                                 f"the candidate adds a qualifier of kind '{name}' the original does not have",
                                 qualifier_set=name, **common))

        issues += _closed_value_issues(s_text, o_text, src.text, out.text)

        e_src, e_out_near = _verb_classes(s_text, table["events"]), _verb_classes(o_near, table["events"])
        e_new = _verb_classes(o_text, table["events"]) - _verb_classes(s_near, table["events"])
        missing = e_src - e_out_near
        if missing and e_new:
            issues.append(_issue("event_changed", "major",
                                 f"the event class {sorted(missing)} became {sorted(e_new)} with the values intact: "
                                 "another action, not a paraphrase?", source_classes=sorted(missing),
                                 candidate_classes=sorted(e_new), **common))
        g_added = _verb_classes(o_text, table["governors"]) - _verb_classes(s_near, table["governors"])
        if g_added:
            issues.append(_issue("fact_status_changed", "major",
                                 f"the candidate adds {sorted(g_added)}: what happened may now be only wanted, "
                                 "attempted, asked for or proposed", governors=sorted(g_added), **common))
    return issues


def _same_word(a: str, b: str) -> bool:
    """Same head word, allowing an inflection ("fornecedor"/"fornecedores")."""
    if a == b:
        return True
    shorter, longer = sorted((a, b), key=len)
    return len(shorter) >= 5 and longer.startswith(shorter[:-1]) and len(longer) - len(shorter) <= 2


def _event_issues(src, out, alignment) -> list[dict]:
    """Who received what, and whether the event turned into its converse
    (v0.8 CP6, V08-GAP-04), from ``voznativa.events`` frames:

    * ``recipient_dropped`` / ``recipient_changed`` (major): a transfer verb's
      recipient ("ao cliente", "para a diretoria") is nowhere in the aligned
      candidate sentence or its neighbours (moving it, or a passive that keeps
      it, is fine);
    * ``agent_recipient_swapped`` (major): the same transfer with giver and
      receiver exchanged;
    * ``event_converted`` (major): the verb became its converse (comprou ->
      vendeu, enviou -> recebeu) with the same subject; a converse with the
      roles swapped ("A comprou de B" -> "B vendeu para A") is not flagged.

    Major, never critical: frames come from rules and abstain on anything
    unclear; a person or a judge decides. Absence of these issues proves
    nothing."""
    from .events import converse, frames
    issues = []
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        source = src.entries[i].sentence.text
        near = [out.entries[k].sentence.text for k in (j - 1, j, j + 1) if 0 <= k < len(out.entries)]
        near_words = {fold(w) for text in near for w in words(text)}
        out_frames = [f for text in near for f in frames(text)]
        for f in frames(source):
            loc = {"source_sentence": source, "candidate_sentence": out.entries[j].sentence.text}
            same_verb = [g for g in out_frames if g.stem == f.stem]
            if f.recipient and f.agent and any(g.agent and g.recipient and _same_word(g.agent, f.recipient)
                                               and _same_word(g.recipient, f.agent) for g in same_verb):
                issues.append(_issue("agent_recipient_swapped", "major",
                                     f"'{f.agent}' gave and '{f.recipient}' received '{f.verb}'; the candidate "
                                     "swaps giver and receiver", verb=f.verb, location=loc))
                continue
            if f.recipient and not any(_same_word(f.recipient, w) for w in near_words):
                other = next((g.recipient for g in same_verb if g.recipient), None)
                code, why = (("recipient_changed", f"now '{other}'") if other else
                             ("recipient_dropped", "it is no longer said who receives it"))
                issues.append(_issue(code, "major", f"recipient '{f.recipient}' of '{f.verb}' is gone: {why}",
                                     verb=f.verb, recipient=f.recipient, location=loc))
            if f.agent and not any(w.startswith(f.stem) for w in near_words):
                for g in out_frames:
                    if g.agent and not g.passive and converse(f.stem, g.stem) and _same_word(g.agent, f.agent):
                        issues.append(_issue("event_converted", "major",
                                             f"'{f.verb}' became its converse '{g.verb}' with the same subject "
                                             f"'{f.agent}': the direction of the event changed", verb=f.verb,
                                             candidate_verb=g.verb, location=loc))
                        break
    return issues


def _order_issues(src, out, alignment) -> list[dict]:
    """A sentence that leans on the previous one ("Por isso...", "Ele...")
    now sits elsewhere: its antecedent changed (v0.7.0 CP9)."""
    from .longform import _BACK_OPENINGS
    image = {i: j for i, j, sim in alignment if j is not None and sim >= ALIGN_MIN_SIMILARITY}
    issues = []
    for i, j in sorted(image.items()):
        if i == 0 or (i - 1) not in image:
            continue
        opening = fold(src.entries[i].sentence.text.strip().lstrip("—–-\"“'«( \t"))[:60]
        if not _BACK_OPENINGS.match(opening):
            continue
        antecedent = image[i - 1]
        between = [k for k, v in image.items() if k not in (i, i - 1) and antecedent < v < j]
        if antecedent >= j or between:
            issues.append(_issue("dependent_sentence_moved", "major",
                                 "a sentence that refers back to the previous one no longer follows it: "
                                 "what it refers to may have changed",
                                 sentence=src.entries[i].sentence.text))
    return issues


def _cause_effect(entry) -> tuple[set, set] | None:
    causal = [m for m in entry.markers if m.label == "causality.causal"]
    if len(causal) != 1:  # zero or several connectors: direction is ambiguous
        return None
    m = causal[0]
    before = set(content_stems(entry.sentence.text[:m.start]))
    after = set(content_stems(entry.sentence.text[m.end:]))
    return (after, before) if signals.causal_orientation(m.phrase) == "backward" else (before, after)


def _causal_relations(led) -> list[tuple[set, set, str]]:
    """(cause stems, effect stems, sentence) for every causal link the text
    states: inside one sentence ("X porque Y") and across adjacent sentences
    when a forward connector opens the second one ("X. Por isso, Y.")."""
    relations = []
    for k, entry in enumerate(led.entries):
        causal = [m for m in entry.markers if m.label == "causality.causal"]
        opener = causal[0] if causal and not entry.sentence.text[:causal[0].start].strip(" \"'(") else None
        if opener and k > 0 and len(causal) == 1 and signals.causal_orientation(opener.phrase) == "forward" \
                and led.entries[k - 1].sentence.paragraph == entry.sentence.paragraph:
            relations.append((set(led.entries[k - 1].stems), set(content_stems(entry.sentence.text[opener.end:])),
                              led.entries[k - 1].sentence.text + " " + entry.sentence.text))
            continue
        pair = _cause_effect(entry)
        if pair and pair[0] and pair[1]:
            relations.append((pair[0], pair[1], entry.sentence.text))
    return relations


def _causal_direction_issues(src, out, alignment=None) -> list[dict]:
    """A stated cause and effect that traded places, inside a sentence
    ("a falha causou a queda" -> "a queda causou a falha") or across
    sentences ("X. Por isso, Y." -> "Y. Por isso, X.")."""
    issues = []
    candidates = _causal_relations(out)
    for o_cause, o_effect, o_text in _causal_relations(src):
        best = max(candidates, key=lambda r: _jaccard(o_cause | o_effect, r[0] | r[1]), default=None)
        if not best or _jaccard(o_cause | o_effect, best[0] | best[1]) < 0.4:
            continue
        c_cause, c_effect, c_text = best
        crossed = _jaccard(c_cause, o_effect), _jaccard(c_effect, o_cause)
        kept = _jaccard(c_cause, o_cause), _jaccard(c_effect, o_effect)
        if min(crossed) >= 0.3 and crossed[0] > kept[0] and crossed[1] > kept[1]:
            issues.append(_issue("causal_direction_reversed", "critical", "cause and effect traded places",
                                 location={"source_sentence": o_text, "candidate_sentence": c_text}))
    return issues


def _polarity_issues(src, out, alignment) -> list[dict]:
    """A polarity class replaced by its antonym in an aligned sentence
    ("aumentou" -> "diminuiu", "aprovado" -> "recusado")."""
    issues = []
    raw = signals.lexicon().get("comparison", {}).get("implicit_negation", {})
    complementary = {frozenset(pair) for pair in raw.get("complementary", [])}
    for i, j, sim in alignment:
        if j is None or sim < ALIGN_MIN_SIMILARITY:
            continue
        before, after = src.entries[i].signal_counts(), out.entries[j].signal_counts()
        for x, y in signals.polarity_antonyms():
            lx, ly = f"polarity.{x}", f"polarity.{y}"
            for lost, gained in ((lx, ly), (ly, lx)):
                if after.get(lost, 0) < before.get(lost, 0) and after.get(gained, 0) > before.get(gained, 0):
                    extra, severity = {}, "critical"
                    # A-11: "proibiu" -> "não permitiu" (or back) denies the other pole of a complementary
                    # pair, which says the same; the alert stays for the judge, as major
                    if frozenset((x, y)) in complementary and (
                            _negated_pole(out.entries[j], gained) > _negated_pole(src.entries[i], gained)
                            or _negated_pole(src.entries[i], lost) > _negated_pole(out.entries[j], lost)):
                        extra, severity = {"rewording": {"kind": "antonym_with_negation"}}, "major"
                    issues.append(_issue("polarity_flipped", severity,
                                         f"{lost} replaced by its antonym {gained}",
                                         location={"source_sentence": src.entries[i].sentence.text,
                                                   "candidate_sentence": out.entries[j].sentence.text}, **extra))
    return issues


_SAYS_IT_TURNED = {"polarity_flipped", "claim_denied", "denial_dropped", "comparison_reversed"}


def _opposite_issues(src, out, alignment, issues) -> list[dict]:
    """v0.73: a word in the place of its opposite, outside the quotations of the candidate and where nothing said so yet. What the pair of
    the sentence does not show is looked for in the sentences of the source that share most of its words, quotations included."""
    said = {(i.get("location") or {}).get("candidate_sentence") for i in issues if i["code"] in _SAYS_IT_TURNED}
    paired = {j: i for i, j, sim in alignment if j is not None and sim >= ALIGN_MIN_SIMILARITY}
    texts = [e.sentence.text for e in src.entries]
    source, written, stems, found = opposites.Source("\n".join(texts)), set(texts), None, []
    for j, entry in enumerate(out.entries):
        text, prose = entry.sentence.text, ledger_mod.prose(entry)
        if text in said or text in written or not entry.stems or not source.may_be_turned(prose):
            continue
        stems = stems or [set(content_stems(t)) for t in texts]
        mine = set(content_stems(prose))
        near = sorted((i for i, those in enumerate(stems) if len(mine & those) >= 2), key=lambda i: -len(mine & stems[i]))[:3]
        for i, loose in ([(paired[j], False)] if j in paired else []) + [(i, True) for i in near]:
            pairs = [p for p in opposites.turned(texts[i], prose, loose) if not source.has_it_there(p[1], prose)]
            found += [_issue("opposite_word", "major", f"'{before}' gave place to its opposite '{after}'", before=before, after=after,
                             location={"source_sentence": texts[i], "candidate_sentence": text}) for before, after in pairs]
            if pairs:
                break
    return found


def _allegation_issues(src, out, alignment) -> list[dict]:
    """v0.82: a person the original only accuses is called guilty, condemned or a criminal."""
    texts = [e.sentence.text for e in src.entries]
    source = allegations.Source(texts)
    if not source.open:
        return []
    paired: dict[int, set[int]] = {}
    for i, j, _ in alignment:
        if j is not None:
            paired.setdefault(j, set()).add(i)
    written, stems, found = set(texts), [set(content_stems(t)) for t in texts], []
    for j, entry in enumerate(out.entries):
        text = entry.sentence.text
        if text in written:
            continue
        mine = set(content_stems(text))
        near = paired.get(j, set()) | {i for i, those in enumerate(stems) if len(mine & those) >= 2}
        if said := source.called_guilty(text, near):
            severity, i, before, after = said
            found.append(_issue("accusation_settled", severity, f"'{before}' of the original became '{after}'", before=before, after=after,
                                location={"source_sentence": texts[i], "candidate_sentence": text}))
    return found


def _negated_pole(entry, label: str) -> int:
    """Markers of a polarity label with a negation head at most three words before them ("não permitiu")."""
    text = entry.sentence.text
    heads = [m.end for m in entry.markers if m.category == "negation" and fold(m.phrase) in _NEG_HEADS]
    return sum(1 for m in entry.markers if m.label == label
               and any(h <= m.start and len(words(text[h:m.start])) <= 3 for h in heads))


PREPOSED_SOURCE = {"segundo", "de acordo com", "conforme"}


def _attributions(led, entity_texts: list[str]) -> dict[str, set]:
    """Map each source entity to the content it introduces, clause by clause:
    'A Ana disse que X' (source before the verb), 'Segundo o IBGE, X' and
    'X, segundo o IBGE' (preposed/postposed source)."""
    table: dict[str, set] = {}
    keys = [(name, _letters_key(name)) for name in entity_texts]
    preposed = {fold(p) for p in PREPOSED_SOURCE}
    for entry in led.entries:
        text = entry.sentence.text
        bounds = [0] + [m.end() for m in re.finditer(r";", text)] + [len(text) + 1]
        for k in range(len(bounds) - 1):
            lo, hi = bounds[k], bounds[k + 1] - 1
            clause = text[lo:hi]
            marks = [m for m in entry.markers if m.category == "attribution" and lo <= m.start < hi]
            if len(marks) != 1:
                continue
            m = marks[0]
            m_start, m_end = m.start - lo, m.end - lo
            found, letters = [], _letters_key(clause)
            for name, key in keys:
                if key not in letters and _NO_KEY not in clause + name:
                    continue                    # a book has hundreds of names, and a clause one or two
                for hit in re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", clause, re.IGNORECASE):
                    found.append((hit.start(), hit.end(), name))
            if fold(m.phrase) in preposed:
                after = [f for f in found if f[0] >= m_end]
                if not after:
                    continue
                start, end, name = min(after)
                claim = clause[end:] if m_start <= 2 else clause[:m_start]
            else:
                before = [f for f in found if f[1] <= m_start]
                if not before:
                    continue
                start, end, name = max(before)
                claim = clause[m_end:]
            table.setdefault(name.casefold(), set()).update(content_stems(claim))
    return table


def _attribution_issues(src, out) -> list[dict]:
    """Two sources that traded the claims they are credited with."""
    names = sorted({s.text for s in src.spans if s.type == "entity"})
    if len(names) < 2:
        return []
    a_src, a_out = _attributions(src, names), _attributions(out, names)
    issues, seen = [], set()
    for a in a_src:
        for b in a_src:
            if a >= b or a not in a_out or b not in a_out:
                continue
            crossed = _jaccard(a_out[a], a_src[b]), _jaccard(a_out[b], a_src[a])
            kept = _jaccard(a_out[a], a_src[a]), _jaccard(a_out[b], a_src[b])
            if min(crossed) >= 0.3 and crossed[0] > kept[0] and crossed[1] > kept[1] and (a, b) not in seen:
                seen.add((a, b))
                issues.append(_issue("attribution_swapped", "critical",
                                     f"claims attributed to '{a}' and '{b}' were exchanged", text=a, swapped_with=b))
    return issues


def _marker_examples(led, label) -> list[str]:
    return [m.phrase for e in led.entries for m in e.markers
            if m.label == label or m.category == label][:3]


LOCAL_MIN_STEMS = 5            # v0.10.5: sentences this rich in content are checked locally too
LOCAL_MIN_CONTAINMENT = 0.4    # share of its content words one candidate sentence (or two adjacent) must carry


def _local_containment(stems: set, out, index: dict) -> float:
    """Largest share of ``stems`` carried by one candidate sentence or two adjacent ones."""
    counts: dict[int, int] = {}
    for stem in stems:
        for j in index.get(stem, ()):
            counts[j] = counts.get(j, 0) + 1
    best = 0.0
    # integral round: ties broken by position. They followed the iteration order of a set of strings, which
    # changes with PYTHONHASHSEED, so sentence_not_carried came and went between runs of the same input
    for j in sorted(counts, key=lambda j: (-counts[j], j))[:3]:
        for k in (j - 1, j, j + 1):
            window = set(out.entries[j].stems)
            if 0 <= k < len(out.entries) and k != j:
                window |= set(out.entries[k].stems)
            best = max(best, len(stems & window) / len(stems))
    return best


def _norm_sentence(text: str) -> str:
    return " ".join(text.lower().split())


ALIGN_MIN_SIMILARITY = 0.5     # v0.14: stems shared (Jaccard) for an edited sentence to count as the same unit
MERGED_MIN_CONTAINMENT = 0.7   # share of a unit's stems a neighbouring candidate sentence carries when merged
MAX_DROPPED_RUN = 3            # with rewritten neighbours, longer gaps are a rewrite the coverage checks speak for


def _similarity(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _aligned_drops(src, out) -> dict[int, bool]:
    """v0.14 (A2; I-15 ``ft-0235``): source units with no counterpart in the candidate, found by aligning the
    two texts in order rather than by looking for their words anywhere. A dropped repetition of an earlier line
    used to pass: its text and its words were still in the other copy. A unit counts as dropped when it, or a
    run of at most ``MAX_DROPPED_RUN`` units, is unmatched while the matched units around it are adjacent in the
    candidate (or the run reaches an end of the text: truncation). A unit moved elsewhere, or merged into a
    neighbouring candidate sentence, is not dropped. The value says whether the neighbours were kept word for word:
    the only evidence that counts for a sentence too short to be found by its words (V011-GAP-27).

    v0.24 F1 (R9 ``s10-0023``): with that evidence the length of the run does not matter (a caption of five short items
    went away unseen), nor whether it is at the start or the end of the text, where there is one neighbour only."""
    from difflib import SequenceMatcher
    a = [_flat(e.sentence.text) for e in src.entries]
    b = [_flat(e.sentence.text) for e in out.entries]
    sa, sb = [set(e.stems) for e in src.entries], [set(e.stems) for e in out.entries]
    matched: dict[int, int] = {}
    for tag, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            matched.update({i1 + k: j1 + k for k in range(i2 - i1)})
        elif tag == "replace":   # edited units: an in-order, one-to-one match by shared stems
            j = j1
            for i in range(i1, i2):
                best = max(range(j, j2), key=lambda c: _similarity(sa[i], sb[c]), default=None)
                if best is not None and _similarity(sa[i], sb[best]) >= ALIGN_MIN_SIMILARITY:
                    matched[i] = best
                    j = best + 1
    used = set(matched.values())
    free = [j for j in range(len(b)) if j not in used]
    drops: dict[int, bool] = {}
    i = 0
    while i < len(a):
        if i in matched:
            i += 1
            continue
        k = i
        while k + 1 < len(a) and k + 1 not in matched:
            k += 1
        before = matched[i - 1] if i > 0 else -1
        after = matched[k + 1] if k + 1 < len(a) else len(b)
        exact = (i == 0 or a[i - 1] == b[before]) and (k + 1 == len(a) or a[k + 1] == b[after])
        if (k - i + 1 <= MAX_DROPPED_RUN or exact) and after == before + 1 and (i > 0 or k + 1 < len(a)):
            for u in range(i, k + 1):
                if len(a[u].split()) < 3:
                    continue
                if any(a[u] == b[j] or _similarity(sa[u], sb[j]) >= ALIGN_MIN_SIMILARITY for j in free):
                    continue     # moved
                # merged into a neighbour: only a neighbour the candidate rewrote can have absorbed it; one kept
                # word for word did not (R9 news-0060: "no segundo e terceiro blocos..." deleted next to "no
                # primeiro bloco...", same words, nothing merged)
                rewritten = {after if k + 1 < len(a) and a[k + 1] != b[after] else None,
                             before if i > 0 and a[i - 1] != b[before] else None} - {None}
                if sa[u] and any(len(sa[u] & sb[j]) / len(sa[u]) >= MERGED_MIN_CONTAINMENT for j in rewritten):
                    continue
                drops[u] = exact
        i = k + 1
    return drops


_INNER_SPLIT = re.compile(r"(?<=[.!?…])\s+")
_DIALOGUE_DASH = re.compile(r"(?:(?<=\s)|^)[-–—]+(?=\s|$)")


def _flat(text: str) -> str:
    """Lower-cased text with whitespace collapsed and standalone dialogue dashes removed."""
    return _norm_sentence(_DIALOGUE_DASH.sub(" ", text))


def _dropped_inside_units(src, candidate_flat: str) -> list[str]:
    """v0.11 (V011-GAP-27): the structural evidence of ``_aligned_drops`` at the level of the sentences
    inside the ledger units (a dialogue turn is one unit, so a sentence removed inside it, or at its edge, was
    invisible): a sentence of 3+ words is gone while the sentences before and after it now stand together word for
    word in the candidate. A paraphrase or a punctuation edit keeps the sentence between them, so it is not
    reported."""
    raw = [p for e in src.entries for p in _INNER_SPLIT.split(e.sentence.text.strip()) if _flat(p)]
    parts = [_flat(p) for p in raw]
    whole = {_flat(e.sentence.text) for e in src.entries}
    dropped = []
    for k in range(1, len(parts) - 1):
        if parts[k] in whole or len(parts[k].split()) < 3 or parts[k] in candidate_flat:
            continue                          # whole units are the job of _aligned_drops
        if parts[k - 1] + " " + parts[k + 1] in candidate_flat:
            dropped.append(raw[k])
    return dropped


def _coverage_issues(src, out) -> list[dict]:
    issues = []
    for part in _dropped_inside_units(src, _flat(" ".join(e.sentence.text for e in out.entries))):
        issues.append(_issue("sentence_dropped", "major",
                             "the sentences before and after it are kept word for word and now stand together: "
                             "this sentence was removed", sentence=part))
    out_stems, src_stems = out.stems() | _stems_put_together(src.text, out.text), src.stems()
    index: dict[str, list[int]] = {}
    for j, entry in enumerate(out.entries):
        for stem in set(entry.stems):
            index.setdefault(stem, []).append(j)
    drops = _aligned_drops(src, out)
    for n, entry in enumerate(src.entries):
        stems = set(entry.stems)
        if len(stems) < MIN_STEMS_FOR_COVERAGE:
            # v0.11 (V011-GAP-27): the structural check rests on the neighbours, not on content words, so a
            # short sentence ("Leia com calma.") removed between two kept sentences is still seen; between neighbours
            # the candidate paraphrased, a short sentence's absence is not evidence of a drop
            if drops.get(n):
                issues.append(_issue("sentence_dropped", "major",
                                     "the text around it is kept word for word and now stands together: this "
                                     "sentence was removed", sentence=entry.sentence.text))
            continue
        coverage = len(stems & out_stems) / len(stems)
        if coverage < OMISSION_MAX_COVERAGE:
            issues.append(_issue("possible_omission", "major",
                                 "most content words of a source sentence are absent",
                                 sentence=entry.sentence.text, coverage=round(coverage, 3)))
        elif n in drops:
            issues.append(_issue("sentence_dropped", "major",
                                 "the sentences before and after it are kept word for word and are now adjacent: "
                                 "this sentence was removed", sentence=entry.sentence.text))
        elif len(stems) >= LOCAL_MIN_STEMS and _local_containment(stems, out, index) < LOCAL_MIN_CONTAINMENT:
            # v0.10.5 (V105-GAP-06, fire trial): a whole sentence deleted from a real text passed when its
            # words occurred elsewhere in the document (the global check above found them all).
            issues.append(_issue("sentence_not_carried", "major",
                                 "no candidate sentence (or two adjacent ones) carries most of the content words "
                                 "of this source sentence; it may have been dropped",
                                 sentence=entry.sentence.text, coverage=round(coverage, 3)))
    for entry in out.entries:
        stems = set(entry.stems)
        new = stems - src_stems
        if not stems:
            continue
        novelty = len(new) / len(stems)
        if (len(stems) > MIN_STEMS_FOR_COVERAGE and novelty >= ADDITION_MIN_NOVELTY) \
                or len(new) >= INLINE_ADDITION_MIN_NEW_STEMS:
            issues.append(_issue("possible_addition", "major",
                                 "candidate sentence introduces content words absent from the source; "
                                 "check for added claims",
                                 sentence=entry.sentence.text, novelty=round(novelty, 3),
                                 new_words=sorted(new)))
            continue
        if len(stems) >= 2 and not stems & src_stems:
            # v0.7.0 CP9: a short sentence made only of new content ("Ele assinou o termo.")
            # stayed under both thresholds above.
            issues.append(_issue("possible_addition", "major",
                                 "candidate sentence has no content word of the source; check for an added claim",
                                 sentence=entry.sentence.text, novelty=1.0, new_words=sorted(new)))
            continue
        clause = _novel_clause(entry, src_stems)
        if clause:
            issues.append(_issue("possible_addition", "major",
                                 "a clause of the candidate is mostly new content; check for an inserted claim",
                                 sentence=entry.sentence.text, clause=clause[0], new_words=clause[1]))
    return issues


_CLAUSE_SPLIT = re.compile(r"[,;:()\[\]]|\s[—–-]\s")


def _omitted_clause_issues(src, out, alignment, found: list[dict]) -> list[dict]:
    """A clause of a source sentence whose content words are absent from its
    aligned candidate sentence and both neighbours (v0.8.1 DF-04): the mirror
    of ``_novel_clause``. ``_coverage_issues`` measures a whole sentence
    against the stems of the whole candidate, so a dropped clause whose words
    occur anywhere else, or that leaves most of its sentence, was invisible
    (", gerando planilhas auditáveis dos lotes" deleted: no_deterministic_issues).
    Same thresholds as for an inserted clause; major, a person decides.
    A clause that is wholly an editorial formula of the pattern catalogue
    ("No cenário atual", "vale ressaltar") is what the planner asks to cut,
    not a claim (holdout h4-ac-003)."""
    from .patterns import catalog
    formulas = [p["compiled"] for p in catalog() if p.get("compiled") is not None]

    def is_formula(piece: str) -> bool:
        piece = " ".join(piece.split())   # the catalogue's regexes spell spaces (test_metamorphic: tabs)
        size = len(piece)
        # The connective patterns end in a comma ("dessa forma\s*,"), which the clause
        # split removed: match the clause with its comma back (real dogfood replay).
        return any(len(m.group(0).rstrip(", ").strip()) >= 0.8 * size
                   for rx in formulas for m in rx.finditer(piece + ","))

    already = {i.get("sentence") for i in found if i["code"] == "possible_omission"}
    joined = _stems_put_together(src.text, out.text)
    issues = []
    for i, j, _sim in alignment:
        if j is None:
            continue
        entry = src.entries[i]
        if entry.sentence.text in already:
            continue
        pieces = [p for p in _CLAUSE_SPLIT.split(entry.content) if p.strip()]
        if len(pieces) < 2:
            continue
        near = joined.union(*(set(out.entries[k].stems) for k in (j - 1, j, j + 1) if 0 <= k < len(out.entries)))
        for piece in pieces:
            stems = set(content_stems(piece))
            lost = stems - near
            if len(lost) >= CLAUSE_MIN_NEW_STEMS and len(lost) / len(stems) >= CLAUSE_MIN_NOVELTY \
                    and not is_formula(piece):
                issues.append(_issue("possible_omission", "major",
                                     "a clause of the source sentence is absent from its candidate sentence; "
                                     "check for a dropped claim",
                                     sentence=entry.sentence.text, clause=piece.strip(), lost_words=sorted(lost),
                                     candidate_sentence=out.entries[j].sentence.text))
                break
    return issues


def _novel_clause(entry, src_stems: set) -> tuple[str, list[str]] | None:
    """An inserted clause ("..., onde liderei a migração, ...") can hide inside
    a sentence whose overall novelty is low. Look at each clause: at least
    CLAUSE_MIN_NEW_STEMS new content stems making up most of the clause."""
    pieces = [p for p in _CLAUSE_SPLIT.split(entry.content) if p.strip()]
    if len(pieces) < 2:  # a single clause is the whole sentence, already checked above
        return None
    for piece in pieces:
        stems = set(content_stems(piece))
        new = stems - src_stems
        if len(new) >= CLAUSE_MIN_NEW_STEMS and len(new) / len(stems) >= CLAUSE_MIN_NOVELTY:
            return piece.strip(), sorted(new)
    return None


def _structure_issues(src, out) -> list[dict]:
    """Markdown structure: list items, headings and code blocks are part of a
    document's contract (navigation, steps); paragraph merges are routine."""
    def counts(led):
        kinds = Counter(e.sentence.kind for e in led.entries)
        return {"list_item": kinds["list_item"], "heading": kinds["heading"], "code": kinds["code"],
                "paragraph": len({e.sentence.paragraph for e in led.entries if e.sentence.kind == "prose"})}
    before, after = counts(src), counts(out)
    issues = []
    for kind in ("list_item", "heading", "code"):
        if before[kind] != after[kind]:
            issues.append(_issue("structure_changed", "major", f"{kind} count {before[kind]} -> {after[kind]}",
                                 element=kind, before=before[kind], after=after[kind]))
    if before["paragraph"] != after["paragraph"]:
        issues.append(_issue("paragraphs_changed", "info",
                             f"paragraph count {before['paragraph']} -> {after['paragraph']}"))
    return issues


def _length_issues(original: str, candidate: str) -> list[dict]:
    a, b = len(original.split()), len(candidate.split())
    if a < 8:
        return []
    ratio = b / a
    low, high = LENGTH_RATIO_BOUNDS
    if ratio < low or ratio > high:
        return [_issue("length_ratio", "major", f"length ratio {ratio:.2f} outside {low}-{high}",
                       ratio=round(ratio, 3))]
    return []


# --- Judgments -----------------------------------------------------------------

JUDGE_KINDS = {"llm", "human"}
JUDGE_VERDICTS = {"equivalent", "not_equivalent", "uncertain"}


ALERT_LABELS = ("acceptable", "contextual", "violation")


def alert_evidence(issue: dict) -> str:
    """The evidence a gate alert carries, as text a judge or a person can check: the sentences it
    points to (``location``, ``where``, ``sentence``...), the clause, the words, the values."""
    loc = issue.get("location") or {}
    parts = []
    for label, value in (("original", loc.get("source_sentence") or issue.get("source_sentence")),
                         ("candidata", loc.get("candidate_sentence") or issue.get("candidate_sentence"))):
        if value:
            parts.append(f'{label}: "{value[:300]}"')
    if issue.get("sentence"):
        parts.append(f'frase: "{issue["sentence"][:300]}"')
    where = issue.get("where") or {}
    for sentence in where.get("sentences", []):
        side = "original" if where.get("side") == "source" else "candidata"
        parts.append(f'marcador no {side}: "{sentence[:300]}"')
    for key in ("clause", "text", "removed_from", "added_to"):
        if isinstance(issue.get(key), str):
            parts.append(f'{key}: "{issue[key][:200]}"')
    for key in ("new_words", "lost_words", "examples"):
        if issue.get(key):
            parts.append(f'{key}: {", ".join(str(v) for v in issue[key][:12])}')
    question = _rewording_question(issue)
    if question:
        parts.append(question)
    return " | ".join(parts)


# v0.11 audit (contrast probes): a rewording class lowers an alert to a question; the question must say
# what to check. "dispensou" -> "não demitiu" matched implicit_made_explicit (a negative predicate and a
# new "não") and is a reversal: the class is a hypothesis, the judge decides whether it holds.
_REWORDING_QUESTIONS = {
    "implicit_made_explicit": "o predicado negado na candidata diz o mesmo que o predicado implicitamente "
                              "negativo do original ({items})? Se diz outra coisa ou o contrário, é violation",
    "explicit_made_implicit": "o predicado implicitamente negativo da candidata ({items}) diz o mesmo que a "
                              "negação do original? Se não, é violation",
    "double_negation_resolved": "a dupla negação resolvida ({items}) mantém o sentido, ou 'não proibir' virou "
                                "'permitir' expressamente?",
    "exceptive_restrictive": "a exceptiva e o restritivo ('não ... senão' / 'apenas') dizem o mesmo aqui?",
    "added_in_gloss": "a negação dentro da glosa explica o mesmo fato ou acrescenta outro?",
    "antonym_with_negation": "o antônimo negado diz o mesmo que o termo do original?",
    "spelling_variant": "é o mesmo nome com outra grafia, ou outra pessoa/lugar?",
    "value_put_together": "as partes do valor estão na fonte; juntas, dizem o que ela diz?",
    "now_said_otherwise": "o original diz \"atualmente\" ou \"atual\". O \"hoje\" do texto quer dizer o mesmo, sem marcar um dia?",
    "value_from_a_quotation": "o valor diz aqui o mesmo que na citação da fonte?",
    "name_in_another_form": "o nome designa a mesma pessoa, o mesmo lugar ou o mesmo órgão que a fonte cita?",
    "acronym": "a sigla designa a mesma entidade e o leitor a entende sem a forma por extenso?",
    "numeral_form": "mesmo valor; a convenção (romano em nome de papa, rei, século) importa aqui?",
    "repeated_source_value": "o número acrescentado retoma um valor que o original já dá (\"esta idade\" -> "
                             "\"aos oito\"), referindo-se à mesma coisa? Se aponta para outra coisa, é violation",
    "quote_marks_on_source_words": "as palavras entre aspas são as do original; a mudança de acento ou de "
                                   "pontuação dentro delas muda o que a fala diz?",
    "boundary_only": "as palavras e a ordem são as mesmas; só a pontuação ou o limite das frases mudou. A "
                     "causa, a negação ou a condição passou a valer para outra afirmação? Se sim, é violation",
    "maybe_quotation": "a passagem abre aspas num parágrafo e as fecha em outro. É citação? Então as palavras dela "
                       "não podem mudar (violation). É só uma aspa esquecida? Então vale como prosa",
    "spelling_updated": "a grafia antiga foi atualizada. O pedido autoriza atualizar a ortografia? Se não autoriza, é violation",
    "told_in_another_language": "o original traz este valor só num trecho em outra língua. O texto diz o mesmo que o trecho?",
    "word_followed_its_clause": "a negação, a possibilidade ou a causa saiu com o trecho cortado, ou veio de outra frase do original. O que ficou "
                                "continua afirmado com a mesma certeza e o mesmo sentido? Se não, é violation",
    "omission_under_request": "o pedido autoriza deixar este dado de fora? Só com trecho do pedido que o "
                              "permita (omitted_by_request); se o dado é essencial ao que foi pedido, é violation",
}


def _rewording_question(issue: dict) -> str | None:
    rewording = issue.get("rewording")
    if not rewording:
        return None
    kind = rewording.get("kind") if isinstance(rewording, dict) else rewording
    items = ", ".join(str(v) for v in (rewording.get("items") or [])) if isinstance(rewording, dict) else ""
    template = _REWORDING_QUESTIONS.get(kind)
    if not template:
        return f"hipótese do verificador ({kind}), não prova: confirme pelo texto"
    return f"hipótese do verificador ({kind}), não prova: " + template.format(items=items or "-")


def contextual_alerts(report: dict) -> list[dict]:
    """v0.11 audit A-02: the ``major`` alerts of a report with no ``critical`` one, numbered, with their
    evidence, as questions for a judge the engine runs. A report with any critical alert has none: a
    critical alert is never put to a judge as a question, it keeps failing the candidate."""
    issues = report.get("issues") or []
    if report.get("status") != "review_required" or any(i["severity"] == "critical" for i in issues):
        return []
    major = [i for i in issues if i["severity"] == "major"]
    return [{"id": f"A{n + 1}", "code": i["code"], "severity": i["severity"], "message": i.get("message", ""),
             "evidence": alert_evidence(i), **({"source_excerpts": ex} if (ex := _lost_source_excerpts(i)) else {})}
            for n, i in enumerate(major)]


def _lost_source_excerpts(issue: dict) -> list[str]:
    """VN-C (integral round): the passages of the ORIGINAL an alert says are gone from the candidate, taken
    from the alert itself (no word list): the clause of a ``possible_omission``; the markers of a family whose
    count fell (``before`` > ``after``), which are source-side examples."""
    # only the omission's clause is the original's; possible_addition carries a clause of the candidate
    if issue.get("code") == "possible_omission" and isinstance(issue.get("clause"), str) and issue["clause"].strip():
        return [issue["clause"].strip()]
    before, after = issue.get("before"), issue.get("after")
    if isinstance(before, int) and isinstance(after, int) and before > after:
        return [str(e) for e in issue.get("examples") or [] if str(e).strip()][:3]
    return []


def _addressed(excerpt: str, claims: list) -> bool:
    """Some claim of the judge's inventory quotes the passage: every content word of it (all words when the
    passage is only function words, as a marker like "se que" can be) inside one claim's ``source``, accents
    and case folded, any order. Says the judge looked at the passage, not that its reading is right."""
    every = set(words(fold(excerpt)))
    need = {w for w in every if w not in STOPWORDS} or every
    # a claim whose quote of the candidate is not in the candidate (judge.validate marks it) addresses nothing
    return bool(need) and any(isinstance(c, dict) and not c.get("candidate_quote_not_found")
                              and need <= set(words(fold(str(c.get("source") or "")))) for c in claims)


def _resolve_alerts(merged: dict, report: dict, judgment: dict) -> dict:
    """Every contextual alert must come back ``acceptable`` with a reason; a ``violation`` fails the
    candidate; anything else (``contextual``, unknown, missing) keeps it for a person."""
    questions = report["contextual_alerts"]
    answers = {a.get("id"): a for a in judgment.get("alerts") or [] if isinstance(a, dict)}
    got = [(q, answers.get(q["id"]) or {}) for q in questions]
    verdicts = [a.get("label") if a.get("label") in ALERT_LABELS and str(a.get("reason", "")).strip() else None
                for _, a in got]
    # VN-C (integral round): "acceptable" for a passage the candidate lost counts only when the judge's own
    # claim inventory addresses that passage; a judge that lists only the easy claims leaves it for a person.
    claims = judgment.get("claims") or []
    unaddressed = [i for i, ((q, _), v) in enumerate(zip(got, verdicts))
                   if v == "acceptable" and not all(_addressed(e, claims) for e in q.get("source_excerpts") or [])]
    record = [{"id": q["id"], "code": q["code"], "label": v, **({"unaddressed_in_claims": True} if i in unaddressed
                                                                else {})}
              for i, ((q, _), v) in enumerate(zip(got, verdicts))]
    verdicts = [None if i in unaddressed else v for i, v in enumerate(verdicts)]
    merged["alert_answers"] = record
    if "violation" in verdicts:
        merged.update(status="fail", semantic_equivalence="violated", safe_to_auto_accept=False, requires=[])
        return merged
    if any(v != "acceptable" for v in verdicts):
        merged.update(status="review_required", safe_to_auto_accept=False, requires=["human_review"])
        merged.pop("review_resolved_by_judge", None)
        return merged
    merged.update(status="accepted_by_llm", semantic_equivalence="judged_equivalent_by_llm",
                  safe_to_auto_accept=True, requires=[],
                  review_resolved_by_judge=[q["code"] for q in questions])
    merged["judge_independence"] = {
        "relation": judgment.get("generator_relation"),
        "level": "partial" if judgment.get("generator_relation") in PARTIAL_INDEPENDENCE else "provider",
        "relation_evidence": "ENGINE_OBSERVED",
        "note": "the deterministic gate raised only non-critical alerts and the judge the engine ran answered "
                "each one as acceptable, with a reason; a model judge is evidence, not a human review"}
    return merged


def apply_judgment(report: dict, judgment: dict) -> dict:
    """Merge an external semantic judgment into a comparison report.

    * Deterministic ``fail`` is never overridden.
    * An LLM ``equivalent`` verdict only upgrades ``no_deterministic_issues``.
    * A human ``equivalent`` verdict also resolves ``review_required``, but only
      when its signature verified (``authenticity == "verified"``); otherwise
      the result is ``human_review_claimed`` and nothing is accepted.
    * ``not_equivalent`` from anyone downgrades to ``fail``; ``uncertain`` to review.
    * An LLM judgment with ``generator_relation == "same_agent"`` (the agent
      judging its own candidate, v0.8 V08-GAP-16) is a dependent
      self-assessment: an ``equivalent`` is recorded as ``agent_assessment``
      and accepts nothing; the report still requires an independent judgment.
    """
    kind = judgment.get("kind")
    verdict = judgment.get("verdict")
    if kind not in JUDGE_KINDS or verdict not in JUDGE_VERDICTS:
        raise ValueError(f"judgment needs kind in {sorted(JUDGE_KINDS)} and verdict in {sorted(JUDGE_VERDICTS)}")
    merged = dict(report)
    merged["evidence"] = {**report["evidence"], "judgments": report["evidence"]["judgments"] + [judgment]}
    status = report["status"]
    if status in {"fail", "identical"}:
        return merged
    relation = judgment.get("generator_relation", "unknown")
    # v0.10 CP6 (D-02): an LLM equivalent accepts only with a relation that shows independence;
    # same_agent/same_model are self-assessment and unknown is not evidence of independence.
    if kind == "llm" and verdict == "equivalent" and relation not in ACCEPTING_RELATIONS:
        note = ("the agent that wrote the candidate judged it: a dependent self-assessment, not an independent "
                "judgment; nothing is accepted on it" if relation in ("same_agent", "same_model") else
                "the judge's relation to the writer is unknown: two commands can run the same model, so this "
                "verdict is not evidence of independence; declare the judge model (e.g. --model in the judge "
                "command, --judge-api-model) or use a judge of another provider")
        merged["agent_assessment"] = {
            "verdict": verdict, "judge_id": judgment.get("judge_id"), "generator_relation": relation,
            "evidence": "AGENT_OBSERVED", "note": note}
        merged["safe_to_auto_accept"] = False
        merged["requires"] = sorted(set(report.get("requires") or []) | {"independent_judgment"})
        return merged
    # v0.10.5 (continuation of V105-GAP-11, decision D-03): a relation that only a file declares cannot accept.
    # In the Skill flow the agent that wrote the candidate also writes the judgment file, so "different_model" or
    # "independence_verified" there is a claim, not evidence. Only a judge the engine ran itself (relation derived
    # from the commands it executed) accepts. A declared rejection still counts below: it can only make it safer.
    if kind == "llm" and verdict == "equivalent" and judgment.get("relation_evidence") != "ENGINE_OBSERVED":
        merged["declared_assessment"] = {
            "verdict": verdict, "judge_id": judgment.get("judge_id"), "generator_relation": relation,
            "relation_evidence": "DECLARED",
            "note": "a judgment file declares who judged; nothing observed that the judge is independent of the "
                    "writer, so nothing is accepted on it. Use `voznativa rewrite --judge-cmd` (the engine runs "
                    "the judge and observes the relation) or a signed human review"}
        merged["safe_to_auto_accept"] = False
        merged["requires"] = sorted(set(report.get("requires") or []) | {"independent_judgment"})
        return merged
    if (verdict == "equivalent" and kind == "llm" and report.get("contextual_alerts")
            and judgment.get("relation_evidence") == "ENGINE_OBSERVED"
            and (status == "review_required" or report.get("review_resolved_by_judge"))):
        # v0.11 audit A-02: each vote must resolve every alert again (votes are applied in turn)
        return _resolve_alerts(merged, report, judgment)
    if verdict == "not_equivalent":
        # Rejections are accepted from any source: they can only make the result safer.
        merged.update(status="fail", semantic_equivalence="violated", safe_to_auto_accept=False, requires=[])
    elif kind == "human" and judgment.get("authenticity") != "verified":
        merged.update(status="human_review_claimed", safe_to_auto_accept=False,
                      requires=["verified_human_review"],
                      human_review={"authenticity": judgment.get("authenticity", "unsigned"),
                                    "note": "a JSON file alone does not prove a human review; "
                                            "run `voznativa review` in an interactive terminal"})
    elif verdict == "uncertain":
        merged.update(status="review_required", safe_to_auto_accept=False, requires=["human_review"])
    elif status == "no_deterministic_issues" or (status == "review_required" and kind == "human"):
        if kind == "human":
            # Accepted on a valid signature; what the signature does NOT show
            # (who the person is, whether they are independent) travels with it.
            merged["human_review"] = {"authenticity": "verified", "assurance": judgment.get("assurance")}
        judged = "grounded" if judgment.get("mode") == "grounding" else "equivalent"
        merged.update(status=f"accepted_by_{kind}",
                      semantic_equivalence=f"judged_{judged}_by_{kind}",
                      safe_to_auto_accept=True, requires=[])
        if kind == "llm":
            merged["judge_independence"] = {
                "relation": relation,
                "level": "partial" if relation in PARTIAL_INDEPENDENCE else "declared" if relation ==
                "independence_verified" else "provider",
                # v0.10.5 V105-GAP-11: who established the relation. Only the engine, which ran both models,
                # observes it; a judgment file (written by the agent itself, possibly) only declares it.
                "relation_evidence": "ENGINE_OBSERVED" if judgment.get("relation_evidence") == "ENGINE_OBSERVED"
                else "DECLARED",
                "note": "a model judge is evidence, not a human review; same vendor or an undeclared vendor means "
                        "shared training and blind spots are possible"}
    return merged
