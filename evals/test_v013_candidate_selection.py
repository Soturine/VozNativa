"""VN-B (PR #8, integral round): the signal ranking picks which eligible candidate the judge reads first.

Before: with ``candidates > 1`` the judge read only the top-ranked candidate (fewest alerts); when it rejected
that one, the other eligible candidates of the same attempt were thrown away and the engine generated again
(or, on the last attempt, returned the original). Now the judge reads the next eligible candidate of the same
attempt before generating again: no extra generation call, a rejected candidate is never accepted, and a
deterministic ``fail`` is never sent to the judge.
"""
import json
import re
import unittest

from voznativa import engine
from voznativa.compare import compare
from voznativa.providers import StaticProvider
from voznativa.review import content_hash
from voznativa.router import route

ORIGINAL = ("O cliente não aceitou a proposta porque o preço estava alto. "
            "Depois ele pediu outra reunião com a equipe.")
# a paraphrase with major alerts, which the judge accepts
GOOD = "Achando o valor caro, o cliente recusou a oferta e marcou um novo encontro com o time."
# reverses the time order; the gate sees nothing (no_deterministic_issues), the judge rejects it
BAD = ("O cliente não aceitou a proposta porque o preço estava alto. "
       "Antes ele pediu outra reunião com a equipe.")
# fails the deterministic gate (negation removed)
FAIL = ("O cliente aceitou a proposta porque o preço estava alto. "
        "Depois ele pediu outra reunião com a equipe.")


class OracleJudge:
    """Answers by the candidate it is shown: equivalent for GOOD, not_equivalent for anything else."""
    id = "judge:oracle"
    model = "gpt-oracle"  # observable identity: another vendor than the writer, so the relation can accept

    def __init__(self):
        self.seen = []

    def generate(self, prompt, n=1):
        cand = re.search(r'"candidate_sha256": "([0-9a-f]+)"', prompt).group(1)
        self.seen.append(cand)
        good = cand == content_hash(GOOD)
        alerts = [{"id": a, "label": "acceptable", "reason": "paráfrase legítima"}
                  for a in re.findall(r"^(A\d+) \[", prompt, re.M)]
        return [json.dumps({
            "kind": "llm", "judge_id": "oracle", "generator_relation": "different_provider",
            "verdict": "equivalent" if good else "not_equivalent",
            "original_sha256": content_hash(ORIGINAL), "candidate_sha256": cand,
            "claims": [{"source": "o cliente não aceitou a proposta", "status": "preserved"},
                       {"source": "porque o preço estava alto", "status": "preserved"},
                       {"source": "Depois ele pediu outra reunião", "status": "preserved" if good else "reversed"}],
            "added_claims": [], "alerts": alerts})]


def run(cands, attempts=1, candidates=2):
    writer, judge = StaticProvider(list(cands)), OracleJudge()
    writer.model = "claude-writer"
    out = engine.rewrite(ORIGINAL, route(ORIGINAL), writer, attempts=attempts, candidates=candidates,
                         judge_provider=judge, judge_votes=1, force=True)
    return out, writer, judge


class Preconditions(unittest.TestCase):
    def test_gate_statuses(self):
        self.assertEqual(compare(ORIGINAL, GOOD)["status"], "review_required")
        self.assertEqual(compare(ORIGINAL, BAD)["status"], "no_deterministic_issues")
        self.assertEqual(compare(ORIGINAL, FAIL)["status"], "fail")


class NextEligible(unittest.TestCase):
    def test_judge_reads_the_next_eligible_candidate_in_either_order(self):
        for order in ([GOOD, BAD], [BAD, GOOD]):
            with self.subTest(order=[c[:12] for c in order]):
                out, writer, judge = run(order)
                self.assertEqual(out["outcome"], "accepted")
                self.assertEqual(out["text"], GOOD)
                self.assertEqual(len(writer.calls), 1, "no extra generation call")
                decisions = {a["preview"][:12]: a["decision"] for a in out["attempts"]}
                self.assertEqual(decisions[BAD[:12]], "rejected_judge")
                self.assertEqual(decisions[GOOD[:12]], "selected")

    def test_rejected_candidates_are_never_accepted(self):
        out, _, judge = run([BAD, BAD])
        self.assertEqual(out["outcome"], "returned_original")
        self.assertEqual(out["text"], ORIGINAL)
        self.assertEqual(len(judge.seen), 2)

    def test_deterministic_fail_is_never_judged(self):
        out, _, judge = run([FAIL, BAD])
        self.assertEqual(out["outcome"], "returned_original")
        self.assertEqual(judge.seen, [content_hash(BAD)])

    def test_single_candidate_behaviour_unchanged(self):
        # candidates=1 (the default): a rejection asks the writer again, with the judge's feedback
        out, writer, judge = run([BAD, GOOD], attempts=2, candidates=1)
        self.assertEqual(out["outcome"], "accepted")
        self.assertEqual(len(writer.calls), 2)
        self.assertIn("o juiz semântico", writer.calls[1])


if __name__ == "__main__":
    unittest.main()
