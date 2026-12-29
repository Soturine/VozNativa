"""v0.101: the text of a footnote is corrected as the text of the body is, and a sentence written again may lose its word in italics. Every text was made up."""
from __future__ import annotations

import contextlib
import io
import json
import random
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v09_docx import NS  # noqa: E402
from test_v099_docx_inplace import ITALIC, NOTE, OLD, THESIS, build, run  # noqa: E402
from voznativa import cli, docx, docx_inplace  # noqa: E402

REF = '<w:r><w:rPr><w:rStyle w:val="Refdenotaderodap"/></w:rPr><w:footnoteRef/></w:r>'
SPECIAL = '<w:footnote w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:footnote>'


def with_notes(folder: str, *notes: str, kind: str = "footnote") -> Path:
    """The thesis with one note for each paragraph of ``notes``."""
    source, out = build(folder, THESIS, "<w:p>" + run("A rede ficou no barco.") + "</w:p>"), Path(folder) / "com-notas.docx"
    body = "".join(f'<w:{kind} w:id="{n}">{xml_p}</w:{kind}>' for n, xml_p in enumerate(notes, 2))
    with zipfile.ZipFile(source) as a, zipfile.ZipFile(out, "w") as b:
        for name in a.namelist():
            b.writestr(name, a.read(name))
        b.writestr(f"word/{kind}s.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<w:{kind}s {NS}>{SPECIAL.replace("footnote", kind)}{body}</w:{kind}s>')
    return out


FIRST = '<w:p><w:pPr><w:pStyle w:val="Textodenotaderodap"/></w:pPr>' + REF + run(" Os mestre chamam isso de ") + run("tapera", ITALIC) + run(".") + "</w:p>"
SECOND = "<w:p>" + run("O registro começou em 1998.") + "</w:p>"
SAID = " Os mestre chamam isso de tapera."


class Notes(unittest.TestCase):
    def test_a_note_is_corrected(self):
        for kind in ("footnote", "endnote"):
            with self.subTest(kind), tempfile.TemporaryDirectory() as folder:
                source = with_notes(folder, FIRST.replace("footnoteRef", f"{kind}Ref"), SECOND, kind=kind)
                found = [e for e in docx.extract(source, other_parts=True)["other_parts"] if e["kind"] == kind]
                self.assertEqual([(e["id"], e["text"], bool(e.get("in_place")), e["editable"]) for e in found],
                                 [(f"{kind}s:p0", SAID, True, False), (f"{kind}s:p1", "O registro começou em 1998.", False, True)])
                out = Path(folder) / "copia.docx"
                report = docx.apply(source, {f"{kind}s:p0": SAID.replace("mestre", "mestres"), "p1": "A rede ficou no porto."}, out)
                self.assertEqual((report["verified"]["status"], report["edited"]), ("PASS", [f"{kind}s:p0", "p1"]))
                with zipfile.ZipFile(source) as a, zipfile.ZipFile(out) as b:
                    self.assertEqual(b.read(f"word/{kind}s.xml").decode(), a.read(f"word/{kind}s.xml").decode().replace("Os mestre ", "Os mestres "))

    def test_a_change_nobody_asked_for_is_seen(self):
        with tempfile.TemporaryDirectory() as folder:
            source, other = with_notes(folder, FIRST, SECOND), Path(folder) / "mexido.docx"
            with zipfile.ZipFile(source) as a, zipfile.ZipFile(other, "w") as b:
                for name in a.namelist():
                    data = a.read(name).decode()
                    b.writestr(name, data.replace("1998", "1989") if name.endswith("footnotes.xml") else data)
            self.assertEqual(docx.check(source, other, allowed=["p1"])["status"], "FAIL")
            self.assertEqual(docx.check(source, other)["changed_paragraphs"], ["footnotes:p1"])
            with zipfile.ZipFile(source) as a, zipfile.ZipFile(other, "w") as b:
                for name in a.namelist():
                    b.writestr(name, a.read(name).decode().replace('<w:rStyle w:val="Refdenotaderodap"/>', ""))
            self.assertEqual(docx.check(source, other)["status"], "FAIL")

    def test_an_edited_extract_with_a_note(self):
        with tempfile.TemporaryDirectory() as folder:
            source, out = with_notes(folder, FIRST, SECOND), Path(folder) / "copia.docx"
            ir = docx.extract(source, other_parts=True)
            next(e for e in ir["other_parts"] if e["id"] == "footnotes:p0")["text"] = SAID.replace("mestre", "mestres")
            edits = Path(folder) / "edits.json"
            edits.write_text(json.dumps(ir, ensure_ascii=False), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["docx", "apply", str(source), str(edits), "--out", str(out)]), 0)
            self.assertIn(SAID.replace("mestre", "mestres"), [e["text"] for e in docx.extract(out, other_parts=True)["other_parts"]])

    def test_an_id_that_is_not_there(self):
        with tempfile.TemporaryDirectory() as folder:
            source = with_notes(folder, FIRST)
            for pid in ("footnotes:p7", "header1:p0", "comments:p0"):
                with self.subTest(pid), self.assertRaises(docx.DocxError):
                    docx.apply(source, {pid: "Outro texto."}, Path(folder) / "copia.docx")


class TwoFormats(unittest.TestCase):
    LONG = "<w:p>" + run("Na foz, o ") + run("habitat", ITALIC) + run(" muda quando a maré sobe e os barcos voltam.") + "</w:p>"

    def test_the_word_in_italics_is_gone(self):
        lost: list[str] = []
        new = "Na foz, tudo troca-se quando a maré sobe e os barcos voltam."
        after = docx_inplace.edit(self.LONG, new, lost)
        self.assertEqual(("".join(p["text"] for p in docx_inplace.pieces(after)), lost), (new, ["habitat"]))
        self.assertEqual(docx_inplace.skeleton(after), docx_inplace.skeleton(self.LONG))
        self.assertTrue(all(p["look"] == "" for p in docx_inplace.pieces(after) if p["text"]))

    def test_the_report_says_what_was_lost(self):
        with tempfile.TemporaryDirectory() as folder:
            report = docx.apply(build(folder, self.LONG), {"p0": "Na foz, tudo troca-se quando a maré sobe e os barcos voltam."}, Path(folder) / "copia.docx")
            self.assertEqual(report["format_dropped"], {"p0": ["habitat"]})

    def test_a_word_that_stays_keeps_its_italics(self):
        after = docx_inplace.edit(self.LONG, "Na foz, o habitat fica igual quando a maré sobe e os barcos voltam.")
        self.assertEqual([p["text"] for p in docx_inplace.pieces(after) if p["look"]], ["habitat"])

    def test_what_nobody_sees_is_not_a_format(self):
        plain, arabic = run("Os barcos "), run("saem cedo.", "<w:rPr><w:bCs/><w:szCs w:val=\"24\"/></w:rPr>")
        after = docx_inplace.edit(f"<w:p>{plain}{arabic}</w:p>", "Os homens-voltam cedo.")
        self.assertEqual("".join(p["text"] for p in docx_inplace.pieces(after)), "Os homens-voltam cedo.")

    def test_the_call_of_a_note_is_not_crossed(self):
        noted = "<w:p>" + run("Os barcos") + NOTE + run(" saem cedo.") + "</w:p>"
        with self.assertRaises(docx_inplace.InPlaceError) as error:
            docx_inplace.edit(noted, "Os homens-voltam cedo.")
        self.assertIn("call of a note", str(error.exception))
        self.assertEqual("".join(p["text"] for p in docx_inplace.pieces(docx_inplace.edit(noted, "Os homens saem tarde."))), "Os homens saem tarde.")

    def test_a_tab_before_the_text(self):
        tab = '<w:r><w:tab/><w:t>Os barco saem.</w:t></w:r>'
        self.assertEqual(docx_inplace.edit(f"<w:p>{tab}</w:p>", "Todos os barcos saem."), "<w:p>" + tab.replace("Os barco", "Todos os barcos") + "</w:p>")
        self.assertIsNone(docx_inplace.pieces("<w:p>" + run("Rio") + tab + "</w:p>"))

    def test_changes_at_random(self):
        rnd, words = random.Random(101), "barco rede maré porto vila foz peixe canoa".split()
        for _ in range(3000):
            parts = [run(" ".join(rnd.choice(words) for _ in range(rnd.randint(1, 4))) + " ", ITALIC if rnd.random() < .3 else "") if rnd.random() < .85 else NOTE for _ in range(rnd.randint(2, 7))]
            xml_p = "<w:p>" + "".join(parts) + "</w:p>"
            old = "".join(p["text"] for p in docx_inplace.pieces(xml_p))
            toks = old.split(" ")
            if len(toks) < 3:
                continue
            i = rnd.randrange(len(toks) - 1)
            j = min(len(toks) - 1, i + rnd.randint(0, 5))
            new = " ".join(toks[:i] + [rnd.choice(words).upper() for _ in range(rnd.randint(0, 4))] + toks[j:])
            if not new.strip():
                continue
            try:
                after = docx_inplace.edit(xml_p, new)
            except docx_inplace.InPlaceError:
                continue
            self.assertEqual("".join(p["text"] for p in docx_inplace.pieces(after)), new)
            self.assertEqual(docx_inplace.skeleton(after), docx_inplace.skeleton(xml_p))


if __name__ == "__main__":
    unittest.main()
