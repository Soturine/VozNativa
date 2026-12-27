"""v0.58: a period after an initial closes no sentence, and "the same words traded sides" speaks only of the words beside the pivot.

Every sentence here is invented. The kinds of initial are the ones seen in science articles and encyclopedia pages.
"""
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose
from voznativa.text import sentences


def cut(text: str) -> list[str]:
    return [s.text for s in sentences(text)]


def codes(source: str, text: str, **options) -> list[str]:
    return [i["code"] for i in compare(source, text, **options)["issues"]]


class WholeSentences(unittest.TestCase):
    def test_defect_an_initial_or_an_abbreviation_closed_the_sentence(self):
        for text in ("O caldo tinha E. coli e S. aureus em partes iguais.", "A muda de H. annuus secou no verão.", "D. João mandou erguer o moinho.",
                     "Foi o rei D. Afonso quem doou a mata.", "Saiu no Estado de S. Paulo de ontem.", "O desenho é de J. F. Moura e filhos.",
                     "Segundo M. da Costa, o moinho parou.", "Moura et al. (2016) mediram o vento.", "O moinho (c. 1775) ainda gira.",
                     "O oleiro (m. 1846) deixou três fornos.", "A Moinhos do Sul S.A. foi vendida em maio.", "Richard S. Moura comprou o moinho."):
            self.assertEqual([text], cut(text))

    def test_a_label_or_the_end_of_a_period_still_closes_it(self):
        for first, second in (("Falta vitamina C.", "A dose subiu."), ("Ele mora no bloco B.", "Depois vem o pátio."), ("A turma é a do 9º B.", "Marina chegou."),
                              ("O time subiu para a Divisão I.", "No ano seguinte caiu."), ("Morreu em 44 a.C.", "Depois veio a guerra."),
                              ("Reinava D. Pedro II.", "A corte ficou."), ("Mora nos E.U.A.", "O filho ficou."), ("Falta vitamina D.", "Marina sabe disso."),
                              ("O moinho é antigo.", "O vento, não."), ("A ponte é do tempo de Jaime I.", "Relatórios citam a obra."),
                              ("A lista está no Apêndice L.", "Página 9 em diante."), ("Quem viu foi Moura et al.", "Os outros não viram.")):
            self.assertEqual([first, second], cut(f"{first} {second}"))

    def test_the_place_of_each_sentence_is_kept(self):
        text = "D. João veio. A mata de E. grandis cresceu.\n\n- A. flavus é um fungo."
        for s in sentences(text):
            self.assertEqual(s.text, text[s.start:s.end])

    def test_a_repeated_passage_is_shown_from_its_beginning(self):
        text = "As placas tinham colônias de E. coli e de S. aureus em todos os poços. Fez frio. As placas tinham colônias de E. coli e de S. aureus em todos os poços."
        shown = [d["text"] for d in diagnose(text)["diagnostics"] if d["type"] == "repeated_sentence"]
        self.assertEqual(1, len(shown))
        self.assertTrue(shown[0].startswith("As placas"), shown)


class TradedSides(unittest.TestCase):
    CODE = "role_or_order_swapped"

    def test_an_exchange_beside_the_pivot_is_still_seen(self):
        for source, text in (("O cliente processou a empresa em março.", "A empresa processou o cliente em março."),
                             ("Faça o teste antes da publicação do aviso.", "Faça a publicação antes do teste do aviso."),
                             ("Vale lembrar que o oleiro contratou o ferreiro na feira de maio.", "O ferreiro contratou o oleiro na feira de maio.")):
            self.assertIn(self.CODE, codes(source, text), text)

    def test_defect_a_summary_that_moves_a_word_is_no_exchange(self):
        for source, text in (
                ("No sábado, o balão que ele guiava caiu perto da represa, na região da serra do município.",
                 "O balão caiu na região da serra no sábado, perto da represa, e ninguém do município se feriu."),
                ("Milhares de pessoas marcharam na capital no domingo pela reforma da ponte antiga.",
                 "No domingo, milhares marcharam pela reforma da ponte antiga na capital."),
                ('"O forno está velho e gasta muita lenha", opinou o oleiro Bento Moura.', "O oleiro Bento Moura opinou que o forno está velho e gasta muita lenha.")):
            self.assertNotIn(self.CODE, codes(source, text, omission_allowed=True), text)


if __name__ == "__main__":
    unittest.main()
