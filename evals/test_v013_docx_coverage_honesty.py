"""Integral round, DOCX audit (second pass): ``text_complete`` is never true while text of the package went unread.

v0.12 (D4) and CP3 counted unread text by the part's *file name* (``word/header1.xml``...), decoded every part
as UTF-8 with replacement and looked for paragraphs only under the ``w:`` prefix. Each of these let a document
with unread text report ``text_complete: true``:

* WordprocessingML bound to another prefix (``ns0:``, written by some XML libraries) or to the default
  namespace: no paragraph found, nothing counted as unread;
* a header, note or comment part encoded in UTF-16 (legal XML): decoded as garbage, zero paragraphs counted;
* a header under another name (part names are free in OOXML; the content type says what a part is);
* a chart or SmartArt part, or DrawingML text (``a:t``) inside the body: never counted.

Now every XML part of the package is decoded by its BOM or declaration and its text nodes are counted under
any prefix; a part is classified by its declared content type (the name only when none is declared). Text in
no extracted element makes ``text_complete`` false, with the part and the reason; a body whose
WordprocessingML prefix is not ``w`` is refused with an action instead of read as empty. Equations stay
"visual" as in v0.12 (they never made ``text_complete`` false). Fixtures are synthetic.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))

from voznativa import docx  # noqa: E402
from test_v012_documents import Fixture, body, write  # noqa: E402
from test_v09_docx import PARTS, W, para  # noqa: E402

MAIN = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
STRICT = "http://purl.oclc.org/ooxml/wordprocessingml/main"
HEADER_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"


def with_override(part: str, content_type: str) -> str:
    return PARTS["[Content_Types].xml"].replace(
        "</Types>", f'<Override PartName="/{part}" ContentType="{content_type}"/></Types>')


def header(text: str) -> str:
    return f'<?xml version="1.0" encoding="UTF-8"?><w:hdr {W}>{para(text)}</w:hdr>'


class Fixtures(Fixture):
    def coverage(self, name="d.docx", other_parts=False, **parts):
        return docx.extract(write(self.tmp / name, dict(PARTS, **parts)), other_parts=other_parts)["coverage"]

    def assertIncomplete(self, coverage, needle):
        self.assertFalse(coverage["text_complete"], coverage["not_read"])
        self.assertTrue(any(needle in n for n in coverage["not_read"]), coverage["not_read"])


class Control(Fixtures):
    def test_a_body_only_document_is_complete(self):
        cov = self.coverage()
        # the base fixture has a footer: without --other-parts it is unread, with it the document is complete
        self.assertIncomplete(cov, "word/footer1.xml")
        self.assertTrue(self.coverage(other_parts=True)["text_complete"])


class Prefixes(Fixtures):
    def test_another_prefix_for_wordprocessingml_is_refused_not_read_as_empty(self):
        doc = (f'<?xml version="1.0" encoding="UTF-8"?><ns0:document xmlns:ns0="{MAIN}"><ns0:body><ns0:p><ns0:r>'
               '<ns0:t>O prazo vence na sexta.</ns0:t></ns0:r></ns0:p></ns0:body></ns0:document>')
        with self.assertRaisesRegex(docx.DocxError, "prefix"):
            docx.extract(write(self.tmp / "ns0.docx", dict(PARTS, **{"word/document.xml": doc})))

    def test_the_default_namespace_is_refused_too(self):
        doc = (f'<?xml version="1.0" encoding="UTF-8"?><document xmlns="{MAIN}"><body><p><r><t>O prazo vence na '
               'sexta.</t></r></p></body></document>')
        with self.assertRaisesRegex(docx.DocxError, "prefix"):
            docx.extract(write(self.tmp / "default.docx", dict(PARTS, **{"word/document.xml": doc})))

    def test_strict_conformance_with_the_w_prefix_is_read_and_named(self):
        doc = body(para("O prazo vence na sexta.")).replace(MAIN, STRICT)
        ir = docx.extract(write(self.tmp / "strict.docx", dict(PARTS, **{"word/document.xml": doc})))
        self.assertEqual([e["text"] for e in ir["elements"]][0], "O prazo vence na sexta.")
        self.assertEqual(ir["coverage"]["conformance"], "strict")


class Encodings(Fixtures):
    def test_a_utf16_header_counts_as_text_and_is_read_with_other_parts(self):
        raw = header("Cooperativa Horta Viva").replace('encoding="UTF-8"', 'encoding="UTF-16"')
        data = b"\xff\xfe" + raw.encode("utf-16-le")
        path = write(self.tmp / "u16.docx", PARTS, raw={"word/header1.xml": data})
        self.assertIncomplete(docx.extract(path)["coverage"], "word/header1.xml")
        ir = docx.extract(path, other_parts=True)
        self.assertIn("Cooperativa Horta Viva", [e["text"] for e in ir["other_parts"]])

    def test_an_undecodable_part_is_unread_never_complete(self):
        path = write(self.tmp / "bad.docx", PARTS, raw={"word/header1.xml": b"<w:hdr>\xff\xfe\xfa caf\xe9</w:hdr>"})
        self.assertIncomplete(docx.extract(path, other_parts=True)["coverage"], "word/header1.xml")


class PartsByContentType(Fixtures):
    def test_a_header_under_another_name_is_found_by_its_content_type(self):
        name = "word/cabecalho-a.xml"
        parts = {"[Content_Types].xml": with_override(name, HEADER_TYPE), name: header("Cooperativa Horta Viva")}
        self.assertIncomplete(self.coverage(**parts), name)
        ir = docx.extract(write(self.tmp / "named.docx", dict(PARTS, **parts)), other_parts=True)
        self.assertIn("Cooperativa Horta Viva", [e["text"] for e in ir["other_parts"]])
        self.assertEqual(next(e for e in ir["other_parts"] if e["part"] == name)["kind"], "header")

    def test_chart_and_diagram_text_is_counted_as_unread(self):
        chart = ('<?xml version="1.0" encoding="UTF-8"?><c:chartSpace xmlns:c="http://schemas.openxmlformats.org/'
                 'drawingml/2006/chart" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><c:chart>'
                 '<c:title><c:tx><c:rich><a:p><a:r><a:t>Colheita por mês</a:t></a:r></a:p></c:rich></c:tx>'
                 '</c:title></c:chart></c:chartSpace>')
        cov = self.coverage(other_parts=True, **{"word/charts/chart1.xml": chart})
        self.assertIncomplete(cov, "word/charts/chart1.xml")

    def test_drawing_text_inside_the_body_is_counted_as_unread(self):
        shape = ('<w:p><w:r><w:drawing><wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/'
                 'wordprocessingDrawing"><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                 '<a:graphicData><a:p><a:r><a:t>Só sócios votam</a:t></a:r></a:p></a:graphicData></a:graphic>'
                 '</wp:inline></w:drawing></w:r></w:p>')
        cov = self.coverage(other_parts=True, **{"word/document.xml": body(para("Ata."), shape)})
        self.assertIncomplete(cov, "drawing")

    def test_metadata_is_listed_but_does_not_decide_completeness(self):
        core = ('<?xml version="1.0" encoding="UTF-8"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/'
                'package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Ata'
                '</dc:title></cp:coreProperties>')
        cov = self.coverage(other_parts=True, **{"docProps/core.xml": core})
        self.assertTrue(cov["text_complete"], cov["not_read"])


class DataBoundContentControl(Fixtures):
    def test_a_paragraph_bound_to_custom_xml_is_protected_and_cannot_be_applied(self):
        bound = ('<w:sdt><w:sdtPr><w:dataBinding w:xpath="/ata/local" w:storeItemID="{00000000-0000-0000-0000-'
                 '000000000001}"/></w:sdtPr><w:sdtContent>' + para("Sede da cooperativa") + '</w:sdtContent></w:sdt>')
        free = '<w:sdt><w:sdtPr><w:alias w:val="livre"/></w:sdtPr><w:sdtContent>' + para("Texto livre") + \
               '</w:sdtContent></w:sdt>'
        path = write(self.tmp / "sdt.docx", dict(PARTS, **{"word/document.xml": body(bound, free)}))
        elements = {e["text"]: e for e in docx.extract(path)["elements"]}
        self.assertFalse(elements["Sede da cooperativa"]["editable"])
        self.assertIn("data-bound content control", elements["Sede da cooperativa"]["protected_reasons"])
        self.assertTrue(elements["Texto livre"]["editable"], "an unbound content control is not protected by this")
        with self.assertRaisesRegex(docx.DocxError, "data-bound"):
            docx.apply(path, {elements["Sede da cooperativa"]["id"]: "Outra sede"}, self.tmp / "out.docx")


if __name__ == "__main__":
    unittest.main()
