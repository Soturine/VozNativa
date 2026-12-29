"""v0.12 VN12-03/04: honest DOCX coverage, unsafe packages, and a delivered copy that is re-read before it exists.

Criteria D1-D6 of docs/releases/v0.12/PLAN.md. Every test protects a **capability** unless its docstring says
**mechanism**: any implementation that reports the same coverage, refuses the same packages and never leaves a
partial or unverified file passes. The fixtures are synthetic (a garden cooperative newsletter, built by
``test_v09_docx``), never a real document.
"""
import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

from voznativa import docx  # noqa: E402
from test_v09_docx import DOCUMENT, NS, PARTS, W, para  # noqa: E402

DOC_HEAD = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<w:document {NS}><w:body>'
DOC_TAIL = '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/></w:sectPr></w:body></w:document>'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path: Path, parts: dict, raw: dict | None = None) -> Path:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in parts.items():
            z.writestr(name, content)
        for name, content in (raw or {}).items():
            z.writestr(name, content)
    return path


def body(*paragraphs: str) -> str:
    return DOC_HEAD + "".join(paragraphs) + DOC_TAIL


RICH = body(
    para("Ata da assembleia da horta"),
    para("A compra do regador foi aprovada por unanimidade."),
    '<w:p><w:r><w:t xml:space="preserve">O mutirão será </w:t></w:r><w:ins w:id="1" w:author="A" '
    'w:date="2026-01-01T00:00:00Z"><w:r><w:t>no domingo</w:t></w:r></w:ins><w:del w:id="2" w:author="A" '
    'w:date="2026-01-01T00:00:00Z"><w:r><w:delText>no sábado</w:delText></w:r></w:del></w:p>',
    '<w:p><w:commentRangeStart w:id="0"/><w:r><w:t>Faltou registrar o caixa.</w:t></w:r><w:commentRangeEnd w:id="0"/>'
    '<w:r><w:commentReference w:id="0"/></w:r></w:p>',
    '<w:p><w:r><w:drawing><wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
    '<wp:docPr id="1" name="Foto" descr="canteiro"/></wp:inline></w:drawing></w:r></w:p>',
    '<w:p><m:oMathPara xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:oMath><m:r><m:t>x=2</m:t>'
    '</m:r></m:oMath></m:oMathPara></w:p>',
)
COMMENTS = f'<?xml version="1.0" encoding="UTF-8"?><w:comments {W}><w:comment w:id="0" w:author="B">' \
           f'{para("Conferir com a tesouraria.")}</w:comment></w:comments>'
FOOTNOTES = f'<?xml version="1.0" encoding="UTF-8"?><w:footnotes {W}><w:footnote w:id="1">' \
            f'{para("Nota sobre a doação de sementes.")}</w:footnote></w:footnotes>'
HEADER = f'<?xml version="1.0" encoding="UTF-8"?><w:hdr {W}>{para("Cooperativa Horta Viva")}</w:hdr>'


class Fixture(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="vn12-docx-"))
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))

    def plain(self, name="plain.docx") -> Path:
        return write(self.tmp / name, PARTS)

    def rich(self, name="rich.docx", **extra) -> Path:
        parts = dict(PARTS, **{"word/document.xml": RICH, "word/comments.xml": COMMENTS,
                               "word/footnotes.xml": FOOTNOTES, "word/header1.xml": HEADER})
        parts.update(extra)
        return write(self.tmp / name, parts)

    def files(self) -> set[str]:
        return {p.name for p in self.tmp.iterdir()}


class Coverage(Fixture):
    """D4: the extraction says what it read and what it did not."""

    def test_text_outside_the_body_is_listed_as_not_read_without_echoing_it(self):
        ir = docx.extract(self.rich())
        cov = ir["coverage"]
        self.assertFalse(cov["text_complete"])
        unread = {p["part"]: p["paragraphs_with_text"] for p in cov["parts"] if not p["read"]}
        self.assertEqual(unread, {"word/comments.xml": 1, "word/footer1.xml": 1, "word/footnotes.xml": 1,
                                  "word/header1.xml": 1})
        dumped = json.dumps(cov, ensure_ascii=False)
        for private in ("tesouraria", "doação", "Horta Viva", "Rodapé"):
            self.assertNotIn(private, dumped)        # counts, never the unread text itself

    def test_body_elements_are_counted(self):
        elements = docx.extract(self.rich())["coverage"]["body"]
        self.assertEqual(elements["tracked_insertions"], 1)
        self.assertEqual(elements["tracked_deletions"], 1)
        self.assertEqual(elements["comment_anchors"], 1)
        self.assertEqual(elements["images"], 1)
        self.assertEqual(elements["equations"], 1)

    def test_limits_explain_what_the_text_does_not_show(self):
        notes = " ".join(docx.extract(self.rich())["coverage"]["not_read"])
        self.assertIn("deleted text", notes)
        self.assertIn("visual content", notes)
        self.assertIn("word/comments.xml", notes)
        self.assertFalse(docx.extract(self.rich())["coverage"]["visual_complete"])

    def test_a_body_only_document_is_complete(self):
        parts = {k: v for k, v in PARTS.items() if k != "word/footer1.xml"}
        cov = docx.extract(write(self.tmp / "only.docx", parts))["coverage"]
        self.assertTrue(cov["text_complete"], cov["not_read"])
        self.assertEqual(cov["not_read"], [])


class UnsafePackages(Fixture):
    """D5: risky packages are detected; nothing in them is executed or fetched."""

    def test_external_relationships_are_counted_not_followed(self):
        risks = docx.extract(self.plain())["risks"]
        self.assertEqual(risks["external_relationships"], 1)
        self.assertNotIn("example.org", json.dumps(risks))

    def test_macros_are_reported_and_kept_byte_for_byte(self):
        src = write(self.tmp / "m.docx", PARTS, {"word/vbaProject.bin": b"\x00VBA-fake"})
        self.assertTrue(docx.extract(src)["risks"]["macros"])
        out = self.tmp / "m-out.docx"
        docx.apply(src, {"p2": "A feira e o mutirão acontecem no sábado."}, out)
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.read("word/vbaProject.bin"), b"\x00VBA-fake")

    def test_a_signed_document_is_not_edited(self):
        src = write(self.tmp / "s.docx", PARTS, {"_xmlsignatures/sig1.xml": "<Signature/>"})
        self.assertTrue(docx.extract(src)["risks"]["digital_signature"])
        before = sha(src)
        with self.assertRaisesRegex(docx.DocxError, "signature"):
            docx.apply(src, {"p2": "Outro texto."}, self.tmp / "s-out.docx")
        self.assertFalse((self.tmp / "s-out.docx").exists())
        self.assertEqual(sha(src), before)

    def test_an_encrypted_or_legacy_container_gets_an_actionable_error(self):
        src = self.tmp / "e.docx"
        src.write_bytes(bytes.fromhex("d0cf11e0a1b11ae1") + b"\x00" * 600)
        with self.assertRaisesRegex(docx.DocxError, "documento com senha; .* salve como \\.docx"):
            docx.extract(src)

    def test_unsafe_member_names_are_refused(self):
        src = write(self.tmp / "z.docx", PARTS, {"../escape.xml": "<x/>"})
        with self.assertRaisesRegex(docx.DocxError, "unsafe"):
            docx.extract(src)

    def test_a_decompression_bomb_is_refused(self):
        """Mechanism: the limit itself is patched down so the test stays small."""
        src = write(self.tmp / "b.docx", PARTS, {"word/media/big.bin": b"\x00" * 2_000_000})
        with mock.patch.object(docx, "MAX_PACKAGE_BYTES", 1_000_000):
            with self.assertRaisesRegex(docx.DocxError, "uncompressed"):
                docx.extract(src)


class DeliveredCopy(Fixture):
    """D1-D3: original intact, no partial file, the delivered file is re-read and checked."""

    EDIT = {"p2": "A feira e o mutirão acontecem no sábado, dia 12."}

    def test_success_report_is_bound_to_the_file_on_disk(self):
        src, out = self.plain(), self.tmp / "out.docx"
        before = sha(src)
        report = docx.apply(src, self.EDIT, out)
        self.assertEqual(sha(src), before)
        self.assertEqual(report["source_sha256"], before)
        self.assertEqual(report["output_sha256"], sha(out))
        self.assertEqual(report["verified"]["status"], "PASS")
        texts = {e["id"]: e["text"] for e in docx.extract(out)["elements"]}
        self.assertEqual(texts["p2"], self.EDIT["p2"])

    def test_a_write_failure_leaves_no_final_or_partial_file(self):
        src, out = self.plain(), self.tmp / "out.docx"
        before, existing = sha(src), self.files()
        real = zipfile.ZipFile.writestr
        calls = {"n": 0}

        def failing(zself, *a, **k):
            calls["n"] += 1
            if calls["n"] == 3:
                raise OSError("disk full (injected)")
            return real(zself, *a, **k)

        with mock.patch.object(zipfile.ZipFile, "writestr", failing):
            with self.assertRaises(OSError):
                docx.apply(src, self.EDIT, out)
        self.assertEqual(self.files(), existing)
        self.assertEqual(sha(src), before)

    def test_a_copy_that_does_not_read_back_as_planned_is_not_delivered(self):
        """Kills the mutant that trusts the in-memory edit: the writer is made to drop a word."""
        src, out = self.plain(), self.tmp / "out.docx"
        real = docx._new_paragraph
        with mock.patch.object(docx, "_new_paragraph", lambda xml_p, info, text: real(xml_p, info, text[:-4])):
            with self.assertRaisesRegex(docx.DocxError, "read back"):
                docx.apply(src, self.EDIT, out)
        self.assertEqual(self.files(), {"plain.docx"})

    def test_a_failed_overwrite_keeps_the_previous_copy(self):
        """An unverified copy must not replace a file that was already there (overwrite=True)."""
        src, out = self.plain(), self.tmp / "out.docx"
        out.write_bytes(b"previous delivery")
        real = docx._new_paragraph
        with mock.patch.object(docx, "_new_paragraph", lambda xml_p, info, text: real(xml_p, info, text[:-4])):
            with self.assertRaises(docx.DocxError):
                docx.apply(src, self.EDIT, out, overwrite=True)
        self.assertEqual(out.read_bytes(), b"previous delivery")
        self.assertEqual(self.files(), {"plain.docx", "out.docx"})

    def test_repeating_the_operation_gives_the_same_document(self):
        src = self.plain()
        docx.apply(src, self.EDIT, self.tmp / "a.docx")
        docx.apply(src, self.EDIT, self.tmp / "b.docx")
        with zipfile.ZipFile(self.tmp / "a.docx") as a, zipfile.ZipFile(self.tmp / "b.docx") as b:
            self.assertEqual({n: a.read(n) for n in a.namelist()}, {n: b.read(n) for n in b.namelist()})

    def test_existing_comments_and_revisions_survive_an_edit_elsewhere(self):
        src, out = self.rich(), self.tmp / "out.docx"
        ids = {e["text"]: e for e in docx.extract(src)["elements"]}
        target = ids["A compra do regador foi aprovada por unanimidade."]
        revised = next(e for e in ids.values() if "mutirão" in e["text"])
        self.assertFalse(revised["editable"])            # a paragraph with a revision is never edited
        report = docx.apply(src, {target["id"]: "A compra do regador foi aprovada por todos."}, out)
        self.assertEqual(report["verified"]["status"], "PASS")
        with zipfile.ZipFile(src) as a, zipfile.ZipFile(out) as b:
            self.assertEqual(a.read("word/comments.xml"), b.read("word/comments.xml"))
            xml = b.read("word/document.xml").decode("utf-8")
        self.assertIn("<w:delText>no sábado</w:delText>", xml)
        self.assertIn('<w:commentReference w:id="0"/>', xml)
        self.assertEqual(docx.extract(out)["coverage"]["body"]["tracked_deletions"], 1)


try:
    import pypdf
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject, NumberObject
except ImportError:   # optional dependency
    pypdf = None


@unittest.skipIf(pypdf is None, "optional dependency pypdf not installed")
class PdfCoverage(Fixture):
    """D4 for PDF: pages without a text layer and pages with images are named; nothing visual is claimed."""

    def build(self) -> Path:
        from voznativa import pdf  # noqa: F401
        from test_v09_pdf import LINES_PAGE_1, build_pdf
        src = build_pdf(self.tmp / "horta.pdf", [LINES_PAGE_1, []])
        reader = pypdf.PdfReader(str(src))
        writer = pypdf.PdfWriter(clone_from=reader)
        image = DecodedStreamObject()
        image.set_data(b"\x00\x00\x00")
        image.update({NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Image"),
                      NameObject("/Width"): NumberObject(1), NameObject("/Height"): NumberObject(1),
                      NameObject("/ColorSpace"): NameObject("/DeviceRGB"),
                      NameObject("/BitsPerComponent"): NumberObject(8)})
        writer.pages[0][NameObject("/Resources")][NameObject("/XObject")] = DictionaryObject(
            {NameObject("/Im1"): writer._add_object(image)})
        drawn = DecodedStreamObject()                       # v0.55: an image the page really draws, not only declares
        drawn.set_data(writer.pages[0].get_contents().get_data() + b" q 50 0 0 50 300 300 cm /Im1 Do Q")
        writer.pages[0][NameObject("/Contents")] = writer._add_object(drawn)
        out = self.tmp / "horta-img.pdf"
        with open(out, "wb") as fh:
            writer.write(fh)
        return out

    def test_pages_without_text_and_with_images_are_reported(self):
        from voznativa import pdf
        cov = pdf.extract(self.build())["coverage"]
        self.assertEqual(cov["pages_with_text"], [1])
        self.assertEqual(cov["pages_without_text"], [2])
        self.assertEqual(cov["pages_with_images"], [1])
        self.assertFalse(cov["text_complete"])
        self.assertFalse(cov["visual_complete"])
        self.assertTrue(any("OCR" in n for n in cov["not_read"]))

    def test_a_failed_annotation_leaves_no_file_and_the_source_intact(self):
        from voznativa import pdf
        src = self.build()
        before, existing = sha(src), self.files()
        with mock.patch.object(pypdf.PdfWriter, "write", side_effect=OSError("disk full (injected)")):
            with self.assertRaises(OSError):
                pdf.annotate(src, [{"page": 1, "text": "Conferir o total."}], self.tmp / "notas.pdf")
        self.assertEqual(self.files(), existing)
        self.assertEqual(sha(src), before)
        report = pdf.annotate(src, [{"page": 1, "text": "Conferir o total."}], self.tmp / "notas.pdf")
        self.assertEqual(report["source_sha256"], before)
        self.assertEqual(sha(src), before)


class Compatibility(Fixture):
    """D6: the v0.9 fields stay; coverage and risks are additions."""

    def test_old_fields_are_unchanged(self):
        ir = docx.extract(self.plain())
        for key in ("kind", "schema_version", "source", "parts", "edited_part", "untouched_parts", "elements",
                    "summary"):
            self.assertIn(key, ir)
        self.assertEqual(ir["schema_version"], 1)
        self.assertEqual(DOCUMENT, PARTS["word/document.xml"])


if __name__ == "__main__":
    unittest.main()
