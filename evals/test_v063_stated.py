"""v0.63: a value the source has, written in another form, does not fail the text. People, places and sentences are invented."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

SOURCE = ("A feira de Vila Serena abriu em 8 outubro de 2008, com 1 175 expositores inscritos na prefeitura. A cooperativa vendeu mais em setembro/2024 do que no ano anterior. "
          "A taxa de abandono escolar é de 23,3/100.000 no município. Rui Prado, 49, coordena a cooperativa de pescadores. O fundo da cidade tem 31.199 cotistas ativos. "
          "O Projeto de Lei 370/21 trata da pesca no rio. A reunião da prefeitura começou às 8:30h de terça. Em agosto choveu demais no vale. O levantamento da chuva é de 2021. "
          "As usinas do rio ficam em Vila Serena e em Porto Claro. A obra da ponte durou 14 horas no domingo.")


def added(text: str, source: str = SOURCE, cut: bool = True) -> list[tuple[str, str]]:
    return [(i["text"], i["severity"]) for i in compare(source, text, omission_allowed=cut)["issues"] if i["code"] == "span_added" and i["severity"] != "info"]


class Stated(unittest.TestCase):
    def test_defect_the_same_value_in_another_form(self):
        for text in ("A feira de Vila Serena abriu em 8 de outubro de 2008.", "A feira de Vila Serena teve 1.175 expositores inscritos na prefeitura.",
                     "A cooperativa vendeu mais em setembro de 2024 do que no ano anterior.", "A taxa de abandono escolar é de 23,3 por 100 mil no município.",
                     "O PL 370/21 trata da pesca no rio.", "A reunião da prefeitura começou às 8h30 de terça."):
            with self.subTest(text):
                self.assertEqual([], added(text))
                self.assertNotEqual("fail", compare(SOURCE, text, omission_allowed=True)["status"])

    def test_parts_put_together_are_a_question(self):
        for text, value in (("Choveu demais no vale em agosto de 2021.", "agosto de 2021"), ("Rui Prado, de 49 anos, coordena a cooperativa de pescadores.", "49 anos"),
                            ("O fundo da cidade tem 31 mil cotistas ativos.", "31 mil"), ("Nas duas cidades há usinas do rio.", "duas")):
            with self.subTest(text):
                self.assertEqual([(value, "major")], added(text))
                self.assertNotEqual("fail", compare(SOURCE, text, omission_allowed=True)["status"])

    def test_the_page_says_what_to_look_at(self):
        report = compare(SOURCE, "Rui Prado, de 49 anos, coordena a cooperativa de pescadores.", omission_allowed=True)
        self.assertIn('o original não traz este valor escrito assim, só as partes dele ou um número próximo; veja se está certo: "49 anos"', page(report, True))

    def test_a_wrong_value_still_fails(self):
        for text in ("A feira de Vila Serena abriu em 9 de outubro de 2008.", "A feira de Vila Serena abriu em 8 de novembro de 2008.", "A feira de Vila Serena abriu em 8 de outubro de 2009.",
                     "A feira de Vila Serena teve 1.275 expositores inscritos.", "A obra da ponte durou 14 dias.", "Rui Prado, de 59 anos, coordena a cooperativa.",
                     "O fundo da cidade tem 33 mil cotistas ativos.", "O PL 371/21 trata da pesca no rio.", "Três usinas do rio ficam em Vila Serena.", "A reunião da prefeitura começou às 9h30."):
            with self.subTest(text):
                self.assertEqual("fail", compare(SOURCE, text, omission_allowed=True)["status"])

    def test_words_that_only_look_like_a_value(self):
        source = "A escola criou um jornal novo. Os alunos esperam vê-lo impresso. A chuva é a pior desde 1950, segundo a prefeitura. O caso de covid foi confirmado."
        for text in ("A escola criou um jornal do zero.", "Os alunos esperam um dia vê-lo impresso.", "A chuva é a pior desde 1950 segundo a prefeitura.", "O caso de covid-19 foi confirmado."):
            with self.subTest(text):
                self.assertEqual([], added(text, source))

    def test_a_date_in_a_foreign_passage(self):
        source = "O jornal escreveu: “The bridge was closed on June 6th, 2011, after the flood in the valley, and 40 families left for 3 months”. A ponte reabriu depois."
        self.assertNotEqual("fail", compare(source, "A ponte fechou em 6 de junho de 2011, depois da enchente, e 40 famílias saíram por 3 meses.", omission_allowed=True)["status"])

    def test_an_edit_without_a_cut(self):
        self.assertEqual("fail", compare("A feira abriu em 8 outubro de 2008 no centro.", "A feira abriu em 8 de outubro de 2009 no centro.")["status"])
        self.assertNotEqual("fail", compare("A feira abriu em 8 outubro de 2008 no centro.", "A feira abriu em 8 de outubro de 2008 no centro.")["status"])


if __name__ == "__main__":
    unittest.main()
