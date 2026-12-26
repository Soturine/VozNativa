"""v0.45: a slip put right is the same text, and compare says so; a slip never hides a change of meaning."""
import unittest

from voznativa.compare import compare
from voznativa.oldspelling import mended


def codes(report, *severities):
    return {i["code"] for i in report["issues"] if i["severity"] in (severities or ("critical", "major"))}


class SlipsPutRight(unittest.TestCase):
    PAIRS = (
        ("A feira de flores existe desde julho de de 2020 na praça.", "A feira de flores existe desde julho de 2020 na praça."),
        ("O parque provavlemente fecha as portas no domingo.", "O parque provavelmente fecha as portas no domingo."),
        ("A diretora infomrou que o museu reabre na segunda.", "A diretora informou que o museu reabre na segunda."),
        ("Os barcos contniuam parados no porto velho.", "Os barcos continuam parados no porto velho."),
        ("A perícia ainda apura as causa do incêndio no galpão.", "A perícia ainda apura as causas do incêndio no galpão."),
        ("É imposísvel chegar à ilha sem barco.", "É impossível chegar à ilha sem barco."),
    )

    def test_a_slip_put_right_raises_no_alert(self):
        for wrong, right in self.PAIRS:
            with self.subTest(wrong):
                report = compare(wrong, right)
                self.assertEqual(report["status"], "no_deterministic_issues", report["issues"])
                self.assertIn("slip_mended", codes(report, "info"))

    def test_the_pairs_are_listed_for_the_person(self):
        issue = next(i for i in compare(*self.PAIRS[1])["issues"] if i["code"] == "slip_mended")
        self.assertEqual(issue["pairs"], [["provavlemente", "provavelmente"]])


class WhatIsNotASlip(unittest.TestCase):
    def test_a_change_beside_a_mended_slip_is_still_found(self):
        for wrong, changed in (
            ("O museu provavlemente não reabre em julho de de 2020.", "O museu provavelmente reabre em julho de 2020."),
            ("O museu provavlemente não reabre em julho de de 2020.", "O museu provavelmente não reabre em julho de 2021."),
            ("A diretora infomrou que o museu pode reabrir.", "A diretora informou que o museu vai reabrir."),
        ):
            with self.subTest(changed):
                self.assertTrue(codes(compare(wrong, changed)))

    def test_words_that_exist_are_never_taken_for_slips(self):
        for a, b in (("ratificar", "retificar"), ("iminente", "eminente"), ("infligir", "infringir"), ("imigrantes", "emigrantes"),
                     ("abdução", "adução"), ("legal", "leal"), ("caso", "casos"), ("mais", "mas"), ("possível", "impossível")):
            with self.subTest(a):
                self.assertEqual(mended(f"o texto fala de {a} hoje", f"o texto fala de {b} hoje")[1], [])

    def test_a_plural_that_changes_the_number_is_not_a_slip(self):
        self.assertEqual(mended("o caso chegou ao fim", "os casos chegaram ao fim")[1], [])
        self.assertEqual(mended("a prova foi aceita", "as provas foram aceitas")[1], [])

    def test_another_language_is_not_portuguese_with_slips(self):
        for text, new in (("the difference between them is unclear to some readers", "nuclear"), ("los libros de los cuales se aprovecha", "caules"),
                          ("cappa, mantello, schermo, barriera, ostacolo", "barreira")):
            word = next(w for w in ("unclear", "cuales", "barriera") if w in text)
            with self.subTest(word):
                self.assertEqual(mended(text, text.replace(word, new))[1], [])

    def test_a_word_typed_without_cedilla_and_accents_is_known(self):
        self.assertEqual(mended("tem a opcao de sair", "tem a opaco de sair")[1], [])

    def test_a_slip_with_two_readings_is_not_decided_here(self):
        self.assertEqual(mended("os contartos da empresa", "os contratos da empresa")[1], [])

    def test_names_quotations_and_emphasis_are_left_alone(self):
        self.assertEqual(mended("o rio Itapocuu subiu", "o rio Itapocu subiu")[1], [])
        self.assertEqual(mended("a rua é muito muito longa", "a rua é muito longa")[1], [])
        self.assertTrue(codes(compare('A atriz disse: "eu provavlemente volto ao palco".', 'A atriz disse: "eu provavelmente volto ao palco".')))


if __name__ == "__main__":
    unittest.main()
