"""v0.61: a number of the source in the place of another. People, places and sentences are invented."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

SOURCE = ("Um rapaz de 21 anos foi ferido em Vila Serena na noite de sábado, quando voltava da feira com 2 amigos. A prefeitura gastou R$ 48 mil na reforma da praça. A ponte de madeira custou R$ 95 mil. "
          "Na pesquisa, 34% dos moradores querem mais ônibus e 9% preferem ciclovias novas. O time da cidade venceu o rival por três a um no domingo.")


def traded(text: str, source: str = SOURCE, cut: bool = True) -> list[tuple[str, str]]:
    return [(i["number"], i["other"]) for i in compare(source, text, omission_allowed=cut)["issues"] if i["code"] == "number_traded"]


class Numbers(unittest.TestCase):
    def test_defect_the_number_of_something_else(self):
        self.assertEqual([("2", "21")], traded("Um rapaz de 2 anos foi ferido em Vila Serena na noite de sábado."))

    def test_defect_the_price_of_the_other(self):
        self.assertEqual([("R$ 95", "R$ 48")], traded("A prefeitura gastou R$ 95 mil na reforma da praça."))

    def test_defect_a_score_the_source_does_not_have(self):
        self.assertEqual([("3 a 2", "três a um")], traded("O time da cidade venceu o rival por 3 a 2 no domingo."))

    def test_it_is_a_question_and_not_a_failure(self):
        report = compare(SOURCE, "Um rapaz de 2 anos foi ferido em Vila Serena na noite de sábado.", omission_allowed=True)
        self.assertEqual({"major"}, {i["severity"] for i in report["issues"] if i["code"] == "number_traded"})
        self.assertIn('o original tem "21" junto dessas palavras, e aqui está "2"', page(report, True))

    def test_the_right_numbers_raise_nothing(self):
        for text in ("Um rapaz de 21 anos, com 2 amigos, foi ferido em Vila Serena.", "A praça custou R$ 48 mil e a ponte, R$ 95 mil.",
                     "A ponte de madeira custou R$ 95 mil à prefeitura.", "Mais ônibus é o pedido de 34%; ciclovias novas, de 9%.",
                     "O time da cidade venceu por 3 a 1 no domingo.", "O time venceu o rival por 3x1."):
            with self.subTest(text):
                self.assertEqual([], traded(text))

    def test_a_range_a_round_value_and_a_list_number(self):
        source = SOURCE + " A obra dura de 10 a 14 meses e já custou R$ 7,25 milhões aos cofres da cidade."
        for text in ("1. A obra dura de 10 a 14 meses.\n2. Já custou R$ 7,25 milhões aos cofres da cidade.", "A obra dura de 10 a 14 meses."):
            with self.subTest(text):
                self.assertEqual([], traded(text, source))

    def test_the_same_text_and_a_text_without_numbers(self):
        self.assertEqual([], traded(SOURCE.replace("ferido", "machucado"), cut=False))
        self.assertEqual([], traded("O mercado abriu ontem.", "O mercado novo abriu."))


if __name__ == "__main__":
    unittest.main()
