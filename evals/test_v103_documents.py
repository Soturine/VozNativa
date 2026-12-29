"""v0.103: ``diagnose`` and ``compare`` read a Word or PDF file, and each warning says in which paragraph it is. Every text was made up."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
import test_v055_pdf  # noqa: E402
from test_v101_docx_notes import FIRST, SAID, with_notes  # noqa: E402
from voznativa import cli, docx, documents  # noqa: E402


def command(*args: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(args))
    return code or 0, out.getvalue(), err.getvalue()


class Word(unittest.TestCase):
    def test_each_warning_says_where_it_is(self):
        with tempfile.TemporaryDirectory() as folder:
            source = with_notes(folder, FIRST)
            report = json.loads(command("diagnose", str(source))[1])
            ir = docx.extract(source, other_parts=True)
            texts = {e["id"]: e["text"] for e in [*ir["elements"], *ir["other_parts"]]}
            note = [d for d in report["diagnostics"] if d["place"]["paragraph"] == "footnotes:p0"]
            self.assertTrue(note, "the slip in the note is seen")
            whole = documents.read(source)[0]
            for d in report["diagnostics"]:
                at = d["place"]["at"]
                self.assertEqual(texts[d["place"]["paragraph"]][at:at + 3], whole[d["start"]:d["start"] + 3])
            self.assertEqual(report["source"], {"file": "com-notas.docx", "format": "docx", "not_read": []})

    def test_a_copy_is_compared_with_its_original(self):
        with tempfile.TemporaryDirectory() as folder:
            source, good, bad = with_notes(folder, FIRST), Path(folder) / "boa.docx", Path(folder) / "ruim.docx"
            docx.apply(source, {"footnotes:p0": SAID.replace("mestre", "mestres")}, good, track="Ana")
            docx.apply(source, {"footnotes:p0": SAID.replace("chamam", "não chamam").replace("mestre", "mestres")}, bad)
            self.assertEqual(command("compare", str(source), str(good))[0], 3)
            code, page, _ = command("compare", str(source), str(bad), "--plain")
            self.assertNotEqual(code, 3)
            self.assertIn("não", page)

    def test_the_text_for_the_other_commands(self):
        with tempfile.TemporaryDirectory() as folder:
            source, out = with_notes(folder, FIRST), Path(folder) / "texto.txt"
            self.assertEqual(command("docx", "extract", str(source), "--text", str(out), "--out", str(Path(folder) / "ir.json"))[0], 0)
            self.assertEqual(out.read_text(encoding="utf-8"), documents.read(source)[0])
            self.assertTrue(out.read_text(encoding="utf-8").rstrip().endswith(SAID.strip()))
            code, _, error = command("analyze", str(source))
            self.assertNotEqual(code, 0)
            self.assertIn("docx extract", error)

    def test_a_plain_text_is_read_as_before(self):
        with tempfile.TemporaryDirectory() as folder:
            text = Path(folder) / "texto.txt"
            text.write_text("Fazem dez anos que a feira abriu.\n", encoding="utf-8")
            report = json.loads(command("diagnose", str(text))[1])
            self.assertNotIn("source", report)
            self.assertNotIn("place", report["diagnostics"][0])


@unittest.skipIf(test_v055_pdf.pypdf is None or not test_v055_pdf.pdf_layout.available(), "optional dependencies pypdf and pypdfium2 not installed")
class Pdf(unittest.TestCase):
    def test_each_warning_says_its_page(self):
        with tempfile.TemporaryDirectory() as folder:
            source = test_v055_pdf.draw(Path(folder) / "feira.pdf", [[(72, 700, 10, "A feira abriu cedo e recebeu muita gente no domingo.")], [(72, 700, 10, "Fazem dez anos que a feira abriu na praça da vila.")]])
            report = json.loads(command("diagnose", str(source))[1])
            self.assertEqual([d["place"] for d in report["diagnostics"] if d["type"] == "impersonal_fazer"], [{"page": 2}])


class Places(unittest.TestCase):
    def test_the_place_of_a_letter(self):
        about = {"format": "docx", "places": [(0, "p0"), (12, "p3")]}
        self.assertEqual([documents.place(about, n) for n in (0, 11, 12, 20)],
                         [{"paragraph": "p0", "at": 0}, {"paragraph": "p0", "at": 11}, {"paragraph": "p3", "at": 0}, {"paragraph": "p3", "at": 8}])
        self.assertEqual(documents.place({"format": "pdf", "places": [(0, 1), (12, 2)]}, 15), {"page": 2})


if __name__ == "__main__":
    unittest.main()
