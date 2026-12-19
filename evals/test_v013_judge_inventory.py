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


def judged(original, candidate, sources, quotes=None):
    report = compare(original, candidate)
    report = dict(report, contextual_alerts=contextual_alerts(report))
    quotes = quotes or {}
    answer = {"kind": "llm", "judge_id": "unit", "verdict": "equivalent", "generator_relation": "different_provider",
              "original_sha256": content_hash(original), "candidate_sha256": content_hash(candidate),
              "claims": [{"source": s, "status": "preserved", **({"candidate": quotes[s]} if s in quotes else {})}
                         for s in sources], "added_claims": [],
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


class InventedQuote(unittest.TestCase):
    """Second pass: quoting the lost passage in ``source`` is not enough when the claim says it is preserved and
    cites, as the candidate's text, words the candidate does not have. A real judge (haiku, 24 judgments of the
    first pass) always quoted text that is in the candidate, so the check costs nothing to a judge that reads;
    what it cannot see is a judge that quotes real text and reads it wrongly (see AUDIT, VN-C second pass)."""

    def test_a_claim_citing_text_the_candidate_lacks_addresses_nothing(self):
        original, candidate, easy = VIOLATIONS[0]
        _, out = judged(original, candidate, easy + ["exceto se houver greve"],
                        quotes={"exceto se houver greve": "exceto se houver greve"})
        self.assertEqual(out["status"], "review_required")
        self.assertTrue(any(a.get("unaddressed_in_claims") for a in out["alert_answers"]))

    def test_real_quotes_still_resolve_case_punctuation_and_ellipsis_ignored(self):
        original, candidate, sources = LEGIT[1]
        quotes = {"caso ambas as partes concordem": "havendo acordo entre as partes",
                  "O contrato pode ser renovado por mais um ano": "o contrato pode ser renovado ... mais um ano."}
        _, out = judged(original, candidate, sources, quotes=quotes)
        self.assertEqual(out["status"], "accepted_by_llm")

    def test_the_mark_is_recorded_without_changing_the_verdict(self):
        original, candidate, easy = VIOLATIONS[0]
        answer = {"kind": "llm", "judge_id": "unit", "verdict": "equivalent", "generator_relation": "different_provider",
                  "original_sha256": content_hash(original), "candidate_sha256": content_hash(candidate),
                  "claims": [{"source": easy[0], "status": "preserved", "candidate": "chega até domingo"}],
                  "added_claims": []}
        j = judge.validate(answer, original, candidate)
        self.assertEqual(j["verdict"], "equivalent")
        self.assertEqual(j["candidate_quotes_not_found"], 1)
        self.assertTrue(j["claims"][0]["candidate_quote_not_found"])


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
