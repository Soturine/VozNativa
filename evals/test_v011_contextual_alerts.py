"""v0.11 audit A-02: non-critical gate alerts become contextual questions for the judge the engine runs.

Measured before this change (docs/releases/v0.11/AUDIT.md): over 711 alerts of 120 real rewrites, a judge
of another vendor confirmed 16% as meaning violations; families such as ``predicate_missing`` (0 of 26) and
``role_or_order_swapped`` (3 of 61) blocked valid rewrites, and the engine never asked its judge about a
``review_required`` candidate. Now, with only ``major`` alerts, the engine sends each alert, with its
evidence, as a question. Acceptance needs an ``equivalent`` verdict, a judge the engine ran with an
accepting relation, and **every** alert answered ``acceptable``. A ``violation`` fails; ``contextual`` or a
missing answer stays in review. ``critical`` alerts are never sent: they keep failing. A judgment read from
a file still accepts nothing (``ENGINE_OBSERVED`` only).
"""
import json
import unittest
from unittest import mock

from voznativa import engine, judge
from voznativa.compare import apply_judgment, compare, contextual_alerts
from voznativa.providers import StaticProvider
from voznativa.review import content_hash
from voznativa.router import route

ORIGINAL = "O cliente não aceitou a proposta porque o preço estava alto. Depois ele pediu outra reunião com a equipe."
PARAPHRASE = "Achando o valor caro, o cliente recusou a oferta e marcou um novo encontro com o time."
CRITICAL = "O cliente aceitou a proposta porque o preço estava alto. Depois ele pediu outra reunião com a equipe."


def report_with_alerts(original=ORIGINAL, candidate=PARAPHRASE):
    report = compare(original, candidate)
    return dict(report, contextual_alerts=contextual_alerts(report))


def answer(alerts, verdict="equivalent", observed=True, original=ORIGINAL, candidate=PARAPHRASE):
    a = {"kind": "llm", "judge_id": "unit", "verdict": verdict, "generator_relation": "different_provider",
         "original_sha256": content_hash(original), "candidate_sha256": content_hash(candidate),
         "claims": [{"source": "o cliente não aceitou a proposta", "status": "preserved"},
                    {"source": "porque o preço estava alto", "status": "preserved"},
                    {"source": "pediu outra reunião", "status": "preserved"}],
         "added_claims": [], "alerts": alerts}
    j = judge.validate(a, original, candidate)
    return dict(j, relation_evidence="ENGINE_OBSERVED") if observed else j


def labels(report, label):
    return [{"id": q["id"], "label": label, "reason": "paráfrase: recusou = não aceitou"}
            for q in report["contextual_alerts"]]


class Contract(unittest.TestCase):
    def test_precondition_only_major_alerts(self):
        r = report_with_alerts()
        self.assertEqual(r["status"], "review_required")
        self.assertTrue(r["contextual_alerts"])
        self.assertEqual({q["severity"] for q in r["contextual_alerts"]}, {"major"})
        self.assertTrue(all(q["evidence"] for q in r["contextual_alerts"]))

    def test_every_alert_acceptable_resolves_review(self):
        r = report_with_alerts()
        out = apply_judgment(r, answer(labels(r, "acceptable")))
        self.assertEqual(out["status"], "accepted_by_llm")
        self.assertEqual(sorted(out["review_resolved_by_judge"]),
                         sorted(q["code"] for q in r["contextual_alerts"]))

    def test_one_contextual_answer_keeps_review(self):
        r = report_with_alerts()
        alerts = labels(r, "acceptable")
        alerts[0]["label"] = "contextual"
        self.assertEqual(apply_judgment(r, answer(alerts))["status"], "review_required")

    def test_one_violation_fails(self):
        r = report_with_alerts()
        alerts = labels(r, "acceptable")
        alerts[-1]["label"] = "violation"
        self.assertEqual(apply_judgment(r, answer(alerts))["status"], "fail")

    def test_missing_answer_keeps_review(self):
        r = report_with_alerts()
        self.assertEqual(apply_judgment(r, answer(labels(r, "acceptable")[:-1]))["status"], "review_required")

    def test_declared_judgment_accepts_nothing(self):
        r = report_with_alerts()
        out = apply_judgment(r, answer(labels(r, "acceptable"), observed=False))
        self.assertEqual(out["status"], "review_required")

    def test_without_alert_questions_review_still_needs_a_person(self):
        r = compare(ORIGINAL, PARAPHRASE)          # no contextual_alerts: the old contract holds
        self.assertEqual(apply_judgment(r, answer([]))["status"], "review_required")

    def test_critical_is_never_a_question(self):
        r = compare(ORIGINAL, CRITICAL)
        self.assertEqual(r["status"], "fail")
        self.assertEqual(contextual_alerts(r), [])

    def test_judge_prompt_lists_the_questions(self):
        r = report_with_alerts()
        text = judge.prompt(ORIGINAL, PARAPHRASE, r)
        self.assertIn("ALERTAS DO VERIFICADOR", text)
        for q in r["contextual_alerts"]:
            self.assertIn(q["id"], text)


class EnginePath(unittest.TestCase):
    # integral round (VN-C): the reply inventories every claim of the original, as the judge prompt asks; a
    # reply that lists only the first claim is the lazy judge of test_only_the_easy_claim_stays_in_review
    FULL = [{"source": "o cliente não aceitou a proposta", "status": "preserved"},
            {"source": "porque o preço estava alto", "status": "preserved"},
            {"source": "pediu outra reunião", "status": "preserved"}]

    def _judge_reply(self, label, claims=FULL):
        r = report_with_alerts()
        body = {"kind": "llm", "judge_id": "unit", "verdict": "equivalent",
                "claims": claims, "added_claims": [], "alerts": labels(r, label)}
        return json.dumps(body, ensure_ascii=False)

    def _run(self, label, votes=2, claims=FULL):
        provider = StaticProvider([PARAPHRASE])
        judge_provider = StaticProvider([self._judge_reply(label, claims)] * votes)
        with mock.patch.object(engine, "_generator_relation", return_value="different_provider"):
            return engine.rewrite(ORIGINAL, route(ORIGINAL, genre="corporate"), provider, attempts=1,
                                  judge_provider=judge_provider, judge_votes=votes, force=True)

    def test_engine_asks_and_accepts_when_every_vote_resolves_every_alert(self):
        result = self._run("acceptable")
        self.assertEqual(result["outcome"], "accepted")
        self.assertEqual(result["text"], PARAPHRASE)

    def test_only_the_easy_claim_stays_in_review(self):
        # VN-C: "acceptable" for the lost "porque" with no claim about the cause is not an answer
        result = self._run("acceptable", claims=self.FULL[:1])
        self.assertEqual(result["outcome"], "needs_review")
        self.assertEqual(result["text"], PARAPHRASE)

    def test_engine_keeps_review_when_the_judge_finds_it_contextual(self):
        self.assertEqual(self._run("contextual")["outcome"], "needs_review")

    def test_engine_fails_the_candidate_when_the_judge_confirms_a_violation(self):
        self.assertEqual(self._run("violation")["outcome"], "returned_original")


if __name__ == "__main__":
    unittest.main()
