"""V105-GAP-23 (v0.11 CP6): every rewrite attempt says what happened to it and why.

The v0.10.5 record kept the status and the issue codes of each attempt but not
who rejected it (deterministic gate, judge, or the NO_CHANGE retry), the
severity and message of the issues, nor the judge's reasons. Without that, the
four engine omissions of the prospective holdout could not be classified as
necessary or unnecessary rejections.
"""
import hashlib
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.engine import rewrite  # noqa: E402
from voznativa.providers import StaticProvider  # noqa: E402
from voznativa.router import route  # noqa: E402

SOURCE = "É importante destacar que o deploy não deve ser feito antes das 18h, porque o banco estará em manutenção."
FLIPPED = "<final>O deploy deve ser feito antes das 18h, porque o banco estará em manutenção.</final>"
CLEAN_TEXT = "O deploy não deve ser feito antes das 18h, porque o banco estará em manutenção."
CLEAN = f"<final>{CLEAN_TEXT}</final>"


def ctx(**kw):
    kw.setdefault("genre", "technical")
    return route(SOURCE, **kw)


def declared(provider, model):
    provider.model = model
    return provider


class AttemptRecord(unittest.TestCase):
    def test_deterministic_rejection_names_the_gate_and_the_issue(self):
        result = rewrite(SOURCE, ctx(), StaticProvider([FLIPPED, CLEAN]), attempts=3)
        first, second = result["attempts"]
        self.assertEqual(first["decision"], "rejected_deterministic")
        critical = [i for i in first["issues"] if i["severity"] == "critical"]
        self.assertTrue(critical)
        self.assertIn("negation", critical[0]["code"])
        self.assertTrue(critical[0]["message"])
        self.assertEqual(second["decision"], "selected")

    def test_judge_rejection_keeps_the_judge_reasons(self):
        reject = json.dumps({"verdict": "not_equivalent", "claims": [
            {"source": "o banco estará em manutenção", "status": "omitted", "note": "o motivo sumiu"}]})
        accept = json.dumps({"verdict": "equivalent", "claims": [{"source": "x", "status": "preserved"}]})
        writer = declared(StaticProvider([CLEAN, CLEAN.replace("porque", "pois")]), "writer-model")  # integral round (VN-B): the retry brings another text; the same text, once rejected, is not judged again
        judge = declared(StaticProvider([reject, accept, accept]), "judge-model")
        result = rewrite(SOURCE, ctx(), writer, judge_provider=judge)
        first = result["attempts"][0]
        self.assertEqual(first["decision"], "rejected_judge")
        self.assertTrue(any("o motivo sumiu" in r for r in first["judge_reasons"]))
        self.assertEqual(result["attempts"][-1]["decision"], "selected")

    def test_every_attempt_failing_is_recorded_before_the_original_returns(self):
        result = rewrite(SOURCE, ctx(), StaticProvider([FLIPPED, FLIPPED]), attempts=2)
        self.assertEqual(result["outcome"], "returned_original")
        self.assertEqual([a["decision"] for a in result["attempts"]], ["rejected_deterministic"] * 2)

    def test_best_of_n_marks_the_runner_up(self):
        review = "<final>Apenas o deploy não deve ser feito antes das 18h, porque o banco estará em manutenção.</final>"
        result = rewrite(SOURCE, ctx(), StaticProvider([review, CLEAN]), candidates=2)
        decisions = sorted(a["decision"] for a in result["attempts"])
        self.assertEqual(decisions, ["not_selected", "selected"])

    def test_candidate_is_identified_by_hash_and_size(self):
        result = rewrite(SOURCE, ctx(), StaticProvider([CLEAN]))
        entry = result["attempts"][0]
        self.assertEqual(entry["candidate_sha256"], hashlib.sha256(CLEAN_TEXT.encode("utf-8")).hexdigest())
        self.assertEqual(entry["candidate_words"], len(CLEAN_TEXT.split()))

    def test_no_change_retry_is_named(self):
        # An e-mail asked as a WhatsApp message: the first NO_CHANGE is asked again (test_hardening_v040).
        from evals.test_hardening_v040 import EMAIL, WHATSAPP
        result = rewrite(EMAIL, route(EMAIL, channel="whatsapp"), StaticProvider(["NO_CHANGE", WHATSAPP]),
                         attempts=2)
        self.assertEqual(result["attempts"][0]["decision"], "no_change_rejected")
        self.assertEqual(result["attempts"][1]["decision"], "selected")

    def test_issue_list_is_bounded(self):
        result = rewrite(SOURCE, ctx(), StaticProvider([FLIPPED, FLIPPED]), attempts=2)
        for entry in result["attempts"]:
            self.assertLessEqual(len(entry["issues"]), 8)
            for issue in entry["issues"]:
                self.assertLessEqual(len(issue["message"]), 200)


if __name__ == "__main__":
    unittest.main()
