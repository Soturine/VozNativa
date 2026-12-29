"""v0.39 C4: the inventory of the diagnose rules (docs/evaluation/DIAGNOSE_RULES.md) says what the code does."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import voznativa.diagnose as module
from voznativa.diagnose import diagnose

DOC = ROOT / "docs" / "evaluation" / "DIAGNOSE_RULES.md"
FORMAL = {"register": {"value": "professional-formal", "source": "explicit"}}
CONTEXTS = ({}, FORMAL, {"register": {"value": "casual", "source": "explicit"}},
            {"genre": {"value": "literary", "source": "explicit"}})
ROW = re.compile(r"^\| `(\w+)` \| ([^|]+) \| (\S+) \| (\S+) \| (\S+) \| (\S+) \|$", re.M)


def _action(kind, text, context):
    return next((d["action"] for d in diagnose(text, context)["diagnostics"] if d["type"] == kind), "—")


class Inventory(unittest.TestCase):
    rows = ROW.findall(DOC.read_text(encoding="utf-8"))

    def test_the_table_says_what_the_code_does(self):
        self.assertEqual(len(self.rows), 93)
        for kind, example, *said in self.rows:
            with self.subTest(kind):
                self.assertEqual([_action(kind, example.strip(), c) for c in CONTEXTS], said)

    def test_no_rule_of_the_code_is_left_out(self):
        source = Path(module.__file__).read_text(encoding="utf-8")
        kinds = set(re.findall(r'\b(?:add|hint)\("(\w+)"', source)) | set(re.findall(r'_d\((?:"\w+"(?: if artistic else "\w+")?|cls), "(\w+)"', source))
        slips = (Path(module.__file__).parent / "slips.py").read_text(encoding="utf-8")
        slips += (Path(module.__file__).parent / "mixups.py").read_text(encoding="utf-8")
        slips += (Path(module.__file__).parent / "forms.py").read_text(encoding="utf-8")
        slips += (near := (Path(module.__file__).parent / "nearwords.py").read_text(encoding="utf-8"))
        kinds |= set(re.findall(r'\("(\w+)", _(?:PAIRS|PHRASES)\)', near))
        for name in ("spelling.py", "hyphens.py", "placement.py", "commas.py", "usage.py", "crase.py", "concord.py", "govern.py", "everyday.py", "hurried.py", "spoken.py", "agreement.py", "oldaccent.py", "nounsgender.py", "typos.py", "loose.py", "clauses.py"):
            slips += (Path(module.__file__).parent / name).read_text(encoding="utf-8")
        kinds |= set(re.findall(r'(?:out\.append\(\(|\badd\(|\baccent\()"(\w+)"', slips))
        self.assertEqual(kinds - {"repetition"}, {r[0] for r in self.rows})

    def test_every_rule_has_a_measure_or_is_said_to_have_none(self):
        measured = DOC.read_text(encoding="utf-8").split("## O que se mediu")[1].split("## O que o inventário mostra")[0]
        self.assertEqual([r[0] for r in self.rows if f"`{r[0]}`" not in measured], [])

    def test_nothing_is_fixed_alone_inside_a_quotation(self):
        for kind, example, *_ in self.rows:
            with self.subTest(kind):
                self.assertNotEqual(_action(kind, f"O cartaz dizia: “{example.strip()}” Ninguém reparou.", FORMAL), "auto_fix")


if __name__ == "__main__":
    unittest.main()
