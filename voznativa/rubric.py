"""Rubric Engine (v0.8 CP11, ST-05): objective criteria with evidence, nothing graded.

Given a text and a ``document_profile``, the engine asks the Standards
Registry which source applies (``standards.resolve``) and goes through that
source's criteria:

* an **objective** criterion with a ``check`` is checked only when the
  source decision is ``APPLICABLE`` or ``APPLICABLE_UNVERIFIED`` **and** the
  criterion itself is at least ``SOURCE_CITED``; the result is ``MET`` or
  ``NOT_MET`` with evidence and offsets;
* anything else is ``NOT_ENFORCED`` with the reason (criterion only
  catalogued, source unknown or conflicted, no check defined);
* a **subjective** criterion is ``NEEDS_JUDGMENT``: listed for a person or a
  judge, never turned into a boolean or a score.

No total, no weight and no grade are computed: an official score belongs to
the official evaluators. Each result names its source, edition and validity.

Checks: ``word_range`` {min, max}, ``line_range`` {min, max} (non-empty
lines), ``required_sections`` [heading texts, case-insensitive]; v0.14: ``labelled_block_words``
{label, min, max}, ``labelled_list_count`` {label, separator, min, max}, ``required_labels`` [labels],
``forbidden_terms`` [terms].
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from . import standards
from .text import YAML_LOADER

ENFORCEABLE_SOURCE = ("APPLICABLE", "APPLICABLE_UNVERIFIED")
ENFORCEABLE_CRITERION = ("SOURCE_CITED", "VERIFIED")
_HEADING = re.compile(r"(?m)^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")


def _check(check: dict, text: str) -> tuple[bool, dict]:
    kind = check.get("type")
    if kind == "word_range":
        n = len(text.split())
        ok = (check.get("min") is None or n >= check["min"]) and (check.get("max") is None or n <= check["max"])
        return ok, {"words": n, "min": check.get("min"), "max": check.get("max")}
    if kind == "line_range":
        n = sum(1 for line in text.splitlines() if line.strip())
        ok = (check.get("min") is None or n >= check["min"]) and (check.get("max") is None or n <= check["max"])
        return ok, {"lines": n, "min": check.get("min"), "max": check.get("max")}
    if kind == "required_sections":
        found = {m.group(1).strip().casefold(): m.start() for m in _HEADING.finditer(text)}
        missing = [s for s in check.get("sections", []) if s.casefold() not in found]
        present = {s: found[s.casefold()] for s in check.get("sections", []) if s.casefold() in found}
        return not missing, {"missing": missing, "present_at": present}
    if kind == "labelled_block_words":
        block = _labelled_block(text, check["label"])
        if block is None:
            return False, {"label": check["label"], "found": False}
        n = len(block.split())
        ok = (check.get("min") is None or n >= check["min"]) and (check.get("max") is None or n <= check["max"])
        return ok, {"label": check["label"], "words": n, "min": check.get("min"), "max": check.get("max")}
    if kind == "labelled_list_count":
        block = _labelled_block(text, check["label"])
        if block is None:
            return False, {"label": check["label"], "found": False}
        items = [x.strip(" .") for x in re.split(check.get("separator", ";"), block) if x.strip(" .")]
        ok = (check.get("min") is None or len(items) >= check["min"]) and \
             (check.get("max") is None or len(items) <= check["max"])
        return ok, {"label": check["label"], "items": len(items), "min": check.get("min"), "max": check.get("max")}
    if kind == "required_labels":
        missing = [lab for lab in check["labels"] if _labelled_block(text, lab) is None]
        return not missing, {"missing": missing}
    if kind == "forbidden_terms":
        hits = sorted({m.group(0) for t in check["terms"]
                       for m in re.finditer(r"(?<!\w)" + re.escape(t) + r"(?!\w)", text, re.IGNORECASE)})
        return not hits, {"found": hits}
    raise ValueError(f"unknown check type {kind!r}")


def _labelled_block(text: str, label: str) -> str | None:
    """v0.14 (B5): the text after a line that starts with ``label`` ("RESUMO:", "Palavras-chave:"), up to the
    next blank line; the label line's own text after the colon counts. None when the label is absent."""
    pattern = re.compile(r"(?im)^\s*(?:\*\*|#+\s*)?" + re.escape(label) + r"\s*(?:\*\*)?\s*[:.\-–]?\s*(.*)$")
    m = pattern.search(text)
    if not m:
        return None
    rest = text[m.end():]
    end = re.search(r"\n\s*\n", rest)
    return (m.group(1) + " " + (rest[:end.start()] if end else rest)).strip()


def evaluate(text: str, profile: dict, entries: tuple[dict, ...] | None = None) -> dict:
    entries = standards.load() if entries is None else entries
    resolution = standards.resolve(profile, entries)
    by_id = {e["id"]: e for e in entries}
    sources = [by_id[i] for i in resolution.get("edition_found", resolution.get("selected", []))]
    results = []
    for source in sources:
        cite = {"source": source["id"], "edition": source["edition"], "validity": source["validity"],
                "source_verification": source["verification"]["status"]}
        for c in source["criteria"]:
            base = dict(cite, criterion=c["id"], kind=c["kind"], statement=c.get("statement"),
                        criterion_verification=c["verification"], **{k: c[k] for k in ("effect", "note", "weight") if c.get(k)})
            if c.get("effect") == "zero":                       # an agent could not tell which of the two it was
                base["effect_scope"] = "the whole text gets zero, not one criterion"
            # Evidence first, for every kind: an unverified criterion is not presented as applicable.
            if resolution["decision"] not in ENFORCEABLE_SOURCE:
                results.append(dict(base, status="NOT_ENFORCED",
                                    reason=f"source decision {resolution['decision']}: {resolution['reason']}"))
            elif c["verification"] not in ENFORCEABLE_CRITERION:
                results.append(dict(base, status="NOT_ENFORCED",
                                    reason=f"criterion only {c['verification']}: not verified in an official source"))
            elif c["kind"] == "subjective":
                results.append(dict(base, status="NEEDS_JUDGMENT",
                                    reason="subjective criterion: a person or a judge decides; no score is produced"))
            elif not c.get("check"):
                results.append(dict(base, status="NOT_ENFORCED", reason="no deterministic check defined"))
            else:
                ok, evidence = _check(c["check"], text)
                results.append(dict(base, status="MET" if ok else "NOT_MET", evidence=evidence))
    counts = {s: sum(r["status"] == s for r in results) for s in ("MET", "NOT_MET", "NOT_ENFORCED", "NEEDS_JUDGMENT")}
    return {"kind": "voznativa.rubric_report", "schema_version": 1, "profile": profile, "resolution": resolution,
            "criteria": results, "counts": counts,
            "note": "objective checks only where source and criterion are verified enough; subjective criteria are "
                    "listed, never scored; no total or official grade is produced"}


_NO_RULE = {
    "NOT_FOUND": "Não há regra registrada para este tipo de documento. Isso não quer dizer que nenhuma vale: procure o documento oficial ou peça à pessoa.",
    "NOT_APPLICABLE": "Não há regra registrada para esse ano.",
    "UNKNOWN": "Não há edição registrada para essa data ou esse ano.",
    "CONFLICTED": "Mais de uma edição vale nessa data. Pergunte à pessoa qual é a dela.",
}


_COUNTED = {"words": "palavras", "lines": "linhas", "items": "itens", "min": "mínimo", "max": "máximo", "missing": "falta", "label": "parte"}


@lru_cache(maxsize=1)
def _portuguese() -> dict[str, str]:
    table = yaml.load((Path(__file__).parent / "data" / "standards_pt.yml").read_text(encoding="utf-8"), Loader=YAML_LOADER)
    return {english: said for group in table.values() for english, said in group.items()}


def _said(sentence: str) -> str:
    """The rule in Portuguese; one of the person's own files (``--own``) is shown as it was written."""
    return _portuguese().get(sentence, sentence)


def _counted(evidence: dict) -> str:
    if evidence.get("found") is False:
        return f"{evidence['label']}: não encontrado no texto"
    found = evidence.get("found")
    if found:
        return "encontrado: " + ", ".join(found)
    return "; ".join(f"{_COUNTED.get(k, k)}: {', '.join(v) if isinstance(v, list) else v}" for k, v in evidence.items()
                     if v not in (None, []) and k != "present_at")


def page(report: dict, entries: tuple[dict, ...]) -> str:
    """v0.84: the report in one page for whoever reads the text; the JSON repeats the source in every criterion."""
    found = report["resolution"]
    by_id = {e["id"]: e for e in entries}
    if not found.get("selected"):
        out = [_NO_RULE.get(found["decision"], "A regra registrada não pode ser aplicada.") + " Não use a regra de outro ano nem responda de memória como se fosse a oficial."]
        if found.get("destinations"):
            out.append("Registradas só para estes destinos (--authority): " + "; ".join(found["destinations"]) + ".")
        years = sorted({c["event_year"] for c in found.get("candidates", []) if c.get("event_year")})
        if years:
            out.append(f"Anos registrados: {standards._ranges(years)} (--event-year).")
        return "\n".join(out)
    out = []
    for i in found["selected"]:
        e = by_id[i]
        out += [f"Vale: {e['title']} ({e['authority']}, edição {e['edition']}).", f"Documento oficial: {e['urls'].get('file') or e['urls']['official']}",
                f"Sobre a edição: {_said(e['validity'].get('note') or e['validity']['from'])}",
                "As frases abaixo são um RESUMO do VozNativa, não o texto do documento. Conte a regra com as suas palavras, sem aspas; para citar, abra o documento."]
    groups: dict[str, list[str]] = {}
    for c in report["criteria"]:
        effect = c.get("effect")
        line = f"- {_said(c['statement'])}" + (f" (peso oficial: {c['weight']})" if c.get("weight") else "") + (f" [{_said(effect)}]" if effect and (effect != "zero" or c["status"] in ("MET", "NOT_MET")) else "") + (f" (nota: {_said(c['note'])})" if c.get("note") else "")
        if c["status"] in ("MET", "NOT_MET"):
            counted = _counted(c["evidence"])
            groups.setdefault("Contado no texto, NÃO cumpre:" if c["status"] == "NOT_MET" else "Contado no texto, cumpre:", []).append(f"{line} ({counted})" if counted else line)
        elif effect == "zero":
            groups.setdefault("Dá zero na redação inteira, e só lendo se sabe:", []).append(line)
        elif c["status"] == "NEEDS_JUDGMENT":
            groups.setdefault("Outra consequência que o documento dá:" if effect else "O que se avalia lendo:", []).append(line)
        else:
            groups.setdefault("O programa não confere:", []).append(line)
    for title in ("Contado no texto, NÃO cumpre:", "Dá zero na redação inteira, e só lendo se sabe:", "Outra consequência que o documento dá:", "O que se avalia lendo:", "O programa não confere:", "Contado no texto, cumpre:"):
        if groups.get(title):
            out += ["", title] + groups[title]
    return "\n".join(out + ["", "Não dê nota nem estimativa de nota. O que não está nesta página o documento registrado não diz: não complete de memória."])
