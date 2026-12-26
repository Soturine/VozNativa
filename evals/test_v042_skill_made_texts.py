"""v0.42: the Skill is found and checks its work when a text is made from another (summary, e-mail, plain words)."""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))


@unittest.skipUnless((ROOT / "SKILL.md").exists(), "the wheel has no SKILL.md at the root")
class TheSkill(unittest.TestCase):
    def setUp(self):
        self.skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.description = re.search(r"^description: (.*)$", self.skill, re.M).group(1)

    def test_the_description_names_these_requests_and_loads(self):
        """An agent decides on the description alone; an unquoted ": " in it breaks the header and the Skill does not load at all."""
        for word in ("resumir", "do que trata", "explicar", "encurtar", "corrigir", "e-mail", "mensagem", "urgente", "texto antigo"):
            self.assertIn(word, self.description)
        self.assertNotIn(": ", self.description)
        self.assertLessEqual(len(self.description), 1024)

    def test_each_sentence_needs_a_source_before_the_text_is_written(self):
        essential = re.search(r"## O essencial.*?(?=\n## )", self.skill, re.S).group(0)
        self.assertIn("Sem lastro, sem frase", essential)
        self.assertLess(essential.index("Sem lastro"), essential.index("Grave o texto em `texto.txt`"))


@unittest.skipUnless((ROOT / "scripts" / "experiments" / "v042_skill_real_text.py").exists(), "scripts are not in the wheel")
class TheConference(unittest.TestCase):
    def test_texts_that_may_not_leave_are_not_drawn(self):
        import v042_skill_real_text as real
        text = " ".join(["palavra"] * 129) + " fim."
        rows = [("a", "wikinoticias", "cc_by"), ("b", "wikinoticias", "unknown"), ("c", "b2w-reviews01", "cc_by")]
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "fire-trial1").mkdir()
            (Path(tmp) / "fire-trial1" / "items.jsonl").write_text(
                "\n".join(json.dumps({"id": i, "source": s, "rights": r, "text": text}) for i, s, r in rows), encoding="utf-8")
            home, real.HOME = real.HOME, Path(tmp)
            try:
                drawn = [k for split in ("dev", "conf") for k, _ in real.pool("news", split, 110, 220)]
            finally:
                real.HOME = home
        self.assertEqual(drawn, ["a"])

    def test_the_wordings_of_the_two_halves_are_not_shared(self):
        import v042_skill_real_text as real
        for kind in ("mail", "short", "lay"):
            seen = {*real.PHRASES["dev2"][kind], *real.KINDS[kind][2:]}
            self.assertFalse(seen & set(real.PHRASES["conf2"][kind]))


if __name__ == "__main__":
    unittest.main()
