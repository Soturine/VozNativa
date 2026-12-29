"""v0.106: comments over the words of a Word file. Every text was made up."""
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v099_docx_inplace import CLOSED, ITALIC, OLD, THESIS, build, run  # noqa: E402
from test_v101_docx_notes import FIRST, with_notes  # noqa: E402
from test_v103_documents import command  # noqa: E402
from voznativa import docx, docx_comments, docx_inplace  # noqa: E402

PLAIN = "<w:p>" + run("A rede ficou no barco &amp; no cais.") + "</w:p>"


def scope(xml: str, number: str) -> str:
    """What a reader shows between the two marks of a comment."""
    between = xml[xml.index(f'<w:commentRangeStart w:id="{number}"/>'):xml.index(f'<w:commentRangeEnd w:id="{number}"/>')]
    return "".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", between))


class Comments(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.out = self.folder / "comentado.docx"

    def read(self, path=None):
        with zipfile.ZipFile(path or self.out) as z:
            self.assertIsNone(z.testzip())
            return {n: z.read(n).decode("utf-8") for n in z.namelist() if n.endswith((".xml", ".rels"))}

    def put(self, source, comments, **more):
        report = docx.apply(source, more.pop("edits", {}), self.out, comments=comments, author="Ana & Rui", **more)
        self.assertEqual(report["verified"]["status"], "PASS", report["verified"])
        return report

    def test_the_words_have_the_comment_and_the_text_is_the_same(self):
        source = build(self.folder, THESIS, PLAIN)
        report = self.put(source, {"p0": [["tranporte dos", "“transporte”?\nVeja a nota."], ["habitat explica", "termo certo?"]], "p1": [["barco & no", "x < y"]]})
        self.assertEqual((report["comments"], report["edited"], report["verified"]["commented"], report["verified"]["changed_paragraphs"]), (3, [], ["p0", "p1"], []))
        parts = self.read()
        found = dict(re.findall(r'<w:comment w:id="(\d+)".*?<w:t xml:space="preserve">([^<]*)</w:t>', parts["word/comments.xml"]))
        self.assertEqual({t: scope(parts["word/document.xml"], n) for n, t in found.items()}, {"“transporte”?": "tranporte dos", "termo certo?": "habitat explica", "x &lt; y": "barco &amp; no"})
        self.assertIn('w:author="Ana &amp; Rui"', parts["word/comments.xml"])
        self.assertIn("/word/comments.xml", parts["[Content_Types].xml"])
        self.assertIn('Target="comments.xml"', parts["word/_rels/document.xml.rels"])
        self.assertEqual([e["text"] for e in docx.extract(self.out)["elements"]], [e["text"] for e in docx.extract(source)["elements"]])

    def test_a_citation_is_taken_whole_and_a_whole_paragraph_can_be_commented(self):
        source = build(self.folder, THESIS, PLAIN)
        self.put(source, {"p0": [["foz (MARES", "confira a fonte"]], "p1": "fala de quê?"})
        body = self.read()["word/document.xml"]
        self.assertEqual([scope(body, n) for n in sorted(docx_comments.numbers(body), key=int)], ["foz (MARES, 2020)", "A rede ficou no barco &amp; no cais."])

    def test_a_paragraph_that_takes_no_correction_takes_a_comment(self):
        for what, xml_p in CLOSED.items():
            with self.subTest(what):
                source = build(self.folder, xml_p, PLAIN)
                self.out.unlink(missing_ok=True)
                self.assertEqual(self.put(source, {"p0": "ver"})["verified"]["commented"], ["p0"])

    def test_with_tracked_changes_in_the_same_copy(self):
        source = build(self.folder, THESIS, PLAIN)
        report = self.put(source, {"p0": [["dos peixes na foz", "que foz?"]], "p1": [["no cais", "qual?"]]}, edits={"p0": [["dos peixe", "dos peixes"]], "p1": [["A rede", "As redes"], ["ficou", "ficaram"]]}, track="Ana")
        self.assertEqual((report["verified"]["tracked"], report["verified"]["commented"]), (["p0", "p1"], ["p0", "p1"]))
        body = docx_comments.without(self.read()["word/document.xml"], {n for n in docx_comments.numbers(self.read()["word/document.xml"])})
        self.assertEqual(docx_inplace.normal(docx_inplace.refused(body[body.index("<w:p "):body.index("</w:body>")])), docx_inplace.normal(THESIS + PLAIN))

    def test_corrected_with_no_track_and_commented(self):
        source = build(self.folder, THESIS, PLAIN)
        self.put(source, {"p0": [["peixes na", "a"]], "p1": [["no porto", "b"]]}, edits={"p0": OLD.replace("peixe ", "peixes "), "p1": "A rede ficou no porto."})
        self.assertEqual(docx.check(source, self.out)["status"], "PASS")

    def test_a_second_reader_adds_to_the_comments_of_the_first(self):
        source = build(self.folder, THESIS, PLAIN)
        self.put(source, {"p1": [["rede", "um"]]})
        first, self.out = self.out, self.folder / "segundo.docx"
        report = self.put(first, {"p1": [["rede ficou", "dois"]]})
        self.assertEqual((report["comments"], report["verified"]["commented"], self.read()["word/comments.xml"].count("<w:comment ")), (1, ["p1"], 2))

    def test_what_cannot_be_done_is_said_and_nothing_is_written(self):
        source = with_notes(self.folder, FIRST)
        for asked, said in (({"p0": [["mar", "x"]]}, "0 times"), ({"p0": [["o", "x"]]}, "a few more words"), ({"p9": "x"}, "unknown element"), ({"footnotes:p0": "x"}, "no comments in notes"),
                            ({"p0": [["foz", " "]]}, "is a pair"), ({"p0": 3}, "is a pair")):
            with self.subTest(said), self.assertRaisesRegex(docx.DocxError, said):
                docx.apply(source, {}, self.out, comments=asked)
        with self.assertRaisesRegex(docx.DocxError, "name of who"):
            docx.apply(source, {}, self.out, comments={"p1": "x"}, author=" ")
        self.assertEqual([p.name for p in self.folder.iterdir() if "partial" in p.name or p == self.out], [])

    def test_check_sees_what_is_not_only_a_comment(self):
        source = build(self.folder, THESIS, PLAIN)
        self.put(source, {"p1": [["rede", "um"]]})
        for name, old, new in (("word/document.xml", "ficou", "fica"), ("word/document.xml", '<w:commentRangeEnd w:id="3"/>', ""), ("word/comments.xml", 'w:id="3"', 'w:id="7"'),
                               ("[Content_Types].xml", "</Types>", '<Default Extension="exe" ContentType="x"/></Types>'), ("word/_rels/document.xml.rels", "</Relationships>", '<Relationship Id="rId99" Type="x" Target="y"/></Relationships>')):
            forged = self.folder / "forjado.docx"
            with zipfile.ZipFile(self.out) as a, zipfile.ZipFile(forged, "w") as b:
                for n in a.namelist():
                    data = a.read(n).decode("utf-8")
                    self.assertTrue(n != name or old in data, (name, old, data[-300:]))
                    b.writestr(n, data.replace(old, new) if n == name else data)
            with self.subTest(name, old=old):
                report = docx.check(source, forged)
                self.assertTrue(report["status"] == "FAIL" or report["changed_paragraphs"] == ["p1"], report)

    def test_the_commands(self):
        source, notes, edits = build(self.folder, THESIS, PLAIN), self.folder / "notas.json", self.folder / "edits.json"
        notes.write_text(json.dumps({"p1": [["no cais", "qual?"]]}), encoding="utf-8")
        edits.write_text(json.dumps({"p0": [["peixe", "peixes"]]}), encoding="utf-8")
        code, said, _ = command("docx", "comment", str(source), str(notes), "--out", str(self.out), "--author", "Banca")
        self.assertEqual((code, json.loads(said)["comments"], json.loads(said)["check"]["status"]), (0, 1, "PASS"))
        self.out.unlink()
        code, said, _ = command("docx", "apply", str(source), str(edits), "--out", str(self.out), "--track", "--author", "Banca", "--comments", str(notes))
        self.assertEqual((code, json.loads(said)["comments"], json.loads(said)["edited"], json.loads(said)["check"]["status"]), (0, 1, ["p0"], "PASS"))
        self.assertIn('w:author="Banca"', self.read()["word/comments.xml"])


if __name__ == "__main__":
    unittest.main()
