"""v0.43: the Skill runs commands the host accepts, keeps short texts short and corrects only what is wrong."""
import contextlib
import io
import json
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "experiments"))

TEXT = ("A feira de orquídeas abriu as portas ontem no parque da cidade. Os produtores chegaram cedo e montaram as barracas na praça. "
        "Há dois anos a feira não acontecia por falta de patrocínio. As crianças ganharam mudas e aprenderam a regar as plantas. "
        "A organização espera vender três mil vasos até o fim da semana. Nós sabemos que a chuva pode atrapalhar, mas a festa continua.")


@unittest.skipUnless((ROOT / "SKILL.md").exists(), "the wheel has no SKILL.md at the root")
class TheSkill(unittest.TestCase):
    def setUp(self):
        self.skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.essential = re.search(r"## O essencial.*?(?=\n## )", self.skill, re.S).group(0)

    def test_commands_run_alone_and_the_status_is_read_from_the_json(self):
        """Hosts refuse compound commands; asking for the exit code made agents write `; echo $?`."""
        self.assertIn("Rode cada comando sozinho", self.essential)
        self.assertIn("| Status | O que fazer |", self.skill)
        self.assertNotRegex(self.skill, r"(?i)aja pelo código de saída")

    def test_no_example_is_a_compound_command(self):
        for block in re.findall(r"```bash\n(.*?)```", self.skill, re.S):
            for line in block.splitlines():
                self.assertNotRegex(line, r"&&|;|\|\s*(?:head|tail)|\becho\b", line)

    def test_a_short_text_has_a_limit_that_the_person_can_change(self):
        self.assertIn("no máximo três frases", self.essential)
        self.assertIn("Se a pessoa der outro tamanho, vale o dela", self.essential)

    def test_a_correction_changes_only_what_is_wrong(self):
        self.assertIn("Sem erro, sem troca", self.essential)
        self.assertLess(self.essential.index("Sem erro, sem troca"), self.essential.index("Grave o texto em `texto.txt`"))


@unittest.skipUnless((ROOT / "scripts" / "experiments" / "v043_skill_proofread.py").exists(), "scripts are not in the wheel")
class TheConference(unittest.TestCase):
    def setUp(self):
        import v043_skill_proofread as proofread
        self.proofread = proofread
        self.wrong, self.slips = proofread.plant(TEXT, random.Random(3))

    def count(self, final):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "tasks.json").write_text(json.dumps({"tasks": [
                {"id": "x", "text": self.wrong, "published": TEXT, "slips": self.slips}]}), encoding="utf-8")
            (out / "x__new.json").write_text(json.dumps({"final_text": final, "skill_invoked": True, "seconds": 1}), encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as said:
                self.proofread.count(out / "tasks.json", out, ["new"])
        return json.loads(said.getvalue().splitlines()[-1])["new"]

    def test_the_planted_slips_are_undone_by_the_published_text(self):
        self.assertEqual(len(self.slips), self.proofread.SLIPS)
        for s in self.slips:
            self.assertEqual(TEXT[s["start"]:s["end"]], s["right"])
            self.assertNotEqual(s["right"], s["wrong"])

    def test_count_tells_a_fix_a_slip_left_and_another_place(self):
        right = self.count(TEXT)
        self.assertEqual((right["left"], right["other"]), (0, 0))
        self.assertEqual(self.count(self.wrong)["left"], self.proofread.SLIPS)
        self.assertEqual(self.count(TEXT.replace("abriu as portas", "começou"))["other"], 1)

    def test_the_wordings_of_the_splits_are_not_shared(self):
        import v042_skill_real_text as real
        for sets in ([set(v) for v in self.proofread.REQUESTS.values()], [set(real.PHRASES[k]["mail"]) for k in real.PHRASES]):
            self.assertEqual(sum(map(len, sets)), len(set().union(*sets)))


if __name__ == "__main__":
    unittest.main()
