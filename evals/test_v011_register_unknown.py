"""v0.11 (V011-GAP-13, maintainer decision): an unknown register is not a formal one.

Without a declared or evidenced register, ``diagnose`` treated every text as formal: "Nós vai chegar" in a family
message became a confirmed error with an automatic fix, so PROOFREAD and the planner would "correct" speech the
author may have meant. The register is now three-valued (formal, informal, unknown) with its evidence. With an
unknown register, the forms the knowledge registry lists as legitimate in informal registers
(``VARIANT_IN_INFORMAL``) are context-dependent suggestions that say why; errors of the written code (crase before a
verb, "daqui há", a doubled article) stay confirmed; declared or evidenced formal text keeps the confirmed errors.
Texts built for the test.
"""
import unittest

from voznativa.diagnose import VARIANT_IN_INFORMAL, diagnose
from voznativa.planner import plan
from voznativa.router import route


def found(text, **kw):
    diagnosis = diagnose(text, route(text, **kw))
    return diagnosis, {(d["type"], d["status"]) for d in diagnosis["diagnostics"]}


class UnknownRegister(unittest.TestCase):
    def test_a_variant_in_unknown_register_is_context_dependent_not_confirmed(self):
        for text, kind in (("Oi, gente! Nós vai chegar umas oito, tá?", "nos_agreement"),
                           ("As vacina chegaram ao posto na terça-feira.", "plural_agreement"),
                           ("Fazem cinco meses que a quadra está fechada.", "impersonal_fazer")):
            with self.subTest(text=text):
                diagnosis, pairs = found(text)
                self.assertEqual(diagnosis["register"]["value"], "unknown")
                self.assertIn((kind, "CONTEXT_DEPENDENT"), pairs)
                self.assertNotIn("ERROR_CONFIRMED", {s for _, s in pairs})
                item = next(d for d in diagnosis["diagnostics"] if d["type"] == kind)
                self.assertEqual(item["action"], "suggest")
                self.assertIn("register", item["message"])

    def test_the_kinds_relaxed_are_the_registry_variants_only(self):
        diagnosis, _ = found("As vacina chegaram. Fazem cinco meses. Houveram três reuniões. Ela saiu à partir das 8h.")
        relaxed = {d["type"] for d in diagnosis["diagnostics"] if d["status"] == "CONTEXT_DEPENDENT"}
        self.assertTrue(relaxed)
        self.assertLessEqual(relaxed, VARIANT_IN_INFORMAL)

    def test_errors_of_the_written_code_stay_confirmed_in_unknown_register(self):
        diagnosis, pairs = found("A vacinação continua à partir das 8h.")
        self.assertEqual(diagnosis["register"]["value"], "unknown")
        self.assertIn(("crase", "ERROR_CONFIRMED"), pairs)

    def test_a_declared_formal_register_keeps_the_confirmed_error(self):
        for kw in ({"register": "professional-formal"}, {"genre": "corporate"}):
            with self.subTest(**kw):
                diagnosis, pairs = found("As vacina chegaram ao posto na terça-feira.", **kw)
                self.assertEqual(diagnosis["register"]["value"], "formal")
                self.assertIn(("plural_agreement", "ERROR_CONFIRMED"), pairs)

    def test_a_declared_informal_register_keeps_the_acceptable_variant(self):
        diagnosis, pairs = found("Nós vai chegar umas oito.", register="colloquial")
        self.assertEqual(diagnosis["register"]["value"], "informal")
        self.assertIn(("nos_agreement", "ACCEPTABLE_VARIANT"), pairs)

    def test_the_plan_does_not_require_an_edit_for_a_variant_in_unknown_register(self):
        text = "As vacina chegaram ao posto na terça-feira."
        self.assertEqual(plan(text, route(text))["decision"], "no_change")
        self.assertEqual(plan(text, route(text, genre="corporate"))["decision"], "edit")


if __name__ == "__main__":
    unittest.main()
