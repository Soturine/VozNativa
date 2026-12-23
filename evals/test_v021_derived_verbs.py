"""v0.21 N3: a clitic before a verb with a derivational verbal suffix, with invented sentences.

The v0.20 conference showed "a superação das dificuldades ... as qualifica como boa mãe": the ending in -a alone
cannot decide ("as casa" is an error), the unaccented suffixes -ifica and -iza can.
"""
import unittest

from voznativa.diagnose import diagnose


def found(text: str) -> list[str]:
    return [d["text"] for d in diagnose(text)["diagnostics"] if d["type"] == "plural_agreement"]


class DerivedVerbAfterAClitic(unittest.TestCase):
    def test_defect_the_clitic_before_ifica_and_iza(self):
        self.assertEqual(found("O esforço diário das atletas as qualifica para a final."), [])
        self.assertEqual(found("O sistema guarda as senhas e depois as organiza por data."), [])
        self.assertEqual(found("A treinadora conhece os novatos e os identifica pelo nome."), [])

    def test_control_other_endings_in_a_are_still_errors(self):
        self.assertEqual(found("Ele estudou as técnica de pintura."), ["as técnica"])
        self.assertEqual(found("Todos ouviram as música do festival."), ["as música"])

    def test_control_an_accented_adjective_is_not_a_verb(self):
        self.assertEqual(found("Ela leu as específica normas do edital."), ["as específica"])


if __name__ == "__main__":
    unittest.main()
