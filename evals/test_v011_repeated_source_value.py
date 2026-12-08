"""v0.11 prospective set 3 (P16, V011-GAP-37): a value the source states, repeated in another form, read as new.

"Chegando o filho da escrava a esta idade" (the age of "oito anos" said just before) -> "Aos oito": the
candidate resolves the reference with the source's own value, and the gate called "oito" a number "not in
the source" (critical), because the source has it as the quantity "oito anos". An added number whose value
the source states is now a major alert with a question for the judge; when another value went missing it
stays critical (it may be a substitution), and a value the source never states stays critical."""
import unittest

from voznativa.compare import compare

SOURCE = ("Ficavam sob a autoridade do senhor até a idade de oito anos completos. Chegando o filho a esta idade, "
          "o senhor podia escolher.")


def added(original, candidate, **kw):
    return [(i["severity"], i.get("rewording")) for i in compare(original, candidate, **kw)["issues"]
            if i["code"] == "span_added" and i.get("type") == "number"]


class RepeatedSourceValue(unittest.TestCase):
    def test_the_reference_resolved_with_the_source_value_is_a_question(self):
        for candidate in ("Ficavam sob a autoridade do senhor até os oito anos. Aos oito, o senhor podia escolher.",
                          "Ficavam sob a autoridade do senhor até os 8 anos. Aos 8, o senhor podia escolher."):
            with self.subTest(candidate=candidate):
                self.assertEqual(added(SOURCE, candidate), [("major", "repeated_source_value")])
                self.assertEqual(compare(SOURCE, candidate)["status"], "review_required")

    def test_a_value_the_source_never_states_stays_critical(self):
        candidate = "Ficavam sob a autoridade do senhor até os oito anos. Aos nove, o senhor podia escolher."
        self.assertEqual(added(SOURCE, candidate), [("critical", None)])

    def test_a_substitution_by_another_source_value_stays_a_failure(self):
        for original, candidate in (("A prefeitura atendeu 1.247 famílias em 2025.",
                                     "A prefeitura atendeu 2025 famílias em 2025."),
                                    ("O time venceu 3 jogos e perdeu 2.", "O time venceu 3 jogos e perdeu 3.")):
            with self.subTest(candidate=candidate):
                self.assertEqual(compare(original, candidate)["status"], "fail")
                self.assertEqual(compare(original, candidate, omission_allowed=True)["status"], "fail")

    def test_another_value_lost_keeps_the_added_one_critical(self):
        original = "O contrato vale por oito anos e custa 300 reais por mês."
        candidate = "O contrato vale por oito anos. São oito por mês."
        self.assertIn(("critical", None), added(original, candidate))


if __name__ == "__main__":
    unittest.main()
