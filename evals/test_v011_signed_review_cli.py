"""A review signed by `voznativa review` must still verify when read back through `compare --judgment`.

Regression found by the v0.11 CI pty check: the CLI stamps relation_evidence=DECLARED on every judgment
file before validation, and that field was part of the signed body, so every signed review became
human_review_claimed."""
import json
import unittest

from voznativa import review
from voznativa.cli import _declared_judgment


class SignedReviewThroughCli(unittest.TestCase):
    def test_signature_survives_declared_relation_stamp(self):
        key = b"k" * 32
        judgment = {"kind": "human", "judge_id": "reviewer", "verdict": "equivalent", "claims": [],
                    "added_claims": [], "statement": "ok"}
        signed = review.sign(judgment, key)
        read_back = _declared_judgment(json.dumps(signed))
        self.assertEqual(read_back["relation_evidence"], "DECLARED")
        self.assertEqual(review._canonical(read_back), review._canonical(signed))

    def test_tampered_content_still_breaks_signature(self):
        key = b"k" * 32
        signed = review.sign({"kind": "human", "verdict": "equivalent", "claims": []}, key)
        tampered = dict(signed, verdict="not_equivalent")
        self.assertNotEqual(review._canonical(tampered), review._canonical(signed))


if __name__ == "__main__":
    unittest.main()
