"""v0.11 CP5: the declared mode reaches every path that builds a plan, and the plan says
"allowed" where only the request opens a sentence and "required" where a finding asks for a change.

Before, ``plan --mode`` existed but ``rewrite-prompt`` and the engine built the plan without the mode,
so a POLISH request could still reach the writer as "F1: manter como está" for every sentence, the
same contradiction found in the v0.10.5 sessions (V105-GAP-16). A mode opens sentences to change; it
does not order the writer to change a sentence that already serves the request.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from voznativa.engine import rewrite, skill_prompt
from voznativa.planner import plan, prompt_block
from voznativa.providers import StaticProvider
from voznativa.router import route

ROOT = Path(__file__).resolve().parents[1]
ABSTRACT = ("Este estudo teve como objetivo analisar a adesão ao tratamento em 120 pacientes atendidos em 2022. "
            "Os dados foram coletados por meio de questionário aplicado pela equipe. "
            "Os resultados indicaram que 64% dos pacientes mantiveram o tratamento por seis meses. "
            "Conclui-se que o acompanhamento mensal pode estar associado a maior adesão.")
# a sentence with a detector finding ("É importante destacar que" is a formula the planner cuts)
WITH_FINDING = "É importante destacar que o prazo de entrega é sexta-feira. A equipe já foi avisada por e-mail."
MIXED = ("A função abaixo calcula o total do pedido.\n\n```python\ndef total(itens):\n    return sum(itens)\n```\n\n"
         "> Nada se cria, tudo se transforma.\n\nO resultado é usado no relatório mensal.")


def ctx(text, **kw):
    return route(text, **kw)


class Authority(unittest.TestCase):
    def test_mode_only_sentences_are_permitted_not_required(self):
        p = plan(ABSTRACT, ctx(ABSTRACT, genre="academic"), mode="POLISH")
        prose = [r for r in p["sentences"] if r["kind"] == "prose"]
        self.assertTrue(prose)
        self.assertEqual({r["authority"] for r in prose}, {"permitted"})

    def test_a_finding_makes_its_sentence_required(self):
        p = plan(WITH_FINDING, ctx(WITH_FINDING, genre="corporate"), mode="POLISH")
        first = p["sentences"][0]
        self.assertEqual(first["authority"], "required")

    def test_kept_sentences_have_no_authority(self):
        p = plan(ABSTRACT, ctx(ABSTRACT, genre="academic"), mode="REVIEW")
        self.assertEqual({r["authority"] for r in p["sentences"]}, {None})

    def test_prompt_says_keeping_is_valid_for_permitted_sentences(self):
        block = prompt_block(plan(ABSTRACT, ctx(ABSTRACT, genre="academic"), mode="POLISH"))
        self.assertNotIn("manter como está", block)
        self.assertIn("manter também vale", block)

    def test_prompt_keeps_the_order_for_required_sentences(self):
        block = prompt_block(plan(WITH_FINDING, ctx(WITH_FINDING, genre="corporate"), mode="POLISH"))
        first = next(line for line in block.splitlines() if line.startswith("- F1"))
        self.assertNotIn("manter também vale", first)

    def test_code_and_quotations_stay_closed_under_polish_and_adapt(self):
        for mode in ("POLISH", "ADAPT"):
            p = plan(MIXED, ctx(MIXED), mode=mode)
            closed = [r for r in p["sentences"] if r["kind"] not in ("prose", "list_item")]
            self.assertTrue(closed, mode)
            self.assertEqual({r["op"] for r in closed}, {"keep"}, mode)
            self.assertNotIn("def total", " ".join(r["preview"] for r in p["sentences"]
                                                    if r.get("authority") == "permitted"))


class ModeReachesEveryPath(unittest.TestCase):
    def test_skill_prompt_with_mode_opens_the_sentences(self):
        c = ctx(ABSTRACT, genre="academic")
        without = skill_prompt(ABSTRACT, c)
        with_mode = skill_prompt(ABSTRACT, c, mode="POLISH")
        self.assertNotIn("manter também vale", without)
        self.assertIn("manter também vale", with_mode)

    def test_engine_sends_the_mode_plan_to_the_writer(self):
        provider = StaticProvider(["NO_CHANGE"] * 6)
        rewrite(ABSTRACT, ctx(ABSTRACT, genre="academic"), provider, force=True, mode="POLISH", attempts=1)
        self.assertTrue(provider.calls)
        self.assertIn("manter também vale", provider.calls[0])
        self.assertNotIn("manter como está", provider.calls[0])

    def test_engine_without_mode_is_unchanged(self):
        provider = StaticProvider(["NO_CHANGE"] * 6)
        rewrite(ABSTRACT, ctx(ABSTRACT, genre="academic"), provider, force=True, attempts=1)
        self.assertTrue(provider.calls)
        self.assertNotIn("manter também vale", provider.calls[0])

    def test_cli_rewrite_prompt_accepts_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp, "t.txt")
            src.write_text(ABSTRACT, encoding="utf-8")
            done = subprocess.run([sys.executable, "-m", "voznativa", "rewrite-prompt", str(src), "--genre",
                                   "academic", "--mode", "POLISH"], cwd=ROOT, capture_output=True, text=True,
                                  encoding="utf-8", env={**__import__("os").environ, "PYTHONUTF8": "1"})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("manter também vale", done.stdout)

    def test_cli_plan_rejects_create_as_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp, "t.txt")
            src.write_text(ABSTRACT, encoding="utf-8")
            done = subprocess.run([sys.executable, "-m", "voznativa", "rewrite-prompt", str(src), "--mode", "CREATE"],
                                  cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertNotEqual(done.returncode, 0)


if __name__ == "__main__":
    unittest.main()
