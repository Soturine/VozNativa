"""v0.11 prospective finding (P11, V011-GAP-22): a requested condensation had no path through the gate.

Asked to turn a 169-word telegram dense with dates and ordinals into a news note of at most 50 words,
"keeping the numbers and dates that fit", the engine returned the original in all four runs: every
candidate failed on ``span_missing`` (critical), which fires for any number left out. The judge, which
v0.11 lets accept an omission the request authorizes (``omitted_by_request`` with a quoted basis, checked
in ``judge.validate``), never saw a candidate.

When the mode contract already allows omission (ADAPT, or no mode, with a request or a genre/channel
reshape: ``omission_allowed`` of the engine's judge request), a **pure** omission of a span becomes a
major question for the judge (``rewording="omission_under_request"``). It stays critical when the
candidate adds a name, for the values of the same kind when it changes an amount or a date (v0.47:
before, for every span), and in every other mode.
Without a judge the result is review, never acceptance. Texts below are built for the test, not P11."""
import json
import unittest
from unittest import mock

from voznativa import engine
from voznativa.compare import alert_evidence, compare, contextual_alerts
from voznativa.providers import StaticProvider
from voznativa.router import route
from voznativa.task_context import build

ORIGINAL = ("A ponte foi aberta em 12 de março de 1931. Custou 480 contos e levou 3 anos para ficar pronta. "
            "Em 1950 recebeu nova pintura, paga pela Prefeitura de Itaúna.")
CONDENSED = "A ponte foi aberta em 12 de março de 1931 e levou 3 anos para ficar pronta."
DATE_CHANGED = "A ponte foi aberta em 12 de março de 1932 e levou 3 anos para ficar pronta."
VALUE_CHANGED = "A ponte foi aberta em 12 de março de 1931 e levou 4 anos para ficar pronta."
NAME_ADDED = "A ponte de Juiz de Fora foi aberta em 12 de março de 1931 e levou 3 anos para ficar pronta."
PEDIDO = "Resuma em uma nota de até 20 palavras, mantendo as datas que couberem"


def missing(report):
    return [i for i in report["issues"] if i["code"] == "span_missing"]


class Gate(unittest.TestCase):
    def test_by_default_a_dropped_number_is_critical(self):
        report = compare(ORIGINAL, CONDENSED)
        self.assertEqual(report["status"], "fail")
        self.assertTrue(missing(report))
        self.assertTrue(all(i["severity"] == "critical" for i in missing(report)))

    def test_under_an_authorized_omission_a_pure_omission_is_a_question(self):
        report = compare(ORIGINAL, CONDENSED, omission_allowed=True)
        self.assertEqual(report["status"], "review_required")
        self.assertEqual({i["text"] for i in missing(report)}, {"480", "1950", "Prefeitura", "Itaúna"})
        for item in missing(report):
            self.assertEqual(item["severity"], "major")
            self.assertEqual(item["rewording"], "omission_under_request")

    def test_a_changed_date_is_not_a_condensation(self):
        report = compare(ORIGINAL, DATE_CHANGED, omission_allowed=True)
        self.assertEqual(report["status"], "fail")
        self.assertEqual({i["text"] for i in missing(report) if i["severity"] == "critical"}, {"12 de março de 1931"})

    def test_a_changed_quantity_is_not_a_condensation(self):
        report = compare(ORIGINAL, VALUE_CHANGED, omission_allowed=True)
        self.assertEqual(report["status"], "fail")
        self.assertEqual({i["text"] for i in missing(report) if i["severity"] == "critical"}, {"3 anos", "480", "1950"})

    def test_an_added_name_is_the_failure(self):  # v0.53: up to v0.52, the omissions were
        report = compare(ORIGINAL, NAME_ADDED, omission_allowed=True)
        self.assertEqual(report["status"], "fail")
        self.assertEqual({i["code"] for i in report["issues"] if i["severity"] == "critical"}, {"span_added"})

    def test_a_text_that_is_not_shorter_is_not_a_condensation(self):
        # Planted control (A-26): a value replaced by a word the ledger does not extract leaves only a
        # "missing" span; the same length shows it was a substitution, not a cut.
        swapped = ORIGINAL.replace("Custou 480 contos", "Custou muitos contos")
        report = compare(ORIGINAL, swapped, omission_allowed=True)
        self.assertEqual(report["status"], "fail")
        self.assertTrue(all(i["severity"] == "critical" for i in missing(report)))

    def test_other_critical_checks_are_untouched(self):
        negated = "A ponte não foi aberta em 12 de março de 1931 e levou 3 anos para ficar pronta."
        self.assertEqual(compare(ORIGINAL, negated, omission_allowed=True)["status"], "fail")

    def test_the_judge_is_asked_whether_the_request_covers_the_omission(self):
        report = compare(ORIGINAL, CONDENSED, omission_allowed=True)
        alerts = contextual_alerts(report)
        dropped = [a for a in alerts if "480" in a["evidence"]]
        self.assertTrue(dropped)
        self.assertIn("pedido", alert_evidence(missing(report)[0]))


class EnginePath(unittest.TestCase):
    def judge_reply(self, omitted_status):
        claims = [{"source": "a ponte foi aberta em 12 de março de 1931", "status": "preserved"},
                  {"source": "levou 3 anos para ficar pronta", "status": "preserved"},
                  {"source": "custou 480 contos", "status": omitted_status},
                  {"source": "em 1950 recebeu nova pintura paga pela Prefeitura de Itaúna", "status": omitted_status}]
        for c in claims:
            if c["status"] == "omitted_by_request":
                c["request_basis"] = "Resuma em uma nota de até 20 palavras"
                # condensation contract: not needed by the note, and a reason, since the claim has numbers
                c.update(essential=False, reason="custo e pintura não cabem numa nota de 20 palavras")
        body = {"kind": "llm", "judge_id": "unit", "verdict": "equivalent", "added_claims": [], "claims": claims,
                "alerts": [{"id": f"A{i}", "label": "acceptable", "reason": "omissão que a nota pedida exige"}
                           for i in range(1, 9)]}
        return json.dumps(body, ensure_ascii=False)

    def run_engine(self, mode, pedido, judge=True, omitted_status="omitted_by_request"):
        context = route(ORIGINAL, genre="news")
        if pedido:
            context["task_context"] = build(ORIGINAL, context, attributes={"pedido": pedido})
        judge_provider = StaticProvider([self.judge_reply(omitted_status)] * 4) if judge else None
        with mock.patch.object(engine, "_generator_relation", return_value="different_provider"):
            return engine.rewrite(ORIGINAL, context, StaticProvider([CONDENSED]), attempts=1,
                                  judge_provider=judge_provider, judge_votes=2, force=True, mode=mode)

    def test_adapt_with_a_request_reaches_the_judge_and_can_be_accepted(self):
        result = self.run_engine("ADAPT", PEDIDO)
        self.assertEqual(result["outcome"], "accepted", result.get("reason"))
        self.assertEqual(result["text"], CONDENSED)

    def test_without_a_judge_it_is_review_not_acceptance(self):
        result = self.run_engine("ADAPT", PEDIDO, judge=False)
        self.assertNotEqual(result["outcome"], "accepted")
        self.assertNotEqual(result["outcome"], "returned_original")

    def test_a_judge_that_calls_the_omission_a_loss_is_not_overridden(self):
        result = self.run_engine("ADAPT", PEDIDO, omitted_status="missing")
        self.assertNotEqual(result["outcome"], "accepted")

    def test_proofread_never_relaxes_the_gate(self):
        result = self.run_engine("PROOFREAD", PEDIDO)
        self.assertEqual(result["outcome"], "returned_original")

    def test_adapt_without_a_request_or_reshape_keeps_the_gate(self):
        result = self.run_engine("ADAPT", None)
        self.assertEqual(result["outcome"], "returned_original")


if __name__ == "__main__":
    unittest.main()
