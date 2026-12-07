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
TYPO = "O relatório foi enviado para o o cliente, que não aprovou o orçamento."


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
        self.assertNotIn("o o cliente", out["text"])
        self.assertIsNone(out["provider"])

    def test_the_call_budget_counts_the_writer_in_proofread(self):
        code, out = self.run_cli(EMAIL, "--dry-run", candidate=EMAIL_FIXED)
        self.assertGreater(out["budget"]["max_provider_calls"], 0)


if __name__ == "__main__":
    unittest.main()
