"""v0.17 K4: the nominal chain read in the v0.16 conference (17 of 22 unprompted proposals unjustified).

Shapes from the planner reading of G6 (docs/releases/v0.16/AUDIT.md); every sentence here is invented, in other
domains. Defect tests fail on 0.16.0rc1; controls pass on both.
"""
import unittest

from voznativa.patterns import detect


def chains(text, genre="unknown"):
    return [f["text"] for f in detect(text, genre)["findings"] if f["id"] == "nominal_chain"]


class CompoundNounWithBareDe(unittest.TestCase):
    def test_defect_n_de_n_without_article_is_a_compound(self):
        for text in ("A cooperativa comprou um equipamento de medição para a lavoura.",
                     "O estágio favorece a aquisição de conhecimento sobre o solo.",
                     "Os agricultores relataram um sentimento de isolamento no inverno."):
            self.assertEqual(chains(text), [], text)

    def test_control_a_chain_with_the_article_is_still_found(self):
        self.assertEqual(chains("A implementação da validação dos dados atrasou a colheita."),
                         ["implementação da validação"])


class RepeatedChainIsATermOfTheText(unittest.TestCase):
    TEXT = ("A rotação da plantação define o calendário da fazenda. No primeiro ano, a rotação da plantação "
            "seguiu o milho. Os técnicos mediram a rotação da plantação em três talhões.")

    def test_defect_a_chain_repeated_in_the_text_is_not_a_finding(self):
        self.assertEqual(chains(self.TEXT), [])

    def test_control_a_single_chain_beside_the_repeated_one_is_still_found(self):
        text = self.TEXT + " A organização da distribuição ficou com a cooperativa."
        self.assertEqual(chains(text), ["organização da distribuição"])

    def test_control_exempt_genres_unchanged(self):
        self.assertEqual(chains("A implementação da validação dos dados atrasou a colheita.", "legal"), [])


if __name__ == "__main__":
    unittest.main()
