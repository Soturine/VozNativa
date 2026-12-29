"""Standards Registry and Applicability Resolver (v0.8 CP10, ST-01..ST-04).

Follows the Corpus Registry's conventions (one YAML per source in
``data/standards/``, strict validation, a status that needs evidence) for
editais, manuals, norms, rubrics and exam guides. Nothing here grades a
document; it answers "which rules apply to this document, from which source,
in which edition, and how sure are we".

* **Registry entry** (``voznativa.standard_source``): authority, series, title,
  official URL, edition, publication date, validity, the event and year it
  governs, document types, rights over the text (never redistributed),
  verification, and criteria (each with its own verification).
* **Verification ladder:** ``CATALOGUED`` (named, unchecked) ->
  ``SOURCE_CITED`` (official URL and publication date seen on the official
  page, dated) -> ``VERIFIED`` (also the sha256 of the official file, dated).
  ``STALE``, ``CONFLICTED`` and ``BLOCKED`` are explicit.
* **Applicability Resolver:** picks the edition *valid on the submission
  date* for the given authority, series, event year and document type -
  never the latest by default. Two valid editions of one series, or a
  source the resolver cannot date, give ``CONFLICTED`` or ``UNKNOWN`` with
  the reason; a source below ``SOURCE_CITED`` cannot make a rule applicable.

Without a ``document_profile`` nothing here runs: the plain analysis of a text
is unchanged (ST-04).
"""
from __future__ import annotations

import re
from datetime import date
from functools import lru_cache
from pathlib import Path

import yaml

from .text import YAML_LOADER

KIND = "voznativa.standard_source"
SCHEMA_VERSION = 1
REGISTRY_DIR = Path(__file__).resolve().parent / "data" / "standards"
CATEGORIES = ("edital", "manual", "norma", "rubrica", "template", "cartilha", "diretriz", "prova")
VERIFICATION = ("CATALOGUED", "SOURCE_CITED", "VERIFIED", "STALE", "CONFLICTED", "BLOCKED")
APPLICABLE_FROM = ("SOURCE_CITED", "VERIFIED")
TEXT_RIGHTS = ("metadata_only", "paraphrase_only", "open_licence", "unknown")
CRITERION_KINDS = ("objective", "subjective")
# NOT_FOUND (v0.14): no registered source for the document, which says nothing about its obligations;
# NOT_APPLICABLE: a source registered for the document type governs another event year.
DECISIONS = ("APPLICABLE", "APPLICABLE_UNVERIFIED", "UNKNOWN", "CONFLICTED", "STALE", "BLOCKED", "NOT_APPLICABLE",
             "NOT_FOUND")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,80}$")
# v0.14 (B5): an official page with no date of its own (journal guidelines) is dated by the day it was read
# ("access"): valid from then on, never before, and the resolver says the criteria must be rechecked.
# v0.81: "file" is the day the official file was closed and "address" the month in its official address, when no page says the day it came out
DATED_BY = ("publication", "access", "file", "address", "year")
# v0.14 (B5): the same decision in the vocabulary of template discovery
DISCOVERY = {"APPLICABLE": "CONFIRMED", "APPLICABLE_UNVERIFIED": "FOUND", "UNKNOWN": "PROBABLE",
             "NOT_FOUND": "NOT_FOUND", "CONFLICTED": "CONFLICTED", "STALE": "UNKNOWN", "BLOCKED": "UNKNOWN",
             "NOT_APPLICABLE": "NOT_APPLICABLE"}
REQUIRED = ("schema_version", "kind", "id", "authority", "series", "category", "title", "urls", "edition",
            "published", "validity", "applies_to", "rights", "verification", "criteria")


def _date(value) -> date | None:
    if isinstance(value, date):
        return value
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return date.fromisoformat(value)
    return None


def validate_entry(entry: dict) -> list[str]:
    """Problems that make an entry unusable (empty = usable)."""
    problems = [f"missing {k}" for k in REQUIRED if k not in entry]
    if problems:
        return problems
    if entry["kind"] != KIND or entry["schema_version"] != SCHEMA_VERSION:
        problems.append("unsupported kind or schema_version")
    if not isinstance(entry["id"], str) or not ID_RE.fullmatch(entry["id"]):
        problems.append("id must be lowercase letters, digits and hyphens")
    if entry["category"] not in CATEGORIES:
        problems.append(f"category must be one of {CATEGORIES}")
    official = (entry["urls"] or {}).get("official")
    if not isinstance(official, str) or not official.startswith("https://"):
        problems.append("urls.official must be an https URL")
    if _date(entry["published"]) is None:
        problems.append("published must be an ISO date")
    validity = entry["validity"] or {}
    start, end = _date(validity.get("from")), validity.get("until")
    if start is None:
        problems.append("validity.from must be an ISO date")
    if end is not None and _date(end) is None:
        problems.append("validity.until must be an ISO date or null")
    if start and _date(end) and _date(end) < start:
        problems.append("validity.until is before validity.from")
    applies = entry["applies_to"] or {}
    if not isinstance(applies.get("document_types"), list) or not applies["document_types"]:
        problems.append("applies_to.document_types must be a non-empty list")
    if applies.get("event_year") is not None and not isinstance(applies.get("event_year"), int):
        problems.append("applies_to.event_year must be an integer or null")
    # v0.84: a document without a year of its own, and the years for which an official source was seen to use it
    years = applies.get("event_years", [])
    if not isinstance(years, list) or not all(isinstance(y, int) for y in years) or (years and applies.get("event_year") is not None):
        problems.append("applies_to.event_years must be a list of integers, and only without event_year")
    if not isinstance(applies.get("requires_authority", False), bool):
        problems.append("applies_to.requires_authority must be true or false")
    rights = entry["rights"] or {}
    if rights.get("text") not in TEXT_RIGHTS:
        problems.append(f"rights.text must be one of {TEXT_RIGHTS}")
    if rights.get("text") != "open_licence" and entry.get("text"):
        problems.append("the source's text is not redistributable: keep metadata and paraphrased criteria only")
    ver = entry["verification"] or {}
    status = ver.get("status")
    if status not in VERIFICATION:
        problems.append(f"verification.status must be one of {VERIFICATION}")
    if status in ("SOURCE_CITED", "VERIFIED"):
        if _date(ver.get("checked_at")) is None:
            problems.append(f"{status} needs verification.checked_at")
        if not ver.get("evidence"):
            problems.append(f"{status} needs verification.evidence (what was seen, where)")
    if ver.get("dated_by", "publication") not in DATED_BY:
        problems.append(f"verification.dated_by must be one of {DATED_BY}")
    if ver.get("dated_by") == "access" and _date(entry["published"]) != _date((entry["validity"] or {}).get("from")):
        problems.append("a page dated by access is valid from the day it was read: validity.from must equal published")
    if status == "VERIFIED" and not re.fullmatch(r"[0-9a-f]{64}", str(ver.get("sha256") or "")):
        problems.append("VERIFIED needs the sha256 of the official file")
    if not isinstance(entry["criteria"], list):
        problems.append("criteria must be a list")
    else:
        seen = set()
        for n, c in enumerate(entry["criteria"]):
            where = f"criteria[{n}]"
            if not isinstance(c, dict) or not isinstance(c.get("id"), str):
                problems.append(f"{where} needs an id")
                continue
            if c["id"] in seen:
                problems.append(f"{where}: duplicate id {c['id']}")
            seen.add(c["id"])
            if c.get("kind") not in CRITERION_KINDS:
                problems.append(f"{where}: kind must be one of {CRITERION_KINDS}")
            if c.get("verification") not in VERIFICATION:
                problems.append(f"{where}: verification must be one of {VERIFICATION}")
            if c.get("weight") is not None and not c.get("weight_official"):
                problems.append(f"{where}: a weight is allowed only when the source states it (weight_official)")
            if c.get("kind") == "objective" and c.get("check") is not None and not isinstance(c["check"], dict):
                problems.append(f"{where}: check must be an object")
    return problems


def _iso_dates(value):
    """YAML reads 2026-09-18 as a date; keep ISO strings so entries are JSON-ready."""
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, dict):
        return {k: _iso_dates(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_iso_dates(v) for v in value]
    return value


def load(directory: Path | None = None) -> tuple[dict, ...]:
    directory = directory or REGISTRY_DIR
    return _load(str(directory))


def with_own(directory: Path | None) -> tuple[dict, ...]:
    """v0.81: the registry plus the user's own entries (the manual of a course, the notice of one exam), read from a folder outside the
    package. An entry that says ``replaces: <id>`` stands in the place of the registered one; without that, two entries valid for the same
    document stay CONFLICTED for a person to decide."""
    if directory is None:
        return load()
    if not Path(directory).is_dir():
        raise ValueError(f"no folder {directory}")
    own, known = _load(str(directory)), {e["id"] for e in load()}
    if unknown := [e["replaces"] for e in own if e.get("replaces") and e["replaces"] not in known]:
        raise ValueError(f"replaces names no registered source: {unknown}")
    gone = {e.get("replaces") for e in own}
    if same := sorted((known - gone) & {e["id"] for e in own}):
        raise ValueError(f"ids already registered: {same}; choose another id, and add replaces to stand in the place of the registered source")
    return tuple(e for e in load() if e["id"] not in gone) + own


def changes(old: dict, new: dict) -> dict:
    """v0.81: which criteria came in, left or changed between two editions, so that a rule of one year is not taken for a rule of another."""
    one, two = ({c["id"]: c for c in e["criteria"]} for e in (old, new))
    return {"from": old["id"], "to": new["id"], "same_series": (old["authority"], old["series"]) == (new["authority"], new["series"]),
            "came_in": [two[i] for i in two if i not in one], "left": [one[i] for i in one if i not in two],
            "changed": [{"id": i, "from": one[i]["statement"], "to": two[i]["statement"]} for i in one if i in two and one[i]["statement"] != two[i]["statement"]],
            "unchanged": [i for i in one if i in two and one[i]["statement"] == two[i]["statement"]]}


@lru_cache(maxsize=4)
def _load(directory: str) -> tuple[dict, ...]:
    entries, problems = [], []
    for path in sorted(Path(directory).glob("*.yml")):
        try:
            # a safe loader: tags such as !!python/object are refused, never constructed (v0.8 CP13); the C one is ten times faster (v0.81)
            entry = _iso_dates(yaml.load(path.read_text(encoding="utf-8"), Loader=YAML_LOADER))
        except yaml.YAMLError as error:
            problems.append(f"{path.name}: not valid YAML ({type(error).__name__})")
            continue
        found = validate_entry(entry) if isinstance(entry, dict) else ["not a mapping"]
        if isinstance(entry, dict) and entry.get("id") != path.stem:
            found.append("id must equal the file name")
        problems += [f"{path.name}: {p}" for p in found]
        entries.append(entry)
    ids = [e.get("id") for e in entries if isinstance(e, dict)]
    if len(ids) != len(set(ids)):
        problems.append("duplicate ids in the standards registry")
    if problems:
        raise ValueError("invalid standards registry: " + "; ".join(problems))
    return tuple(entries)


def _of_the_year(entry: dict, year: int) -> bool:
    applies = entry["applies_to"]
    return applies.get("event_year") == year or year in applies.get("event_years", [])


def _valid_on(entry: dict, day: date) -> bool:
    start = _date(entry["validity"]["from"])
    end = _date(entry["validity"].get("until"))
    applies = entry["applies_to"]
    years = [applies["event_year"]] if applies.get("event_year") else applies.get("event_years", [])
    if end is None and years:  # the rules of one exam never reach the exam of another year
        end = date(max(years), 12, 31)
    return start <= day and (end is None or day <= end)


def resolve(profile: dict, entries: tuple[dict, ...] | None = None, today: date | None = None) -> dict:
    """See ``_resolve``; adds ``discovery`` (the decision in template-discovery terms: CONFIRMED, FOUND,
    PROBABLE, NOT_FOUND, CONFLICTED, NOT_APPLICABLE, UNKNOWN) and the recheck note of undated pages."""
    entries = load() if entries is None else entries
    result = _resolve(profile, entries, today)
    result["discovery"] = DISCOVERY[result["decision"]]
    by_id = {e["id"]: e for e in entries}
    undated = [i for i in result.get("edition_found", []) if (by_id[i]["verification"].get("dated_by") == "access")]
    if undated:
        result["undated_sources"] = undated
        result["reason"] += ("; the official page has no date of its own: its criteria are as read on "
                             + ", ".join(str(by_id[i]["published"]) for i in undated) + " and must be rechecked")
    return result


def _resolve(profile: dict, entries: tuple[dict, ...] | None = None, today: date | None = None) -> dict:
    """Which registered sources apply to a document described by ``profile``:
    ``authority`` and ``series`` (or ``institution``), ``document_type``,
    ``event_year`` (optional) and ``submission_date`` (ISO; required - the
    edition is chosen by the date the document is for, never by recency - unless
    the year of the exam is given, which names the edition by itself: v0.81)."""
    entries = load() if entries is None else entries
    day = _date(profile.get("submission_date"))
    by_year = day is None and not profile.get("submission_date") and isinstance(profile.get("event_year"), int)
    if day is None and not by_year:
        return {"decision": "UNKNOWN", "selected": [], "reason": "submission_date is required to pick an edition",
                "candidates": []}
    doc_type = profile.get("document_type")
    of_type = [e for e in entries if doc_type in e["applies_to"]["document_types"]
               and (not profile.get("series") or e["series"] == profile["series"])]
    # a destination's own rules (one journal's guidelines) govern only documents sent there: without the
    # authority named they are listed as possible destinations, never applied to every document of the type
    if profile.get("authority"):
        for_type = [e for e in of_type if e["authority"] == profile["authority"]]
        destinations = []
    else:
        for_type = [e for e in of_type if not e["applies_to"].get("requires_authority")]
        destinations = sorted({e["authority"] for e in of_type if e["applies_to"].get("requires_authority")})
    candidates = [e for e in for_type if profile.get("event_year") is None
                  or e["applies_to"].get("event_year") in (None, profile["event_year"])]

    def _trail(found):
        return [{"id": e["id"], "edition": e["edition"], "validity": e["validity"],
                 "verification": e["verification"]["status"], "event_year": e["applies_to"].get("event_year")}
                for e in found]

    trail = _trail(candidates)
    if not for_type and destinations:
        return {"decision": "NOT_FOUND", "selected": [], "candidates": [], "destinations": destinations,
                "reason": "guidelines are registered only for specific destinations of this document type ("
                          + "; ".join(destinations) + "); name the destination with authority to apply one, or "
                          "find the official guide of the actual destination"}
    if not for_type:
        # v0.14 (A4): the registry's silence is not an answer about the document's obligations
        return {"decision": "NOT_FOUND", "selected": [], "candidates": [],
                "reason": "no registered source for this document type, authority and series; that is not "
                          "evidence that no norm applies: look for the destination's official guide or ask the "
                          "user for the norm and edition"}
    if not candidates:
        years = sorted({e["applies_to"].get("event_year") for e in for_type})
        return {"decision": "NOT_APPLICABLE", "selected": [], "candidates": _trail(for_type),
                "reason": f"the registered sources for this document type govern event year(s) {years}, not "
                          f"{profile['event_year']}; other norms may still apply"}
    valid = [e for e in candidates if (_of_the_year(e, profile["event_year"]) if by_year else _valid_on(e, day))]
    if not valid:
        return {"decision": "UNKNOWN", "selected": [], "candidates": trail,
                "reason": f"no registered edition {'names the year ' + str(profile['event_year']) if by_year else 'was valid on ' + day.isoformat()}; the newest edition is not "
                          "assumed to apply to an earlier or later document"}
    by_series: dict[tuple, list[dict]] = {}
    for e in valid:
        by_series.setdefault((e["authority"], e["series"]), []).append(e)
    conflicts = {k: v for k, v in by_series.items() if len(v) > 1}
    if conflicts:
        return {"decision": "CONFLICTED", "selected": [], "candidates": trail,
                "reason": "more than one edition of the same series is valid on that date: "
                          + "; ".join(f"{a}/{s}: {[e['id'] for e in v]}" for (a, s), v in conflicts.items())
                          + "; a person must decide (no silent choice)"}
    selected = [v[0] for v in by_series.values()]
    statuses = {e["verification"]["status"] for e in selected}
    if statuses & {"BLOCKED"}:
        decision = "BLOCKED"
    elif statuses & {"CONFLICTED"}:
        decision = "CONFLICTED"
    elif statuses & {"STALE"}:
        decision = "STALE"
    elif statuses <= {"VERIFIED"}:
        decision = "APPLICABLE"
    elif statuses <= set(APPLICABLE_FROM):
        decision = "APPLICABLE_UNVERIFIED"
    else:
        decision = "UNKNOWN"
    applicable = decision in ("APPLICABLE", "APPLICABLE_UNVERIFIED")
    return {"decision": decision, "selected": [e["id"] for e in selected] if applicable else [],
            "edition_found": [e["id"] for e in selected], "candidates": trail,
            "reason": {"APPLICABLE": f"edition {'of that year of the exam' if by_year else 'valid on the date'}, official file verified by hash",
                       "APPLICABLE_UNVERIFIED": "edition valid on the date, cited from the official page; the "
                                                "official file was not hashed, so criteria are not enforced as rules",
                       "UNKNOWN": "the only valid edition is merely catalogued: not enough evidence to apply it",
                       "STALE": "the source's verification is stale", "CONFLICTED": "the source is marked conflicted",
                       "BLOCKED": "the source is blocked"}[decision],
            "date": day.isoformat() if day else None}


def _ranges(years: list[int]) -> str:
    runs: list[list[int]] = []
    for y in sorted(set(years)):
        if runs and y == runs[-1][-1] + 1:
            runs[-1].append(y)
        else:
            runs.append([y])
    return ", ".join(str(r[0]) if len(r) == 1 else f"{r[0]}, {r[1]}" if len(r) == 2 else f"{r[0]} a {r[-1]}" for r in runs)


def listing(entries: tuple[dict, ...]) -> str:
    """v0.84: the registry in a line for each kind of document: which years, or which destinations, have a rule."""
    rows: dict[tuple, list[dict]] = {}
    for e in entries:
        applies = e["applies_to"]
        rows.setdefault((tuple(applies["document_types"]), None if applies.get("requires_authority") else e["authority"]), []).append(e)
    out = ["Tipo de documento e o que está registrado:"]
    for (types, authority), found in sorted(rows.items(), key=lambda r: r[0][0]):
        years = [y for e in found for y in ([e["applies_to"]["event_year"]] if e["applies_to"].get("event_year") else e["applies_to"].get("event_years", []))]
        if authority is None:
            said = "só para estes destinos, com --authority: " + "; ".join(f"{e['authority']} ({e['edition']})" for e in found)
        elif years:
            said = f"provas de {_ranges(years)} ({authority})" if len(set(years)) > 1 else f"prova de {years[0]} ({authority})"
        else:
            said = f"{authority}, edição " + "; ".join(e["edition"] for e in found)
        out.append(f"- {', '.join(types)}: {said}")
    return "\n".join(out + ["", "Ano ou destino que não está aqui não tem regra registrada. Não use a de outro: procure o documento oficial ou peça à pessoa."])
