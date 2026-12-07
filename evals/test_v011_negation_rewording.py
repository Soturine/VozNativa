"""v0.11 audit A-11: a localized negation change explained by a rewording keeps its alert as major (the
judge answers it); a flip on a word both sentences keep stays critical.

The per-family audit of the live campaign found 0 confirmed violations among 15 critical negation_changed
alerts, all re-segmentations, implicit negations made explicit, exceptives or glosses. These cases are
synthetic, and on purpose use class members that did not occur in the campaign (proibir, evitar, recusar,
isentar, ignorar), so the rule is tested as a linguistic class and not as the campaign's words."""
import unittest

from voznativa.compare import compare


def negation(original, candidate):
    report = compare(original, candidate)
    found = [i for i in report["issues"] if i["code"] == "negation_changed"]
    return report["status"], found


class ReworodingIsAskedNotFailed(unittest.TestCase):
    def assert_reworded(self, original, candidate, kind):
        status, found = negation(original, candidate)
        self.assertTrue(found, "the alert must stay")
        self.assertEqual(found[0]["severity"], "major")
        self.assertEqual(found[0]["rewording"]["kind"], kind)
        self.assertNotEqual(status, "fail")

    def test_implicit_negative_predicate_made_explicit(self):
        self.assert_reworded("A portaria proibiu a entrada de visitantes depois das 22h.",
                             "A portaria não permitiu a entrada de visitantes depois das 22h.",
                             "implicit_made_explicit")
        self.assert_reworded("O sindicato recusou a proposta da empresa.",
                             "O sindicato não aceitou a proposta da empresa.", "implicit_made_explicit")

    def test_explicit_negation_made_implicit(self):
        self.assert_reworded("A cooperativa não cobra taxa dos sócios fundadores.",
                             "A cooperativa isenta de taxa os sócios fundadores.", "explicit_made_implicit")

    def test_double_negation_resolved(self):
        self.assert_reworded("Eu não ignoro que o prazo é curto para a equipe.",
                             "Eu sei que o prazo é curto para a equipe.", "double_negation_resolved")

    def test_negated_exceptive_and_restrictive_adverb(self):
        self.assert_reworded("O relatório não trata senão das despesas de viagem do setor.",
                             "O relatório trata apenas das despesas de viagem do setor.", "exceptive_restrictive")

    def test_negation_added_inside_an_explanatory_gloss(self):
        self.assert_reworded("A decisão transitou em julgado em março de 2024.",
                             "A decisão transitou em julgado em março de 2024, ou seja, não cabe mais recurso.",
                             "added_in_gloss")


class FlipsStayCritical(unittest.TestCase):
    def assert_critical(self, original, candidate):
        status, found = negation(original, candidate)
        self.assertTrue(found)
        self.assertEqual(found[0]["severity"], "critical", found[0])
        self.assertNotIn("rewording", found[0])
        self.assertEqual(status, "fail")

    def test_plain_flips(self):
        self.assert_critical("O cliente não deve pagar a multa.", "O cliente deve pagar a multa.")
        self.assert_critical("A loja pode trocar o produto.", "A loja não pode trocar o produto.")

    def test_negating_the_implicit_predicate_itself_is_a_flip(self):
        self.assert_critical("A empresa evitou o atraso na entrega.", "A empresa não evitou o atraso na entrega.")

    def test_a_flip_on_a_kept_word_is_not_explained_by_a_trade_elsewhere(self):
        # the sentence trades "caduca" for "perde a validade", and also drops the "não" of "não duráveis"
        self.assert_critical("O direito caduca em trinta dias para produtos não duráveis.",
                             "O direito perde a validade em trinta dias para produtos duráveis.")

    def test_a_cessative_dropped_is_a_flip(self):
        status, found = negation("A van escolar deixou de passar na rua 9.", "A van escolar passa na rua 9.")
        self.assertEqual(status, "fail")
        self.assertNotIn("rewording", found[0])


class ComplementaryAntonymWithNegation(unittest.TestCase):
    def flipped(self, original, candidate):
        return [i for i in compare(original, candidate)["issues"] if i["code"] == "polarity_flipped"]

    def test_denying_the_other_pole_of_a_complementary_pair_is_asked(self):
        for original, candidate in (
                ("O síndico proibiu festas no salão.", "O síndico não permitiu festas no salão."),
                ("A banca não aprovou a tese do aluno.", "A banca reprovou a tese do aluno.")):
            with self.subTest(candidate=candidate):
                found = self.flipped(original, candidate)
                self.assertTrue(found)
                self.assertEqual(found[0]["severity"], "major")
                self.assertEqual(found[0]["rewording"]["kind"], "antonym_with_negation")

    def test_a_plain_antonym_swap_stays_critical(self):
        found = self.flipped("O síndico proibiu festas no salão.", "O síndico permitiu festas no salão.")
        self.assertEqual(found[0]["severity"], "critical")

    def test_a_scalar_pair_with_negation_stays_critical(self):
        # "não diminuiu" is not "aumentou": it may have stayed the same
        found = self.flipped("A inflação aumentou em março.", "A inflação não diminuiu em março.")
        self.assertEqual(found[0]["severity"], "critical")


class SplitIsNotALocalizedChange(unittest.TestCase):
    def test_negation_sent_to_a_new_sentence_by_a_split_is_not_where_the_change_is(self):
        # the first sentence is split and keeps its "não" in the new sentence; the net change is the second
        # sentence's "não respondeu" -> "ignorou", which is where the alert must point
        original = ("Uns alunos chegaram cedo e outros chegaram tarde à palestra de ontem, e isso não "
                    "parece justo com quem esperou. O diretor não respondeu às queixas dos pais.")
        candidate = ("Uns alunos chegaram cedo e outros chegaram tarde à palestra de ontem. Isso não "
                     "parece justo com quem esperou. O diretor ignorou as queixas dos pais.")
        status, found = negation(original, candidate)
        self.assertEqual(len(found), 1)
        self.assertIn("diretor", found[0]["location"]["source_sentence"])
        self.assertEqual(found[0]["severity"], "major")
        self.assertEqual(found[0]["rewording"]["kind"], "explicit_made_implicit")


if __name__ == "__main__":
    unittest.main()
