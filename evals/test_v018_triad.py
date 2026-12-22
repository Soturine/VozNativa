"""v0.18 K4: a triad is a formula when two of its items are evaluative words, not when they are abstract nouns.

Shapes from the planner readings of the v0.15, v0.16 and v0.17 conferences, where 38 of 40 triads proposed in
scientific text were real lists; every sentence here is invented, in other domains. Defect tests fail on 0.17.0rc1;
controls pass on both.
"""
import unittest

from voznativa.patterns import detect


def triads(text, genre="unknown"):
    return [f["text"] for f in detect(text, genre)["findings"] if f["id"] == "formulaic_triad"]


class RealListOfTerms(unittest.TestCase):
    def test_defect_abstract_nouns_without_an_evaluative_word(self):
        for text in ("O tratamento das mudas reduziu a germinação, a ramificação e a floração precoce.",
                     "O plano da defesa civil prevê prevenção, mitigação e preparação ante as cheias.",
                     "A oficina trabalhou planejamento, montagem e avaliação das peças."):
            self.assertEqual(triads(text), [], text)

    def test_defect_one_evaluative_word_is_not_enough(self):
        self.assertEqual(triads("O consórcio busca inovação, integração e articulação entre as cooperativas."), [])


class FormulaOfEvaluativeWords(unittest.TestCase):
    def test_control_evaluative_nouns_and_adjectives(self):
        for text in ("Nossa plataforma traz eficiência, agilidade e inovação.",
                     "O aplicativo é rápido, seguro e intuitivo.",
                     "A cooperativa oferece transparência, credibilidade e excelência aos sócios."):
            self.assertNotEqual(triads(text), [], text)

    def test_control_a_list_announced_by_a_colon(self):
        self.assertEqual(triads("Os critérios são: segurança, disponibilidade e custo."), [])


if __name__ == "__main__":
    unittest.main()
