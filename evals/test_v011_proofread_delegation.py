"""v0.11 prospective finding (P10, V011-GAP-12): a confirmed formal error with no deterministic fix was left
in place by PROOFREAD.

``diagnose`` confirmed "nós vai" in a professional e-mail (ERROR_CONFIRMED, never auto_fix by design), but
the plan did not list it (the planner's grammar types left nos_agreement out) and ``rewrite --mode
PROOFREAD`` answered "no authorised formal fix" without asking the model. Deterministic fixes stay
deterministic; a confirmed error the engine cannot fix by itself goes to the writer with a PROOFREAD plan
(only formal errors act), and without a writer the result says which errors are pending.

Texts are synthetic and are not the prospective items."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from voznativa.planner import plan
from voznativa.router import route

ROOT = Path(__file__).resolve().parents[1]
EMAIL = ("Prezada Ana,\n\nInformamos que nós vai enviar a proposta revisada na segunda-feira, dia 9.\n\n"
         "Atenciosamente,\nEquipe Comercial")
EMAIL_FIXED = EMAIL.replace("nós vai enviar", "nós vamos enviar")
CHAT = "Oi, gente! Nós vai chegar umas oito, tá? Levo o refri."
TYPO = "O relatório vale à partir de hoje para o cliente, que não aprovou o orçamento."


class PlanListsTheError(unittest.TestCase):
    def test_a_confirmed_nos_agreement_is_a_required_row_in_formal_text(self):
        p = plan(EMAIL, route(EMAIL, genre="corporate"), mode="PROOFREAD")
        self.assertEqual(p["decision"], "edit")
        rows = [r for r in p["sentences"] if any(x["id"] == "grammar_nos_agreement" for x in r["reasons"])]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["authority"], "required")

    def test_informal_register_keeps_it(self):
        p = plan(CHAT, route(CHAT, genre="whatsapp"), mode="PROOFREAD")
        self.assertFalse([r for r in p["sentences"] if any(x["id"] == "grammar_nos_agreement" for x in r["reasons"])])


class ProofreadDelegates(unittest.TestCase):
    def run_cli(self, text, *args, candidate=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.txt"
            path.write_text(text, encoding="utf-8")
            extra = []
            if candidate is not None:
                cand = Path(tmp) / "c.txt"
                cand.write_text(candidate, encoding="utf-8")
                extra = ["--candidate", str(cand)]
            env = dict(os.environ, PYTHONPATH=str(ROOT), PYTHONIOENCODING="utf-8")
            done = subprocess.run([sys.executable, "-m", "voznativa", "rewrite", str(path), "--genre", "corporate",
                                   "--mode", "PROOFREAD", *extra, *args], cwd=tmp, capture_output=True, env=env)
            return done.returncode, json.loads(done.stdout.decode("utf-8"))

    def test_without_a_writer_the_pending_error_is_named(self):
        code, out = self.run_cli(EMAIL)
        self.assertEqual((out["outcome"], out["text"]), ("no_change", EMAIL))
        self.assertEqual([p["type"] for p in out["pending_formal_errors"]], ["nos_agreement"])
        self.assertIn("confirmed formal error", out["reason"])

    def test_with_a_writer_the_error_goes_to_the_model(self):
        code, out = self.run_cli(EMAIL, candidate=EMAIL_FIXED)
        self.assertEqual(out["text"], EMAIL_FIXED)
        self.assertIsNotNone(out["provider"])
        # without a judge the gate's alerts on the agreement fix ("vamos" read as a commitment marker and a
        # possible subjunctive) leave it for review; with a judge they become its contextual questions
        self.assertIn(out["outcome"], {"accepted", "needs_judgment", "needs_review"})

    def test_a_deterministic_fix_still_needs_no_model(self):
        code, out = self.run_cli(TYPO, candidate="o que o modelo escreveria")
        self.assertEqual(out["text"], TYPO.replace("à partir", "a partir"))
        self.assertIsNone(out["provider"])

    # V011-GAP-20 (prospective P01): an explicit request in PROOFREAD was not read when no formal error was
    # found. Synthetic text in the old spelling; the request, not a rule, asks for the change.
    OLD = "A pharmacia do bairro abriu cedo e o pharmaceutico já estava no balcão."
    MODERN = "A farmácia do bairro abriu cedo e o farmacêutico já estava no balcão."
    ASK = "pedido=Atualize a ortografia para a norma atual, sem trocar palavras"

    def test_a_request_goes_to_the_writer_even_with_no_formal_error(self):
        code, out = self.run_cli(self.OLD, "--attr", self.ASK, candidate=self.MODERN)
        self.assertIsNotNone(out["provider"])
        self.assertEqual(out["text"], self.MODERN)

    def test_without_a_writer_the_unread_request_is_named(self):
        code, out = self.run_cli(self.OLD, "--attr", self.ASK)
        self.assertEqual((out["outcome"], out["text"]), ("no_change", self.OLD))
        self.assertIn("Atualize a ortografia", out["request_not_read"])
        self.assertIn("only through a writer", out["reason"])

    def test_a_request_the_writer_leaves_unchanged_is_no_change(self):
        code, out = self.run_cli(self.OLD, "--attr", "pedido=Corrija os erros deste trecho", candidate=self.OLD)
        self.assertEqual(out["text"], self.OLD)
        self.assertIn(out["outcome"], {"no_change", "returned_original"})

    def test_dry_run_counts_the_call_for_a_request(self):
        code, out = self.run_cli(self.OLD, "--attr", self.ASK, "--dry-run", candidate=self.MODERN)
        self.assertTrue(out["would_call_model"])

    def test_the_call_budget_counts_the_writer_in_proofread(self):
        code, out = self.run_cli(EMAIL, "--dry-run", candidate=EMAIL_FIXED)
        self.assertGreater(out["budget"]["max_provider_calls"], 0)


class RequestIsFreeText(unittest.TestCase):
    """V011-GAP-20: "--attr pedido=..." with commas reached the writer and the judge as list fragments (and
    more than 8 commas refused the request). Lists stay for the other attributes."""

    def test_pedido_keeps_its_commas(self):
        from voznativa.task_context import parse_pairs
        ask = "Transforme em um post curto (até 60 palavras), na primeira pessoa, mantendo o tom, sem emojis, " \
              "sem hashtags, sem links, sem nomes, sem datas, sem números"
        self.assertEqual(parse_pairs([f"pedido={ask}", "genre=e-mail,post"]),
                         {"pedido": ask, "genre": ["e-mail", "post"]})

    def test_a_list_given_by_an_agent_is_read_as_one_request(self):
        from voznativa import engine
        context = {"task_context": {"attributes": {"pedido": {"value": ["Resuma em 60 palavras", "na primeira pessoa"]}}}}
        self.assertEqual(engine._judge_request(context, "ADAPT", [])["pedido"],
                         "Resuma em 60 palavras, na primeira pessoa")


if __name__ == "__main__":
    unittest.main()
