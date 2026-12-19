"""VN-C (PR #8, integral round): a judge that inventories only the easy claims cannot settle an alert about a
passage the candidate lost.

Dropping the exception or the condition of a sentence raises only ``major`` alerts (``condition_changed``,
``possible_omission``): the same marker count falls in a legitimate paraphrase ("salvo em caso de"), so the
gate cannot fail it without false blocks. The engine puts those alerts to its judge. Before, a judge that
answered ``acceptable`` with a reason and listed only the deadline and the price had the candidate accepted.
Now an ``acceptable`` answer about a lost passage (the omission's clause; the markers of a family whose count
fell) counts only when a claim of the judge's own inventory quotes that passage. Unanswered, the candidate
stays for a person: never ``fail``, never accepted. Development pairs written for this round (fictitious;
not a holdout). A real judge (haiku, 2 repetitions) rejected all 12 violations of these pairs and its 9
accepted answers with alerts all inventoried the passage (measured on the same development pairs).
"""
import unittest

from voznativa import judge
from voznativa.compare import _lost_source_excerpts, apply_judgment, compare, contextual_alerts
from voznativa.review import content_hash

VIOLATIONS = [
    ("O envio pode ocorrer até sexta, exceto se houver greve, e custa R$ 50.",
     "O envio pode ocorrer até sexta e custa R$ 50.", ["O envio pode ocorrer até sexta", "custa R$ 50"]),
    ("O envio pode ocorrer até sexta, desde que o cliente confirme, e custa R$ 50.",
     "O envio pode ocorrer até sexta e custa R$ 50.", ["O envio pode ocorrer até sexta", "custa R$ 50"]),
    ("A taxa vale para todos os clientes, salvo os aposentados.",
     "A taxa vale para todos os clientes.", ["A taxa vale para todos os clientes"]),
    ("Se chover, o evento será adiado para domingo.",
     "O evento será adiado para domingo.", ["o evento será adiado para domingo"]),
    ("O contrato pode ser renovado por mais um ano, caso ambas as partes concordem.",
     "O contrato pode ser renovado por mais um ano.", ["O contrato pode ser renovado por mais um ano"]),
]

LEGIT = [
    ("O envio pode ocorrer até sexta, exceto se houver greve, e custa R$ 50.",
     "Salvo em caso de greve, o envio pode ocorrer até sexta e custa R$ 50.",
     ["O envio pode ocorrer até sexta", "exceto se houver greve", "custa R$ 50"]),
    ("O contrato pode ser renovado por mais um ano, caso ambas as partes concordem.",
     "Havendo acordo entre as partes, o contrato pode ser renovado por mais um ano.",
     ["O contrato pode ser renovado por mais um ano", "caso ambas as partes concordem"]),
]


def judged(original, candidate, sources):
    report = compare(original, candidate)
    report = dict(report, contextual_alerts=contextual_alerts(report))
    answer = {"kind": "llm", "judge_id": "unit", "verdict": "equivalent", "generator_relation": "different_provider",
              "original_sha256": content_hash(original), "candidate_sha256": content_hash(candidate),
              "claims": [{"source": s, "status": "preserved"} for s in sources], "added_claims": [],
              "alerts": [{"id": q["id"], "label": "acceptable", "reason": "paráfrase"}
                         for q in report["contextual_alerts"]]}
    j = dict(judge.validate(answer, original, candidate), relation_evidence="ENGINE_OBSERVED")
    return report, apply_judgment(report, j)


class LazyJudge(unittest.TestCase):
    def test_precondition_the_gate_only_raises_major_alerts(self):
        for original, candidate, _ in VIOLATIONS:
            report = compare(original, candidate)
            self.assertEqual(report["status"], "review_required", candidate)
            self.assertTrue(contextual_alerts(report), candidate)

    def test_easy_claims_only_never_accept_a_lost_condition(self):
        for original, candidate, easy in VIOLATIONS:
            with self.subTest(candidate=candidate):
                _, out = judged(original, candidate, easy)
                self.assertEqual(out["status"], "review_required")
                self.assertNotEqual(out["status"], "fail", "an unanswered alert is for a person, not a failure")
                self.assertTrue(any(a.get("unaddressed_in_claims") for a in out["alert_answers"]))


class DiligentJudge(unittest.TestCase):
    def test_an_inventory_that_quotes_the_passage_still_resolves_the_alert(self):
        for original, candidate, sources in LEGIT:
            with self.subTest(candidate=candidate):
                report, out = judged(original, candidate, sources)
                self.assertEqual(out["status"], "accepted_by_llm")
        # the second pair loses the clause "caso ambas as partes concordem" (possible_omission): the guard runs
        report, _ = judged(*LEGIT[1])
        self.assertTrue(any(q.get("source_excerpts") for q in report["contextual_alerts"]))

    def test_function_words_of_the_clause_are_not_required(self):
        original = "A escola funcionava numa casa grande, com um jardim de laranjeiras nos fundos."
        candidate = "A escola funcionava numa casa grande."
        report = compare(original, candidate, omission_allowed=True)
        excerpts = [e for q in contextual_alerts(report) for e in q.get("source_excerpts", [])]
        self.assertTrue(excerpts)
        from voznativa.compare import _addressed
        self.assertTrue(_addressed(excerpts[0], [{"source": "jardim de laranjeiras nos fundos"}]))
        self.assertFalse(_addressed(excerpts[0], [{"source": "a escola funcionava numa casa grande"}]))


class Excerpts(unittest.TestCase):
    def test_only_source_side_passages(self):
        self.assertEqual(_lost_source_excerpts({"code": "possible_omission", "clause": "se houver greve"}),
                         ["se houver greve"])
        # possible_addition carries a clause of the candidate, which the inventory of the original cannot quote
        self.assertEqual(_lost_source_excerpts({"code": "possible_addition", "clause": "com novidade"}), [])
        self.assertEqual(_lost_source_excerpts({"code": "condition_changed", "before": 1, "after": 0,
                                                "examples": ["exceto"]}), ["exceto"])
        # a marker the candidate gained is not a lost passage
        self.assertEqual(_lost_source_excerpts({"code": "quantifier_changed", "before": 0, "after": 1,
                                                "examples": ["Alguns"]}), [])


if __name__ == "__main__":
    unittest.main()
