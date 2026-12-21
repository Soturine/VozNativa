"""v0.15 F2: a hedge marker replaced one-for-one by a word the lexicon does not classify is a question, not a failure.

Measured on real scientific discussions (plan ``docs/releases/v0.15/PLAN_F1_F2.md``): "sugerem que" -> "apontam
que" and "parecem ser" -> "aparentam ser" failed every comparison. The replacement word may keep, weaken or
strengthen the claim, so the alert stays (``review_required``); deletion, a phrase collapsed and a swap to a
certainty marker still fail. Invented sentences, no corpus text.
"""
import unittest

from voznativa.compare import compare


def _modality(report):
    return [i for i in report["issues"] if i["code"] == "modality_changed"]


class MarkerReplacedByWord(unittest.TestCase):
    def assertQuestion(self, a, b):
        r = compare(a, b)
        self.assertEqual(r["status"], "review_required", r["issues"])
        self.assertTrue(_modality(r))
        self.assertTrue(all(i["severity"] == "major" and i.get("rewording") == "marker_replaced_by_word"
                            for i in _modality(r)))

    def assertFailure(self, a, b):
        r = compare(a, b)
        self.assertEqual(r["status"], "fail", r["issues"])
        self.assertTrue(any(i["severity"] == "critical" for i in _modality(r)))

    def test_evidential_verb_outside_the_lexicon_is_a_question(self):
        self.assertQuestion("As medições sugerem que a ponte cedeu no inverno.",
                            "As medições apontam que a ponte cedeu no inverno.")

    def test_seeming_verb_outside_the_lexicon_is_a_question(self):
        self.assertQuestion("Os pilares parecem estar firmes depois da cheia.",
                            "Os pilares aparentam estar firmes depois da cheia.")

    def test_replacement_that_is_a_marker_of_another_category_is_a_question(self):
        # "aponta" is a reporting verb (attribution), not a modality marker
        self.assertQuestion("A medição indica que a ponte cedeu no inverno.",
                            "A medição aponta que a ponte cedeu no inverno.")

    def test_a_stronger_word_outside_the_lexicon_is_still_flagged(self):
        # the trade-off of the rule: the engine cannot rank an unknown word, so the agent judges
        self.assertQuestion("As medições sugerem que a ponte cedeu no inverno.",
                            "As medições mostram que a ponte cedeu no inverno.")

    def test_necessity_replaced_by_a_word_still_fails(self):
        # found by the full suite on the first version of the rule, which covered every modality label
        self.assertFailure("Preciso vistoriar a ponte hoje.", "Quero vistoriar a ponte hoje.")

    def test_possibility_replaced_by_a_word_still_fails(self):
        self.assertFailure("A equipe pode vistoriar a ponte hoje.", "A equipe vai vistoriar a ponte hoje.")

    def test_swap_to_a_certainty_marker_still_fails(self):
        self.assertFailure("As medições sugerem que a ponte cedeu no inverno.",
                           "As medições demonstram que a ponte cedeu no inverno.")

    def test_deleted_hedge_still_fails(self):
        self.assertFailure("A ponte provavelmente cedeu no inverno.", "A ponte cedeu no inverno.")

    def test_collapsed_modal_phrase_still_fails(self):
        self.assertFailure("A ponte pode ser reformada no verão.", "A ponte é reformada no verão.")

    def test_a_dropped_sentence_is_not_read_as_a_replacement(self):
        # the hedge leaves with its sentence: the omission alert answers it, not this rule
        a = "A ponte foi vistoriada em março. As medições sugerem que ela cedeu no inverno."
        b = "A ponte foi vistoriada em março."
        r = compare(a, b)
        self.assertNotEqual(r["status"], "no_deterministic_issues")
        self.assertTrue(any(i["code"] == "possible_omission" for i in r["issues"]))
        self.assertFalse(any(i.get("rewording") == "marker_replaced_by_word" for i in _modality(r)))


if __name__ == "__main__":
    unittest.main()
