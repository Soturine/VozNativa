"""v0.67: a word without its accent and the common misspellings. Every sentence here is invented."""
import unittest

from voznativa import oldspelling, spelling
from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread

TYPES = {"missing_accent", "misspelling"}
FOUND = {                                                                # sentence: [(what is wrong, the form offered)]
    "A policia fechou a rua ontem.": [("policia", "polícia")],
    "Voce viu o meu chapéu?": [("Voce", "Você")],
    "Nao sei se eles tambem querem ir.": [("Nao", "Não"), ("tambem", "também")],
    "O onibus parou perto da estacao.": [("onibus", "ônibus"), ("estacao", "estação")],
    "A noticia saiu no jornal da manhã.": [("noticia", "notícia")],
    "Foi uma excessão à regra.": [("excessão", "exceção")],
    "Ele soube atravez do vizinho.": [("atravez", "através")],
    "O impecilho era o preço da tijela.": [("impecilho", "empecilho"), ("tijela", "tigela")],
    "Na minha opnião, o bolo ficou exelente.": [("opnião", "opinião"), ("exelente", "excelente")],
}
RIGHT = (
    "Ele publica um livro por ano.", "A editora copia o modelo e influencia o mercado.", "Quem duvida do padeiro?", "Eu pratico remo aos domingos.",
    "O pais da menina chegaram.", "A secretaria abre às nove.", "Eu analise? Nunca.", "Ele falara com o dono antes de sair.",
    "A Vitoria chegou com a Historia debaixo do braço.", "Coletamos folhas de C. sanguinea na serra.", "Escreva `voce` no campo do nome.",
    "O endereço é exemplo.com/noticia e o arquivo é historia.txt.", "Use a etiqueta #musica na foto.",
    "We saw the videos of the area and the radio was on.", "Los niños de la provincia y la musica del pueblo.",
    "O médico receitou corticoides, e os amigos proveem o resto.", "Foi um voo heroico, que ideia!", "Ele gastou os trocos em despesas loucas.",
    "A pharmacia do theatro tem uma historia antiga.", "Eu te amo, e tu sabes.", "A estreia rendeu elogios à atriz.", "O filho húmido de suor pediu água.",
)


def found(text, context=None):
    return [(d["text"], d.get("fix")) for d in diagnose(text, context)["diagnostics"] if d["type"] in TYPES]


class Spelling(unittest.TestCase):
    def test_defect_each_slip_is_seen_with_its_form(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                self.assertEqual(expected, found(text))

    def test_right_words_names_code_and_other_languages_are_left_alone(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([], found(text))

    def test_all_are_suggestions_and_nothing_changes_alone(self):
        for text in FOUND:
            with self.subTest(text):
                report = diagnose(text)
                self.assertEqual({"suggest"}, {d["action"] for d in report["diagnostics"] if d["type"] in TYPES})
                self.assertEqual(text, proofread(text, report, "PROOFREAD")["text"])

    def test_the_form_offered_is_accepted_by_compare(self):
        for text, slips in FOUND.items():
            with self.subTest(text):
                right = text
                for wrong, fix in slips:
                    right = right.replace(wrong, fix)
                self.assertNotEqual("fail", compare(text, right)["status"])

    def test_of_two_accents_the_brazilian_one_is_offered(self):
        self.assertEqual([("economico", "econômico"), ("genero", "gênero")], found("O plano economico e o genero do conto mudaram."))


class WordList(unittest.TestCase):
    def test_no_wrong_form_is_a_word_of_today(self):
        self.assertEqual([], [w for w in spelling._MISSPELT if oldspelling.is_current(w)])

    def test_no_form_is_both_wrong_and_right(self):
        self.assertEqual(set(), set(spelling._MISSPELT) & set(spelling._MISSPELT.values()))


if __name__ == "__main__":
    unittest.main()
