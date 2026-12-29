"""v0.104: a Word file as a short list an agent can read, in pages, with the warnings below each paragraph; and a correction asked for as an exchange of words. Every text was made up."""
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v099_docx_inplace import OLD, THESIS, build, run  # noqa: E402
from test_v101_docx_notes import FIRST, with_notes  # noqa: E402
from test_v103_documents import command  # noqa: E402
from voznativa import docx, documents  # noqa: E402


class Listing(unittest.TestCase):
    def test_a_line_for_each_paragraph(self):
        with tempfile.TemporaryDirectory() as folder:
            source = with_notes(folder, FIRST)
            page = documents.listing(source, warnings=True)
            self.assertIn(f"\np0 [não mude: (MARES, 2020)] {OLD}", page)
            self.assertIn("\nfootnotes:p0 [nota] Os mestre chamam isso de tapera.\n    ! “Os mestre”: plural determiner with a singular word (check)", page)
            self.assertNotIn("!", documents.listing(source))
            code, said, _ = command("docx", "extract", str(source), "--list", "--warnings")
            self.assertEqual((code, said.rstrip("\n")), (0, page))

    def test_pages_have_every_paragraph_once(self):
        with tempfile.TemporaryDirectory() as folder:
            source = build(folder, *("<w:p>" + run(f"O barco número {n} saiu cedo da foz.") + "</w:p>" for n in range(40)))
            seen, start = [], None
            while True:
                page = documents.listing(source, start, limit=600)
                self.assertLess(len(page), 800)
                seen += re.findall(r"(?m)^(p\d+) ", page)
                after = re.search(r"--from (\S+)$", page)
                if not after:
                    break
                start = after[1]
            self.assertEqual(seen, [f"p{n}" for n in range(40)])
            with self.assertRaises(ValueError):
                documents.listing(source, "p99")


class Exchange(unittest.TestCase):
    def apply(self, edits: dict, **more):
        with tempfile.TemporaryDirectory() as folder:
            source, out = build(folder, THESIS, "<w:p>" + run("Os barco e os barco saem. A rede ficou.") + "</w:p>"), Path(folder) / "copia.docx"
            docx.apply(source, edits, out, **more)
            return [e["text"] for e in docx.extract(out)["elements"]]

    def test_words_for_words(self):
        for more in ({}, {"track": "Ana"}):
            with self.subTest(more):
                self.assertEqual(self.apply({"p1": [["A rede", "As redes"], ["ficou", "ficaram"]]}, **more)[1], "Os barco e os barco saem. As redes ficaram.")
        self.assertEqual(self.apply({"p1": [["Os barco e os barco", "Os barcos"]]})[1], "Os barcos saem. A rede ficou.")

    def test_what_is_refused_says_why(self):
        for asked, why in ((["barco", "barcos"], "a pair"), ([["barco", "barcos"]], "2 times"), ([["canoa", "canoas"]], "0 times"), ([["", "x"]], "a pair"),
                           ([["A rede", "As redes"], ["rede ficou", "redes ficaram"]], "same words"), ([["Os barco e os barco saem. A rede ficou.", " "]], "non-empty")):
            with self.subTest(asked), self.assertRaises(docx.DocxError) as error:
                self.apply({"p1": asked})
            self.assertIn(why, str(error.exception))

    def test_the_fixed_pieces_stay_fixed(self):
        with self.assertRaises(docx.DocxError):
            self.apply({"p0": [["2020", "2021"]]})

    def test_the_command(self):
        with tempfile.TemporaryDirectory() as folder:
            source, edits, out = build(folder, "<w:p>" + run("Os barco saem.") + "</w:p>"), Path(folder) / "e.json", Path(folder) / "copia.docx"
            edits.write_text(json.dumps({"p0": [["barco", "barcos"]]}), encoding="utf-8")
            self.assertEqual(command("docx", "apply", str(source), str(edits), "--out", str(out))[0], 0)
            self.assertEqual(docx.extract(out)["elements"][0]["text"], "Os barcos saem.")


if __name__ == "__main__":
    unittest.main()
