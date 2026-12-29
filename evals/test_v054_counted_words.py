"""v0.54: in a requested cut, a "não", a "deve" or a "pode" counted once more or once less is not always a claim that changed.

Invented sentences, one group per cause seen in delivered texts. Each group also has the real error that must go on failing."""
import unittest

from voznativa.compare import compare

BRIDGE = ("A prefeitura de Lagoa Verde reabriu ontem a ponte da rua do Moinho para carros e ônibus. "
          "A engenheira Lia Prado, da equipe da obra, disse ontem que a reforma da ponte \"não atrasou\" por falta de cimento. "
          "A nova passarela de madeira, com dois metros de largura, \"deve\" ficar pronta em agosto, segundo a equipe da prefeitura. "
          "O bairro tem dez escolas e uma feira de peixe aos sábados, que atrai moradores das cidades vizinhas.")
OPENS = "A prefeitura de Lagoa Verde reabriu ontem a ponte da rua do Moinho para carros e ônibus. "


def failures(source: str, short: str) -> set[str]:
    return {i["code"] for i in compare(source, short, omission_allowed=True)["issues"] if i["severity"] == "critical"}


class SaidInAQuotation(unittest.TestCase):
    def test_what_the_source_quotes_may_be_told_without_the_marks(self):
        for short in (OPENS + "A engenheira Lia Prado disse ontem que a reforma da ponte não atrasou por falta de cimento.",
                      OPENS + "A nova passarela de madeira, com dois metros de largura, deve ficar pronta em agosto."):
            with self.subTest(short):
                self.assertEqual(failures(BRIDGE, short), set())

    def test_a_denial_put_on_something_else(self):
        self.assertNotEqual(failures(BRIDGE, "A prefeitura de Lagoa Verde não reabriu ontem a ponte da rua do Moinho para carros e ônibus."), set())

    def test_a_forecast_put_on_something_else_is_for_whoever_reads(self):  # v0.80: up to v0.79, a failure
        report = compare(BRIDGE, "A prefeitura de Lagoa Verde deve reabrir a ponte da rua do Moinho para carros e ônibus.", omission_allowed=True)
        self.assertEqual([c["word"] for i in report["issues"] if i.get("rewording") == "reader_decides" for c in i["counted"] if c["side"] == "candidate"], ["deve"])


class AboutTheTextItself(unittest.TestCase):
    def test_the_summary_says_what_the_text_does_not(self):
        for short in ("A prefeitura de Lagoa Verde reabriu ontem a ponte da rua do Moinho para carros e ônibus, e o texto não informa o preço.",
                      "A prefeitura de Lagoa Verde reabriu ontem a ponte da rua do Moinho para carros e ônibus; a notícia não diz o preço nem o prazo.",
                      "A prefeitura de Lagoa Verde reabriu ontem a ponte da rua do Moinho para carros e ônibus, mas o preço não aparece na notícia."):
            with self.subTest(short):
                self.assertEqual(failures(BRIDGE, short), set())

    def test_a_denial_in_the_same_sentence_goes_on_failing(self):
        for short in ("A prefeitura de Lagoa Verde não reabriu ontem a ponte da rua do Moinho para carros e ônibus, e o texto não informa o preço.",
                      "O texto não informa o preço, e a prefeitura de Lagoa Verde não reabriu ontem a ponte da rua do Moinho para carros e ônibus."):
            with self.subTest(short):
                self.assertNotEqual(failures(BRIDGE, short), set())

    def test_a_source_that_speaks_of_a_text_of_its_own(self):
        source = ("Os ministros discutiram ontem em Lagoa Verde o rascunho do acordo da pesca. O texto do acordo menciona o fim das redes de arrasto em cinco anos. "
                  "A votação ficou para sexta-feira, depois da reunião com os pescadores.")
        self.assertNotEqual(failures(source, "Os ministros discutiram o rascunho do acordo da pesca. O texto do acordo não menciona o fim das redes de arrasto em cinco anos."), set())


class DeniesNothing(unittest.TestCase):
    SNOW = ("A neve não só chegou mais cedo a Serra Alta, como cobriu a estrada inteira ontem de manhã. Mais do que nunca os motoristas levam correntes para os pneus. "
            "A prefeitura não liberou a descida para caminhões de carga, e a polícia fechou o posto da serra.")

    def test_emphasis_left_out(self):
        for short in ("A neve chegou mais cedo a Serra Alta e cobriu a estrada inteira ontem de manhã. A prefeitura não liberou a descida para caminhões de carga.",
                      "Os motoristas levam correntes para os pneus. A prefeitura não liberou a descida para caminhões de carga."):
            with self.subTest(short):
                self.assertEqual(failures(self.SNOW, short), set())

    def test_the_denial_beside_it(self):
        self.assertNotEqual(failures(self.SNOW, "A neve chegou mais cedo a Serra Alta e cobriu a estrada inteira ontem de manhã. A prefeitura liberou a descida para caminhões de carga."), set())

    def test_the_emphasis_that_became_a_denial_is_for_whoever_reads(self):  # v0.83: up to v0.82, a failure
        short = "A neve não chegou mais cedo a Serra Alta, mas cobriu a estrada inteira ontem de manhã. A prefeitura não liberou a descida para caminhões de carga."
        self.assertIn("reader_decides", [i.get("rewording") for i in compare(self.SNOW, short, omission_allowed=True)["issues"]])


class WithoutARequestedCut(unittest.TestCase):
    def test_nothing_changes(self):
        short = "A prefeitura de Lagoa Verde reabriu ontem a ponte da rua do Moinho para carros e ônibus, e o texto não informa o preço."
        self.assertIn("negation_changed", [i["code"] for i in compare(BRIDGE, short)["issues"] if i["severity"] == "critical"])


if __name__ == "__main__":
    unittest.main()
