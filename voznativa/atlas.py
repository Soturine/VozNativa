"""Linguistic atlas: one contract to consult attested variation by place, period, community and modality (v0.14).

The agent asks; the atlas answers with evidence or abstains. It never infers where a person is from, never
fills a gap with a guess, and never presents a share from a sample as the usage of a population.

* **Attestation** (``voznativa.attestation``): a form, the referent or function it was observed for, where
  (macro region, state, named region; ``granularity`` says how fine), when (``period`` with its kind:
  collected, published, written), modality and channel, population, share/count/total as printed, source with
  citation and URL, verification, evidence level (E0-E4), review status and rights. Several attestations may
  cover one form; none implies exclusivity, and a form missing from a sample is unknown there, not absent.
* **Sources**: attestation sets in ``data/atlas/attestations/*.yml`` (read from published studies), the
  regional evidence packs (``regional.py``) and the dated slang attestations (``temporal.py``), all read
  through the same contract.
* **query**: attestations that match a form/referent, a place and a period, with what the atlas cannot say
  (coarser granularity, period not covered, unknown place) spelled out.
* **suggest**: the most frequent attested form for a referent in a place, only from E2+ evidence and only as
  an option; otherwise an abstention with its reason.
* **orthography**: dated Brazilian spelling markers (``data/atlas/orthography.yml``); ``anachronisms`` lists
  markers whose window excludes a year, as signals for the agent, never as errors.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from .text import YAML_LOADER, fold

SCHEMA_VERSION = 1
DATA = Path(__file__).resolve().parent / "data" / "atlas"
from .temporal import EVIDENCE  # noqa: E402  (one owner for the evidence ladder)
SUGGEST_MIN_EVIDENCE = "E2"
VERIFICATION = ("VERBATIM_TEXT", "VERIFIED", "SOURCE_CITED", "PROBABLE", "SUMMARY_ONLY", "UNVERIFIED")
NON_EXCLUSIVE = ("shares describe the answers of a sample; a form attested in one place is not exclusive to it, "
                 "and a form not attested in a sample is unknown there, not absent")
SET_REQUIRED = ("schema_version", "kind", "id", "source", "study", "evidence_level", "review_status", "rights")


# ---------------------------------------------------------------- places

@lru_cache(maxsize=2)
def _places(directory: str) -> dict:
    return yaml.load((Path(directory) / "places.yml").read_text(encoding="utf-8"), Loader=YAML_LOADER)


def places(directory: Path | None = None) -> dict:
    return _places(str(directory or DATA))


def resolve_place(text: str | None, directory: Path | None = None) -> dict | None:
    """``"RN"``, ``"Natal"``, ``"Rio Grande do Norte"``, ``"Nordeste"``, ``"Vale do Ribeira"`` -> an address.
    Free text naming a smaller place inside a known state ("interior do Ceará", "Petrolina, PE") keeps the
    words and resolves to the state; anything else is ``unknown`` and matches nothing (abstention)."""
    if not text or not text.strip():
        return None
    data = places(directory)
    raw = text.strip()
    key = fold(raw).replace(" ", "-")
    if key in data["macro_regions"]:
        return {"input": raw, "granularity": "macro_region", "macro_region": key,
                "states": list(data["macro_regions"][key]["states"])}
    for rid, region in data["named_regions"].items():
        if key == fold(rid) or key == fold(region["name"]).replace(" ", "-"):
            return {"input": raw, "granularity": "named_region", "named_region": rid, "states": list(region["states"])}
    if raw.upper() in data["states"]:
        return _state(raw.upper(), raw, "state", data)
    folded = fold(raw)
    for uf, state in data["states"].items():
        if folded == fold(state["name"]):
            return _state(uf, raw, "state", data)
    for uf, state in data["states"].items():
        if folded == fold(state["capital"]) and uf != "RJ" and uf != "SP":
            return _state(uf, raw, "capital", data, capital=state["capital"])
    # a smaller place: the request names the state ("Petrolina, PE", "interior do Ceará")
    tokens = re.findall(r"[\w-]+", raw)
    for uf, state in data["states"].items():
        if uf in tokens or fold(state["name"]) in folded:
            return _state(uf, raw, "locality", data, locality=raw)
    return {"input": raw, "granularity": "unknown", "states": []}


def _state(uf: str, raw: str, granularity: str, data: dict, **extra) -> dict:
    macro = next(m for m, r in data["macro_regions"].items() if uf in r["states"])
    return {"input": raw, "granularity": granularity, "state": uf, "macro_region": macro, "states": [uf], **extra}


# ---------------------------------------------------------------- periods

HISTORICAL_BEFORE = 1950         # evidence that ends before this year is a record of another time (v0.24: a fixed year;
                                 # "100 years ago" changed the answer with the clock). A convention, not a finding
CONTEMPORARY_WINDOW = 25        # years: "atual" is an open interval, not the current year alone
STALE_AFTER = 10                 # years: older evidence for "atual" is named as not re-verified
_CONTEMPORARY = frozenset({"atual", "hoje", "contemporaneo", "contemporanea", "current", "present", "presente",
                           "agora", "dias atuais", "hoje em dia"})


def resolve_period(value) -> dict | None:
    """``1950`` / ``"1950"`` / ``"1920-1960"`` / ``"século XIX"`` -> ``{"from": y, "to": y}``.

    v0.20 (live test Q1): ``"atual"``/``"hoje"``/``"contemporâneo"``/``"current"`` is an open interval of the last
    ``CONTEMPORARY_WINDOW`` years with ``contemporary`` True. A bare current year stays a single year."""
    if value is None or value == "":
        return None
    if isinstance(value, int):
        return {"from": value, "to": value}
    raw = str(value).strip()
    if fold(raw) in _CONTEMPORARY:
        from datetime import date
        year = date.today().year
        return {"from": year - CONTEMPORARY_WINDOW, "to": year, "input": raw, "contemporary": True}
    m = re.fullmatch(r"(\d{3,4})\s*(?:-|–|a|até)\s*(\d{3,4})", raw)
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        return {"from": min(a, b), "to": max(a, b)}
    if re.fullmatch(r"\d{3,4}", raw):
        return {"from": int(raw), "to": int(raw)}
    m = re.fullmatch(r"(?:s[eé]culo|s[eé]c\.?)\s+([ivxlc]+)", fold(raw))
    if m:
        n = _roman(m.group(1))
        if n:
            return {"from": (n - 1) * 100 + 1, "to": n * 100, "input": raw}
    raise ValueError(f"period {raw!r}: use a year, a range (1920-1960), 'século XIX' or 'atual'")


def _roman(s: str) -> int | None:
    values = {"i": 1, "v": 5, "x": 10, "l": 50, "c": 100}
    if not s or any(c not in values for c in s):
        return None
    total = 0
    for k, c in enumerate(s):
        v = values[c]
        total += -v if k + 1 < len(s) and values[s[k + 1]] > v else v
    return total


def _overlaps(period: dict | None, a_from, a_to) -> bool | None:
    if period is None:
        return True
    if a_from is None and a_to is None:
        return None
    lo = a_from if a_from is not None else a_to
    hi = a_to if a_to is not None else a_from
    return lo <= period["to"] and period["from"] <= hi


def _historical(year) -> bool:
    return year is not None and year < HISTORICAL_BEFORE


def is_historical(a: dict) -> bool:
    """Whether an attestation is a record of another time, counted apart from present use."""
    return _historical(a["period"].get("to"))


def _readable(a: dict, when: dict | None) -> bool:
    """A historical record is read only for a request about another time, or for a period that covers the record."""
    if not _historical(a["period"].get("to")):
        return True
    if not when or when.get("contemporary"):
        return False
    return _historical(when["to"]) or bool(_overlaps(when, a["period"].get("from"), a["period"].get("to")))


# ---------------------------------------------------------------- attestations

def _rows(data: dict) -> list[dict]:
    """The attestations of a set. A study of one referent lists them under ``attestations``; a source with many
    referents (a dictionary, v0.22) groups them under ``referents``: each with its own id, sense and forms, one row
    per form and state."""
    rows = list(data.get("attestations") or [])
    for ref in data.get("referents") or []:
        for f in ref.get("forms") or []:
            for state in f.get("states") or [None]:
                rows.append({"form": f.get("form"), "locality": {"state": state} if state else {},
                             "note": f.get("note"), "entry": f.get("entry"), "referent": ref.get("referent"),
                             "referent_id": ref.get("id"), "other_senses": ref.get("other_senses", [])})
    return rows


def validate_set(data: dict) -> list[str]:
    problems = [f"missing {k}" for k in SET_REQUIRED if k not in data]
    if not data.get("attestations") and not data.get("referents"):
        problems.append("missing attestations (or referents)")
    if problems:
        return problems
    if data["kind"] != "voznativa.attestation_set" or data["schema_version"] != SCHEMA_VERSION:
        problems.append("unsupported kind or schema_version")
    if data["evidence_level"] not in EVIDENCE:
        problems.append(f"evidence_level must be one of {EVIDENCE}")
    src = data["source"]
    if not src.get("citation") or not str(src.get("url", "")).startswith("https://"):
        problems.append("source needs a citation and an https url")
    if src.get("verification") not in VERIFICATION:
        problems.append(f"source.verification must be one of {VERIFICATION}")
    st = data["study"]
    for k in ("referent", "referent_id", "modality", "population", "period"):
        if not st.get(k):
            problems.append(f"study needs {k}")
    states = set(places()["states"])
    for ref in data.get("referents") or []:
        for k in ("id", "referent", "forms"):
            if not ref.get(k):
                problems.append(f"referents[{ref.get('id')}] needs {k}")
    for n, a in enumerate(_rows(data)):
        loc = a.get("locality") or {}
        if not a.get("form"):
            problems.append(f"attestations[{n}] needs a form")
        if loc.get("state") and loc["state"] not in states:
            problems.append(f"attestations[{n}]: unknown state {loc['state']}")
        if loc.get("macro_region") and loc["macro_region"] not in places()["macro_regions"]:
            problems.append(f"attestations[{n}]: unknown macro region {loc['macro_region']}")
        if not (loc.get("state") or loc.get("macro_region")):
            problems.append(f"attestations[{n}] needs a state or macro region")
        if loc.get("capital") and not loc.get("state"):
            problems.append(f"attestations[{n}]: a capital needs its state")
        share = a.get("share")
        if share is not None and not 0 <= float(share) <= 1:
            problems.append(f"attestations[{n}]: share must be between 0 and 1")
    return problems


def _granularity(loc: dict) -> str:
    """v0.15 (F5): ``capital`` is data collected in the state capital only (the ALiB capitals network); it
    speaks for that city, not for the state."""
    if loc.get("capital"):
        return "capital"
    return "named_region" if loc.get("place") else "state" if loc.get("state") else "macro_region"


@lru_cache(maxsize=2)
def _load(directory: str) -> tuple[dict, ...]:
    out: list[dict] = []
    for path in sorted((Path(directory) / "attestations").glob("*.yml")):
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=YAML_LOADER)
        problems = validate_set(data)
        if problems:
            raise ValueError(f"{path.name}: invalid attestation set: {problems}")
        st, src = data["study"], data["source"]
        for a in _rows(data):
            loc = dict(a["locality"])
            out.append({"kind": "voznativa.attestation", "schema_version": SCHEMA_VERSION,
                        "set": data["id"], "form": a["form"], "referent": a.get("referent") or st["referent"],
                        "referent_id": a.get("referent_id") or st["referent_id"], "function": st.get("function", "lexical"),
                        "locality": loc, "granularity": _granularity(loc), "period": st["period"],
                        "modality": st["modality"], "genre_channel": st.get("genre_channel"),
                        "population": st["population"], "share": a.get("share"), "count": a.get("count"),
                        "localities": a.get("localities"), "note": a.get("note"), "entry": a.get("entry"),
                        "source": {"citation": src["citation"], "url": src["url"], "doi": src.get("doi"),
                                   "licence": src.get("licence")},
                        "verification": src["verification"], "evidence_level": data["evidence_level"],
                        "review_status": data["review_status"], "limitations": st.get("limitations", []),
                        "other_senses": list(a.get("other_senses") or st.get("other_senses", []))})
    return tuple(out)


def _from_regional_packs() -> list[dict]:
    from . import regional
    out = []
    for pack in regional.load_packs():
        for feature in pack["features"]:
            for f in feature["forms"]:
                out.append({"kind": "voznativa.attestation", "schema_version": SCHEMA_VERSION, "set": pack["id"],
                            "form": f["form"], "referent": feature["referent"], "referent_id": feature["id"],
                            "function": feature["level"], "locality": {"macro_region": pack["scope"]["macro_region"]},
                            "granularity": "macro_region",
                            "period": {"kind": "collected", "from": pack["epoch"]["collected_from"],
                                       "to": pack["epoch"]["collected_to"]},
                            "modality": pack["modality"], "genre_channel": pack.get("genre_channel"),
                            "population": (pack.get("scope") or {}).get("localities"), "share": f.get("share"),
                            "count": f.get("count"), "localities": None, "note": None,
                            "source": {"citation": pack["sources"][0]["citation"], "url": pack["sources"][0]["url"]},
                            "verification": "SOURCE_CITED", "evidence_level": feature["evidence_level"],
                            "review_status": "human_reviewed" if pack["human_reviewed"] else "not_reviewed_by_speakers",
                            "limitations": feature.get("limitations", [])})
    return out


def _from_slang() -> list[dict]:
    from . import temporal
    out = []
    lexicon = temporal.load_lexicon()
    for entry in lexicon.get("entries", []):
        for a in ((entry.get("period") or {}).get("attestations") or []):
            if not a.get("count"):
                continue
            out.append({"kind": "voznativa.attestation", "schema_version": SCHEMA_VERSION, "set": "slang-attestations",
                        "form": entry.get("term") or entry["id"], "referent": "; ".join(
                            m.get("gloss", "") if isinstance(m, dict) else str(m) for m in entry.get("meanings", [])),
                        "referent_id": entry["id"], "function": entry.get("type"), "locality": {},
                        "granularity": "country", "period": {"kind": "written", "from": a["from"], "to": a["to"]},
                        "modality": "written", "genre_channel": a.get("genre"), "population": a.get("source"),
                        "share": None, "count": a["count"], "per_million_words": a.get("per_million_words"),
                        "localities": None, "note": "surface form counted; sense not checked" if not
                        a.get("sense_checked") else None,
                        "source": {"citation": a.get("source"), "url": None}, "verification": "SOURCE_CITED",
                        "evidence_level": (entry.get("evidence") or {}).get("level", "E0"),
                        "review_status": "not_reviewed_by_speakers", "limitations": []})
    return out


def attestations(directory: Path | None = None) -> list[dict]:
    """Every attestation the atlas can consult, through one contract."""
    return list(_load(str(directory or DATA))) + _from_regional_packs() + _from_slang()


def _place_match(a: dict, place: dict | None) -> str | None:
    """How an attestation relates to the requested place: ``exact``, ``coarser`` (state data for a
    municipality, region data for a state), ``finer`` (state data inside a requested region) or None."""
    if place is None:
        return "exact"
    loc = a["locality"]
    if place["granularity"] == "unknown":
        return None
    if a["granularity"] == "country":
        return "coarser"
    if a["granularity"] == "capital":
        # a city: exact for that capital, finer inside its state or region, unrelated to other places
        if place["granularity"] == "capital":
            return "exact" if loc.get("state") == place["state"] else None
        if place["granularity"] in ("state", "macro_region"):
            return "finer" if loc.get("state") in place["states"] else None
        return None
    if place["granularity"] == "macro_region":
        if loc.get("macro_region") == place["macro_region"]:
            return "exact"
        return "finer" if loc.get("state") in place["states"] else None
    if place["granularity"] == "named_region":
        if loc.get("place") == place["named_region"]:
            return "exact"
        return "coarser" if loc.get("state") in place["states"] and not loc.get("place") else None
    state = place["state"]
    if loc.get("state") == state:
        if loc.get("place"):
            return "finer"
        return "exact" if place["granularity"] == "state" else "coarser"
    if loc.get("macro_region") and not loc.get("state") and loc["macro_region"] == place["macro_region"]:
        return "coarser"
    return None


def _names(a: dict, referent: str) -> bool:
    return referent in (a["referent_id"], a["referent"]) or fold(referent) in fold(a["referent"])


def query(form: str | None = None, referent: str | None = None, place: str | None = None, period=None,
          modality: str | None = None, directory: Path | None = None) -> dict:
    """What the atlas holds for a form or referent in a place and period, and what it cannot say."""
    where = resolve_place(place, directory)
    when = resolve_period(period)
    found, out_of_period, gaps = [], [], []
    for a in attestations(directory):
        if form and fold(a["form"]) != fold(form):
            continue
        if referent and not _names(a, referent):
            continue
        if modality and a["modality"] != modality:
            continue
        match = _place_match(a, where)
        if match is None:
            continue
        overlap = _overlaps(when, a["period"].get("from"), a["period"].get("to"))
        item = dict(a, place_match=match)
        (out_of_period if overlap is False else found).append(item)
    if where and where["granularity"] == "unknown":
        gaps.append(f"unknown place {where['input']!r}: name a state (UF), its capital, a macro region or a "
                    "named region; the atlas never guesses a location")
    if where and where["granularity"] in ("locality", "capital") and found and \
            all(a["place_match"] != "exact" for a in found):
        gaps.append(f"no evidence at the granularity asked ({where['input']}); what follows is for "
                    f"{where.get('state')} or coarser")
    if when and out_of_period and not found:
        spans = sorted({(a["period"].get("from"), a["period"].get("to")) for a in out_of_period}, key=str)
        gaps.append(f"evidence exists only for other periods {spans}; nothing is extrapolated to "
                    f"{when['from']}-{when['to']}")
    if not found and not out_of_period and not gaps:
        gaps.append("no attestation in the atlas for this request: unknown, not nonexistent")
    found.sort(key=lambda a: ({"exact": 0, "finer": 1, "coarser": 2}[a["place_match"]], -(a["share"] or 0)))
    return {"kind": "voznativa.atlas_query", "schema_version": SCHEMA_VERSION,
            "request": {"form": form, "referent": referent, "place": where, "period": when, "modality": modality},
            "attestations": found, "out_of_period": out_of_period, "gaps": gaps, "note": NON_EXCLUSIVE}


def suggest(referent: str, place: str | None, period=None, directory: Path | None = None) -> dict:
    """The most frequent attested form for ``referent`` in ``place`` (E2+ evidence, exact or coarser match):
    an option for an explicitly requested place, never a rule, never inserted without a request."""
    result = query(referent=referent, place=place, period=period, directory=directory)
    usable = [a for a in result["attestations"] if a["share"] is not None and a["place_match"] in ("exact", "coarser")
              and EVIDENCE.index(a["evidence_level"]) >= EVIDENCE.index(SUGGEST_MIN_EVIDENCE)]
    out = {"kind": "voznativa.atlas_suggestion", "schema_version": SCHEMA_VERSION, "request": result["request"],
           "status": "abstain", "form": None, "evidence": [], "reasons": list(result["gaps"]), "note": NON_EXCLUSIVE}
    if place is None:
        out["reasons"].append("no place requested: VozNativa never infers a region from the text or the author")
        return out
    everywhere = attestations(directory)
    if not any(_names(a, referent) for a in everywhere):                   # v0.39: not the same as missing evidence
        of = sorted({a["referent_id"] for a in everywhere if fold(a["form"]) == fold(referent)})
        out["reasons"] = [f"{referent!r} is a form, not a referent: ask for {' or '.join(of)}" if of else
                          f"no referent called {referent!r}: `atlas coverage` lists the ones the atlas has"]
        return out
    if not usable:
        out["reasons"].append(f"no E2+ attestation with a share for this referent in {place}")
        return out
    when = result["request"]["period"]
    if when and when.get("contemporary"):
        latest = max((a["period"].get("to") or a["period"].get("from") or 0) for a in usable)
        if latest and when["to"] - latest > STALE_AFTER:
            out["reasons"].append(f"evidence up to {latest}: contemporary use is not re-verified after it")
    best_rank = min({"exact": 0, "coarser": 1}[a["place_match"]] for a in usable)
    pool = [a for a in usable if {"exact": 0, "coarser": 1}[a["place_match"]] == best_rank]
    pool.sort(key=lambda a: -a["share"])
    top = pool[0]
    tied = [a["form"] for a in pool[1:] if top["share"] - a["share"] < 0.05]
    out.update(status="option", form=top["form"], evidence=pool[:4],
               reasons=out["reasons"] + [
                   f"{top['form']!r}: {top['share']:.1%} of the answers in {top['locality']} "
                   f"({top['source']['citation'].split('.')[0]}; {top['modality']}; {top['evidence_level']}, "
                   f"{top['review_status']})"] + ([f"close to {tied}: no clear preference"] if tied else []))
    if tied:
        out["status"] = "ambiguous"
    return out


SURFACE_MATCH = ("surface form found in the text; whether the text uses it for this referent (its sense) is not "
                 "checked: read the sentence before acting")


def in_text(text: str, place: str | None, directory: Path | None = None, period=None) -> list[dict]:
    """v0.14: the attested forms the text already uses, and what the atlas says about each referent in the requested
    place. Only referents with geographic data (a share, or presence by place since v0.20) are read; the author's
    form is kept unless the request asks for the place's form and the atlas has a clear option with its source.

    v0.20: ``period`` is the period the text is set in or written for; evidence outside it gives no option. Without
    it, each item says when its evidence is from. A form is matched on the surface only (``sense_checked`` False),
    and a form with other common senses is named in ``other_senses``.

    v0.22: evidence that ends before ``HISTORICAL_BEFORE`` is read only when the requested period is that old too or
    covers it, so a present-day text is never read through an old dictionary. Such an item gives the sense recorded then
    (``referent``) and ``recorded_here``: the forms the source records in the place, each with its date. It is
    presence, never an option."""
    when, where = resolve_period(period), resolve_place(place, directory)
    historical: set[str] = set()
    pool = [a for a in attestations(directory) if _readable(a, when)]
    found: dict[str, set] = {}
    names: dict[str, str] = {}
    spans: dict[str, list] = {}
    senses: dict[str, set] = {}
    folded = fold(text)
    for a in pool:
        if a["granularity"] == "country" or (a["share"] is None and a["set"] == "slang-attestations"):
            continue        # the dated slang lexicon has no place; ``temporal`` reads it
        if re.search(r"(?<!\w)" + re.escape(fold(a["form"])) + r"(?!\w)", folded):
            found.setdefault(a["referent_id"], set()).add(a["form"])
            names[a["referent_id"]] = a["referent"]
            spans.setdefault(a["referent_id"], []).append((a["period"].get("from"), a["period"].get("to")))
            senses.setdefault(a["referent_id"], set()).update(
                f for f in a.get("other_senses", []) if fold(f) == fold(a["form"]))
            if _historical(a["period"].get("to")):
                historical.add(a["referent_id"])
    out = []
    for ref in sorted(found):
        s = suggest(ref, place, period=period, directory=directory)
        years = [y for span in spans[ref] for y in span if y is not None]
        evidence_period = {"from": min(years), "to": max(years)} if years else None
        if period is None:
            s["reasons"].append(f"no period requested: the evidence is from {evidence_period['from']}-"
                                f"{evidence_period['to']}; give the period of the text for anything else"
                                if evidence_period else "no period requested, and the evidence has no date")
        here = {e["form"] for e in s["evidence"]}
        author = sorted(found[ref])
        if s["status"] == "option" and s["form"] in found[ref]:
            decision = "keep: the author's form is the most frequent attested form here"
        elif s["status"] == "option":
            decision = (f"option {s['form']!r} if the request asks for the place's form: cite the source and the "
                        "sample share; " + ("the author's form is attested here too" if set(author) & here
                                             else "the author's form has no share here"))
        elif s["status"] == "ambiguous":
            decision = "keep the author's form: the sample shows no clear preference here"
        else:
            decision = "keep the author's form: no usable evidence for this place and period"
        recorded = []
        if ref in historical:
            rows = {(a["form"], a["locality"].get("state"), a["period"]["from"], a["period"]["to"]) for a in pool
                    if a["referent_id"] == ref and _place_match(a, where)}
            recorded = [{"form": f, "state": uf, "from": lo, "to": hi, "in_period": bool(_overlaps(when, lo, hi))}
                        for f, uf, lo, hi in sorted(rows, key=str)]
            span = f"{evidence_period['from']}" if evidence_period["from"] == evidence_period["to"] else \
                f"{evidence_period['from']}-{evidence_period['to']}"
            decision = (f"keep the author's form; this referent is the sense recorded in {span}: check that the "
                        "sentence uses it")
            if recorded:
                decision += (f". Recorded here: {sorted({r['form'] for r in recorded})} (presence only, no frequency"
                             + ("" if any(r["in_period"] for r in recorded) else f"; {span}, not the period asked")
                             + "): name it only if the request asks for the place's word of that time")
        if senses[ref]:
            decision += f"; {sorted(senses[ref])} also name other things: check the sense first"
        extra = {"recorded_here": recorded} if ref in historical else {}
        out.append({"referent_id": ref, "referent": names[ref], **extra, "author_forms": author, "status": s["status"],
                    "form": s["form"], "decision": decision, "reasons": s["reasons"][-3:],
                    "evidence_period": evidence_period, "period": resolve_period(period),
                    "match": SURFACE_MATCH, "sense_checked": False, "other_senses": sorted(senses[ref]),
                    "evidence": [{"form": e["form"], "share": e["share"], "locality": e["locality"],
                                  "source": e["source"]["citation"].split(".")[0]} for e in s["evidence"]]})
    return out


def coverage(directory: Path | None = None) -> dict:
    """Per state and macro region: how many attestations and referents the atlas holds (unknown elsewhere)."""
    data = places(directory)
    by_state = {uf: {"attestations": 0, "referents": set(), "capital_only": True} for uf in data["states"]}
    by_macro = {m: {"attestations": 0, "referents": set()} for m in data["macro_regions"]}
    past: dict[str, dict] = {}
    for a in attestations(directory):
        loc = a["locality"]
        if _historical(a["period"].get("to")) and loc.get("state"):
            # v0.22: a record of 1889 says nothing about the state today, so it is counted apart
            h = past.setdefault(loc["state"], {"attestations": 0, "referents": set(), "periods": set()})
            h["attestations"] += 1
            h["referents"].add(a["referent_id"])
            h["periods"].add((a["period"]["from"], a["period"]["to"]))
            continue
        if loc.get("state"):
            by_state[loc["state"]]["attestations"] += 1
            by_state[loc["state"]]["referents"].add(a["referent_id"])
            if a["granularity"] != "capital":
                by_state[loc["state"]]["capital_only"] = False
        elif loc.get("macro_region"):
            by_macro[loc["macro_region"]]["attestations"] += 1
            by_macro[loc["macro_region"]]["referents"].add(a["referent_id"])
    fmt = lambda d: {k: {"attestations": v["attestations"], "referents": sorted(v["referents"])} for k, v in d.items()}
    states_without = sorted(uf for uf, v in by_state.items() if not v["attestations"])
    capital_only = sorted(uf for uf, v in by_state.items() if v["attestations"] and v["capital_only"])
    return {"kind": "voznativa.atlas_coverage", "schema_version": SCHEMA_VERSION, "states": fmt(by_state),
            "macro_regions": fmt(by_macro),
            "historical": {uf: {"attestations": h["attestations"], "referents": sorted(h["referents"]),
                                "periods": [list(p) for p in sorted(h["periods"])]} for uf, h in sorted(past.items())},
            "states_without_evidence": states_without,
            "states_with_capital_only": capital_only,
            "note": "a state without evidence is unknown to the atlas, not a place without variation; a state with "
                    "capital-only evidence is unknown outside its capital; ``historical`` counts dated records apart: "
                    "they do not cover the present"}


# ---------------------------------------------------------------- orthography (epochs)

@lru_cache(maxsize=2)
def _regimes(directory: str) -> dict:
    data = yaml.load((Path(directory) / "orthography.yml").read_text(encoding="utf-8"), Loader=YAML_LOADER)
    compiled = []
    for m in data["markers"]:
        if m["source"] not in data["sources"]:
            raise ValueError(f"orthography marker {m['id']}: unknown source {m['source']}")
        words = {w.lower() for w in m.get("words", [])}
        patterns = [re.compile(p, re.IGNORECASE) for p in m.get("patterns", [])]
        compiled.append((m, words, patterns))
    return {"sources": data["sources"], "markers": compiled}


def orthography(text: str, directory: Path | None = None) -> list[dict]:
    """Dated spelling markers found in ``text`` (word, marker, window, source, verification)."""
    reg = _regimes(str(directory or DATA))
    hits = []
    for m, words, patterns in reg["markers"]:
        found = []
        for w in re.finditer(r"[^\W\d_]+", text):
            if w.group(0).lower() in words:
                found.append(w.group(0))
        for p in patterns:
            found += [x.group(0) for x in p.finditer(text)]
        if found:
            src = reg["sources"][m["source"]]
            hits.append({"marker": m["id"], "regime": m["regime"], "valid_from": m.get("valid_from"),
                         "valid_until": m.get("valid_until"), "words": sorted(set(found)), "source": src["citation"],
                         "url": src["url"], "verification": src["verification"], "note": m.get("note")})
    return hits


def orthography_window(text: str, directory: Path | None = None) -> dict:
    """The years the text's spelling markers are compatible with (intersection), or a conflict."""
    hits = orthography(text, directory)
    lo = max([h["valid_from"] for h in hits if h["valid_from"]] or [None], key=lambda x: x or -1)
    hi = min([h["valid_until"] for h in hits if h["valid_until"]] or [None], key=lambda x: x or 10 ** 6)
    conflict = lo is not None and hi is not None and lo > hi
    return {"markers": hits, "compatible_from": lo, "compatible_until": hi, "mixed": conflict,
            "note": "a window from spelling only: an edition may modernize or archaize; mixed regimes can be a "
                    "modernized edition with kept quotations, a revision, or an inconsistency to ask about"}


def anachronisms(text: str, year: int, directory: Path | None = None) -> list[dict]:
    """Spelling markers whose window excludes ``year``: signals for the agent (CONTEXT_DEPENDENT), never errors.
    Legitimate reasons are listed with each one."""
    out = []
    for h in orthography(text, directory):
        before = h["valid_from"] is not None and year < h["valid_from"]
        after = h["valid_until"] is not None and year > h["valid_until"]
        if before or after:
            out.append(dict(h, year=year, status="CONTEXT_DEPENDENT",
                            reason=(f"spelling of the regime {h['regime']!r} ({h['valid_from'] or '…'}–"
                                    f"{h['valid_until'] or '…'}) in a text dated {year}"),
                            legitimate_if=["modernized or archaizing edition", "quotation of an older text",
                                           "European Portuguese", "proper name or title", "deliberate stylization"]))
    return out
