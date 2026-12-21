"""compare reports a change of a period's spelling, as information for the agent (v0.14, B2).

Modernizing is a legitimate request ("atualize a ortografia") and so is keeping a period's spelling; the gate
cannot know which was asked, so the signal is info and never changes the status. Texts are SYNTHETIC.
"""
import unittest

from voznativa.compare import compare


def spelling(original, candidate):
    result = compare(original, candidate)
    return result, {i["code"]: i["words"] for i in result["issues"] if i["code"].startswith("spelling_")}


class SpellingRegime(unittest.TestCase):
    def test_modernized_period_spelling_is_reported_without_changing_the_status(self):
        result, found = spelling("Foi uma idéia antiga, e a assembléia aprovou sem discussão.",
                                 "Foi uma ideia antiga, e a assembleia aprovou sem discussão.")
        self.assertEqual(found, {"spelling_modernized": ["assembléia", "idéia"]})
        self.assertEqual(result["status"], "no_deterministic_issues")

    def test_etymological_spelling_modernized(self):
        _, found = spelling("O pharmaceutico da villa chegou de trem.", "O farmacêutico da vila chegou de trem.")
        self.assertIn("pharmaceutico", found.get("spelling_modernized", []))

    def test_older_spelling_introduced_is_reported(self):
        result, found = spelling("A ideia da assembleia era simples.", "A idéia da assembléia era simples.")
        self.assertEqual(found, {"spelling_archaized": ["assembléia", "idéia"]})
        self.assertEqual(result["status"], "no_deterministic_issues")

    def test_kept_period_spelling_and_modern_text_are_silent(self):
        for original, candidate in (("Foi uma idéia antiga.", "Foi mesmo uma idéia antiga."),
                                    ("O relatório saiu ontem.", "O relatório foi publicado ontem.")):
            with self.subTest(original=original):
                self.assertEqual(spelling(original, candidate)[1], {})

    def test_an_old_form_removed_with_its_word_is_not_modernization(self):
        _, found = spelling("Foi uma idéia antiga. O resto ficou igual.", "Foi uma proposta antiga. O resto ficou igual.")
        self.assertEqual(found, {})


if __name__ == "__main__":
    unittest.main()
