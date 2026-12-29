"""v0.24 F8: the cumulative matrix keeps every original id once, with a state from the closed list."""
import re
import unittest
from pathlib import Path

DOC = Path(__file__).resolve().parent.parent / "docs" / "releases" / "v0.102" / "PROMISE_MATRIX.md"      # the copy in force
STATES = {"PASS", "TESTED_LOCAL", "MEASURED_SMALL", "PARTIAL", "FRESH_HOLDOUT", "BLOCKED", "NOT_RUN", "NOT_ADOPTED",
          "ACCEPTED_RISK", "N/A"}
IDS = ([f"G{n}" for n in range(1, 10)] + [f"L{n:02}" for n in range(1, 36)] + [f"Q{n:02}" for n in range(1, 14)]
       + [f"VN12-{n:02}" for n in range(1, 9)] + [f"E{n:02}" for n in range(1, 11)] + [f"VO-{n:02}" for n in range(1, 6)]
       + ["V011-GAP-14", "V011-GAP-26", "V011-GAP-34", "V011-GAP-36", "V105-GAP-18", "V105-GAP-23"]
       + [f"I-{n:02}" for n in range(1, 23)] + [f"A{n}" for n in range(1, 9)] + [f"B{n}" for n in range(1, 10)]
       + ["C1", "C2", "D1", "E1", "E2", "H1", "H2", "H3"])


def rows():
    out = []
    for line in DOC.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else []
        if cells and re.fullmatch(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*", cells[0]) and cells[0] != "ID" and len(cells) >= 4:
            out.append(cells)
    return out


class Matrix(unittest.TestCase):
    def test_every_original_id_has_one_row(self):
        found = [r[0] for r in rows()]
        self.assertEqual(sorted(set(IDS) - set(found)), [])
        self.assertEqual(sorted({i for i in found if found.count(i) > 1}), [])

    def test_every_row_has_one_known_state(self):
        for cells in rows():
            self.assertEqual(len([c for c in cells[1:] if c in STATES]), 1, cells[0])

    def test_each_requirement_names_its_test_family(self):
        layers = [cells for cells in rows() if re.fullmatch(r"L\d\d", cells[0])]
        self.assertTrue(layers)
        for cells in layers:
            self.assertEqual(cells[1], "T" + cells[0][1:])

    def test_nothing_is_left_to_fill(self):
        self.assertNotIn("@@", DOC.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
