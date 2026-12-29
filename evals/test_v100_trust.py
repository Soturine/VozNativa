"""v0.100: each warning says how its kind did in the readings of whole texts. Every sentence was made up."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from voznativa import diagnose as module  # noqa: E402
from voznativa.diagnose import diagnose  # noqa: E402

RECORD = json.loads((ROOT / "voznativa" / "data" / "diagnose_record.json").read_text(encoding="utf-8"))


class Trust(unittest.TestCase):
    def test_each_warning_carries_the_count_of_its_kind(self):
        report = diagnose("A infra-estrutura do porto é velha, e o circulo de barcos cresceu.", {"register": {"value": "professional-formal"}})
        by = {d["type"]: d for d in report["diagnostics"]}
        self.assertEqual(by["old_hyphen"]["trust"], "firm")
        self.assertEqual(by["missing_accent"]["trust"], "check")
        for d in report["diagnostics"]:
            self.assertEqual([d["record"]["wrong"], d["record"]["read"]], RECORD["types"][d["type"]])
        self.assertEqual(sum(report["trust"].values()), len(report["diagnostics"]))

    def test_the_three_answers(self):
        self.assertEqual(module._trust("a_kind_nobody_read"), ("unmeasured", {"read": 0, "wrong": 0}))
        for kind, (wrong, read) in RECORD["types"].items():
            with self.subTest(kind):
                self.assertEqual(module._trust(kind)[0], "unmeasured" if read < 10 else "firm" if wrong / read <= 0.08 else "check")

    def test_a_text_with_nothing_to_say(self):
        self.assertEqual(diagnose("O barco saiu cedo.")["trust"], {})

    def test_the_record_adds_up(self):
        self.assertEqual(sum(read for _, read in RECORD["types"].values()), sum(r["read"] for r in RECORD["readings"]))
        self.assertEqual(sum(wrong for wrong, _ in RECORD["types"].values()), sum(r["wrong"] for r in RECORD["readings"]))


if __name__ == "__main__":
    unittest.main()
