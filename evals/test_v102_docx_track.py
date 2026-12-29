"""v0.102: the corrected copy can carry its changes as tracked changes of Word. Accepting all gives the corrected text, refusing all gives the original. Every text was made up."""
from __future__ import annotations

import contextlib
import io
import itertools
import json
import random
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v099_docx_inplace import ITALIC, NOTE, run  # noqa: E402
from test_v101_docx_notes import FIRST, SAID, SECOND, with_notes  # noqa: E402
from voznativa import cli, docx, docx_inplace  # noqa: E402

PLAIN = "A rede ficou no barco."


def stamp():
    numbers = itertools.count(1)
    return lambda: f'w:id="{next(numbers)}" w:author="Ana" w:date="2026-12-29T00:00:00Z"'


def said(xml_p: str) -> str:
    return "".join(text for kind, _, text in docx_inplace.normal(xml_p) if kind == "text")


class OneParagraph(unittest.TestCase):
    def test_the_word_is_marked_whole(self):
        after = docx_inplace.track("<w:p>" + run("Os barco saem cedo.") + "</w:p>", "Os barcos saem cedo.", stamp())
        self.assertIn('<w:delText xml:space="preserve">barco</w:delText>', after)
        self.assertIn('<w:ins w:id="2" w:author="Ana" w:date="2026-12-29T00:00:00Z"><w:r><w:t xml:space="preserve">barcos</w:t></w:r></w:ins>', after)

    def test_the_format_of_the_word_is_kept_on_both_sides(self):
        old = "<w:p>" + run("Chamam de ") + run("tapéra", ITALIC) + run(" a casa.") + "</w:p>"
        after = docx_inplace.track(old, "Chamam de tapera a casa.", stamp())
        for mark in ("w:del", "w:ins"):
            self.assertIn(ITALIC, re.search(rf"<{mark} .*?</{mark}>", after)[0])
        self.assertEqual(docx_inplace.normal(docx_inplace.refused(after)), docx_inplace.normal(old))

    def test_a_note_in_the_same_run_stays_where_it_was(self):
        old = '<w:p><w:r><w:t>Os barco</w:t><w:footnoteReference w:id="2"/><w:t xml:space="preserve"> saem.</w:t></w:r></w:p>'
        after = docx_inplace.track(old, "Os barcos saem.", stamp())
        self.assertEqual(after.count("w:footnoteReference"), 1)
        self.assertEqual(docx_inplace.normal(docx_inplace.accepted(after)), docx_inplace.normal(old.replace("barco", "barcos")))

    def test_a_format_change_already_tracked_is_left_alone(self):
        old = "<w:p>" + run("Os barco saem.", '<w:rPr><w:b/><w:rPrChange w:id="7" w:author="Ana"><w:rPr/></w:rPrChange></w:rPr>') + "</w:p>"
        self.assertIn("barcos", docx_inplace.edit(old, "Os barcos saem."))
        with self.assertRaises(docx_inplace.InPlaceError):
            docx_inplace.track(old, "Os barcos saem.", stamp())

    def test_changes_at_random(self):
        rnd, words = random.Random(102), 'barco rede maré & <sal> "porto" vila foz, peixe'.split()
        done = 0
        for _ in range(5000):
            parts = [run(" ".join(rnd.choice(words) for _ in range(rnd.randint(1, 4))) + " ", ITALIC if rnd.random() < .3 else "") if rnd.random() < .85 else NOTE for _ in range(rnd.randint(2, 7))]
            old = "<w:p>" + "".join(parts) + "</w:p>"
            toks = said(old).split(" ")
            if len(toks) < 3:
                continue
            i = rnd.randrange(len(toks) - 1)
            j = min(len(toks) - 1, i + rnd.randint(0, 4))
            new = " ".join(toks[:i] + [rnd.choice(words).upper() for _ in range(rnd.randint(0, 3))] + toks[j:])
            try:
                plain = docx_inplace.edit(old, new)
            except docx_inplace.InPlaceError:
                continue
            after = docx_inplace.track(old, new, stamp())
            self.assertEqual(docx_inplace.normal(docx_inplace.accepted(after)), docx_inplace.normal(plain))
            self.assertEqual(docx_inplace.normal(docx_inplace.refused(after)), docx_inplace.normal(old))
            self.assertEqual(docx_inplace.is_tracked(after), new != said(old))
            done += 1
        self.assertGreater(done, 1500)


class WholeFile(unittest.TestCase):
    def test_body_and_note(self):
        with tempfile.TemporaryDirectory() as folder:
            source, out = with_notes(folder, FIRST, SECOND), Path(folder) / "copia.docx"
            edits = {"footnotes:p0": SAID.replace("mestre", "mestres"), "p1": "A rede ficou no porto."}
            report = docx.apply(source, edits, out, track="Ana & Rui")
            self.assertEqual((report["verified"]["status"], sorted(report["verified"]["tracked"])), ("PASS", ["footnotes:p0", "p1"]))
            read = docx.extract(out, other_parts=True)
            self.assertEqual({e["id"]: e["text"] for e in [*read["elements"], *read["other_parts"]] if e["id"] in edits}, edits)
            with zipfile.ZipFile(out) as z:
                marks = re.findall(r'<w:(?:ins|del) w:id="(\d+)" w:author="([^"]*)"', z.read("word/document.xml").decode() + z.read("word/footnotes.xml").decode())
            self.assertEqual((len(marks), len({n for n, _ in marks}), {who for _, who in marks}), (4, 4, {"Ana &amp; Rui"}))

    def test_a_mark_that_hides_a_change_is_seen(self):
        with tempfile.TemporaryDirectory() as folder:
            source, out, bad = with_notes(folder, SECOND), Path(folder) / "copia.docx", Path(folder) / "mexida.docx"
            docx.apply(source, {"p1": "A rede ficou no porto."}, out, track="Ana")
            with zipfile.ZipFile(out) as a, zipfile.ZipFile(bad, "w") as b:
                for name in a.namelist():
                    b.writestr(name, a.read(name).decode().replace("A rede ficou", "A rede sumiu"))
            report = docx.check(source, bad)
            self.assertEqual(report["status"], "FAIL")
            self.assertIn("does not give the original back", " ".join(report["problems"]))

    def test_the_name_is_needed(self):
        with tempfile.TemporaryDirectory() as folder:
            source = with_notes(folder, SECOND)
            for name in (" ", "Ana\nRui"):
                with self.subTest(name), self.assertRaises(docx.DocxError):
                    docx.apply(source, {"p1": "A rede ficou no porto."}, Path(folder) / "copia.docx", track=name)

    def test_the_command(self):
        with tempfile.TemporaryDirectory() as folder:
            source, out, edits = with_notes(folder, SECOND), Path(folder) / "copia.docx", Path(folder) / "edits.json"
            edits.write_text(json.dumps({"p1": "A rede ficou no porto."}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as said_out:
                code = cli.main(["docx", "apply", str(source), str(edits), "--out", str(out), "--track", "--author", "Ana"])
            self.assertEqual((code, json.loads(said_out.getvalue())["check"]["tracked"]), (0, ["p1"]))


if __name__ == "__main__":
    unittest.main()
