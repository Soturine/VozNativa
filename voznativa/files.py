"""v0.109: what a file is, by what it holds and not by its name, and the text of one that is not in UTF-8.

The files people have come from an old Notepad, from LibreOffice, from a download cut in the middle; the agent's own lists come from a shell that writes UTF-16.
What can be read with no doubt is read. The rest is refused in one line that says what the file is and what to do with it.
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

_SAVE = "abra no Word ou no LibreOffice, salve como .docx e use a cópia"
_HEADS = ((b"%PDF", "é um PDF", "use um nome terminado em .pdf"),
          (b"{\\rtf", "é um RTF", _SAVE),
          (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "é um arquivo antigo do Office (.doc) ou um documento com senha", "abra no Word ou no LibreOffice, tire a senha se houver, salve como .docx e use a cópia"),
          (b"\x89PNG", "é uma imagem", "o texto dentro de imagem não é lido"), (b"\xff\xd8\xff", "é uma imagem", "o texto dentro de imagem não é lido"),
          (b"GIF8", "é uma imagem", "o texto dentro de imagem não é lido"))
_PARTS = (("word/document.xml", "é um documento do Word", "use um nome terminado em .docx; se for .docm ou .dotx, salve como .docx"), ("ppt/", "é uma apresentação", "copie o texto dela para um .docx ou .txt"),
          ("xl/", "é uma planilha", "copie o texto dela para um .docx ou .txt"))


def told(path: str | Path) -> str | None:
    """What the file is and what to do, when it is of a kind that can be told by what it holds; else None."""
    path = Path(path)
    with open(path, "rb") as fh:
        head = fh.read(1024)
    if path.name.startswith("~$"):
        return f"{path.name}: é o arquivo temporário que o Word cria enquanto o documento está aberto; use o que tem o mesmo nome sem “~$”"
    if not head:
        return f"{path.name}: o arquivo está vazio (0 bytes); peça outra cópia"
    found = next(((what, advice) for start, what, advice in _HEADS if head.startswith(start)), None)
    if not found and path.suffix.lower() in (".docx", ".pdf") and re.match(rb"(?i)(?:\xef\xbb\xbf)?\s*<(?:!doctype html|html)", head):
        found = ("é uma página da internet salva com nome de documento", "baixe o arquivo de novo; o site pode ter pedido login ou mostrado um erro")
    if not found and head.startswith(b"PK"):
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                kind = z.read("mimetype")[:80] if "mimetype" in names else b""
        except Exception:  # noqa: BLE001 - zipfile, zlib and lzma raise many types on a damaged file
            return f"{path.name}: o arquivo está danificado ou incompleto; peça outra cópia, ou abra no Word e salve de novo"
        found = (("é um documento do LibreOffice (.odt)" if b"text" in kind else "é um arquivo do LibreOffice", _SAVE) if b"opendocument" in kind
                 else next(((what, advice) for part, what, advice in _PARTS if any(n.startswith(part) for n in names)), ("é um arquivo compactado (.zip)", "tire o documento de dentro dele")))
    return f"{path.name}: {found[0]}; {found[1]}" if found else None


def text(path: str | Path) -> str:
    """The text of a file that is not a document. UTF-8; UTF-16 when it is marked; Windows-1252 when it cannot be UTF-8 and has nothing a text would not have."""
    raw = Path(path).read_bytes()
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return _lines(raw.decode("utf-16"))
    other = told(path) if raw else None
    if other:
        raise ValueError(other)
    try:
        return _lines(raw.decode("utf-8-sig"))
    except UnicodeDecodeError as error:
        name, at = Path(path).name, error.start
        # a file in UTF-8 with a few broken bytes still has whole letters of two bytes; as Windows-1252 they would come out as "Ã£"
        if re.search(rb"[\xc3][\xa0-\xbf]", raw) or re.search(rb"[\x00-\x08\x0e-\x1f\x81\x8d\x8f\x90\x9d]", raw):
            raise ValueError(f"{name}: o arquivo não está em UTF-8 (byte inválido na posição {at}). Salve-o como UTF-8 e tente de novo.") from None
        sys.stderr.write(f"voznativa: {name} não está em UTF-8 e foi lido como Windows-1252; confira os acentos\n")
        return _lines(raw.decode("cp1252"))


def _lines(said: str) -> str:
    return said.replace("\r\n", "\n").replace("\r", "\n")       # as ``Path.read_text`` does


def place_for(output: Path, suffix: str) -> None:
    """Refuses a copy with the name of another format or in a folder that is not there."""
    if output.suffix.lower() != suffix:
        raise ValueError(f"a cópia tem de ter nome terminado em {suffix}, e não {output.suffix or 'sem extensão'}: {output.name}")
    if not output.parent.is_dir():
        raise ValueError(f"a pasta da cópia não existe: {output.parent}. Crie a pasta ou escolha outra")
