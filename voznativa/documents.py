"""v0.103: a Word or PDF file read as text by the commands that only look at a text, ``diagnose`` and ``compare``.

Before, the text had to be copied into a ``.txt`` first; an agent did that by typing the document again, which costs time and may bring slips that are not the
author's. Here every paragraph keeps the name it has in ``docx extract`` ("p12", "footnotes:p3") or the page of the PDF, so that a warning says where it is.
"""
from __future__ import annotations

import re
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


_WHAT = {"heading": "título", "list_item": "item", "table_cell": "tabela", "footnote": "nota", "endnote": "nota de fim", "header": "cabeçalho", "footer": "rodapé", "comment": "comentário"}
_WHY = {"field": "campo automático", "text made by a field": "texto que o Word escreve sozinho", "outside the body: read only": "só leitura", "tab": "tabulação no meio", "line break": "quebra de linha",
        "image": "imagem", "equation": "equação", "text box": "caixa de texto", "tracked change": "alteração controlada", "content control": "controle de conteúdo", "nested paragraphs": "parágrafo dentro de outro"}
PAGE = 24_000                            # letters: the programs that run agents cut a longer answer


def listing(path: str | Path, start: str | None = None, warnings: bool = False, limit: int = PAGE) -> str:
    """v0.104: a Word file to be read by an agent: a line for each paragraph, with its id and what may not change in it, and its warnings below. A long document
    comes in pages; the last line says how to ask for the next."""
    from . import docx
    ir = docx.extract(path, other_parts=True)
    rows = [e for e in [*ir["elements"], *ir["other_parts"]] if e["text"].strip()]
    ids = [e["id"] for e in rows]
    if start is not None and start not in ids:
        raise ValueError(f"não há parágrafo com texto chamado {start}; eles vão de {ids[0]} a {ids[-1]}" if ids else "o arquivo não tem texto")
    found: dict[str, list[str]] = {}
    if warnings:
        from .diagnose import diagnose
        text, about = read(path)
        for d in diagnose(text)["diagnostics"]:
            where = place(about, d["start"])
            found.setdefault(where["paragraph"], []).append(_warning(text, d))
    unread = ir["coverage"]["not_read"]
    out = [f"{Path(path).name}: {len(rows)} parágrafos com texto. Entre colchetes, o que o parágrafo é e o que não pode mudar nele."]
    if unread:
        out.append("Não lido, conte à pessoa: " + "; ".join(unread))
    size, first = sum(map(len, out)), ids.index(start) if start is not None else 0
    for n, e in enumerate(rows[first:], first):
        block = _row(e) + "".join("\n    ! " + w for w in found.get(e["id"], []))
        if size + len(block) > limit and n > first:
            return "\n".join([*out, "", f"Faltam {len(rows) - n} parágrafos: repita com --from {e['id']}"])
        out.append(block)
        size += len(block) + 1
    return "\n".join(out)


def _row(e: dict) -> str:
    notes = [w for w in (_WHAT.get(e.get("kind") or e.get("type") or ""),) if w]
    if not e["editable"] and not e.get("in_place"):
        why = [r for r in e["protected_reasons"] if r != "mixed formatting"] or e["protected_reasons"]
        notes.append("fechado: " + ", ".join(_WHY.get(r, r) for r in why))
    elif e.get("fixed"):
        notes.append("não mude: " + " | ".join(e["fixed"]))
    return f"{e['id']}{' [' + '; '.join(notes) + ']' if notes else ''} {e['text'].strip()}"


def _warning(text: str, d: dict) -> str:
    said = text[d["start"]:d["end"]].replace("\n", " ")
    said = said if len(said) <= 60 else said[:57] + "..."
    fix = d.get("fix")
    return f"“{said}”" + (f" -> “{fix}”" if fix else ": " + re.split(r" \(|; ", d["message"].removeprefix(f"'{said}': "))[0]) + f" ({d['trust']})"


def place(about: dict, start: int) -> dict:
    """Where a letter of the text is: ``{"paragraph": "p12", "at": 40}`` in Word, ``{"page": 3}`` in a PDF."""
    first, name = about["places"][max(0, bisect_right(about["places"], start, key=lambda p: p[0]) - 1)]
    return {"page": name} if about["format"] == "pdf" else {"paragraph": name, "at": start - first}


def summary(about: dict) -> dict:
    return {k: about[k] for k in ("file", "format", "not_read")}
