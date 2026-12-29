"""v0.99: a correction inside a Word paragraph that has italics, a note, a link or a citation field. Every text was made up."""
from __future__ import annotations

import random
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v09_docx import NS, PARTS  # noqa: E402
from voznativa import docx, docx_inplace  # noqa: E402

ITALIC, SUPER = "<w:rPr><w:i/></w:rPr>", '<w:rPr><w:vertAlign w:val="superscript"/></w:rPr>'


def run(text: str, look: str = "") -> str:
    return f'<w:r w:rsidR="00AB12CD">{look}<w:t xml:space="preserve">{text}</w:t></w:r>'


def field(result: str) -> str:
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> ADDIN CSL_CITATION {"id":1} </w:instrText></w:r>'
            f'<w:r><w:fldChar w:fldCharType="separate"/></w:r>{run(result)}<w:r><w:fldChar w:fldCharType="end"/></w:r>')


NOTE = f'<w:r>{SUPER}<w:footnoteReference w:id="2"/></w:r>'
THESIS = ('<w:p w14:paraId="0A0B0C0D"><w:pPr><w:jc w:val="both"/><w:rPr><w:i/></w:rPr></w:pPr>' + run("O conceito de ") + run("habitat", ITALIC) + run(" explica o tranporte dos ")
          + '<w:bookmarkStart w:id="0" w:name="a"/>' + run("peixe") + '<w:bookmarkEnd w:id="0"/>' + NOTE + run(" na foz ") + field("(MARES, 2020)") + run(".") + "</w:p>")
OLD = "O conceito de habitat explica o tranporte dos peixe na foz (MARES, 2020)."
CLOSED = {
    "a tab": "<w:p>" + run("Barco") + "<w:r><w:tab/><w:t>Dono</w:t></w:r></w:p>",
    "a tracked change": "<w:p>" + run("O barco ") + '<w:ins w:id="1" w:author="x">' + run("novo") + "</w:ins></w:p>",
    "an equation": "<w:p>" + run("Onde ") + "<m:oMath><m:r><m:t>x</m:t></m:r></m:oMath></w:p>",
    "a field that began before": '<w:p><w:r><w:fldChar w:fldCharType="end"/></w:r>' + run("O barco saiu") + "</w:p>",
    "only a link": '<w:p><w:hyperlink w:anchor="a">' + run("sumário") + "</w:hyperlink></w:p>",
}


def build(folder: str, *paragraphs: str) -> Path:
    path = Path(folder) / "tese.docx"
    space = NS + ' xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'
    with zipfile.ZipFile(path, "w") as z:
        for name, content in PARTS.items():
            z.writestr(name, content if name != "word/document.xml" else f'<?xml version="1.0" encoding="UTF-8"?>\n<w:document {space}><w:body>{"".join(paragraphs)}</w:body></w:document>')
    return path


def text_of(xml_p: str) -> str:
    return "".join(p["text"] for p in docx_inplace.pieces(xml_p))


class InPlace(unittest.TestCase):
    def test_the_middle_of_a_long_field_is_closed(self):
        """The reference list of Zotero is one field: it begins in the first entry and ends in the last, and Zotero writes all of it again."""
        first = '<w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText> ADDIN ZOTERO_BIBL </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>' + run("ALVES, B. Rios.") + "</w:p>"
        middle, plain = "<w:p>" + run("COSTA, D. ") + run("Redes", ITALIC) + run(".") + "</w:p>", "<w:p>" + run("DIAS, E. Barcos.") + "</w:p>"
        last = "<w:p>" + run("FARIA, G. Marés.") + '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>'
        with tempfile.TemporaryDirectory() as folder:
            source = build(folder, plain, first, middle, plain, last, plain)
            found = docx.extract(source)["elements"]
            self.assertEqual([bool(e["editable"] or e.get("in_place")) for e in found], [True, False, False, False, False, True])
            self.assertIn("text made by a field", found[3]["protected_reasons"])
            with self.assertRaises(docx.DocxError):
                docx.apply(source, {"p3": "DIAS, E. Canoas."}, Path(folder) / "copia.docx")

    def test_a_field_that_never_ends_closes_nothing_else(self):
        begin = '<w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r>' + run("O barco saiu.") + "</w:p>"
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(docx.extract(build(folder, begin, "<w:p>" + run("A rede ficou.") + "</w:p>"))["elements"][1]["editable"])

    def test_the_paragraph_of_a_thesis(self):
        with tempfile.TemporaryDirectory() as folder:
            source = build(folder, THESIS)
            element = docx.extract(source)["elements"][0]
            self.assertEqual((element["text"], element["editable"], element["in_place"], element["fixed"]), (OLD, False, True, ["(MARES, 2020)"]))
            new = OLD.replace("tranporte", "transporte").replace("peixe", "peixes")
            written = docx.apply(source, {"p0": new}, Path(folder) / "copia.docx")
            self.assertEqual((written["edited"], written["verified"]["status"]), (["p0"], "PASS"))
            with zipfile.ZipFile(Path(folder) / "copia.docx") as z:
                xml = z.read("word/document.xml").decode("utf-8")
            self.assertIn(THESIS.replace("tranporte", "transporte").replace(">peixe<", ">peixes<"), xml)      # nothing else changed

    def test_what_is_put_beside_the_italics_is_plain(self):
        self.assertIn(run("habitat", ITALIC) + run(", para o autor, explica o tranporte dos "), docx_inplace.edit(THESIS, OLD.replace("habitat", "habitat, para o autor,")))
        self.assertIn(run("habitats", ITALIC), docx_inplace.edit(THESIS, OLD.replace("habitat", "habitats")))

    def test_a_citation_and_two_formats_are_refused(self):
        long = "<w:p>" + run("O conceito de ") + run("habitat natural", ITALIC) + run(" explica o porto da vila.") + "</w:p>"
        for xml_p, new, said in ((THESIS, OLD.replace("2020", "2021"), "(MARES, 2020)"),
                                 (long, "O conceito de habitat vivo-mostra o porto da vila.", "two formats")):
            with self.subTest(new), self.assertRaises(docx_inplace.InPlaceError) as error:
                docx_inplace.edit(xml_p, new)
            self.assertIn(said, str(error.exception))

    def test_one_change_that_does_not_fit_leaves_the_others(self):
        with tempfile.TemporaryDirectory() as folder:
            source = build(folder, THESIS, "<w:p>" + run("O barco sairam cedo.") + "</w:p>")
            fit, kept = docx.fitting(source, {"p0": OLD.replace("2020", "2021"), "p1": "O barco saiu cedo."})
            self.assertEqual((list(fit), [k["id"] for k in kept]), (["p1"], ["p0"]))

    def test_what_stays_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            source = build(folder, *CLOSED.values())
            for name, element in zip(CLOSED, docx.extract(source)["elements"]):
                with self.subTest(name):
                    self.assertFalse(element["editable"] or element.get("in_place"))
                    with self.assertRaises(docx.DocxError):
                        docx.apply(source, {element["id"]: "Outro texto"}, Path(folder) / "copia.docx")

    def test_a_copy_with_the_citation_changed_fails_the_check(self):
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as other:
            source = build(folder, THESIS)
            for change, status in ((("MARES", "MARE"), "FAIL"), (("<w:i/></w:rPr><w:t", "<w:b/></w:rPr><w:t"), "FAIL"), (('w:id="2"', 'w:id="3"'), "FAIL"), (("na foz", "na barra"), "PASS")):
                with self.subTest(change):
                    self.assertEqual(docx.check(source, build(other, THESIS.replace(*change)))["status"], status)

    def test_whatever_is_written_reads_back_and_keeps_the_rest(self):
        """Paragraphs and changes drawn at random: each is refused, or gives the new text with the same skeleton."""
        rnd, words = random.Random(99), "rio barco rede maré peixe & <sal> foz, porto. vento ilha".split()
        written = refused = 0
        for _ in range(3000):
            parts, look = [], ["", ITALIC, "<w:rPr><w:b/></w:rPr>", '<w:rPr><w:lang w:val="pt-BR"/></w:rPr>']
            for _ in range(rnd.randint(1, 6)):
                said = docx_inplace.escape(rnd.choice(["", " "]) + " ".join(rnd.choices(words, k=rnd.randint(1, 4))) + rnd.choice(["", " "]))
                parts.append(rnd.choice([run(said, rnd.choice(look))] * 4 + [field(said), NOTE, f'<w:hyperlink w:anchor="a">{run(said)}</w:hyperlink>', '<w:proofErr w:type="spellStart"/>']))
            xml_p = "<w:p>" + "".join(parts) + "</w:p>"
            new = text_of(xml_p).split(" ")
            for _ in range(rnd.randint(1, 3)):
                at = rnd.randrange(len(new))
                new[at:at + rnd.randint(0, 2)] = rnd.choices(words, k=rnd.randint(0, 2))
                new = new or ["rio"]
            wanted = " ".join(new)
            try:
                got = docx_inplace.edit(xml_p, wanted)
            except docx_inplace.InPlaceError:
                refused += 1
                continue
            written += 1
            self.assertEqual((text_of(got), docx_inplace.skeleton(got)), (wanted, docx_inplace.skeleton(xml_p)))
        self.assertGreater(written, 1500)
        self.assertGreater(refused, 100)


if __name__ == "__main__":
    unittest.main()
