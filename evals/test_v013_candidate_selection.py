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
# a paraphrase with major alerts that is in fact equivalent, which the judge accepts: "recusou" is the lexical
# negation of "aceitou", "uma nova reunião" is "outra reunião"; facts, cause and order are kept. (An earlier
# version used "Achando o valor caro ... marcou um novo encontro": that turns the price from a fact into the
# client's opinion and "asked for" into "booked", so it was not equivalent and must not be the accepted case.)
GOOD = ("O cliente recusou a proposta porque o preço estava alto. "
        "Depois ele pediu uma nova reunião com a equipe.")
# puts one group of people in the place of another; the gate sees nothing (no_deterministic_issues), the judge rejects it
BAD = ("O cliente não aceitou a proposta porque o preço estava alto. "
       "Depois ele pediu outra reunião com a família.")      # v0.73: "Antes" is seen now
# a paraphrase the gate leaves in review ("valor"/"time", a possible omission) and the judge leaves in review too
# (it labels the alert "contextual"): never accepted, delivered for review only when nothing better is accepted
REVIEWED = ("O cliente não aceitou a proposta porque o valor estava alto. "
            "Depois ele solicitou mais uma reunião com o time.")
# GOOD with the time order reversed: alerts in the gate (so it ranks after REVIEWED), rejected by the judge
REVERSED = ("O cliente recusou a proposta porque o preço estava alto. "
            "Antes ele pediu uma nova reunião com a equipe.")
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
        label = "contextual" if cand == content_hash(REVIEWED) else "acceptable"
        alerts = [{"id": a, "label": label, "reason": "paráfrase legítima"}
                  for a in re.findall(r"^(A\d+) \[", prompt, re.M)]
        return [json.dumps({
            "kind": "llm", "judge_id": "oracle", "generator_relation": "different_provider",
            "verdict": "equivalent" if good or label == "contextual" else "not_equivalent",
            "original_sha256": content_hash(ORIGINAL), "candidate_sha256": cand,
            "claims": [{"source": "o cliente não aceitou a proposta", "status": "preserved"},
                       {"source": "porque o preço estava alto", "status": "preserved"},
                       {"source": "Depois ele pediu outra reunião com a equipe",
                        "status": "preserved" if good or label == "contextual" else "reversed"}],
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
        self.assertEqual(compare(ORIGINAL, REVIEWED)["status"], "review_required")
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

    def test_a_rejected_text_is_not_judged_again(self):
        # a duplicate in the same attempt, or the writer repeating itself in the next one: re-asking until a
        # vote passes would be shopping for a lenient judge; the earlier rejection stands, at no call
        for cands, attempts, candidates in (([BAD, BAD], 1, 2), ([BAD, BAD], 2, 1)):
            with self.subTest(attempts=attempts, candidates=candidates):
                out, _, judge = run(cands, attempts=attempts, candidates=candidates)
                self.assertEqual(out["outcome"], "returned_original")
                self.assertEqual(judge.seen, [content_hash(BAD)])
                self.assertTrue(out["attempts"][1].get("judge_reused"))

    def test_deterministic_fail_is_never_judged(self):
        out, _, judge = run([FAIL, BAD])
        self.assertEqual(out["outcome"], "returned_original")
        self.assertEqual(judge.seen, [content_hash(BAD)])

    def test_a_candidate_left_in_review_does_not_hide_an_accepted_one(self):
        out, writer, judge = run([REVIEWED, GOOD])
        self.assertEqual(out["outcome"], "accepted")
        self.assertEqual(out["text"], GOOD)
        self.assertEqual(len(writer.calls), 1)
        decisions = {a["preview"][:20]: a["decision"] for a in out["attempts"]}
        self.assertEqual(decisions[REVIEWED[:20]], "judge_review_next")

    def test_review_is_delivered_when_nothing_better_is_accepted(self):
        # [REVIEWED, REVERSED]: the held one ranks first and the next is rejected (the fallback path);
        # BAD (no gate alert) ranks before REVIEWED, so there the held one is simply the last read
        self.assertEqual(compare(ORIGINAL, REVERSED)["status"], "review_required")
        for order in ([REVIEWED, REVERSED], [REVERSED, REVIEWED], [REVIEWED, BAD], [BAD, REVIEWED]):
            with self.subTest(order=[c[30:50] for c in order]):
                out, writer, _ = run(order)
                self.assertEqual(out["outcome"], "needs_review")
                self.assertEqual(out["text"], REVIEWED)
                self.assertEqual(len(writer.calls), 1)

    def test_single_candidate_behaviour_unchanged(self):
        # candidates=1 (the default): a rejection asks the writer again, with the judge's feedback
        out, writer, judge = run([BAD, GOOD], attempts=2, candidates=1)
        self.assertEqual(out["outcome"], "accepted")
        self.assertEqual(len(writer.calls), 2)
        self.assertIn("o juiz semântico", writer.calls[1])




# a requested destination the source does not meet (invented fixture: a notice asked as a chat message)
NOTICE = ("Prezados moradores,\nInformamos que a coleta de recicláveis passa a ocorrer às terças, a partir das 8h.\n"
          "Atenciosamente,\nAdministração")
CHAT = "<final>oi, gente! a coleta de recicláveis agora é às terças, a partir das 8h. abs, Administração</final>"


class NoChangeBesideARealEdit(unittest.TestCase):
    def test_no_change_does_not_hide_a_valid_edit_to_the_requested_destination(self):
        writer = StaticProvider(["NO_CHANGE", CHAT])
        out = engine.rewrite(NOTICE, route(NOTICE, channel="whatsapp"), writer, attempts=2, candidates=2)
        self.assertEqual(len(writer.calls), 1, "the valid edit of the same attempt is used, no new call")
        self.assertIn("coleta de recicláveis agora", out["text"])
        self.assertNotEqual(out["outcome"], "returned_original")

    def test_only_no_change_is_still_asked_again(self):
        writer = StaticProvider(["NO_CHANGE", "NO_CHANGE", CHAT, "NO_CHANGE"])
        out = engine.rewrite(NOTICE, route(NOTICE, channel="whatsapp"), writer, attempts=2, candidates=2)
        self.assertEqual(len(writer.calls), 2)
        self.assertIn("você respondeu NO_CHANGE", writer.calls[1])
        self.assertIn("coleta de recicláveis agora", out["text"])


if __name__ == "__main__":
    unittest.main()
