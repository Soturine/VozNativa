"""v0.41: the look-up that comes before correcting an old text, as the Skill asks for it and as the command answers it."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ask(text: str, *flags: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "a.txt"
        path.write_text(text, encoding="utf-8")
        done = subprocess.run([sys.executable, "-m", "voznativa", "atlas", "orthography", str(path), *flags], capture_output=True)
        return json.loads(done.stdout.decode("utf-8"))


class TheCommand(unittest.TestCase):
    def test_a_text_not_recognised_as_old_is_told_apart_from_a_clean_one(self):
        r = ask("A memoria do homem tem repugnancia pelas recordaões tristes.")
        self.assertIsNone(r["period_spelling"])
        self.assertIn("--year", r["period_spelling_note"])
        self.assertEqual(ask("A memoria do homem tem repugnancia pelas recordaões tristes.", "--year", "1890")["period_spelling"]["not_found"][0]["word"],
                         "recordaões")

    def test_the_suspicions_come_before_the_long_part_of_the_answer(self):
        for flags in ((), ("--year", "1890")):
            r = list(ask("Hontem a pharmacia recebeu o coronnel, e elle ficou.", *flags))
            self.assertLess(r.index("period_spelling"), r.index("signals" if flags else "markers"))

    def test_a_word_it_knows_nothing_about_is_listed_apart_and_not_accused(self):
        """In neither list, "cultivae" was read as a slip and modernised, and "diffunddir" was not seen at all."""
        r = ask("Mulheres, cultivae hontem o espirito e a luz que sabeis diffunddir ao coronnel.")["period_spelling"]
        self.assertEqual(r["unlisted"], ["cultivae", "diffunddir"])
        self.assertEqual([s["word"] for s in r["not_found"]], ["coronnel"])
        self.assertIn("most of them are right", r["basis"])

    def test_a_year_after_the_reform_says_nothing_about_it(self):
        self.assertFalse([k for k in ask("Hontem a pharmacia abriu.", "--year", "2020") if k.startswith("period")])


class TheSkill(unittest.TestCase):
    def test_the_look_up_is_the_first_step_of_the_part_that_agents_follow(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8") if (ROOT / "SKILL.md").exists() else None
        if skill is None:
            self.skipTest("the wheel has no SKILL.md at the root")
        first = re.search(r"## O essencial.*?\n\n(.*?)\n\n", skill, re.S).group(1)
        self.assertIn("atlas orthography", first)
        self.assertIn("texto antigo", re.search(r"^description: .*$", skill, re.M).group(0))


if __name__ == "__main__":
    unittest.main()
