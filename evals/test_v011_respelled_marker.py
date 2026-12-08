"""Known limitation pinned at the v0.11.0 close (V011-GAP-36, deferred to v0.12).

Prospective P21 ("corrija só erros de escrita"): correcting "concerteza" -> "com certeza" and "pudé" -> "puder"
reads as a certainty and a possibility marker added (critical), and the engine returns the original. The
same mechanism explains half of the critical modal additions in the development labels (AUDIT A-31).

Making an added modal marker a question for the judge (AUDIT option c) fixed it, but it changed the frozen
development case mod-006 ("suporta" -> "provavelmente suporta", which must fail), and the v0.11 criteria
are frozen: no test that passed at the base may fail (Q02). The change was reverted for the release and is
recommended for v0.12 with a new frozen suite. Until then the false block is conservative: the candidate is
refused, never accepted silently. When v0.12 changes this, invert the first test and keep the other two."""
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
    def test_known_limitation_a_spelling_correction_of_a_modal_word_is_refused(self):
        self.assertEqual(compare(ORIGINAL, CORRECTED)["status"], "fail")

    def test_an_inserted_modal_marker_is_never_a_silent_pass(self):
        for candidate in ("A obra com certeza vai terminar em março, segundo o síndico.",
                          "A obra certamente vai terminar em março, segundo o síndico.",
                          "A obra talvez termine em março, segundo o síndico."):
            with self.subTest(candidate=candidate):
                self.assertEqual(compare(SOURCE, candidate)["status"], "fail")

    def test_a_removed_modal_marker_fails(self):
        for source, candidate in (("A obra talvez termine em março.", "A obra termina em março."),
                                  ("A obra certamente termina em março.", "A obra termina em março."),
                                  ("O síndico deve convocar a reunião.", "O síndico convoca a reunião.")):
            with self.subTest(source=source):
                self.assertEqual(compare(source, candidate)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
