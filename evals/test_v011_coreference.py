"""v0.11 CP5 (VN-L07; V09-GAP-05/V08-GAP-19 "correferência"): referents across sentences.

Reproduced at 8e6fa11 with minimal pairs: two people swapping actions across
sentences passed (names at sentence start are not extracted as entities); a
pronoun replaced by a referent the original never mentions passed; an
ambiguous pronoun resolved to the less likely antecedent passed. All three
become review signals (major), never automatic rejections. Controls are the
false alarms these checks could create.
"""
import unittest

from voznativa.compare import compare


def codes(a, b):
    return {(i["code"], i["severity"]) for i in compare(a, b)["issues"]}


def flagged(a, b, code):
    return any(c == code for c, _ in codes(a, b))


class SentenceInitialNames(unittest.TestCase):
    def test_people_swapping_actions_across_sentences(self):
        a = "Ana aprovou o orçamento. Bruno apenas revisou a planilha."
        b = "Bruno aprovou o orçamento. Ana apenas revisou a planilha."
        self.assertIn(("entity_binding_changed", "major"), codes(a, b))
        self.assertEqual(compare(a, b)["status"], "review_required")

    def test_mid_sentence_names_keep_the_critical_signal(self):
        a = "O contrato foi assinado pela Petrobras. A Vale só revisou o texto."
        b = "O contrato foi assinado pela Vale. A Petrobras só revisou o texto."
        self.assertIn(("entity_binding_changed", "critical"), codes(a, b))

    def test_reordering_whole_sentences_is_not_a_swap(self):
        a = "Ana aprovou o orçamento. Bruno revisou a planilha."
        b = "Bruno revisou a planilha. Ana aprovou o orçamento."
        self.assertFalse(flagged(a, b, "entity_binding_changed"))

    def test_joining_sentences_is_not_a_swap(self):
        a = "Ana aprovou o orçamento. Bruno apenas revisou a planilha."
        b = "Ana aprovou o orçamento, e Bruno só revisou a planilha."
        self.assertFalse(flagged(a, b, "entity_binding_changed"))

    def test_common_sentence_openers_are_not_names(self):
        a = "Hoje a equipe entregou o relatório. Amanhã começa a revisão."
        b = "Hoje a equipe entregou o relatório. Amanhã começa a etapa de revisão."
        self.assertFalse(flagged(a, b, "entity_binding_changed"))


class Pronouns(unittest.TestCase):
    def test_pronoun_replaced_by_a_referent_the_original_never_mentions(self):
        a = "O gerente aprovou o orçamento. Ele também revisou o contrato."
        b = "O gerente aprovou o orçamento. O diretor também revisou o contrato."
        self.assertIn(("referent_introduced", "major"), codes(a, b))

    def test_pronoun_made_explicit_with_the_same_referent(self):
        a = "O gerente aprovou o orçamento. Ele também revisou o contrato."
        b = "O gerente aprovou o orçamento. O gerente também revisou o contrato."
        self.assertFalse(flagged(a, b, "referent_introduced"))
        self.assertFalse(flagged(a, b, "ambiguous_referent_resolved"))

    def test_ambiguous_pronoun_resolved_to_the_non_subject(self):
        a = "A Maria ligou para a Ana. Ela pediu o relatório."
        b = "A Maria ligou para a Ana. A Ana pediu o relatório."
        self.assertIn(("ambiguous_referent_resolved", "major"), codes(a, b))

    def test_pronoun_resolved_to_the_subject_is_the_default_reading(self):
        a = "A Maria ligou para a Ana. Ela pediu o relatório."
        b = "A Maria ligou para a Ana. A Maria pediu o relatório."
        self.assertFalse(flagged(a, b, "ambiguous_referent_resolved"))

    def test_inanimate_object_as_referent_is_flagged(self):
        a = "O gerente aprovou o orçamento. Ele também revisou o contrato."
        b = "O gerente aprovou o orçamento. O orçamento também revisou o contrato."
        self.assertIn(("ambiguous_referent_resolved", "major"), codes(a, b))

    def test_pronoun_kept_is_fine(self):
        a = "A Maria ligou para a Ana. Ela pediu o relatório."
        b = "A Maria telefonou para a Ana. Ela pediu o relatório."
        self.assertFalse(flagged(a, b, "ambiguous_referent_resolved"))
        self.assertFalse(flagged(a, b, "referent_introduced"))

    def test_gender_excludes_an_antecedent(self):
        a = "O Pedro ligou para a Ana. Ela pediu o relatório."
        b = "O Pedro ligou para a Ana. A Ana pediu o relatório."
        self.assertFalse(flagged(a, b, "ambiguous_referent_resolved"))
        self.assertFalse(flagged(a, b, "referent_introduced"))

    def test_pronoun_replaced_by_an_antecedent_that_does_not_agree(self):
        a = "O Pedro ligou para a Ana. Ela pediu o relatório."
        b = "O Pedro ligou para a Ana. O Pedro pediu o relatório."
        self.assertIn(("referent_changed", "major"), codes(a, b))


if __name__ == "__main__":
    unittest.main()
