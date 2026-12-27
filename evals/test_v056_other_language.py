"""v0.56: a source that quotes people in English or Spanish, told in Portuguese by the summary that was asked for.

Every text here is invented.
"""
import unittest

from voznativa import otherlanguage
from voznativa.compare import compare
from voznativa.plain import page

SOURCE = (
    "A cooperativa de barcos publicou ontem o relato de uma moradora da ilha, que acompanhou a troca do motor da balsa.\n\n"
    "“The old engine stopped on May 3, 2008, and over 1,500 people were waiting at the pier. No one was allowed to cross before the captain "
    "arrived, and the repair might have cost three thousand dollars.”\n\n"
    "A diretoria da cooperativa informou que a balsa voltou a operar e que o relato vai para o arquivo da ilha, com as fotografias que a moradora tirou.")
SPANISH = (
    "O blog da feira traz o depoimento de um vendedor de mel, que montou a banca na praça principal da cidade durante a festa do padroeiro.\n\n"
    "“Eran las ocho de la mañana del 20 de octubre cuando llegamos, y no pudimos vender nada hasta el mediodía porque la plaza estaba cerrada.”\n\n"
    "A organização da feira disse que a praça foi liberada depois da vistoria e que o calendário do ano seguinte já está publicado.")


def failures(source, text):
    return [i for i in compare(source, text, omission_allowed=True)["issues"] if i["severity"] == "critical"]


class ToldInPortuguese(unittest.TestCase):
    def test_the_values_of_an_english_quotation_are_the_source_s(self):
        text = "Segundo uma moradora, o motor da balsa parou em 3 de maio de 2008, com mais de 1.500 pessoas à espera."
        self.assertEqual([], failures(SOURCE, text))
        told = [i for i in compare(SOURCE, text, omission_allowed=True)["issues"] if i.get("rewording") == "told_in_another_language"]
        self.assertEqual({"date", "number"}, {i["type"] for i in told})
        self.assertEqual({"major"}, {i["severity"] for i in told})

    def test_a_denial_and_a_doubt_of_the_quotation(self):
        self.assertEqual([], failures(SOURCE, "Uma moradora contou que ninguém podia cruzar antes de o capitão chegar e que não se sabia a hora da travessia."))

    def test_spanish(self):
        self.assertEqual([], failures(SPANISH, "O vendedor chegou às oito da manhã do dia 20 de outubro e não vendeu nada até o meio-dia, porque a praça estava fechada."))

    def test_defect_another_value_is_still_an_invention(self):
        for wrong in ("em 4 de maio de 2008, com mais de 1.500 pessoas", "em 3 de maio de 2009, com mais de 1.500 pessoas", "em 3 de maio de 2008, com mais de 1.600 pessoas"):
            with self.subTest(wrong):
                self.assertTrue(failures(SOURCE, f"Segundo uma moradora, o motor da balsa parou {wrong} à espera."))

    def test_defect_a_denial_put_on_what_the_source_says_in_portuguese(self):
        self.assertTrue(failures(SOURCE, "A diretoria da cooperativa informou que a balsa não voltou a operar e que o relato vai para o arquivo da ilha."))

    def test_without_a_requested_cut_nothing_changes(self):
        report = compare(SOURCE, SOURCE.replace("May 3, 2008", "3 de maio de 2008"))
        self.assertEqual("fail", report["status"])


ABROAD = ("O blog da vila reuniu relatos de quem viajou no verão passado, com fotografias e mapas feitos à mão pelos leitores.\n\n"
          "“We left Johannesburg on the 41st day and reached Turkmenistan after a month; the old man (82yrs) told us that the Supreme Court was closed since 5 o'clock and that Spain was too far.”\n\n"
          "A redação do blog pede que os próximos relatos cheguem até o fim do mês, com a autorização de quem aparece nas fotografias.")


class SecondAttempt(unittest.TestCase):
    """What the first conference showed, in sentences of our own."""

    def test_names_and_values_told_in_portuguese(self):
        for text in ("Um leitor saiu de Joanesburgo e chegou ao Turcomenistão depois de um mês.", "Um senhor de 82 anos disse que a Suprema Corte estava fechada desde as 5 horas.",
                     "Para um dos leitores, a Espanha ficava longe demais, no 41º dia da viagem."):
            with self.subTest(text):
                self.assertEqual([], failures(ABROAD, text))

    def test_defect_another_place_is_still_an_invention(self):
        for text in ("Um leitor saiu de Lisboa e chegou ao Turcomenistão depois de um mês.", "Para um dos leitores, a Hungria ficava longe demais.",
                     "Um senhor de 83 anos disse que a Suprema Corte estava fechada."):
            with self.subTest(text):
                self.assertTrue(failures(ABROAD, text))

    def test_names_that_look_alike_are_not_the_same(self):
        passage = "“We have never been to Australia and we do not know the people of the island.”"
        self.assertTrue(otherlanguage.names(passage, "Austrália"))
        self.assertFalse(otherlanguage.names(passage, "Áustria"))

    def test_an_english_date_outside_a_passage(self):
        source = SOURCE.split("\n\n")[2] + "\n\n— Correio da Ilha (@correiodailha) January 15, 2031"
        self.assertEqual([], failures(source, "Em 15 de janeiro de 2031, a diretoria informou que a balsa voltou a operar."))
        self.assertTrue(failures(source, "Em 16 de janeiro de 2031, a diretoria informou que a balsa voltou a operar."))

    def test_the_numbers_of_a_list_are_no_values(self):
        source = SPANISH.split("\n\n")[2] + " A prefeitura vai consertar a ponte da entrada antes do próximo inverno, segundo a mesma organização."
        listed = "Dois avisos:\n\n1. A praça foi liberada depois da vistoria.\n2. A ponte da entrada será consertada antes do inverno."
        self.assertEqual([], [i for i in failures(source, listed) if i["code"] == "span_added"])
        self.assertEqual(["1 mês"], [i["text"] for i in failures(source, listed.replace("antes do inverno", "em 1 mês")) if i["code"] == "span_added" and i["type"] != "number"])


class Passages(unittest.TestCase):
    def test_portuguese_is_not_another_language(self):
        for text in ("O texto cita o livro The Old Harbour, de 1931, e o filme La Barca, exibido na praça.", SOURCE.split("\n\n")[0], SPANISH.split("\n\n")[2],
                     "O relator pediu vista, e o plenário não votou o projeto, que volta à pauta na terça-feira.", "Conforme Prado et al. (2019), a dose não mudou."):
            with self.subTest(text[:40]):
                self.assertEqual((), otherlanguage.passages(text))

    def test_how_portuguese_writes_them(self):
        for theirs, ours in (("May 3, 2008", "3 de maio de 2008"), ("3rd of May 2008", "3 de maio de 2008"), ("March 1931", "março de 1931"), ("over 1,500 of the boats", "over 1.500 of the boats"),
                             ("at 8:30 p.m.", "at 20h30"), ("forty-six days", "quarenta e seis dias"), ("20 de octubre de 1931", "20 de outubro de 1931"), ("medio día", "meio-dia")):
            with self.subTest(theirs):
                self.assertEqual(ours, otherlanguage.in_portuguese(theirs).strip())


QUOTED = ("O síndico reclamou da obra no salão de festas do prédio, que começou sem aviso aos moradores.\n\n"
          "\"O regimento manda, no artigo 53, que a obra seja avisada no prazo de 24 horas, para que os moradores decidam\", disse o síndico.")


class SaidInsideAQuotation(unittest.TestCase):
    def test_an_abbreviation_names_the_same_article(self):
        text = "O síndico reclamou da obra no salão: o regimento (art. 53) manda avisar no prazo de 24 horas, para que os moradores decidam."
        report = compare(QUOTED, text, omission_allowed=True)
        self.assertEqual([], [i for i in report["issues"] if i["severity"] == "critical"])
        said = page(report, True)
        self.assertNotIn("está no texto e não no original", said)
        self.assertIn("dentro de uma citação", said)

    def test_defect_another_article(self):
        self.assertTrue(failures(QUOTED, "O síndico reclamou da obra no salão: o regimento (art. 54) manda avisar os moradores."))

    def test_the_page_says_that_the_value_was_translated(self):
        self.assertIn("em outra língua", page(compare(SOURCE, "O motor da balsa parou em 3 de maio de 2008, segundo uma moradora.", omission_allowed=True), True))


class ThePageAlwaysComes(unittest.TestCase):
    def test_a_denial_said_another_way(self):
        """`rewording` is a dict there, and the page stopped with a TypeError."""
        source = "Já sem controle e viajando sem luz, o barco saiu do canal, bateu no cais da ilha e se partiu em dois. A tripulação saiu ilesa e voltou para casa de ônibus."
        text = "O barco perdeu o controle, saiu do canal, bateu no cais da ilha e se partiu em dois."
        report = compare(source, text, omission_allowed=True)
        self.assertTrue(any(isinstance(i.get("rewording"), dict) for i in report["issues"]))
        self.assertIn("negação", page(report, True))


class WhatWasNotRead(unittest.TestCase):
    def test_the_page_says_that_a_passage_was_hardly_read(self):
        report = compare(SOURCE, "A cooperativa publicou o relato de uma moradora, que acompanhou a troca do motor da balsa.", omission_allowed=True)
        self.assertTrue(report["other_language"])
        self.assertIn("só lê datas, valores, nomes e negações", page(report, True))

    def test_not_said_of_a_text_in_portuguese(self):
        for report in (compare(QUOTED, "O síndico reclamou da obra no salão.", omission_allowed=True), compare(SOURCE, SOURCE.replace("ontem", "hoje"))):
            self.assertNotIn("other_language", report)


if __name__ == "__main__":
    unittest.main()
