"""v0.103: a Word or PDF file read as text by the commands that only look at a text, ``diagnose`` and ``compare``.

Before, the text had to be copied into a ``.txt`` first; an agent did that by typing the document again, which costs time and may bring slips that are not the
author's. Here every paragraph keeps the name it has in ``docx extract`` ("p12", "footnotes:p3") or the page of the PDF, so that a warning says where it is.
"""
from __future__ import annotations

from bisect import bisect_right
from pathlib import Path

FORMATS = (".docx", ".pdf")
_ASIDE = ("comment", "glossary")         # what somebody else said beside the text, and building blocks nobody sees


def is_document(path: str) -> bool:
    return str(path).lower().endswith(FORMATS)


def read(path: str | Path) -> tuple[str, dict]:
    """(text, about): the paragraphs with a blank line between them, and ``about`` with ``file``, ``format``, ``not_read`` and the ``places``, (start, name)."""
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        from . import pdf
        ir = pdf.extract(path)
        found, unread = [(e["page"], e["text"]) for e in ir["elements"]], list(ir["coverage"]["not_read"])
    else:
        from . import docx
        ir = docx.extract(path, other_parts=True)
        others = ir["other_parts"]
        found = [(e["id"], e["text"]) for e in [*ir["elements"], *(e for e in others if e["kind"] not in _ASIDE)]]
        unread = list(ir["coverage"]["not_read"]) + sorted({f"{e['part']}: {e['kind']}, left aside" for e in others if e["kind"] in _ASIDE})
    places, blocks, at = [], [], 0
    for name, text in found:
        if text.strip():
            places.append((at, name))
            blocks.append(text)
            at += len(text) + 2
    if not blocks:
        raise ValueError(f"{path.name} has no text that can be read" + (f": {'; '.join(unread)}" if unread else ""))
    return "\n\n".join(blocks) + "\n", {"file": path.name, "format": path.suffix.lower()[1:], "not_read": unread, "places": places}


def place(about: dict, start: int) -> dict:
    """Where a letter of the text is: ``{"paragraph": "p12", "at": 40}`` in Word, ``{"page": 3}`` in a PDF."""
    first, name = about["places"][max(0, bisect_right(about["places"], start, key=lambda p: p[0]) - 1)]
    return {"page": name} if about["format"] == "pdf" else {"paragraph": name, "at": start - first}


def summary(about: dict) -> dict:
    return {k: about[k] for k in ("file", "format", "not_read")}
