"""A sealed evidence folder says which files are gone, changed or new (v0.14, A3).

Integral round: two evidence folders were removed during a disk cleanup and nothing recorded which files had
existed, so the loss could only be described from memory.
"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "evidence_seal.py"
spec = importlib.util.spec_from_file_location("evidence_seal", SCRIPT)
seal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seal)


class EvidenceSeal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name) / "run"
        (self.dir / "sub").mkdir(parents=True)
        (self.dir / "judge.jsonl").write_text('{"id": "x"}\n', encoding="utf-8")
        (self.dir / "sub" / "report.json").write_text("{}", encoding="utf-8")

    def test_intact_folder_is_ok(self):
        self.assertEqual(seal.main(["seal", str(self.dir)]), 0)
        self.assertEqual(seal.check(self.dir)["status"], "OK")
        self.assertEqual(seal.main(["check", str(self.dir)]), 0)

    def test_removed_file_is_loss_and_named(self):
        seal.seal(self.dir)
        (self.dir / "judge.jsonl").unlink()
        result = seal.check(self.dir)
        self.assertEqual(result["status"], "LOSS")
        self.assertEqual(result["missing"], ["judge.jsonl"])
        self.assertEqual(seal.main(["check", str(self.dir)]), 1)

    def test_removed_folder_is_loss(self):
        self.assertEqual(seal.check(self.dir / "gone")["status"], "LOSS")

    def test_edit_and_addition_are_reported_apart(self):
        seal.seal(self.dir)
        (self.dir / "sub" / "report.json").write_text('{"edited": true}', encoding="utf-8")
        (self.dir / "later.txt").write_text("new", encoding="utf-8")
        result = seal.check(self.dir)
        self.assertEqual(result["status"], "CHANGED")
        self.assertEqual(result["changed"], ["sub/report.json"])
        self.assertEqual(result["added_after_seal"], ["later.txt"])

    def test_unsealed_folder_is_not_ok(self):
        self.assertEqual(seal.check(self.dir)["status"], "UNSEALED")

    def test_manifest_holds_no_content(self):
        manifest = seal.seal(self.dir)
        self.assertNotIn('"id": "x"', str(manifest))


if __name__ == "__main__":
    unittest.main()
