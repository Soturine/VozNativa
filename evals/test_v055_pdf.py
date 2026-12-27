"""v0.55: what of a PDF is text of the document, and what is a header, a line number or a table.

The pages are drawn here, each line at its place, about an invented report on a bicycle workshop. ``pypdf`` draws them and
``pypdfium2`` reads them; without both the tests are skipped (the suite against the wheel installs neither).
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

try:
    import pypdf
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
except ImportError:
    pypdf = None

from voznativa import longform, pdf, pdf_layout  # noqa: E402

FULL = ["A oficina comunitária recebeu trinta bicicletas no primeiro mês do ano e", "devolveu vinte e duas aos donos antes do fim do prazo combinado com eles"]


def draw(path: Path, pages: list[list[tuple[float, float, float, str]]]) -> Path:
    """Each item is (x, y, size, text)."""
    writer = pypdf.PdfWriter()
    font = writer._add_object(DictionaryObject({
        NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Courier"), NameObject("/Encoding"): NameObject("/WinAnsiEncoding")}))
    for items in pages:
        page = writer.add_blank_page(595, 842)
        body = b" ".join(b"BT /F1 %d Tf %d %d Td (" % (size, x, y) + text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                         .encode("cp1252") + b") Tj ET" for x, y, size, text in items)
        stream = DecodedStreamObject()
        stream.set_data(body)
        page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        page[NameObject("/Contents")] = writer._add_object(stream)
    with open(path, "wb") as fh:
        writer.write(fh)
    return path


@unittest.skipIf(pypdf is None or not pdf_layout.available(), "optional dependencies pypdf and pypdfium2 not installed")
class Layout(unittest.TestCase):
    def extract(self, pages):
        with tempfile.TemporaryDirectory() as tmp:
            return pdf.extract(draw(Path(tmp) / "oficina.pdf", pages))

    def paragraphs(self, ir):
        return [e["text"] for e in ir["elements"] if e["editable"]]

    def test_a_header_and_a_page_number_stay_out_of_the_text(self):
        pages = [[(72, 800, 10, "Relatório da oficina de bicicletas"), (72, 700, 10, FULL[0]), (72, 686, 10, FULL[1]), (72, 672, 10, f"na semana {n}."),
                  (300, 40, 10, str(n))] for n in (1, 2, 3)]
        ir = self.extract(pages)
        self.assertEqual([" ".join(FULL) + f" na semana {n}." for n in (1, 2, 3)], self.paragraphs(ir))
        self.assertEqual(3, sum(a["text"] == "Relatório da oficina de bicicletas" for a in ir["set_aside"]))
        self.assertEqual("pypdfium2", ir["source"]["reader"])

    def test_the_line_numbers_of_a_manuscript_stay_out_of_the_sentence(self):
        lines = [FULL[0], FULL[1], "e guardou as outras oito no galpão da rua de trás até que as peças novas", "chegassem da fábrica, o que",
                 "só aconteceu em março."]
        ir = self.extract([[item for n, line in enumerate(lines) for item in ((40, 700 - 14 * n, 8, str(n + 1)), (72, 700 - 14 * n, 10, line))]])
        self.assertEqual(5, sum(a["kind"] == "line_number" for a in ir["set_aside"]))
        self.assertIn("combinado com eles e guardou as outras", " ".join(self.paragraphs(ir)))

    def test_defect_lines_that_all_begin_at_different_places(self):
        """Centred or drifting text has no left edge; the reader stopped with an error and the PDF was "unreadable"."""
        lines = [FULL[0][:40 + 2 * n] for n in range(12)]
        ir = self.extract([[(200 - 7 * n, 700 - 14 * n, 10, line) for n, line in enumerate(lines)]])
        self.assertIn(lines[5], " ".join(self.paragraphs(ir)))

    def test_a_table_is_protected_and_keeps_its_rows(self):
        rows = [("Peça", "Janeiro", "Março"), ("Pneu", "12", "31"), ("Corrente", "7", "9"), ("Freio", "15", "4")]
        page = [(72, 740, 10, FULL[0]), (72, 726, 10, FULL[1] + "."), (72, 690, 10, "Tabela 1. Peças trocadas")]
        page += [(x, 670 - 14 * n, 10, cell) for n, row in enumerate(rows) for x, cell in zip((72, 250, 400), row)]
        page += [(72, 580, 10, FULL[0]), (72, 566, 10, FULL[1] + " de novo.")]
        ir = self.extract([page])
        table, = [p for p in ir["protected"] if p["kind"] == "table"]
        self.assertIn("Corrente | 7 | 9", table["text"])
        self.assertFalse(any("Corrente" in t for t in self.paragraphs(ir)))
        self.assertIn("Tabela 1. Peças trocadas", self.paragraphs(ir))

    def test_a_paragraph_goes_on_over_two_columns(self):
        left = ["A oficina comunitária recebeu", "trinta bicicletas no primeiro", "mês do ano e devolveu quase"]
        right = ["todas aos donos antes do fim", "do prazo combinado.", "O galpão ficou vazio em maio,", "e a rua ganhou uma vaga nova."]
        ir = self.extract([[(60, 700 - 14 * n, 10, t) for n, t in enumerate(left)] + [(320, 700 - 14 * n, 10, t) for n, t in enumerate(right)]])
        self.assertEqual([" ".join(left + right[:2]), " ".join(right[2:])], self.paragraphs(ir))

    def test_nothing_is_dropped_in_silence(self):
        page = [(72, 800, 10, "Cabeçalho repetido"), (72, 700, 10, FULL[0]), (72, 686, 10, FULL[1]), (72, 40, 8, "Nota de rodapé solta")]
        ir = self.extract([page, page, page])
        kept = "".join(e["text"] for e in ir["elements"] if e["editable"]) + "".join(p["text"] for p in ir["protected"] + ir["set_aside"])
        letters = lambda s: sorted(c for c in s if c.isalpha())  # noqa: E731
        self.assertEqual(letters("".join(t for *_, t in page * 3)), letters(kept))


class LinesOfText(unittest.TestCase):
    def test_the_item_of_a_list_is_not_code(self):
        for line in ("revisar os freios e a corrente;", "como já se viu (Prado & Leme, 2015;", "e guardar as peças no galpão;"):
            self.assertEqual("text", pdf._line_kind(line), line)
        for line in ("int litros = 5;", "total = soma(a, b);", "for (;;) {"):
            self.assertEqual("code", pdf._line_kind(line), line)

    def test_a_sentence_with_statistics_is_not_an_equation(self):
        self.assertEqual("text", pdf._line_kind("p=0,02) e da carga de trabalho (2,4±0,4 vs. 2,8±0,8 kg; p=0,02)."))
        self.assertEqual("equation", pdf._line_kind("y = 2x + 3"))

    def test_a_narrow_column_is_not_verse(self):
        column = ("a oficina recebeu trinta bici-\ncletas no primeiro mês do ano\ne devolveu quase todas antes\ndo prazo que tinha combinado\n"
                  "com os donos, que voltaram")
        self.assertEqual("prose", longform._kind(column))
        self.assertEqual("prose", longform._kind(column.replace("bici-\ncletas", "rodas\nvelhas")))

    def test_verse_is_still_verse(self):
        for poem in ("Passa a roda na ladeira,\nPassa o vento no portão,\nPassa a tarde na poeira\nQue levanto deste chão.",
                     "a roda\nsobe a ladeira devagar\ne ninguém\nno portão espera por ela"):
            self.assertEqual("verse", longform._kind(poem))


class WithoutPositions(unittest.TestCase):
    def test_repeated_edge_lines_are_set_aside(self):
        pages = [f"Relatório da oficina, p. {n}\nO galpão recebeu as peças da semana {n}.\n\nFim." for n in range(1, 6)]
        blocks, aside = pdf._blocks_of_text(pages)
        self.assertEqual(5, sum("Relatório" in a["text"] for a in aside))
        self.assertFalse(any("Relatório" in line for b in blocks for line in b["lines"]))

    @unittest.skipIf(pypdf is None, "optional dependency pypdf not installed")
    def test_the_other_reader_says_what_it_does_not_see(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(pdf_layout, "available", return_value=False):
            ir = pdf.extract(draw(Path(tmp) / "oficina.pdf", [[(72, 700, 10, FULL[0])]]))
        self.assertEqual("pypdf", ir["source"]["reader"])
        self.assertTrue(any("pypdfium2 is not installed" in x for x in ir["limits"]))


if __name__ == "__main__":
    unittest.main()
