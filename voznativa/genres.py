"""Open genre catalogue: conventions retrieved by resemblance, never a closed list (v0.14, B3).

A user may name any genre ("crônica de humor para newsletter", "roteiro de podcast sobre futebol", "ata de
condomínio"). ``resolve`` returns the catalogue entries the words resemble, with the reason: one for a
plain genre, several for a hybrid, none for something new (then the generic path: declare the hypothesis,
keep facts and voice, ask when a convention would change the decision). Entries are reference material for
the agent (E1, written for the project); they never accept, reject or edit a candidate. Genre is not theme,
channel, register or purpose: "notícia sobre poesia" is a news item.
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import yaml

from .text import YAML_LOADER, fold

DATA = Path(__file__).resolve().parent / "data" / "genres.yml"
REQUIRED = ("id", "family", "names", "keep", "legitimate", "risks", "fidelity")
_STOP = frozenset("de da do das dos para sobre com em a o as os um uma e ou no na nos nas por que".split())


def validate(data: dict) -> list[str]:
    problems = []
    if data.get("kind") != "voznativa.genre_catalogue" or data.get("schema_version") != 1:
        problems.append("unsupported kind or schema_version")
    seen = set()
    for n, e in enumerate(data.get("entries", [])):
        problems += [f"entries[{n}]: missing {k}" for k in REQUIRED if not e.get(k)]
        if e.get("id") in seen:
            problems.append(f"duplicate id {e.get('id')}")
        seen.add(e.get("id"))
    for k in ("keep", "risks", "note"):
        if not (data.get("generic") or {}).get(k):
            problems.append(f"generic needs {k}")
    return problems


@lru_cache(maxsize=2)
def _load(path: str) -> dict:
    data = yaml.load(Path(path).read_text(encoding="utf-8"), Loader=YAML_LOADER)
    problems = validate(data)
    if problems:
        raise ValueError(f"invalid genre catalogue: {problems}")
    return data


def catalogue(path: Path | None = None) -> dict:
    return _load(str(path or DATA))


def _tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", fold(text).replace("-", " ")) if t not in _STOP]


def resolve(genre_text: str | None, path: Path | None = None, limit: int = 3) -> dict:
    """Catalogue entries the free text resembles. A whole alias inside the text scores by its length (the
    longest, most specific alias wins: "artigo de opinião" over "artigo"); otherwise shared words count.
    The part of the text after "sobre"/"para" is theme or audience, not genre, and is not matched."""
    data = catalogue(path)
    out = {"kind": "voznativa.genre_resolution", "input": genre_text, "matches": [], "status": "unknown",
           "generic": data["generic"], "evidence_level": data["evidence_level"],
           "note": "reference for the agent, not a rule; the destination's own guide and the user's request win"}
    if not genre_text or not genre_text.strip():
        out["reason"] = "no genre given"
        return out
    head = re.split(r"\b(?:sobre|para|acerca de|a respeito de)\b", fold(genre_text))[0]
    head_tokens = set(_tokens(head))
    padded = " " + " ".join(_tokens(head)) + " "
    scored = []
    for e in data["entries"]:
        best, why = 0.0, None
        for name in e["names"]:
            nt = _tokens(name)
            if nt and " " + " ".join(nt) + " " in padded:
                score = 1.0 + len(nt)
                if score > best:
                    best, why = score, f"names {name!r}"
        if best == 0:
            # only the head noun of an alias counts ("relatório de obra" ~ relatório); a shared adjective
            # ("zine experimental" ~ "relatório experimental") is not a resemblance of genre
            shared = {_tokens(name)[0] for name in e["names"] if _tokens(name)} & head_tokens
            if shared:
                best, why = 0.5 * len(shared), f"shares the head word {sorted(shared)}"
        if best:
            scored.append((best, e, why))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        out["reason"] = "no entry resembles this genre: use the generic path and say the convention is unknown"
        return out
    top = scored[0][0]
    keep = [s for s in scored if s[0] >= top * 0.5][:limit]
    out["matches"] = [dict(e, score=round(s, 2), why=why) for s, e, why in keep]
    families = {e["family"] for _, e, _ in keep}
    out["status"] = "matched" if len(keep) == 1 else "hybrid" if len(families) > 1 else "ambiguous"
    if out["status"] != "matched":
        out["reason"] = ("several conventions apply: keep the strictest fidelity of the matches and say which "
                         "convention guided each choice")
    return out
