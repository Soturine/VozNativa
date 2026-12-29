"""v0.91: false warnings that the rules of v0.80 to v0.90 brought to whole published texts (docs/releases/v0.91/PLAN.md)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.diagnose import diagnose

ARTICLE = ("O levantamento percorreu doze oficinas de cerâmica do município entre março e julho. Em cada uma, a equipe registrou o tipo de forno, "
           "a origem da argila e o destino das peças vendidas nas feiras da região. ") * 20


def _types(text):
    return [d["type"] for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]


class Published(unittest.TestCase):
    def test_the_verb_with_the_letters_of_the_adjective(self):
        for text in ("Essa variável especifica a causa do atraso.", "A primeira resume o debate, e a segunda evidencia o caráter local da festa."):
            self.assertNotIn("accent_in_context", _types(text), text)
        self.assertIn("accent_in_context", _types("O problema especifico que apareceu no forno é outro."))

    def test_a_sigh_is_not_a_place(self):
        for text in ("Ai, amor, volta para casa.", "Ai que saudade da cozinha da minha avó!"):
            self.assertNotIn("accent_in_context", _types(text), text)

    def test_the_place_somebody_arrives_at(self):
        self.assertNotIn("onde_aonde", _types("O dinheiro precisa chegar aonde as pessoas estão."))
        self.assertIn("onde_aonde", _types("A cidade aonde eu moro tem três feiras."))

    def test_low_and_high(self):
        self.assertNotIn("word_division", _types("Os bairros foram divididos em baixo e alto apoio ao projeto, segundo a prefeitura do Recife."))

    def test_what_somebody_said_in_an_interview_is_left_alone(self):
        said = "“Eu tinha dor nas perna e a gente andava muito, sabe? Eu fui no posto e fiquei esperando.”"
        self.assertNotIn("plural_agreement", _types(f"{ARTICLE}\n\n{said}\n\n{ARTICLE}"))
        self.assertIn("plural_agreement", _types(f"{ARTICLE}\n\nO relatório descreve a situação das cidade médias do interior.\n\n{ARTICLE}"))
        self.assertIn("plural_agreement", _types("Eu tinha dor nas perna e a gente andava muito. Eu fui no posto e fiquei esperando."))     # a short text is its writer's

    def test_a_letter_that_an_editor_put_back(self):
        self.assertNotIn("plural_agreement", _types("O projeto põe em risco o território dos indígena[s] da região."))


if __name__ == "__main__":
    unittest.main()
