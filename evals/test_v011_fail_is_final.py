"""v0.11 mutant battery (A-27): "a deterministic fail is never overridden" had no test.

``apply_judgment`` returns early on ``fail``. Removing that return passed the whole suite: the accepting
branches happen to exclude ``fail`` too, but the others do not. An ``uncertain`` vote turned a proven
violation into ``review_required``, and an unsigned human ``equivalent`` into ``human_review_claimed``. Every
kind and verdict below must leave a ``fail`` as ``fail``."""
import itertools
import unittest

from voznativa.compare import JUDGE_KINDS, JUDGE_VERDICTS, apply_judgment, compare
from voznativa.review import content_hash

ORIGINAL = "O contrato vence em 12 de março de 2027 e custa 480 reais por mês."
CHANGED = "O contrato vence em 12 de março de 2028 e custa 480 reais por mês."


def judgment(kind, verdict, **extra):
    return dict({"kind": kind, "verdict": verdict, "judge_id": "unit", "generator_relation": "different_provider",
                 "relation_evidence": "ENGINE_OBSERVED", "original_sha256": content_hash(ORIGINAL),
                 "candidate_sha256": content_hash(CHANGED)}, **extra)


class FailIsFinal(unittest.TestCase):
    def setUp(self):
        self.report = compare(ORIGINAL, CHANGED)
        self.assertEqual(self.report["status"], "fail")

    def test_no_judgment_of_any_kind_or_verdict_lifts_a_fail(self):
        for kind, verdict in itertools.product(sorted(JUDGE_KINDS), sorted(JUDGE_VERDICTS)):
            for extra in ({}, {"authenticity": "verified"}):
                with self.subTest(kind=kind, verdict=verdict, **extra):
                    merged = apply_judgment(self.report, judgment(kind, verdict, **extra))
                    self.assertEqual(merged["status"], "fail")
                    self.assertFalse(merged.get("safe_to_auto_accept"))

    def test_an_uncertain_vote_does_not_turn_a_violation_into_a_review(self):
        self.assertEqual(apply_judgment(self.report, judgment("llm", "uncertain"))["status"], "fail")

    def test_the_judgment_is_still_recorded(self):
        merged = apply_judgment(self.report, judgment("llm", "equivalent"))
        self.assertEqual(len(merged["evidence"]["judgments"]), len(self.report["evidence"]["judgments"]) + 1)


if __name__ == "__main__":
    unittest.main()
