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

    # the causes of the first reading
    def test_a_pronoun_is_not_a_determiner(self):
        for text in ("Pela boca de todos corre que a ponte vai fechar.", "O folheto pede o esforço de todos rumo à limpeza da praia.", "A guarda não separa os vendedores e os agride quando recolhem as barracas.",
                     "A seca tem assustado os criadores e os levado a vender o gado.", "Eu mesma os preparo na cozinha da escola.", "Nesse método, as due dates também são períodos."):
            self.assertNotIn("plural_agreement", _types(text), text)
        for text in ("Em todos os meio de transporte há fila.", "Fique com as conta arrumadas.", "Vi as casa pintadinhas."):
            self.assertIn("plural_agreement", _types(text), text)

    def test_words_that_only_look_wrong(self):
        for text in ("As pancadas ao calhas assustaram a rua.", "Os vários media do Porto falaram da greve.", "Isso facilitou para mim aprender a nadar.", "Foi preciso a ajuda da vizinha.",
                     "O nome vem do original tamil e chegou pelo francês.", "Era a arte de viver na polis; depois mudou."):
            self.assertEqual(_types(text), [], text)

    def test_what_lacks_an_n_is_not_a_plural(self):
        found = [d for d in diagnose("As crianças que estavam dormido no barco acordaram.")["diagnostics"] if d["type"] == "participle_number"]
        self.assertEqual([d["fix"] for d in found], ["dormindo"])

    def test_the_legend_of_a_formula_is_not_repeated(self):
        key = "P é a produção real do forno de cerâmica ;"
        self.assertNotIn("repeated_sentence", _types(f"E é a eficiência do forno ;\n\n{key}\n\nC é a capacidade do forno .\n\n{key}\n\nN é a capacidade nominal ."))

    def test_who_writes_telling_the_own_story_is_not_quoted(self):
        own = "Até o fim da escola eu escrevia cartas para mim mesma e tinha um caderno azul. Me aproximava das palavras devagar e ficava ali até a noite."
        self.assertIn("pronoun_place", _types(f"{ARTICLE}\n\n{own}\n\n{ARTICLE}"))
        self.assertNotIn("pronoun_place", _types(f"{ARTICLE}\n\nA oleira contou:\n\n{own}\n\n{ARTICLE}"))


if __name__ == "__main__":
    unittest.main()
