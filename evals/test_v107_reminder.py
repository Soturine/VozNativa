"""v0.107: what ``docx apply`` says at the end, and a copy that is made again. Every text was made up."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))
from test_v099_docx_inplace import THESIS, build  # noqa: E402
from test_v103_documents import command  # noqa: E402


class Reminder(unittest.TestCase):
    def test_a_doubt_goes_in_a_copy_made_again(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            source, edits, notes, out = build(name, THESIS), folder / "edits.json", folder / "notas.json", folder / "copia.docx"
            edits.write_text(json.dumps({"p0": [["peixe", "peixes"]]}), encoding="utf-8")
            notes.write_text(json.dumps({"p0": [["habitat", "Dúvida: termo certo?"]]}), encoding="utf-8")
            before = source.read_bytes()
            asked = ["docx", "apply", str(source), str(edits), "--out", str(out), "--track"]
            code, said, _ = command(*asked)
            self.assertEqual((code, "--comments notas.json" in json.loads(said)["before_you_answer"]), (0, True))
            self.assertNotEqual(command(*asked, "--comments", str(notes))[0], 0)
            code, said, _ = command(*asked, "--comments", str(notes), "--overwrite")
            self.assertEqual((code, json.loads(said)["comments"], "before_you_answer" in json.loads(said)), (0, 1, False))
            self.assertNotEqual(command("docx", "apply", str(source), str(edits), "--out", str(source), "--overwrite")[0], 0)
            self.assertEqual(source.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
