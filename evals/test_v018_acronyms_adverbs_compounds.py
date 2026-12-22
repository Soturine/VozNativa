"""v0.18 K3: the plural-agreement false alarms read in the v0.17 conference, by spelling, position and closed class.

Shapes from the published-text signals of K5 (docs/releases/v0.17/AUDIT.md); every sentence here is invented, in
other domains. Defect tests fail on 0.17.0rc1; controls pass on both.
"""
import unittest

from voznativa.diagnose import diagnose
from voznativa.router import route


def plural(text):
    return [d["text"] for d in diagnose(text, route(text, genre="news"))["diagnostics"]
            if d["type"] == "plural_agreement"]


class AllCapsDeterminer(unittest.TestCase):
    def test_defect_an_acronym_spelled_like_a_determiner(self):
        for text in ("Desde 2015, o SEUS alterou as regras de pesca do lago.",
                     "O comitê do TODOS delegou a vistoria aos clubes.",
                     "A gestão do SUAS mudará o calendário dos museus."):
            self.assertEqual(plural(text), [], text)

    def test_control_a_lowercase_determiner_and_an_all_caps_heading(self):
        self.assertEqual(plural("O clube trocou suas bandeira no inverno."), ["suas bandeira"])
        self.assertEqual(plural("O CLUBE TROCOU SUAS BANDEIRA NO INVERNO."), [])


class AdverbAfterDeterminer(unittest.TestCase):
    def test_defect_an_adverb_in_mente_or_of_place(self):
        for text in ("O museu recebeu dos aproximadamente trezentos visitantes uma avaliação.",
                     "Os resultados dos praticamente cem ensaios saíram ontem.",
                     "Os dados de todos acima foram conferidos pelo clube.",
                     "Os barcos de todos ali ficaram no cais."):
            self.assertEqual(plural(text), [], text)

    def test_control_short_stem_in_mente_is_a_noun(self):
        for text, found in (("O agricultor guardou as semente do milho.", "as semente"),
                            ("O agricultor separou das semente do milho as piores.", "das semente")):
            self.assertEqual(plural(text), [found], text)


class CompoundWithoutHyphen(unittest.TestCase):
    def test_defect_the_plural_mark_on_the_second_element(self):
        for text in ("A pesquisa ouviu os conta próprias do setor de pesca.",
                     "O evento contratou os guarda costas da banda."):
            self.assertEqual(plural(text), [], text)

    def test_control_same_gender_or_a_function_word_after(self):
        for text, found in (("O museu reformou as sala novas do térreo.", "as sala"),
                            ("O professor explicou os tema das aulas.", "os tema"),
                            ("O guia mostrou os mapa nos painéis.", "os mapa")):
            self.assertEqual(plural(text), [found], text)


if __name__ == "__main__":
    unittest.main()
