"""v0.80: under a requested cut, a "não", "pode" or "deve" the count cannot place is a decision for whoever reads, with the sentences on the
page. The count alone still fails when the sentence is the same but for that word, and when an antonym or a denied claim shows it."""
import unittest

from voznativa.compare import _same_but_for, compare
from voznativa.plain import page

NOTICE = ("A cooperativa de Serra Clara informou que o moinho novo pode atrasar por causa da chuva. "
          "O conselho não aprovou a compra do segundo silo na reunião de maio. Os sócios recebem o relatório até sexta-feira. "
          "A colheita deste ano foi de 420 toneladas, e o galpão antigo continua em uso até dezembro.")


def asked(short: str) -> list[dict]:
    return [i for i in compare(NOTICE, short, omission_allowed=True)["issues"] if i.get("rewording") == "reader_decides"]


class WhoDecides(unittest.TestCase):
    REWORDED = "A chuva deve atrasar o moinho novo da cooperativa de Serra Clara, e o conselho rejeitou a compra do segundo silo."

    def test_a_reworded_sentence_is_a_question_with_the_sentences(self):
        report = compare(NOTICE, self.REWORDED, omission_allowed=True)
        self.assertEqual(report["status"], "review_required")
        issues = asked(self.REWORDED)
        self.assertTrue(issues)
        for issue in issues:
            self.assertEqual(issue["severity"], "major")
            self.assertTrue(all(set(c) == {"side", "sentence", "word"} for c in issue["counted"]))

    def test_the_page_shows_them_before_the_other_points(self):
        shown = page(compare(NOTICE, self.REWORDED, omission_allowed=True), True)
        self.assertIn("Decida primeiro, lendo", shown)
        self.assertIn("no texto, “deve”", shown)
        self.assertLess(shown.index("Decida primeiro"), shown.index("Releia cada ponto") if "Releia cada ponto" in shown else len(shown))

    def test_the_same_sentence_but_for_the_word_still_fails(self):
        for short in ("O conselho aprovou a compra do segundo silo na reunião de maio.",
                      "Os sócios não recebem o relatório até sexta-feira."):
            with self.subTest(short):
                self.assertEqual(compare(NOTICE, short, omission_allowed=True)["status"], "fail")

    def test_without_a_requested_cut_nothing_is_left_to_the_reader(self):
        report = compare(NOTICE, self.REWORDED)
        self.assertEqual(report["status"], "fail")
        self.assertFalse([i for i in report["issues"] if i.get("rewording") == "reader_decides"])


class SameButFor(unittest.TestCase):
    def test_words_around_stand_together(self):
        self.assertTrue(_same_but_for("não", "O conselho não aprovou a compra.", "Ontem, o conselho aprovou a compra."))
        self.assertTrue(_same_but_for("Não", "Não houve feira na praça.", "Em maio, houve feira na praça."))

    def test_reworded_or_too_short_to_tell(self):
        self.assertFalse(_same_but_for("não", "O conselho não aprovou a compra.", "O conselho rejeitou a compra."))
        self.assertFalse(_same_but_for("não", "Ele não veio.", "Ele veio."))


if __name__ == "__main__":
    unittest.main()
