"""v0.56: two fonts of one size with boxes of different heights, and a "fi" with its bytes swapped, as some layout programs write them.

The page is drawn here, about an invented workshop.
"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

try:
    import pypdf
    from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject, NumberObject
except ImportError:
    pypdf = None

from voznativa import pdf, pdf_layout  # noqa: E402

LINES = ["A oficina recebeu trinta bicicletas no primeiro mes do ano e devolveu", "vinte e duas aos donos, com a \x01cha de cada uma, antes do \x01m do prazo",
         "que tinha combinado com eles, e guardou as outras oito no galpao da rua", "de tras, onde a \x01ta de borracha e as pecas novas ainda nao cabiam todas."]
SWAPPED = b"""/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapName /X def /CMapType 2 def
1 begincodespacerange <00> <FF> endcodespacerange
1 beginbfrange <20> <7E> <0020> endbfrange
1 beginbfchar <01> <66006900> endbfchar
endcmap CMapName currentdict /CMap defineresource pop end end"""


def draw(path: Path) -> Path:
    """The lines with a "fi" are in the font whose letters have a taller box."""
    writer = pypdf.PdfWriter()

    def name(x):
        return NameObject(x)

    def font(ascent: int, descent: int):
        cmap = DecodedStreamObject()
        cmap.set_data(SWAPPED)
        about = writer._add_object(DictionaryObject({
            name("/Type"): name("/FontDescriptor"), name("/FontName"): name("/Oficina"), name("/Flags"): NumberObject(32), name("/ItalicAngle"): NumberObject(0),
            name("/Ascent"): NumberObject(ascent), name("/Descent"): NumberObject(descent), name("/CapHeight"): NumberObject(600), name("/StemV"): NumberObject(80),
            name("/FontBBox"): ArrayObject(NumberObject(n) for n in (0, descent, 600, ascent))}))
        return writer._add_object(DictionaryObject({
            name("/Type"): name("/Font"), name("/Subtype"): name("/TrueType"), name("/BaseFont"): name("/Oficina"), name("/Encoding"): name("/WinAnsiEncoding"),
            name("/FirstChar"): NumberObject(0), name("/LastChar"): NumberObject(255), name("/Widths"): ArrayObject(NumberObject(600) for _ in range(256)),
            name("/FontDescriptor"): about, name("/ToUnicode"): writer._add_object(cmap)}))
    page = writer.add_blank_page(595, 842)
    stream = DecodedStreamObject()
    stream.set_data(b" ".join(b"BT /%s 10 Tf 72 %d Td (" % (b"F2" if "\x01" in line else b"F1", 700 - 14 * n) + line.encode("cp1252") + b") Tj ET" for n, line in enumerate(LINES)))
    page[name("/Resources")] = DictionaryObject({name("/Font"): DictionaryObject({name("/F1"): font(800, -200), name("/F2"): font(1150, -350)})})
    page[name("/Contents")] = writer._add_object(stream)
    with open(path, "wb") as fh:
        writer.write(fh)
    return path


@unittest.skipIf(pypdf is None or not pdf_layout.available(), "optional dependencies pypdf and pypdfium2 not installed")
class OneSizeTwoFonts(unittest.TestCase):
    def test_defect_the_paragraph_stays_whole_and_its_words_readable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = draw(Path(tmp) / "oficina.pdf")
            sizes = {line.size for line in pdf_layout.read(path)[0][0]}
            ir = pdf.extract(path)
        self.assertEqual(1, len(sizes))
        self.assertEqual([" ".join(LINES).replace("\x01", "fi")], [e["text"] for e in ir["elements"] if e["editable"]])


if __name__ == "__main__":
    unittest.main()
