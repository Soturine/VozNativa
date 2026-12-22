"""v0.16 G4: academic citations the genre cues did not read.

In the v0.15 F3 reading, 73 of 120 scientific discussions were routed as ``unknown`` and lost the academic
exemptions. Their citations exist but are written with spaces inside the parentheses (``( Autor, 1999 )``, as the
SciELO text comes), in the ABNT form with several authors (``(SILVA; SOUZA, 2019)``) or as a narrative citation
(``Segundo Almeida (2018)``, ``Costa (2020) mostra``). The sentences are invented, in other domains. Defect tests fail on
0.15.0rc1; controls pass on both.
"""
import unittest

from voznativa.router import infer_genre


class AcademicCitations(unittest.TestCase):
    def test_defect_parenthetical_with_spaces(self):
        text = ("Os criadores relataram menor perda de colmeias no inverno ( Moraes, 2017 ). A diferença entre as "
                "regiões repete o que se viu no litoral ( Teixeira, 2019 ).")
        self.assertEqual(infer_genre(text)["value"], "academic")

    def test_defect_abnt_several_authors(self):
        text = ("O manejo do pasto reduziu a erosão (MORAES; TEIXEIRA, 2017). Resultado parecido aparece em "
                "lavouras de café (BRAGA, 2020; LIMA, 2021).")
        self.assertEqual(infer_genre(text)["value"], "academic")

    def test_defect_narrative_citation(self):
        text = ("Segundo Moraes (2017), o manejo do pasto reduz a erosão. Teixeira (2019) mostra o mesmo em "
                "lavouras de café, e Braga e Lima (2021) observaram efeito menor no cerrado.")
        self.assertEqual(infer_genre(text)["value"], "academic")

    def test_defect_ampersand_page_and_cf(self):
        text = ("O pasto rebrotou mais cedo nas encostas ( Moraes & Teixeira, 2006 ). A mesma leitura aparece em "
                "relatos antigos ( Braga, 1992a , p. 13) e em cartas de criadores (cf. Lima, 1846 ; Rocha, 1846 ).")
        self.assertEqual(infer_genre(text)["value"], "academic")

    def test_control_film_titles_with_years_are_not_citations(self):
        text = "Assisti Bacurau (2019) e Aquarius (2016) no fim de semana; os dois passaram no cinema do bairro."
        self.assertNotEqual(infer_genre(text)["value"], "academic")

    def test_control_a_single_citation_is_not_enough(self):
        self.assertEqual(infer_genre("A colheita foi boa este ano ( Moraes, 2017 ).")["value"], "unknown")


if __name__ == "__main__":
    unittest.main()
