"""v0.79: false warnings that were left on whole published texts (docs/releases/v0.79/PLAN.md)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.diagnose import diagnose


def _types(text):
    return [d["type"] for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]


class Published(unittest.TestCase):
    def test_a_passage_announced_as_a_quotation_is_not_a_repetition(self):
        said = "A oficina abriu as portas para os vizinhos do bairro e ensinou a consertar bicicletas."
        self.assertNotIn("repeated_sentence", _types(f"{said}\n\nChoveu muito.\n\nO cartaz da entrada dizia:\n\n{said}"))
        self.assertIn("repeated_sentence", _types(f"{said} Choveu muito. {said}"))

    def test_then_with_a_comma_draws_a_conclusion(self):
        self.assertNotIn("tense_switch", _types("O padeiro investiu na loja nova e perdeu dinheiro. Então, ele perde numa ponta e ganha na outra."))
        self.assertIn("tense_switch", _types("Em 1920 ele fundou o jornal e contratou dois redatores. Em 1922 vende a empresa e viaja para Lisboa. Depois voltou e abriu uma livraria."))

    def test_the_title_of_a_book_keeps_its_hyphen(self):
        self.assertNotIn("old_hyphen", _types("Ele escreveu Atividades Agro-marítimas em Portugal, livro de 1975."))
        self.assertIn("old_hyphen", _types("As atividades agro-marítimas em Portugal cresceram."))

    def test_a_spanish_sentence_gets_no_pronoun_rule(self):
        self.assertNotIn("pronoun_place", _types("Me di cuenta de que a muchas personas les pasa lo mismo porque el folklore está pensado así."))
        self.assertIn("pronoun_place", _types("Me parece que vai chover hoje à tarde."))


if __name__ == "__main__":
    unittest.main()
