"""Brazilian Portuguese contextual layer (v0.4.0 M2).

Four questions a PT-BR rewrite has to answer and a word list alone cannot:

* variant: does the text carry European Portuguese choices (lexicon such as
  "telemóvel", "estar a + infinitivo", spellings with a silent consonant)?
  False friends ("propina", "constipação", "rapariga") are flagged as
  meaning-sensitive: the rewrite must check the sense, not swap the word.
* foreign terms: is "deploy" or "feedback" at home in this genre? Domain terms
  are kept (translating "deploy" in a runbook is purism, not naturalness);
  clusters of out-of-domain terms are reported.
* forms of address: does the text mix "você" with "o senhor", or with "teu"
  in a formal register? (Mixing "você" and "te" is ordinary Brazilian usage
  and is not reported in casual registers.)
* written orality: do chat abbreviations or speech forms clash with the
  target register?

Quoted material is skipped: a quote keeps its own variant and register.
Like the pattern detector, this is descriptive and never an authorship score.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from .text import YAML_LOADER, fold, sentences

DATA = Path(__file__).resolve().parent / "data" / "ptbr_contextual.yml"
_QUOTES = re.compile(r"\"[^\"\n]*\"|“[^”\n]*”|«[^»\n]*»")


@lru_cache(maxsize=1)
def data() -> dict:
    raw = yaml.load(DATA.read_text(encoding="utf-8"), Loader=YAML_LOADER)
    markers = []
    for kind in ("lexical", "spelling"):
        for m in raw["variant_markers"][kind]:
            markers.append(dict(m, kind=kind, confidence=m.get("confidence", "exclusive"),
                                rx=re.compile(rf"\b(?:{m['pt']})\b", re.I if kind == "lexical" else 0)))
    for m in raw["variant_markers"]["syntax"]:
        markers.append(dict(m, kind="syntax", rx=re.compile(m["pt"], re.I),
                            skip_rx=re.compile(m["skip"], re.I) if m.get("skip") else None))
    raw["_markers"] = markers
    terms = {}
    for domain, mapping in raw["foreign_terms"].items():
        if domain == "genre_domains":
            continue
        for term, pt in mapping.items():
            terms[str(term).lower()] = (domain, str(pt))
    raw["_terms"] = terms
    raw["_terms_rx"] = re.compile(r"(?<![\w-])(" + "|".join(sorted((re.escape(t) for t in terms), key=len, reverse=True))
                                  + r")(?![\w-])", re.I)
    t = raw["treatment"]
    raw["_treatment"] = {k: re.compile(t[k], re.I) for k in ("formal", "voce", "tu")}
    o = raw["orality"]
    raw["_orality"] = {k: re.compile(o[k], re.I) for k in ("chat", "speech")}
    return raw


def _unquoted(text: str) -> str:
    """Blank out quoted material, keeping offsets."""
    return _QUOTES.sub(lambda m: " " * len(m.group(0)), text)


def _sentence_of(offset: int, sents) -> int:
    for s in sents:
        if s.start <= offset < s.end:
            return s.index
    return sents[-1].index if sents else 0


# v0.10 CP11 (V010-GAP-16, dogfood on the English README of Assertiva): the Portuguese layers read English
# as Portuguese ("as pytest" -> plural_agreement; 42 English words planned as anglicisms to replace).
# Function words that exist in only one of the two languages; ambiguous ones ("a", "as", "no", "do",
# "se", "e") are left out. Code blocks and inline code are removed first.
_EN_ONLY = frozenset("the and of to is are was were be been with for that this these those it its which when what "
                     "does not or by an on from have has had will would can should could into than then there "
                     "their they you your we our how why where if only also any each".split())
_PT_ONLY = frozenset("de que não para com um uma em da das dos na nas nos pelo pela pelos pelas é são foi ser está "
                     "mais mas como ao aos à às ou seu sua seus suas este esta isso isto também quando onde porque "
                     "muito já ainda sem sobre entre depois antes até".split())
_CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)


def language_of(text: str) -> dict:
    """``pt``, ``en`` or ``unknown`` from function words only (no model, no guess on short text).
    English needs at least 8 English-only function words and three times as many as Portuguese-only ones."""
    words = re.findall(r"[^\W\d_]+", _CODE.sub(" ", text).lower())
    en = sum(w in _EN_ONLY for w in words)
    pt = sum(w in _PT_ONLY for w in words)
    if en >= 8 and en >= 3 * max(pt, 1):
        value = "en"
    elif pt >= 3 and pt >= en:
        value = "pt"
    else:
        value = "unknown"
    return {"value": value, "evidence": {"en_function_words": en, "pt_function_words": pt}}


# v0.25 T3 (v0.24 conference, "J'ai tendance à regarder"): the language was decided for the whole text, so a French or
# English passage inside a Portuguese one was read with Portuguese grammar and the auto-fix changed it. Function words
# in lower case only: a name ("The Who", "Les Feuilles Mortes") is not a foreign sentence. French shares a few with
# Portuguese (``_PT_AND_FR``), and they count for neither.
_FR_ONLY = frozenset("le les des du est et une un dans pour je il elle nous vous ils elles qui sur avec pas ne cette ces "
                     "cet sont être où aux au mon ton son mes ses leur leurs plus très comme sans était".split())
_FR_ELISION = re.compile(r"(?<![\w])(?:[jlcnmst]|qu)['’](?=[a-zà-ÿ])", re.I)
# v0.71 (published text, "agregándole algunas de las ... entre todos con Movie maker"): Spanish, by the words Portuguese does not have
_ES_ONLY = frozenset("el los las y del con una en al muy pero más también hasta donde cuando es son fue su sus lo hay sin luego nos ha está desde".split()) - {"nos", "está", "desde", "donde", "son"}
_PT_AND_ES = frozenset("de que se para como entre sobre este esta o a e no do as os sua ser eu tem".split())
_PT_WORD = _PT_ONLY | frozenset("o e os eu ele ela eles elas se foram tem ter havia do no".split())
_PT_AND_FR = frozenset(("de", "que", "entre", "à", "se", "ou"))
_EN_AND_PT = frozenset(("do", "no"))        # shared with English
_ET_AL = re.compile(r"\bet\s+al\b", re.I)


def _passage_language(passage: str) -> str | None:
    words = re.findall(r"[^\W\d_]+", _ET_AL.sub(" ", passage))
    lower = [w for w in words if w.islower()]
    pt = [w.lower() for w in words if w.lower() in _PT_WORD]
    scores = {"fr": (sum(w in _FR_ONLY for w in lower) + len(_FR_ELISION.findall(passage)),
                     sum(w not in _PT_AND_FR for w in pt)),
              "en": (sum(w in _EN_ONLY and w not in _EN_AND_PT for w in lower),
                     sum(w not in _EN_AND_PT for w in pt)),
              "es": (sum(w in _ES_ONLY for w in lower), sum(w not in _PT_AND_ES for w in pt))}
    language, (own, other) = max(scores.items(), key=lambda kv: kv[1][0])
    return language if own >= 2 and own >= 3 * other else None


def foreign_passages(text: str) -> list[dict]:
    """French, English and Spanish passages of a text: a quotation, or a sentence without its quotations, whose function words
    are of that language. Only these two: they have the forms that Portuguese grammar mistakes for its own."""
    from .spans import quotations
    from .text import sentences
    quoted = quotations(text)
    plain = _CODE.sub(lambda m: " " * len(m.group(0)), text)
    outside = list(plain)
    for a, b in quoted:
        outside[a:b] = " " * (b - a)
    outside = "".join(outside)
    found = [(a, b, _passage_language(plain[a:b])) for a, b in quoted]
    # v0.79: a short piece of a French paragraph ("nettement plus difficile à maîtriser.") goes with the paragraph, unless it has a word that is only Portuguese
    whole: dict[int, str | None] = {}
    for s in sentences(text):
        language = _passage_language(outside[s.start:s.end])
        if not language and outside[s.start:s.end].strip():
            line = text.rfind("\n", 0, s.start) + 1
            if line not in whole:
                whole[line] = _passage_language(outside[line:(text.find("\n", s.start) + 1 or len(text) + 1) - 1])
            shared = {"fr": _PT_AND_FR, "en": _EN_AND_PT, "es": _PT_AND_ES}.get(whole[line], frozenset())
            if whole[line] and not any(w.lower() in _PT_WORD and w.lower() not in shared for w in re.findall(r"[^\W\d_]+", outside[s.start:s.end])):
                language = whole[line]
        found.append((s.start, s.end, language))
    return [{"start": a, "end": b, "language": lang} for a, b, lang in sorted(found, key=lambda f: f[:2]) if lang]


def variant_markers(text: str) -> list[dict]:
    plain = _unquoted(text)
    found = []
    for m in data()["_markers"]:
        for hit in m["rx"].finditer(plain):
            if m.get("skip_rx") and m["skip_rx"].search(hit.group(0)):
                continue
            found.append({"text": hit.group(0), "start": hit.start(), "end": hit.end(), "kind": m["kind"],
                          "pt_br": m["br"], "confidence": m.get("confidence", "exclusive"),
                          **({"meaning_sensitive": m["meaning_sensitive"]} if m.get("meaning_sensitive") else {}),
                          **({"note": m["note"]} if m.get("note") else {})})
    # v0.7.0 CP6 (VN07-DISC-012): a "likely" marker that is also a Brazilian word
    # with another meaning ("propina" = suborno) is no evidence of PT-PT on its
    # own; it counts only next to a different PT-PT marker.
    def weak_alone(f):
        return f["confidence"] == "likely" and f.get("meaning_sensitive")
    others = {f["text"].lower() for f in found if not weak_alone(f)}
    for f in found:
        if weak_alone(f) and not others - {f["text"].lower()}:
            f["uncorroborated"] = True      # kept as a note; never evidence of PT-PT by itself
    return sorted(found, key=lambda f: f["start"])


DOMAIN_EVIDENCE_TERMS = 3
# Only terminology domains: a technical term often has no established Portuguese equivalent
# ("branch" -> "ramo" was rejected in the first v0.8.1 dogfood's human review), while business or
# marketing jargon in an academic text ("deadline", "insights") has one (patterns suite pt-206).
DOMAIN_EVIDENCE_DOMAINS = frozenset({"tech"})


# v0.16 G5 (F3 of v0.15: 3 of 3 proposals wrong): a term before a parenthesis or after an operator or a number is a
# function in a formula ("log(peso)", "y = log x"); a number after it is not enough ("release 2.4"). A capitalised term inside a run of capitalised words is a word of a name
# ("Interferon-Gamma Release Assay"). Neither is a word to replace.
_CAPITALISED = re.compile(r"[A-ZÀ-Ý][\w-]{2,}$")      # "Gamma", not the article "O" of a sentence start


def _in_formula(text: str, start: int, end: int) -> bool:
    after, before = text[end:].lstrip(" "), text[:start].rstrip(" ")
    return after[:1] == "(" or before[-1:] in set("=+*/×(") or before[-1:].isdigit()


def _in_name(text: str, start: int, end: int) -> bool:
    if not text[start:start + 1].isupper():
        return False
    before, after = text[:start].rstrip(" ").split(), text[end:].lstrip(" ").split()
    return bool((before and _CAPITALISED.match(before[-1])) or (after and _CAPITALISED.match(after[0].rstrip(".,;:"))))


def foreign_terms(text: str, genre: str) -> dict:
    """Foreign terms at home in the genre's domains or out of them.

    v0.9 CP4 (V09-GAP-10): the text itself also establishes a domain when it
    uses at least ``DOMAIN_EVIDENCE_TERMS`` distinct terms of it. An academic
    report on software engineering ("backend", "branch", "deploy") is in the
    tech domain even though the academic genre has no home domain; the first
    v0.8.1 dogfood got 25 suggestions to replace established technical terms."""
    d = data()
    home = set(d["foreign_terms"]["genre_domains"].get(genre, d["foreign_terms"]["genre_domains"]["unknown"]))
    hits = []
    plain = _unquoted(text)
    for hit in d["_terms_rx"].finditer(plain):
        if _in_formula(plain, hit.start(), hit.end()) or _in_name(plain, hit.start(), hit.end()):
            continue
        domain, pt = d["_terms"][hit.group(1).lower()]
        hits.append({"text": hit.group(1), "start": hit.start(), "end": hit.end(), "domain": domain, "pt": pt})
    by_domain: dict[str, set] = {}
    for h in hits:
        by_domain.setdefault(h["domain"], set()).add(h["text"].lower())
    established = sorted(dom for dom, terms in by_domain.items()
                         if len(terms) >= DOMAIN_EVIDENCE_TERMS and dom not in home and dom in DOMAIN_EVIDENCE_DOMAINS)
    home |= set(established)
    in_domain = [h for h in hits if h["domain"] in home]
    # Code tells the domain of the text, but it is a protected value: "POST /pedidos" is never a word to replace
    code = [m.span() for m in _CODE.finditer(text)]
    out_domain = [h for h in hits if h["domain"] not in home and not any(s <= h["start"] < e for s, e in code)]
    return {"in_domain": in_domain, "out_of_domain": out_domain, "genre_domains": sorted(home),
            "established_by_text": established}


def treatment(text: str) -> dict:
    plain = _unquoted(text)
    forms = {name: [m.group(0) for m in rx.finditer(plain)] for name, rx in data()["_treatment"].items()}
    used = sorted(name for name, hits in forms.items() if hits)
    return {"forms": used, "examples": {k: v[:3] for k, v in forms.items() if v}}


def orality(text: str) -> dict:
    plain = _unquoted(text)
    return {kind: [m.group(0) for m in rx.finditer(plain)] for kind, rx in data()["_orality"].items()}


def _finding(fid, family, strength, text, start, end, sents, suggestion, **extra) -> dict:
    return {"id": fid, "family": family, "strength": strength, "text": text, "start": start, "end": end,
            "sentence": _sentence_of(start, sents), "suggestion": suggestion, **extra}


def findings(text: str, genre: str = "unknown", channel: str | None = None, register: str | None = None) -> list[dict]:
    """Findings in the pattern-report format, so the detector, the engine and
    the planner treat them like any other editorial finding."""
    d = data()
    sents = sentences(text)
    out = []
    markers = variant_markers(text)
    # Literary text (v0.6.0 CP10): a character's or a period's variant is the
    # text's material. On Machado de Assis (public domain, BR) the strong PT-PT
    # finding fired on pre-1943 Brazilian spelling ("acção", "facto") and on
    # 19th-century usage ("rapariga"), and drove 55% / 16% of segments to
    # `edit` (evals/corpus/LONGFORM_v0.6.md). In literature it is a note that
    # never counts toward an edit (ptbr-bench-v4 bv4-lt-03: three weak notes in
    # a 25-word dialogue still reached the weak threshold).
    literary = genre == "literary"
    # v0.7.0 CP5 (VN07-DISC-011): pre-reform Brazilian spelling ("acção",
    # "facto" next to "elle", "anno") is the time of the text, not PT-PT.
    from .router import infer_time_of_text
    historic = infer_time_of_text(text)["value"] == "pre_reform_orthography"
    literary = literary or historic
    for m in markers:
        exclusive = m["confidence"] == "exclusive" and not literary
        out.append(_finding("pt_pt_variant", "variante PT-PT", "strong" if exclusive else "weak", m["text"],
                            m["start"], m["end"], sents,
                            f"PT-BR: {m['pt_br']}" + (f" (atenção: {m['meaning_sensitive']}; confira o sentido)"
                                                      if m.get("meaning_sensitive") else ""),
                            **({"meaning_sensitive": True} if m.get("meaning_sensitive") else {}),
                            **({"note_only": True} if literary or m.get("uncorroborated") else {})))

    terms = foreign_terms(text, genre if not channel else _channel_genre(channel, genre))
    distinct = {t["text"].lower() for t in terms["out_of_domain"]}
    if distinct:
        strength = "strong" if len(distinct) >= 3 else "weak"
        for t in terms["out_of_domain"]:
            out.append(_finding("anglicism_out_of_domain", "estrangeirismo fora do domínio", strength, t["text"],
                                t["start"], t["end"], sents,
                                f"fora do domínio {t['domain']} prefira '{t['pt']}' se o leitor não usa o termo"))

    casual = (genre in d["orality"]["casual_genres"] or (channel or "") in d["orality"]["casual_genres"]
              or register in d["orality"]["casual_registers"])
    tr = treatment(text)
    plain = _unquoted(text)
    if literary:
        pass  # characters address each other differently; that is dialogue, not inconsistency
    elif "formal" in tr["forms"] and ("voce" in tr["forms"] or "tu" in tr["forms"]):
        hit = data()["_treatment"]["formal"].search(plain)
        out.append(_finding("treatment_mixed", "tratamento", "strong", hit.group(0), hit.start(), hit.end(), sents,
                            "escolha uma forma de tratamento: 'o senhor' ou 'você', e mantenha"))
    elif "voce" in tr["forms"] and "tu" in tr["forms"] and not casual and \
            register in set(d["treatment"]["formal_registers"]) | {"professional-natural"}:
        hit = data()["_treatment"]["tu"].search(plain)
        out.append(_finding("treatment_mixed", "tratamento", "weak", hit.group(0), hit.start(), hit.end(), sents,
                            "em registro profissional, mantenha 'você/seu' em vez de alternar com 'teu/contigo'"))

    if not casual and register:
        for m in data()["_orality"]["chat"].finditer(plain):
            if m.group(0).isupper():
                continue    # v0.16 G5: in capitals it is an acronym ("TB", tuberculose), not chat (F3: 10 of 10 wrong)
            out.append(_finding("orality_in_formal", "oralidade fora do registro", "strong", m.group(0),
                                m.start(), m.end(), sents, "abreviação de chat: escreva a palavra inteira"))
        if register in d["orality"]["formal_registers"]:
            for m in data()["_orality"]["speech"].finditer(plain):
                out.append(_finding("orality_in_formal", "oralidade fora do registro", "weak", m.group(0),
                                    m.start(), m.end(), sents, "forma da fala num registro formal: 'pra' -> 'para'"))
    return out


def _channel_genre(channel: str, genre: str) -> str:
    from .router import data as router_data
    return router_data().get("channel_genre", {}).get(channel.lower(), genre)


def candidate_issues(original: str, candidate: str, genre: str, register_explicit: bool = False) -> list[dict]:
    """What a PT-BR rewrite must not do to the source: introduce European
    Portuguese, translate the domain's own terms, or change the form of
    address nobody asked to change."""
    issues = []
    before = {fold(m["text"]) for m in variant_markers(original)}
    added = sorted({m["text"] for m in variant_markers(candidate) if fold(m["text"]) not in before})
    if added:
        issues.append({"code": "variant_drift", "severity": "major",
                       "message": f"candidate introduces European Portuguese forms: {added}", "examples": added})
    src_terms = {t["text"].lower() for t in foreign_terms(original, genre)["in_domain"]}
    out_low = candidate.lower()
    lost = sorted(t for t in src_terms if not re.search(rf"(?<![\w-]){re.escape(t)}(?![\w-])", out_low))
    if lost:
        issues.append({"code": "domain_term_translated", "severity": "info",
                       "message": f"domain terms of the source are gone from the candidate: {lost}", "examples": lost})
    if not register_explicit:
        src, out = set(treatment(original)["forms"]), set(treatment(candidate)["forms"])
        if src and out and src != out:
            issues.append({"code": "treatment_changed", "severity": "major",
                           "message": f"form of address changed from {sorted(src)} to {sorted(out)} without a request"})
    return issues
