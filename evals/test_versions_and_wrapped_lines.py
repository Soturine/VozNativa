"""A version number keeps its "à", and a line cut after a preposition is not the start of a sentence. Every sentence is invented."""
import unittest

from voznativa.diagnose import diagnose


def kinds(text):
    return [(d["type"], d["text"]) for d in diagnose(text)["diagnostics"]]


class VersionNumbers(unittest.TestCase):
    def test_defect_the_word_version_may_be_left_unsaid(self):
        for text in ("Os relatórios anteriores à 1.3.0 não abrem.", "A mudança vai da 1.2.0 à 2.0.1.", "Atualize até chegar à 2.10.0."):
            with self.subTest(text):
                self.assertEqual([], kinds(text))

    def test_control_dates_thousands_and_measures_are_still_told(self):
        for text in ("A loja fechou de 1.3.2024 à 5.3.2024.", "A loja fechou de 1.3.24 à 5.3.24.", "A conta chegou à 1.300.000 reais.",
                     "O forno foi aquecido à 200 graus.", "A taxa caiu à 8,33% no inverno."):
            with self.subTest(text):
                self.assertEqual([("crase", "à")], kinds(text))


class WrappedLines(unittest.TestCase):
    def test_defect_the_subject_is_on_the_line_above(self):
        for text in ("O crachá de\ntodas as pessoas precisa ser trocado.", "O preço de\ntodos os itens tem desconto.",
                     "O acordo com\ntodas as lojas precisa ser assinado."):
            with self.subTest(text):
                self.assertEqual([], kinds(text))

    def test_control_a_line_that_starts_a_sentence_is_still_read(self):
        for text, expected in {
            "A lista chegou.\ntodas as pessoas precisa sair.": [("verb_agreement", "precisa")],
            "Aviso\ntodas as pessoas precisa sair.": [("verb_agreement", "precisa")],
            "Lista:\ntodos os barcos tem limite.": [("plural_accent", "tem")],
            "Todas as pessoas precisa sair.": [("verb_agreement", "precisa")],
        }.items():
            with self.subTest(text):
                self.assertEqual(expected, kinds(text))


if __name__ == "__main__":
    unittest.main()
