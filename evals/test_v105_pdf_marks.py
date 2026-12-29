"""v0.105: a comment on a PDF goes over the words it is about, and a PDF has the same short list as a Word file. Every text was made up."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v09_pdf import LINES_PAGE_1, LINES_PAGE_2, build_pdf, pypdf  # noqa: E402
from test_v055_pdf import draw  # noqa: E402
from test_v103_documents import command  # noqa: E402
from voznativa import documents, pdf, pdf_layout  # noqa: E402

SLIP = ["Os barco saiu cedo da foz e voltaram antes da chuva de ontem."]


@unittest.skipUnless(pypdf and pdf_layout.available(), "needs pypdf and pypdfium2")
class Marks(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.source = build_pdf(self.folder / "horta.pdf", [LINES_PAGE_1, LINES_PAGE_2, SLIP])
        self.copy = self.folder / "comentado.pdf"

    def marks(self, page):
        found = pypdf.PdfReader(str(self.copy)).pages[page - 1].get("/Annots") or []
        return [a.get_object() for a in found if a.get_object()["/Subtype"] == "/Highlight"]

    def under(self, page, mark):
        import pypdfium2
        document = pypdfium2.PdfDocument(str(self.copy))
        q = [float(v) for v in mark["/QuadPoints"]]
        text = document[page - 1].get_textpage()
        out = [text.get_text_bounded(q[i], q[i + 5] + 4, q[i + 2], q[i + 1] - 4).strip() for i in range(0, len(q), 8)]
        text.close()
        document.close()
        return out

    def test_the_words_are_highlighted_with_the_comment(self):
        report = pdf.annotate(self.source, [{"page": 3, "quote": "Os barco saiu", "text": "“Os barcos saíram”: são vários."}], self.copy, author="Revisão")
        self.assertEqual((report["highlights"], report["pages_annotated"]), (1, [3]))
        [mark] = self.marks(3)
        self.assertEqual((mark["/Contents"], mark["/T"]), ("“Os barcos saíram”: são vários.", "Revisão"))
        self.assertEqual(self.under(3, mark), ["Os barco saiu"])
        self.assertEqual(pdf.extract(self.copy)["elements"], pdf.extract(self.source)["elements"])

    def test_words_cut_at_the_end_of_a_line(self):
        pdf.annotate(self.source, [{"page": 1, "quote": "em planilhas semanais, conferidas", "text": "x"}], self.copy)
        self.assertEqual(self.under(1, self.marks(1)[0]), ["em planilhas sema", "naisconferidas"])     # the middle of the line has no hyphen and no comma

    def test_no_page_and_the_page_before(self):
        pdf.annotate(self.source, [{"quote": "controlador simples", "text": "x"}, {"page": 2, "quote": "antes da chuva", "text": "y"}], self.copy)
        self.assertEqual([len(self.marks(n)) for n in (1, 2, 3)], [0, 1, 1])

    def test_all_that_cannot_be_placed_is_said_and_nothing_is_written(self):
        with self.assertRaises(ValueError) as said:
            pdf.annotate(self.source, [{"page": 1, "quote": "planilhas", "text": "x"}, {"page": 1, "quote": "a horta do vizinho", "text": "x"}, {"page": 3, "quote": "barco", "text": "x"},
                                       {"page": 9, "quote": "barco", "text": "x"}, {"page": 1, "quote": " - ", "text": "x"}, {"page": 1, "quote": "colhei", "text": "x"}], self.copy)
        for part in ("5 of 6", "'planilhas' is 2 times on page 1: quote more words", "'a horta do vizinho' is 0 times", "page 9 does not exist", "no letters", "'colhei' is 0 times"):
            self.assertIn(part, str(said.exception))
        self.assertFalse(self.copy.exists())

    def test_notes_and_highlights_together_from_the_command(self):
        notes = self.folder / "notas.json"
        notes.write_text(json.dumps([{"page": 1, "text": "Texto claro."}, {"page": 3, "quote": "Os barco", "text": "Os barcos"}]), encoding="utf-8")
        code, said, _ = command("pdf", "annotate", str(self.source), str(notes), "--out", str(self.copy), "--author", "Banca")
        self.assertEqual((code, json.loads(said)["pages_annotated"], json.loads(said)["highlights"]), (0, [1, 3], 1))
        self.assertEqual(self.marks(3)[0]["/T"], "Banca")

    def test_line_numbers_and_the_next_page_do_not_get_in_the_way(self):
        rows = ["O barco saiu cedo da foz e a neblina", "cobria as duas margens do rio quando", "os remadores chegaram ao trapiche da", "vila velha sem falar com ninguém e a", "maré já tinha virado sobre as pedras"]
        end = ["do porto novo antes da chuva da tarde.", "A feira abriu depois do almoço."]
        first = [x for n, row in enumerate(rows, 11) for x in ((40, 800 - 20 * n, 11, str(n)), (72, 800 - 20 * n, 11, row))]
        source = draw(self.folder / "remo.pdf", [first, [(72, 780 - 20 * n, 11, row) for n, row in enumerate(end)]])
        report = pdf.annotate(source, [{"page": 1, "quote": "margens do rio quando os remadores", "text": "a"}, {"page": 1, "quote": "sobre as pedras do porto novo", "text": "b"}], self.copy)
        self.assertEqual((report["highlights"], report["pages_annotated"]), (2, [1, 2]))
        self.assertEqual([len(self.marks(n)) for n in (1, 2)], [2, 1])
        self.assertEqual(self.under(1, self.marks(1)[0]), ["margens do rio quando", "os remadores"])
        self.assertEqual(self.under(2, self.marks(2)[0]), ["do porto novo"])

    def test_the_lock_of_the_owner_is_not_taken_off(self):
        writer = pypdf.PdfWriter(clone_from=str(self.source))
        writer.encrypt("", "dono", algorithm="RC4-128", permissions_flag=pypdf.constants.UserAccessPermissions(4))
        locked = self.folder / "protegido.pdf"
        writer.write(str(locked))
        for note in ({"page": 1, "text": "x"}, {"page": 3, "quote": "Os barco", "text": "x"}):
            with self.assertRaisesRegex(ValueError, "protected by its owner"):
                pdf.annotate(locked, [note], self.copy)
        self.assertFalse(self.copy.exists())
        self.assertIn("pg3-p0", documents.listing(locked))

    def test_a_signed_file_is_said(self):
        from pypdf.generic import DictionaryObject, NameObject, NumberObject
        self.assertNotIn("signature", pdf.annotate(self.source, [{"page": 1, "text": "x"}], self.copy))
        writer = pypdf.PdfWriter(clone_from=str(self.source))
        writer._root_object[NameObject("/AcroForm")] = DictionaryObject({NameObject("/SigFlags"): NumberObject(3)})
        signed = self.folder / "assinado.pdf"
        writer.write(str(signed))
        self.assertIn("no longer valid", pdf.annotate(signed, [{"page": 1, "text": "x"}], self.folder / "outro.pdf")["signature"])

    def test_the_short_list(self):
        page = documents.listing(self.source, warnings=True)
        self.assertIn("O número depois de pg é a página.", page)
        self.assertIn("\npg1-p0 A horta escolar produziu 40 quilos", page)
        self.assertIn("\n[[EQ-1-1]] (equação, não revisado)", page)
        self.assertIn(f"\npg3-p0 {SLIP[0]}\n    ! “Os barco”", page)
        code, said, _ = command("pdf", "extract", str(self.source), "--from", "pg3-p0")
        self.assertEqual((code, "pg3-p0" in said, "pg1-p0" in said), (0, True, False))


if __name__ == "__main__":
    unittest.main()
