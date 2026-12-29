"""CP3 (integral round): read, never edit, the text of headers, footers, notes and comments of a DOCX.

v0.12 listed these parts as not read (counts only). Reviewing a document needs their text: a footnote can
carry the exception a sentence depends on, a header the institution's name. ``extract(other_parts=True)``
(CLI ``docx extract --other-parts``) adds ``other_parts``: one read-only element per paragraph with text,
with its part and kind, never the comment's author. Coverage then marks those parts as read (read-only), so
``text_complete`` stops being false because of them. Without the option the output is the v0.12 one (D6).
The parts stay byte-identical in any copy: an id of ``other_parts`` cannot be edited, and an edited extract
that changes their text is refused instead of silently dropped. v0.101: footnotes and endnotes are the exception. Fixtures are synthetic (test_v012_documents).
"""
import contextlib
import hashlib
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "evals"))

from voznativa import cli, docx  # noqa: E402
from test_v012_documents import COMMENTS, FOOTNOTES, HEADER, PARTS, W, Fixture, para, write  # noqa: E402


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = cli.main(list(argv))
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


class ReadOnlyParts(Fixture):
    def test_default_output_is_unchanged(self):
        ir = docx.extract(self.rich())
        self.assertNotIn("other_parts", ir)
        self.assertFalse(any(p.get("read_only") for p in ir["coverage"]["parts"]))

    def test_text_of_every_other_part_is_read(self):
        ir = docx.extract(self.rich(), other_parts=True)
        by_kind = {}
        for e in ir["other_parts"]:
            by_kind.setdefault(e["kind"], []).append(e["text"])
            self.assertEqual(bool(e["editable"] or e.get("in_place")), e["kind"] == "footnote", "v0.101: the text of a note may be corrected")
            self.assertTrue(e["id"].startswith(e["part"].removeprefix("word/").removesuffix(".xml") + ":"))
        self.assertEqual(by_kind, {"comment": ["Conferir com a tesouraria."], "footer": ["Rodapé da cooperativa"],
                                   "footnote": ["Nota sobre a doação de sementes."],
                                   "header": ["Cooperativa Horta Viva"]})
        self.assertNotIn('"B"', json.dumps(ir["other_parts"]), "the comment's author is not copied")

    def test_coverage_marks_the_parts_read_only(self):
        cov = docx.extract(self.rich(), other_parts=True)["coverage"]
        others = [p for p in cov["parts"] if p["part"] != "word/document.xml"]
        self.assertTrue(others and all(p["read"] and p["read_only"] == (p["kind"] != "footnote") for p in others))
        self.assertFalse(any("word/" in n for n in cov["not_read"]))
        # the tracked deletion is still out of reach, so the text is still not complete
        self.assertFalse(cov["text_complete"])
        self.assertTrue(any("deleted text" in n for n in cov["not_read"]))
        # coverage still carries counts only, never the text
        self.assertNotIn("tesouraria", json.dumps(cov, ensure_ascii=False))

    def test_a_document_whose_only_gap_was_a_header_becomes_complete(self):
        path = write(self.tmp / "h.docx", dict(PARTS, **{"word/header1.xml": HEADER}))
        self.assertFalse(docx.extract(path)["coverage"]["text_complete"])
        self.assertTrue(docx.extract(path, other_parts=True)["coverage"]["text_complete"])

    def test_a_part_with_a_dtd_is_not_parsed(self):
        evil = '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]>' \
               f'<w:hdr {W}>{para("&a;&a;")}</w:hdr>'
        path = write(self.tmp / "dtd.docx", dict(PARTS, **{"word/header1.xml": evil}))
        ir = docx.extract(path, other_parts=True)
        self.assertFalse(any(e["part"] == "word/header1.xml" for e in ir["other_parts"]))
        self.assertTrue(any("word/header1.xml" in n and "DTD" in n for n in ir["coverage"]["not_read"]))
        self.assertFalse(ir["coverage"]["text_complete"])


class NeverEdited(Fixture):
    def test_apply_refuses_an_other_part_id(self):
        src = self.rich()
        before = hashlib.sha256(src.read_bytes()).hexdigest()
        with self.assertRaises(docx.DocxError):
            docx.apply(src, {"header1:p0": "Outra cooperativa"}, self.tmp / "out.docx")
        self.assertFalse((self.tmp / "out.docx").exists())
        self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(), before)

    def test_an_edited_extract_that_changes_an_other_part_is_refused(self):
        src = self.rich()
        ir = docx.extract(src, other_parts=True)
        ir["other_parts"][0]["text"] = "texto novo"
        edits = self.tmp / "edits.json"
        edits.write_text(json.dumps(ir, ensure_ascii=False), encoding="utf-8")
        code, out, err = run("docx", "apply", str(src), str(edits), "--out", str(self.tmp / "out.docx"))
        self.assertNotEqual(code, 0)
        self.assertIn("read-only", out + err)
        self.assertFalse((self.tmp / "out.docx").exists())

    def test_an_edited_extract_with_unchanged_other_parts_still_applies(self):
        src = self.rich()
        ir = docx.extract(src, other_parts=True)
        target = next(e for e in ir["elements"] if e["editable"])
        target["text"] = target["text"].replace("regador", "regador novo")
        edits = self.tmp / "edits.json"
        edits.write_text(json.dumps(ir, ensure_ascii=False), encoding="utf-8")
        code, out, err = run("docx", "apply", str(src), str(edits), "--out", str(self.tmp / "out.docx"))
        self.assertEqual(code, 0, out + err)
        self.assertEqual(json.loads(out)["check"]["status"], "PASS")

    def test_cli_option(self):
        code, out, _ = run("docx", "extract", str(self.rich()), "--other-parts")
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)["other_parts"]), 4)


if __name__ == "__main__":
    unittest.main()
