"""v0.11 prospective finding (P13, V011-GAP-24): punctuation-only dialogue edits failed as moved claims.

Asked to fix only the punctuation of the dialogues ("sem trocar nem cortar palavras"), every arm that did
it (direct model, Skill 0.10.5 and 0.11; 6 of 6 outputs, the same words in the same order) failed on
``causality_moved`` and ``negation_moved`` (critical): turning "- E porque ...? quis" into "— E porque ...?
— quis" splits the sentence after "?", the alignment shifts, and the markers seem to land in a sentence of
the previous paragraph.

Identical words are **not** proof of identical meaning: "Ele saiu porque chovia. Ela não ficou." -> "Ele
saiu. Porque chovia, ela não ficou." keeps every word and changes who did what. So a move between
sentences when the word stream is unchanged is a contextual question (``major``, ``rewording=
"boundary_only"``) for the judge or the reviewer, not a proven violation; with any word changed it stays
critical. Texts below are built for the test, not P13."""
import unittest

from voznativa.compare import alert_evidence, compare

ORIGINAL = ("O guarda olhou a lista com cuidado; como o nome estava lá, deixou a mulher entrar no pátio da "
            "estação...\n\n"
            "- E porque não entrou antes? quis saber o menino.\n\n"
            "- Não sei, respondeu ela. Você sabe, disse, cheguei tarde...\n\n"
            "- Olhe bem na lista, insistiu o guarda.")
DASHES = (ORIGINAL.replace("- E porque não entrou antes? quis", "— E porque não entrou antes? — quis")
          .replace("- Não sei, respondeu ela. Você sabe, disse,", "— Não sei — respondeu ela. — Você sabe — disse —,")
          .replace("- Olhe bem na lista, insistiu", "— Olhe bem na lista — insistiu"))


def moved(report):
    return [i for i in report["issues"] if i["code"].endswith("_moved") and i["code"] != "dependent_sentence_moved"]


class BoundaryOnly(unittest.TestCase):
    def test_dialogue_dashes_with_the_same_words_are_a_question_not_a_violation(self):
        report = compare(ORIGINAL, DASHES)
        self.assertTrue(moved(report))
        self.assertNotEqual(report["status"], "fail")
        for item in moved(report):
            self.assertEqual(item["severity"], "major")
            self.assertEqual(item["rewording"], "boundary_only")
            self.assertIn("pontuação", alert_evidence(item))

    def test_same_words_with_the_claim_reattached_is_still_raised(self):
        report = compare("Ele saiu porque chovia. Ela não ficou.", "Ele saiu. Porque chovia, ela não ficou.")
        self.assertTrue(moved(report))
        self.assertEqual(report["status"], "review_required")

    def test_a_move_with_words_changed_stays_critical(self):
        changed = DASHES.replace("cheguei tarde", "cheguei muito tarde")
        report = compare(ORIGINAL, changed)
        self.assertTrue(moved(report))
        self.assertTrue(all(i["severity"] == "critical" for i in moved(report)))
        self.assertEqual(report["status"], "fail")

    def test_a_real_move_of_a_negation_stays_critical(self):
        report = compare("A não contratou o serviço. O contrato prevê multa.",
                         "A contratou o serviço. O contrato não prevê multa.")
        self.assertEqual(report["status"], "fail")


if __name__ == "__main__":
    unittest.main()
