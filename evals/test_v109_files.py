"""v0.109: damaged files, files of other formats, files open in another program. Every text was made up."""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v055_pdf import draw  # noqa: E402
from test_v099_docx_inplace import build, run  # noqa: E402
from test_v101_docx_notes import SECOND, with_notes  # noqa: E402
from test_v103_documents import command  # noqa: E402
from voznativa import docx, files  # noqa: E402

SAID = "A pesca não começou às seis, e o irmão ficou no cais."


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def file(self, name: str, data: bytes) -> str:
        (self.folder / name).write_bytes(data)
        return str(self.folder / name)

    def package(self, name: str, **parts: str) -> str:
        with zipfile.ZipFile(self.folder / name, "w") as z:
            for part, text in parts.items():
                z.writestr(part.replace("__", "/").replace("_xml", ".xml"), text)
        return str(self.folder / name)

    def word(self, change=None, part: str = "word/document.xml") -> Path:
        source, out = build(self.folder, "<w:p>" + run(SAID) + "</w:p>", "<w:p>" + run("O barco voltou.") + "</w:p>"), self.folder / "outro.docx"
        with zipfile.ZipFile(source) as a, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as b:
            for name in a.namelist():
                data = change(a.read(name)) if change and name == part else a.read(name)
                if data is not None:
                    b.writestr(name, data)
        return out

    def refused(self, *args) -> str:
        code, out, err = command(*map(str, args))
        self.assertEqual((code, out), (64, ""), err)
        self.assertNotRegex(err, r"Traceback|Error\b")
        self.assertEqual(err.count("\n"), 1)
        return err

    def test_the_kind_is_told_by_what_the_file_holds(self):
        odt = {"mimetype": "application/vnd.oasis.opendocument.text", "content_xml": SAID}
        kinds = {"(.odt)": self.package("a.odt", **odt), "LibreOffice": self.package("a.docx", **odt), "apresentação": self.package("a.pptx", ppt__presentation_xml="<p/>"),
                 "planilha": self.package("a.xlsx", xl__workbook_xml="<p/>"), "RTF": self.file("a.rtf", b"{\\rtf1 Barco.}"), "é um RTF": self.file("b.docx", b"{\\rtf1 Barco.}"),
                 "senha": self.file("a.doc", bytes.fromhex("D0CF11E0A1B11AE1") + b"\0" * 99), "tire a senha": self.file("c.docx", bytes.fromhex("D0CF11E0A1B11AE1") + b"\0" * 99),
                 "imagem": self.file("a.png", b"\x89PNG\r\n\x1a\n" + b"\0" * 9), "um PDF": self.file("a.txt", b"%PDF-1.7\n"), "vazio": self.file("d.docx", b""),
                 "temporário": self.file("~$a.docx", b"\x05Barco" + b" " * 60), "página da internet": self.file("e.pdf", b"\r\n<!DOCTYPE html>\n<html><p>Entre com a senha</p></html>"), "baixe": self.file("e.docx", b"<html></html>"),
                 "documento do Word": self.package("a.docm", word__document_xml="<w/>")}
        for expected, path in kinds.items():
            with self.subTest(expected):
                self.assertIn(expected, self.refused("diagnose", path))

    def test_text_of_other_encodings_has_the_same_letters(self):
        plain = self.file("a.txt", (SAID + "\r\n").encode("utf-8"))
        for name, data in {"notepad": SAID.encode("cp1252"), "utf-16": SAID.encode("utf-16"), "utf-16 be": b"\xfe\xff" + SAID.encode("utf-16-be"), "bom": SAID.encode("utf-8-sig")}.items():
            with self.subTest(name), contextlib.redirect_stderr(io.StringIO()) as said:
                self.assertEqual(files.text(self.file("b.txt", data)), files.text(plain).rstrip("\n"))
                self.assertEqual("Windows-1252" in said.getvalue(), name == "notepad")

    def test_broken_utf8_is_not_read_as_something_else(self):
        self.assertIn("UTF-8", self.refused("diagnose", self.file("a.txt", SAID.encode("utf-8") + b"\xe3")))
        self.assertIn("UTF-8", self.refused("diagnose", self.file("b.bin", bytes(range(1, 256)))))

    def test_a_damaged_word_file_is_refused_whole(self):
        source = self.word()
        whole, at = source.read_bytes(), source.read_bytes().index(b"word/document.xml") + 40
        damaged = {"cut": whole[:len(whole) // 2], "flipped": whole[:at] + bytes(b ^ 0x5A for b in whole[at:at + 30]) + whole[at + 30:]}
        damaged |= {"xml cut": self.word(lambda b: b[:-40]).read_bytes(), "not utf-8": self.word(lambda b: b + b"\xff").read_bytes(), "no types": self.word(lambda b: None, "[Content_Types].xml").read_bytes()}
        for name, data in damaged.items():
            path = self.file("ruim.docx", data)
            with self.subTest(name):
                self.assertIn("danificado", self.refused("docx", "extract", path, "--list"))
                self.refused("diagnose", path)
                self.refused("compare", source, path)
                self.refused("docx", "comment", path, self.file("n.json", b'{"p0": "?"}'), "--out", self.folder / "copia.docx")
        self.assertFalse((self.folder / "copia.docx").exists())

    def test_a_damaged_note_is_said_and_the_body_is_read(self):
        source = with_notes(self.folder, SECOND)
        with zipfile.ZipFile(source) as z:
            parts = {n: z.read(n) for n in z.namelist()}
        parts["word/footnotes.xml"] = parts["word/footnotes.xml"][:-30]
        with zipfile.ZipFile(source, "w") as z:
            for name, data in parts.items():
                z.writestr(name, data)
        found = docx.extract(source, other_parts=True)
        self.assertIn("word/footnotes.xml: damaged: its text was not read", found["coverage"]["not_read"])
        self.assertEqual(([e["id"] for e in found["other_parts"]], len(found["elements"])), (["footer1:p0"], 2))

    def test_a_document_with_images_only_says_so(self):
        path = self.word(lambda b: re.sub(rb"<w:t[ >].*?</w:t>", b"", b))
        self.assertIn("dentro de imagem", command("docx", "extract", str(path), "--list")[1])

    def test_the_copy_has_the_right_name_and_a_folder(self):
        source, notes = self.word(), self.file("n.json", b'{"p0": "?"}')
        self.assertIn(".docx", self.refused("docx", "comment", source, notes, "--out", self.folder / "a.pdf"))
        self.assertIn("não existe", self.refused("docx", "comment", source, notes, "--out", self.folder / "falta" / "a.docx"))

    def test_the_list_of_the_agent_may_come_from_any_shell_and_a_slip_in_it_is_shown(self):
        source, out = self.word(), self.folder / "a.docx"
        notes = self.file("n.json", json.dumps({"p0": [["às seis", "não é às sete?"]]}, ensure_ascii=False).encode("utf-16"))
        self.assertEqual(command("docx", "comment", str(source), notes, "--out", str(out))[0], 0)
        err = self.refused("docx", "comment", source, self.file("m.json", b'{"p0":\n "o "barco" azul"}'), "--out", self.folder / "b.docx")
        self.assertIn("m.json: JSON inválido na linha 2, coluna 6", err)

    def test_a_list_in_another_shape_is_refused_with_the_right_one(self):
        source, pdf = self.word(), draw(self.folder / "a.pdf", [[(60, 700, 12, "O barco voltou ao cais.")]])
        for said in ('[]', '{}', '["a"]', '[{"text": "x"}]', '[{"page": "um", "text": "x"}]', '[{"page": 1}]', '"x"', 'null', '{"p0": 1}', '{"p0": null}', '{"p0": []}'):
            notes = self.file("n.json", said.encode())
            with self.subTest(said):
                self.refused("docx", "comment", source, notes, "--out", self.folder / "c.docx")
                self.assertIn('"quote"', self.refused("pdf", "annotate", pdf, notes, "--out", self.folder / "c.pdf"))
                if said.startswith("["):
                    self.assertIn('{"p3"', self.refused("docx", "apply", source, notes, "--out", self.folder / "c.docx"))

    def test_a_damaged_pdf_is_refused_by_every_command(self):
        whole = draw(self.folder / "a.pdf", [[(60, 700, 12, "O barco voltou ao cais.")]]).read_bytes()
        path, notes = self.file("b.pdf", whole[:len(whole) // 2]), self.file("n.json", b'[{"page": 1, "text": "?"}]')
        for args in (("diagnose", path), ("pdf", "extract", path, "--list"), ("pdf", "annotate", path, notes, "--out", self.folder / "c.pdf")):
            with self.subTest(args[0]):
                self.assertIn("danificado", self.refused(*args))

    def test_a_file_open_in_another_program(self):
        source, notes = self.word(), self.file("n.json", b'{"p0": "?"}')
        with mock.patch.object(os, "replace", side_effect=PermissionError(13, "in use", "x.partial", 5, "a.docx")):
            self.assertIn("aberto no Word", self.refused("docx", "comment", source, notes, "--out", self.folder / "a.docx"))
        self.assertEqual(list(self.folder.glob("*.partial")) + list(self.folder.glob(".*partial")), [])
        with mock.patch.object(files, "text", side_effect=PermissionError(13, "in use", str(self.folder / "a.txt"))):
            self.assertIn("aberto no Word", self.refused("diagnose", self.folder / "a.txt"))


if __name__ == "__main__":
    unittest.main()
