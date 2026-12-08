"""v0.11 audit of the gate's numbers (modules without direct tests: numerals, spans number keys).

Three defects, all found by reading the code and confirmed through ``compare``:

1. "2 milhões" was keyed as 2000: the number key's regex had no word boundary after the multiplier, and
   "mil" is a prefix of "milhões". "2 milhões" -> "2 mil" (a thousandfold change) passed with no issue,
   and "2 milhões" -> "dois milhões" (the same value) failed as critical. Present since the first ledger.
2. "e meio" / "e meia" after a number was dropped: "um milhão e meio" was 1.000.000, so cutting the half
   ("um milhão") passed and writing it in digits ("1,5 milhão") failed. Same for "duas horas e meia".
3. A Brazilian number with two thousands separators ("2.000.000") was read as a software version, so it
   never matched "2 milhões"."""
import unittest

from voznativa.compare import compare
from voznativa.spans import extract


def critical(original, candidate):
    return [i["type"] for i in compare(original, candidate)["issues"] if i.get("severity") == "critical"]


class Scale(unittest.TestCase):
    def test_millions_are_not_thousands(self):
        self.assertIn("number", critical("O programa atendeu 2 milhões de pessoas.",
                                         "O programa atendeu 2 mil pessoas."))
        self.assertIn("number", critical("A obra custou 4 milhões.", "A obra custou 4 mil."))

    def test_same_value_in_words_or_digits_is_not_a_change(self):
        for candidate in ("O programa atendeu dois milhões de pessoas.",
                          "O programa atendeu 2.000.000 de pessoas."):
            with self.subTest(candidate=candidate):
                self.assertEqual(critical("O programa atendeu 2 milhões de pessoas.", candidate), [])

    def test_controls_kept(self):
        self.assertEqual(critical("A empresa tem 3 bilhões em caixa.", "A empresa tem 3 bi em caixa."), [])
        self.assertIn("number", critical("A empresa tem 3 bilhões em caixa.", "A empresa tem 3 milhões em caixa."))
        self.assertIn("number", critical("Foram 2 mil inscritos.", "Foram 3 mil inscritos."))
        self.assertEqual(critical("Foram 2 mil inscritos.", "Foram dois mil inscritos."), [])


class Half(unittest.TestCase):
    def test_cutting_the_half_is_a_change(self):
        cases = [("O programa atendeu um milhão e meio de pessoas.", "O programa atendeu um milhão de pessoas."),
                 ("A reunião durou duas horas e meia.", "A reunião durou duas horas."),
                 ("O prêmio é de R$ 2 milhões e meio.", "O prêmio é de R$ 2 milhões."),
                 ("A viagem levou 2 horas e meia.", "A viagem levou 2 horas."),
                 ("Ele morou lá dois anos e meio.", "Ele morou lá dois anos."),
                 ("Comprei uma dúzia e meia de ovos.", "Comprei uma dúzia de ovos.")]
        for original, candidate in cases:
            with self.subTest(original=original):
                self.assertTrue(critical(original, candidate))

    def test_the_same_value_written_otherwise_is_not_a_change(self):
        cases = [("O programa atendeu um milhão e meio de pessoas.", "O programa atendeu 1,5 milhão de pessoas."),
                 ("A reunião durou duas horas e meia.", "A reunião durou 2,5 horas."),
                 ("O prêmio é de R$ 2 milhões e meio.", "O prêmio é de R$ 2,5 milhões."),
                 ("Comprei uma dúzia e meia de ovos.", "Comprei 18 ovos.")]
        for original, candidate in cases:
            with self.subTest(original=original):
                self.assertEqual(critical(original, candidate), [])

    def test_meio_that_is_not_a_half_is_left_alone(self):
        spans = extract("Investiu 3 milhões e meio ambiente ficou de fora.")
        self.assertEqual([s.key for s in spans if s.type == "number"], ["number:3000000"])
        self.assertEqual([s.key for s in extract("Parou no meio do caminho.") if s.type == "number"], [])

    def test_versions_stay_versions(self):
        for text in ("Atualize para a 1.2.3.", "Use a v2.000.000 do pacote.", "Python 3.12.1 saiu."):
            with self.subTest(text=text):
                self.assertIn("version", [s.type for s in extract(text)])


if __name__ == "__main__":
    unittest.main()
