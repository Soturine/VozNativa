"""v0.62: a person that stands where the source has another. People, places and sentences are invented."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

SOURCE = ("O prefeito de Vila Serena, Rui Prado, inaugurou o mercado novo na segunda-feira. A arquiteta Ana Couto desenhou o telhado de bambu e escolheu a cor das paredes. "
          "Segundo a médica Lia Torres, a feira antiga não tinha água limpa. O comerciante Davi Moura perdeu a banca de peixe no incêndio de maio. "
          "Prado prometeu abrir outra feira em dezembro.")


def traded(text: str, source: str = SOURCE, cut: bool = True) -> list[tuple[str, str, str]]:
    return [(i["how"], i["name"], i["other"]) for i in compare(source, text, omission_allowed=cut)["issues"] if i["code"] == "name_traded"]


class Names(unittest.TestCase):
    def test_defect_the_office_of_another(self):
        self.assertEqual([("office", "Davi Moura", "Rui Prado")], traded("O prefeito de Vila Serena, Davi Moura, inaugurou o mercado novo na segunda-feira."))
        self.assertEqual([("office", "Ana Couto", "Lia Torres")], traded("Segundo a médica Ana Couto, a feira antiga não tinha água limpa."))

    def test_defect_what_another_did(self):
        self.assertEqual([("around", "Davi Moura", "Ana Couto")], traded("Davi Moura desenhou o telhado de bambu e escolheu a cor das paredes do mercado."))

    def test_defect_two_of_the_same_surname(self):
        source = "Rui Prado abriu a padaria da praça em 1990. O neto dele, Davi Prado, vendeu o forno antigo ao museu da cidade no ano passado."
        self.assertEqual([("around", "Davi Prado", "Rui Prado")], traded("Davi Prado abriu a padaria da praça em 1990.", source))
        self.assertEqual([], traded("Prado abriu a padaria da praça em 1990.", source))

    def test_defect_the_same_office_of_two_places(self):
        source = "Ontem, a presença da diretora da Escola Norte, Ana Couto, animou os alunos. Para o diretor japonês, Rui Prado, a festa durou pouco."
        self.assertEqual([("office", "Rui Prado", "Ana Couto")], traded("A diretora da Escola Norte, Rui Prado, animou os alunos com a presença ontem.", source))
        self.assertEqual([], traded("O diretor japonês, Rui Prado, achou que a festa durou pouco.", source))

    def test_the_helper_of_somebody_is_not_somebody(self):
        source = "O assessor do prefeito, Davi Moura, abriu a porta do mercado. O prefeito Rui Prado chegou mais tarde, de ônibus."
        self.assertEqual([], traded("O assessor do prefeito, Davi Moura, abriu a porta do mercado.", source))

    def test_it_is_a_question_and_not_a_failure(self):
        report = compare(SOURCE, "O prefeito de Vila Serena, Davi Moura, inaugurou o mercado novo na segunda-feira.", omission_allowed=True)
        self.assertEqual({"major"}, {i["severity"] for i in report["issues"] if i["code"] == "name_traded"})
        self.assertIn('no original, "prefeito de Vila Serena" não é Davi Moura, e sim Rui Prado', page(report, True))

    def test_the_right_names_raise_nothing(self):
        for text in ("Rui Prado, prefeito de Vila Serena, inaugurou o mercado novo na segunda-feira.",
                     "O prefeito Prado inaugurou o mercado novo e prometeu outra feira em dezembro.",
                     "Ana Couto desenhou o telhado de bambu e escolheu a cor das paredes. Davi Moura perdeu a banca de peixe no incêndio de maio.",
                     "Segundo Lia Torres, a feira antiga não tinha água limpa.",
                     "Na segunda-feira, em Vila Serena, o prefeito Rui Prado inaugurou o mercado novo."):
            with self.subTest(text):
                self.assertEqual([], traded(text))

    def test_the_same_one_said_another_way(self):
        source = "O Supremo negou o pedido do sindicato por oito votos a três. O ministro da Pesca do governo Rui Prado, Davi Moura, vai recorrer nesta semana."
        for text in ("O STF negou o pedido do sindicato por oito votos a três.", "O ministro da Pesca, Davi Moura, vai recorrer nesta semana."):
            with self.subTest(text):
                self.assertEqual([], traded(text, source))

    def test_the_same_text_and_a_text_without_names(self):
        self.assertEqual([], traded(SOURCE.replace("perdeu", "ficou sem"), cut=False))
        self.assertEqual([], traded("O mercado novo abriu.", "O mercado abriu ontem."))


if __name__ == "__main__":
    unittest.main()
