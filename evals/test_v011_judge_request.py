"""v0.11 prospective finding (P08, V011-GAP-15): the engine's judge never saw the request.

Asked for a 60-word social post, the engine with a judge of another vendor returned the original in both
runs: the judge checks equivalence and rejected the omissions the condensation itself requires ("o caráter
familiar da escola desaparece"). The request and the destination now go to the judge. A claim left out
because the request asks to shorten, summarise or fit a format is ``omitted_by_request``, which counts as
no problem **only** when the judge was given a request; a claim the candidate keeps must still match, and
nothing may be added. Without a request the contract is unchanged."""
import json
import unittest
from unittest import mock

from voznativa import engine, judge
from voznativa.providers import StaticProvider
from voznativa.review import content_hash
from voznativa.router import route
from voznativa.task_context import build

ORIGINAL = ("A escola funcionava numa casa grande do bairro, com um jardim de laranjeiras nos fundos. "
            "As aulas começavam às sete horas e terminavam ao meio-dia. Os alunos almoçavam em casa.")
SUMMARY = "A escola funcionava numa casa grande do bairro, com aulas das sete horas ao meio-dia."
REQUEST = {"mode": "ADAPT", "pedido": "Resuma em uma frase para um post curto", "destination": [],
           "omission_allowed": True}
BASIS = "Resuma em uma frase"


def judgment(statuses, verdict="equivalent", added=(), basis=BASIS):
    sources = ["a escola funcionava numa casa grande do bairro", "jardim de laranjeiras nos fundos",
               "aulas das sete ao meio-dia", "os alunos almoçavam em casa"]
    return {"kind": "llm", "judge_id": "unit", "verdict": verdict, "generator_relation": "different_provider",
            "original_sha256": content_hash(ORIGINAL), "candidate_sha256": content_hash(SUMMARY),
            # v0.11 condensation contract: the judge states that the destination does not need it
            "claims": [dict({"source": s, "status": st}, **({"request_basis": basis, "essential": False}
                                                            if st == "omitted_by_request" else {}))
                       for s, st in zip(sources, statuses)],
            "added_claims": list(added)}


class Prompt(unittest.TestCase):
    def test_without_a_request_the_prompt_is_unchanged(self):
        self.assertNotIn("PEDIDO", judge.prompt(ORIGINAL, SUMMARY))
        self.assertNotIn("omitted_by_request", judge.prompt(ORIGINAL, SUMMARY))

    def test_with_a_request_the_judge_reads_it_and_the_rule(self):
        p = judge.prompt(ORIGINAL, SUMMARY, request=REQUEST)
        self.assertIn("Resuma em uma frase para um post curto", p)
        self.assertIn("omitted_by_request", p)
        self.assertIn("ADAPT", p)

    def test_with_a_request_the_verdict_rule_admits_the_requested_omission(self):
        # Real rerun (P08): rule 3 still demanded every claim preserved, so a judge that marked only
        # omitted_by_request answered not_equivalent. The prompt must not contradict itself.
        p = judge.prompt(ORIGINAL, SUMMARY, request=REQUEST)
        self.assertRegex(p, r'verdict = \\?"equivalent\\?" se toda afirmação for preserved, formula_removed, '
                            r'omitted_by_request ou generalized_by_request')
        self.assertNotIn("ou omitted_by_request e added_claims", judge.prompt(ORIGINAL, SUMMARY))


class Feedback(unittest.TestCase):
    """What goes back to the writer after a rejection: a requested omission is not a problem to fix."""

    def feedback(self, allowed):
        j = judge.validate(judgment(["weakened", "omitted_by_request", "preserved", "omitted_by_request"],
                                    verdict="not_equivalent"), ORIGINAL, SUMMARY,
                           request=REQUEST if allowed else None)
        return engine._judge_feedback({"evidence": {"judgments": [j]}})

    def test_with_a_request_only_the_real_problem_goes_back(self):
        lines = self.feedback(True)
        self.assertEqual(len(lines), 1)
        self.assertIn("weakened", lines[0])

    def test_without_a_request_the_omission_is_reported(self):
        self.assertEqual(sum("omitted_by_request" in line for line in self.feedback(False)), 2)


class Validate(unittest.TestCase):
    STATUSES = ["preserved", "omitted_by_request", "preserved", "omitted_by_request"]

    def test_omission_by_request_needs_a_request(self):
        j = judge.validate(judgment(self.STATUSES), ORIGINAL, SUMMARY)
        self.assertEqual(j["verdict"], "uncertain")
        j = judge.validate(judgment(self.STATUSES), ORIGINAL, SUMMARY, request=REQUEST)
        self.assertEqual(j["verdict"], "equivalent")
        self.assertEqual(j["omitted_by_request"], 2)

    def test_a_changed_kept_claim_still_fails_the_equivalence(self):
        j = judge.validate(judgment(["changed", "omitted_by_request", "preserved", "preserved"]),
                           ORIGINAL, SUMMARY, request=REQUEST)
        self.assertEqual(j["verdict"], "uncertain")

    def test_an_added_claim_still_fails_the_equivalence(self):
        j = judge.validate(judgment(self.STATUSES, added=["a escola era a melhor da cidade"]),
                           ORIGINAL, SUMMARY, request=REQUEST)
        self.assertEqual(j["verdict"], "uncertain")

    def test_omitting_everything_is_not_a_summary(self):
        j = judge.validate(judgment(["omitted_by_request"] * 4), ORIGINAL, SUMMARY, request=REQUEST)
        self.assertEqual(j["verdict"], "uncertain")


class Authorization(unittest.TestCase):
    """A request is not a permission to omit (audit of omission_allowed). Deterministic controls; the
    reading of the request itself is the judge's, qualified with real models (AUDIT)."""
    STATUSES = ["preserved", "omitted_by_request", "preserved", "omitted_by_request"]

    def check(self, request, basis=BASIS, candidate=SUMMARY):
        j = judgment(self.STATUSES, basis=basis)
        j["candidate_sha256"] = content_hash(candidate)
        return judge.validate(j, ORIGINAL, candidate, request=request)

    def test_justified_condensation_counts(self):
        j = self.check(REQUEST)
        self.assertEqual((j["verdict"], j["omitted_by_request"]), ("equivalent", 2))

    def test_basis_must_be_an_excerpt_of_the_request(self):
        j = self.check(REQUEST, basis="o usuário quer algo curto")
        self.assertEqual(j["verdict"], "uncertain")
        self.assertEqual(j.get("omission_not_requested"), ["request_basis is not an excerpt of the request"])
        self.assertEqual(self.check(REQUEST, basis="")["verdict"], "uncertain")

    def test_omission_needs_a_shorter_candidate(self):
        longer = SUMMARY + (" Era uma escola antiga, conhecida de todos no bairro, com muitos alunos, "
                            "professores dedicados e uma biblioteca pequena, mas muito procurada pelas famílias.")
        self.assertGreaterEqual(len(longer.split()), len(ORIGINAL.split()))
        j = self.check(REQUEST, candidate=longer)
        self.assertEqual(j.get("omission_not_requested"), ["the candidate is not shorter than the original"])

    def test_not_allowed_by_the_engine_is_refused_whatever_the_judge_quotes(self):
        j = self.check(dict(REQUEST, mode="PROOFREAD", omission_allowed=False))
        self.assertEqual(j["verdict"], "uncertain")
        self.assertEqual(j.get("omission_not_requested"), ["omission is not allowed for this mode and destination"])
        self.assertTrue(all(c.get("omission_refused") for c in j["claims"] if c["status"] == "omitted_by_request"))

    def test_engine_allows_omission_only_in_adapt_or_unset_mode_with_a_reshaping_request(self):
        def allowed(mode, pedido=None, targets=()):
            context = {"task_context": {"attributes": {"pedido": {"value": pedido}}} if pedido else {}}
            r = engine._judge_request(context, mode, [dict(t, differs=True) for t in targets])
            return bool(r and r["omission_allowed"])
        self.assertTrue(allowed("ADAPT", "post de 60 palavras"))
        self.assertTrue(allowed(None, "post de 60 palavras"))
        self.assertTrue(allowed("ADAPT", targets=[{"target": "channel", "value": "whatsapp"}]))
        for mode in ("PROOFREAD", "PRESERVE", "REVIEW", "POLISH"):
            self.assertFalse(allowed(mode, "resuma em duas linhas"), mode)
        for target in ("register", "region", "community", "audience"):
            self.assertFalse(allowed("ADAPT", targets=[{"target": target, "value": "x"}]), target)
        self.assertFalse(allowed("ADAPT"))

    def test_prompt_says_nothing_may_be_left_out_when_not_allowed(self):
        p = judge.prompt(ORIGINAL, SUMMARY, request=dict(REQUEST, mode="PROOFREAD", omission_allowed=False))
        self.assertIn("nada do ORIGINAL pode ficar de fora", p)
        self.assertNotIn("omitted_by_request", p)


class EnginePath(unittest.TestCase):
    def reply(self):
        body = {"kind": "llm", "judge_id": "unit", "verdict": "equivalent", "added_claims": [],
                "claims": judgment(Validate.STATUSES)["claims"],
                "alerts": [{"id": f"A{i}", "label": "acceptable", "reason": "omissão que o resumo pedido exige"}
                           for i in range(1, 7)]}
        return json.dumps(body, ensure_ascii=False)

    def run_engine(self, mode, pedido):
        context = route(ORIGINAL, genre="literary")
        if pedido:
            context["task_context"] = build(ORIGINAL, context, attributes={"pedido": pedido})
        seen = []

        class Judge(StaticProvider):
            def generate(self, prompt, n=1):
                seen.append(prompt)
                return super().generate(prompt, n)
        with mock.patch.object(engine, "_generator_relation", return_value="different_provider"):
            result = engine.rewrite(ORIGINAL, context, StaticProvider([SUMMARY]), attempts=1,
                                    judge_provider=Judge([self.reply()] * 4), judge_votes=2, force=True, mode=mode)
        return result, seen

    def test_the_request_reaches_the_judge_and_a_requested_condensation_is_accepted(self):
        result, seen = self.run_engine("ADAPT", "Resuma em uma frase para um post curto")
        self.assertTrue(seen)
        self.assertIn("Resuma em uma frase para um post curto", seen[0])
        self.assertEqual(result["outcome"], "accepted")
        self.assertEqual(result["text"], SUMMARY)

    def test_without_a_request_the_same_omissions_are_not_accepted(self):
        result, seen = self.run_engine(None, None)
        self.assertNotIn("PEDIDO", seen[0] if seen else "")
        self.assertNotEqual(result["outcome"], "accepted")


if __name__ == "__main__":
    unittest.main()
