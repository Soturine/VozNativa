"""v0.11 prospective set 3 (P21, V011-GAP-36): an added modal marker is a question, not a verdict.

"Revise esta mensagem... corrija só erros de escrita": the engine's candidate fixed "concerteza" ->
"com certeza" and "pudé" -> "puder", the same text the Skill and the direct model returned. The gate read a
certainty and a possibility marker added (0 -> 1), both critical, and the engine returned the original in
all four engine runs. Same mechanism as the 8 acceptable additions of the development labels (AUDIT,
"Autoridade dos sinais críticos"): the source already said it, in a form the list does not have.

Decision (AUDIT option c, chosen over a spelling-distance rule fitted to this case): a modal marker
**added** in an aligned sentence is ``major`` and goes to the judge or a reviewer; it is never accepted
silently. A modal marker **removed** still fails. These tests hold the capability, not the mechanism: any
other way of getting there (a judge reading the pair, a lemma check) may replace the rule."""
import unittest

from voznativa.compare import compare

ORIGINAL = ("Gente, amanhã a reunião do condomínio vai ser as 19h no salão de festas. Quem não pudé ir manda "
            "procuração pro síndico, tá? Ah, e concerteza vai ter votação da obra da garagem, entaõ é importante "
            "ir. Qualquer coisa me chama aqui.")
CORRECTED = ("Gente, amanhã a reunião do condomínio vai ser às 19h no salão de festas. Quem não puder ir manda "
             "procuração pro síndico, tá? Ah, e com certeza vai ter votação da obra da garagem, então é "
             "importante ir. Qualquer coisa me chama aqui.")
SOURCE = "A obra vai terminar em março, segundo o síndico."


class AddedModality(unittest.TestCase):
    def test_a_spelling_correction_is_not_rejected(self):
        self.assertNotEqual(compare(ORIGINAL, CORRECTED)["status"], "fail")

    def test_an_inserted_modal_marker_is_never_a_silent_pass(self):
        for candidate in ("A obra com certeza vai terminar em março, segundo o síndico.",
                          "A obra certamente vai terminar em março, segundo o síndico.",
                          "A obra talvez termine em março, segundo o síndico."):
            with self.subTest(candidate=candidate):
                report = compare(SOURCE, candidate)
                self.assertIn(report["status"], ("review_required", "fail"))
                self.assertIn("modality_changed", [i["code"] for i in report["issues"]])

    def test_a_removed_modal_marker_still_fails(self):
        for source, candidate in (("A obra talvez termine em março.", "A obra termina em março."),
                                  ("A obra certamente termina em março.", "A obra termina em março."),
                                  ("O síndico deve convocar a reunião.", "O síndico convoca a reunião.")):
            with self.subTest(source=source):
                self.assertEqual(compare(source, candidate)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
