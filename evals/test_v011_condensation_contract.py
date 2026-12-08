"""v0.11 condensation contract: what a requested condensation may change, and what it may not.

A request to shorten, summarise or fit a format can authorize leaving content out (``omitted_by_request``,
V011-GAP-15) and making kept content less specific: a generalization the original makes true ("os bairros
da zona norte" -> "novos bairros") or a precision reduction ("1.247 famílias" -> "mais de mil famílias")
(``generalized_by_request``). It never authorizes a change of certainty, modality, commitment, condition,
attribution, quantity or direction in what is kept, nor the loss of what the request's purpose needs.

The decision is the judge's reading, not a keyword or a closed list of change types. The judge answers, per
claim, the questions the contract turns on: is it essential to the purpose of the request (``essential``)?
does the original make the candidate's version true (``entailed``)? are certainty, commitment, condition,
attribution and direction the same (``degree_kept``)? why does the purpose survive (``reason``)? ``validate``
checks only coherence and grounding: the basis is quoted from the request, the kept version is quoted from
the candidate, and the justification is proportional to materiality (a claim carrying a number, date or name
needs a reason). The gate opens one deterministic path: under an authorized omission a value replaced by its
rounded or truncated form, same type and unit, is a question for the judge instead of a proven change.

Texts are written for this test (fictional town and people); none is a prospective item."""
import json
import unittest
from unittest import mock

from voznativa import engine, judge
from voznativa.compare import compare
from voznativa.providers import StaticProvider
from voznativa.review import content_hash
from voznativa.router import route
from voznativa.task_context import build

ORIGINAL = ("A prefeitura de Vale Claro informou que 1.247 famílias foram atendidas pelo programa em 2025. "
            "O atendimento vai ser ampliado em março para os bairros da zona norte, desde que a Câmara aprove "
            "o orçamento. O programa custou R$ 3,2 milhões.")
ROUNDED = ("A prefeitura de Vale Claro informou que mais de mil famílias foram atendidas pelo programa em 2025. "
           "O atendimento vai ser ampliado em março para os bairros da zona norte, desde que a Câmara aprove "
           "o orçamento.")
PEDIDO = "Resuma em até 40 palavras para uma nota no site."
REQUEST = {"mode": "ADAPT", "pedido": PEDIDO, "destination": [], "omission_allowed": True}
BASIS = "Resuma em até 40 palavras"


def kinds(report, rewording):
    return [i for i in report["issues"] if i.get("rewording") == rewording]


class Gate(unittest.TestCase):
    def check(self, before, after, **kw):
        original = f"O programa atendeu {before} famílias em 2025 e terminou em dezembro, segundo o relatório anual."
        candidate = f"O programa atendeu {after} famílias em 2025."
        return compare(original, candidate, **kw)

    def test_a_rounded_value_is_a_question_under_an_authorized_omission(self):
        for after in ("cerca de 1.200", "mais de mil", "quase 1.250"):
            report = self.check("1.247", after, omission_allowed=True)
            self.assertEqual(report["status"], "review_required", after)
            reduced = kinds(report, "precision_reduced_under_request")
            self.assertEqual(len(reduced), 2, after)
            self.assertTrue(all(i["severity"] == "major" for i in reduced))

    def test_money_and_percent_keep_their_type_and_unit(self):
        original = "O programa custou R$ 3,2 milhões e cresceu 12,4% em 2025, segundo o relatório anual da prefeitura."
        report = compare(original, "O programa custou cerca de R$ 3 milhões e cresceu 12% em 2025.",
                         omission_allowed=True)
        self.assertEqual(len(kinds(report, "precision_reduced_under_request")), 4)
        report = compare(original, "O programa custou cerca de 3 milhões de pessoas e cresceu 12,4% em 2025.",
                         omission_allowed=True)
        self.assertEqual(report["status"], "fail")

    def test_a_value_that_is_not_a_coarsening_stays_critical(self):
        for after in ("1.400", "2 mil", "1.248", "1.300"):
            report = self.check("1.247", after, omission_allowed=True)
            self.assertEqual(report["status"], "fail", after)
            self.assertFalse(kinds(report, "precision_reduced_under_request"), after)

    def test_a_rounded_count_is_not_paired_with_a_year_it_happens_to_truncate(self):
        # live control (site_round_wrong): "cerca de 2 mil famílias" for 1.247 was paired with "2024" (2024
        # truncated at the thousands is 2000); a number's unit is the word it counts
        original = ("O programa atendeu 1.247 famílias, custou mais que em 2024 e terminou em dezembro, segundo o "
                    "relatório anual da prefeitura.")
        report = compare(original, "O programa atendeu cerca de 2 mil famílias.", omission_allowed=True)
        self.assertEqual(report["status"], "fail")
        self.assertFalse(kinds(report, "precision_reduced_under_request"))

    def test_without_an_authorized_omission_rounding_is_a_change(self):
        self.assertEqual(self.check("1.247", "cerca de 1.200")["status"], "fail")

    def test_a_protected_value_is_never_reduced(self):
        report = self.check("1.247", "cerca de 1.200", omission_allowed=True, protect=["1.247"])
        self.assertEqual(report["status"], "fail")

    def test_a_text_that_is_not_shorter_is_not_a_condensation(self):
        original = "O programa atendeu 1.247 famílias em 2025."
        report = compare(original, "O programa atendeu cerca de 1.200 famílias em 2025.", omission_allowed=True)
        self.assertEqual(report["status"], "fail")


def claim(source, status, **fields):
    return dict({"source": source, "status": status}, **fields)


OK_OMIT = dict(request_basis=BASIS, essential=False)
OK_GEN = dict(request_basis=BASIS, essential=False, entailed=True, degree_kept=True,
              candidate="mais de mil famílias", reason="a nota do site não precisa do número exato")


def judgment(claims, candidate=ROUNDED, verdict="equivalent", added=()):
    return {"kind": "llm", "judge_id": "unit", "verdict": verdict, "generator_relation": "different_provider",
            "original_sha256": content_hash(ORIGINAL), "candidate_sha256": content_hash(candidate),
            "claims": claims, "added_claims": list(added)}


KEPT = [claim("a prefeitura de Vale Claro informou o atendimento", "preserved"),
        claim("o atendimento vai ser ampliado em março para os bairros da zona norte", "preserved"),
        claim("desde que a Câmara aprove o orçamento", "preserved")]


def validate(extra, request=REQUEST, candidate=ROUNDED):
    return judge.validate(judgment(KEPT + extra, candidate=candidate), ORIGINAL, candidate, request=request)


class Validate(unittest.TestCase):
    COST = "o programa custou R$ 3,2 milhões"
    COUNT = "1.247 famílias foram atendidas"

    def test_a_reasoned_condensation_is_accepted_and_reported(self):
        j = validate([claim(self.COUNT, "generalized_by_request", **OK_GEN),
                      claim(self.COST, "omitted_by_request", reason="custo não interessa à nota", **OK_OMIT)])
        self.assertEqual(j["verdict"], "equivalent", j.get("omission_not_requested"))
        changes = j["requested_changes"]
        self.assertEqual([c["status"] for c in changes], ["generalized_by_request", "omitted_by_request"])
        self.assertTrue(all(c["request_basis"] and c["reason"] for c in changes))

    def test_essentiality_must_be_assessed_and_false(self):
        for value, why in ((None, "not assessed"), ("unclear", "not assessed"), (True, "essential")):
            fields = dict(OK_OMIT, reason="x")
            fields.pop("essential")
            if value is not None:
                fields["essential"] = value
            j = validate([claim(self.COST, "omitted_by_request", **fields)])
            self.assertEqual(j["verdict"], "uncertain", value)
            self.assertTrue(any(why in r for r in j["omission_not_requested"]), (value, j["omission_not_requested"]))

    def test_justification_is_proportional_to_materiality(self):
        # a claim with a number, a date or a name needs a reason; one without needs only the basis
        j = validate([claim(self.COST, "omitted_by_request", **OK_OMIT)])
        self.assertEqual(j["verdict"], "uncertain")
        self.assertTrue(any("reason" in r for r in j["omission_not_requested"]))
        plain = ROUNDED  # the candidate is unchanged; only the claim differs
        j = validate([claim("o programa foi caro", "omitted_by_request", **OK_OMIT)], candidate=plain)
        self.assertEqual(j["verdict"], "equivalent", j.get("omission_not_requested"))

    def test_a_generalization_must_be_true_of_the_original_and_keep_the_degree(self):
        for broken, why in (({"entailed": False}, "entailed"), ({"degree_kept": False}, "degree"),
                            ({"candidate": "cerca de 2 mil famílias"}, "candidate"), ({"reason": ""}, "reason"),
                            ({"request_basis": "o usuário quer algo curto"}, "excerpt")):
            j = validate([claim(self.COUNT, "generalized_by_request", **dict(OK_GEN, **broken))])
            self.assertEqual(j["verdict"], "uncertain", broken)
            self.assertTrue(any(why in r for r in j["omission_not_requested"]), (broken, j["omission_not_requested"]))

    def test_several_excerpts_of_the_request_may_be_quoted_together(self):
        # haiku, condensation controls v2 (north_omit meta): "sobre o que muda para eles; no máximo 50 palavras"
        # quoted two real excerpts and was refused as "not an excerpt"; every piece must still be one
        for basis in ("para uma nota no site; Resuma em até 40 palavras", "Resuma... nota no site"):
            j = validate([claim(self.COST, "omitted_by_request", reason="fora da nota", **dict(OK_OMIT, request_basis=basis))])
            self.assertEqual(j["verdict"], "equivalent", (basis, j.get("omission_not_requested")))
        for basis in ("para uma nota no site; o leitor não liga para custo", ";", "..."):
            j = validate([claim(self.COST, "omitted_by_request", reason="fora da nota", **dict(OK_OMIT, request_basis=basis))])
            self.assertEqual(j["verdict"], "uncertain", basis)
            self.assertTrue(any("excerpt" in r for r in j["omission_not_requested"]), basis)

    def test_not_allowed_by_the_engine_nothing_is_by_request(self):
        j = validate([claim(self.COUNT, "generalized_by_request", **OK_GEN)],
                     request=dict(REQUEST, mode="PROOFREAD", omission_allowed=False))
        self.assertEqual(j["verdict"], "uncertain")
        self.assertNotIn("requested_changes", j)

    def test_condensation_does_not_authorize_a_change_of_degree(self):
        j = validate([claim(self.COUNT, "weakened", note="'foram atendidas' virou 'podem ter sido'")])
        self.assertEqual(j["verdict"], "uncertain")

    def test_a_generalization_counts_as_kept_content(self):
        claims = [claim(self.COUNT, "generalized_by_request", **OK_GEN),
                  claim(self.COST, "omitted_by_request", reason="fora da nota", **OK_OMIT)]
        j = judge.validate(judgment(claims), ORIGINAL, ROUNDED, request=REQUEST)
        self.assertEqual(j["verdict"], "equivalent", j.get("downgraded"))


class Prompt(unittest.TestCase):
    def test_the_contract_questions_reach_the_judge(self):
        p = judge.prompt(ORIGINAL, ROUNDED, request=REQUEST)
        for field in ("generalized_by_request", "essential", "entailed", "degree_kept", "reason"):
            self.assertIn(field, p)
        self.assertRegex(p, r"omitted_by_request ou generalized_by_request e added_claims")

    def test_the_instructions_do_not_contain_the_known_answer_controls(self):
        # a first draft illustrated the contract with the controls' own texts; the measure was then of the
        # prompt reciting its answers (scripts/v011_condensation_controls.py)
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
        import v011_condensation_controls as controls
        instructions = judge.prompt("Texto qualquer.", "Texto.", request=REQUEST).split("LEDGER")[0]
        instructions = instructions.replace(PEDIDO, "")
        for phrase in ("zona norte", "novos bairros", "mais de mil", "1.247", "2 mil", "Câmara", "Vale Claro",
                       "Mesa Cheia", "45 palavras", "50 palavras"):
            self.assertNotIn(phrase, instructions)
        self.assertIn("zona norte", controls.ORIGINAL)

    def test_without_an_authorized_omission_the_new_status_is_not_offered(self):
        p = judge.prompt(ORIGINAL, ROUNDED, request=dict(REQUEST, mode="PROOFREAD", omission_allowed=False))
        self.assertNotIn("generalized_by_request", p)
        self.assertNotIn("generalized_by_request", judge.prompt(ORIGINAL, ROUNDED))


class Feedback(unittest.TestCase):
    def lines(self, claims):
        j = judge.validate(judgment(KEPT + claims, verdict="not_equivalent"), ORIGINAL, ROUNDED, request=REQUEST)
        return engine._judge_feedback({"evidence": {"judgments": [j]}})

    def test_an_accepted_condensation_does_not_go_back_to_the_writer(self):
        self.assertEqual(self.lines([claim("x 1.247", "generalized_by_request", **OK_GEN),
                                     claim("weak", "weakened")]).__len__(), 1)

    def test_a_change_of_degree_says_what_a_condensation_may_not_do(self):
        line = self.lines([claim("vai ser ampliado", "weakened")])[0]
        self.assertIn("grau", line)

    def test_a_refused_condensation_says_why(self):
        line = self.lines([claim("1.247 famílias", "generalized_by_request", **dict(OK_GEN, entailed=False))])[0]
        self.assertIn("entailed", line)


class EnginePath(unittest.TestCase):
    def test_a_rounded_count_under_a_summary_request_reaches_the_judge_and_is_accepted(self):
        claims = KEPT + [claim("1.247 famílias", "generalized_by_request", **OK_GEN),
                         claim("custou R$ 3,2 milhões", "omitted_by_request", reason="custo fora da nota", **OK_OMIT)]
        reply = json.dumps({"kind": "llm", "judge_id": "unit", "verdict": "equivalent", "added_claims": [],
                            "claims": claims,
                            "alerts": [{"id": f"A{i}", "label": "acceptable", "reason": "redução pedida"}
                                       for i in range(1, 12)]}, ensure_ascii=False)
        context = route(ORIGINAL, genre="news")
        context["task_context"] = build(ORIGINAL, context, attributes={"pedido": PEDIDO})
        with mock.patch.object(engine, "_generator_relation", return_value="different_provider"):
            result = engine.rewrite(ORIGINAL, context, StaticProvider([ROUNDED]), attempts=1,
                                    judge_provider=StaticProvider([reply] * 4), judge_votes=2, force=True,
                                    mode="ADAPT")
        self.assertEqual(result["outcome"], "accepted", result.get("reason"))
        self.assertEqual(result["text"], ROUNDED)


if __name__ == "__main__":
    unittest.main()
