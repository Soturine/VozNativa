"""v0.39 C3: a value that gives its place to another one of its kind is asked about; the same value written another way is not."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.compare import compare


def _codes(a, b):
    r = compare(a, b)
    return r["status"], {i["code"] for i in r["issues"] if i["severity"] in ("major", "critical")}


class Swapped(unittest.TestCase):
    SWAPS = [("O plano custa R$ 30 por mês.", "O plano custa R$ 30 por ano."),
             ("O plano custa R$ 30/mês.", "O plano custa R$ 30/dia."),
             ("Os juros são de 2% ao mês.", "Os juros são de 2% ao ano."),
             ("O trem anda a 80 km/h.", "O trem anda a 80 m/s."),
             ("Dê 5 mg/kg ao gato.", "Dê 5 mg/dia ao gato."),
             ("O galpão tem 50 m².", "O galpão tem 50 km²."),
             ("O sítio tem 12 hectares.", "O sítio tem 12 alqueires."),
             ("Em agosto, a padaria fecha.", "Em maio, a padaria fecha."),
             ("No inverno, a padaria fecha.", "No verão, a padaria fecha."),
             ("A feira abre de manhã.", "A feira abre de noite."),
             ("O primeiro forno chegou.", "O segundo forno chegou."),
             ("A padaria fica no norte da ilha.", "A padaria fica no sul da ilha."),
             ("O forno fica à direita da porta.", "O forno fica à esquerda da porta."),
             ("A temperatura máxima é essa.", "A temperatura mínima é essa."),
             ("Nesse caso, pode-se assar o pão antes.", "Nesse caso, deve-se assar o pão antes."),
             ("Ele deixou a padaria para o filho.", "Ele deixou a padaria para o sobrinho.")]
    SAME = [("O plano custa R$ 30 por mês.", "O plano custa R$ 30/mês."),
            ("O plano custa R$ 30 por mês.", "O plano custa R$ 30 mensais."),
            ("São 40 horas semanais.", "São 40 horas por semana."),
            ("Os juros são de 2% ao mês.", "Os juros são de 2% por mês."),
            ("O trem anda a 80 km/h.", "O trem anda a 80 quilômetros por hora."),
            ("O galpão tem 50 m².", "O galpão tem 50 metros quadrados."),
            ("A carga é de 5 toneladas.", "A carga é de 5 t."),
            ("A tomada é de 220 volts.", "A tomada é de 220 V.")]

    def test_a_swap_is_never_silent(self):
        for a, b in self.SWAPS:
            for x, y in ((a, b), (b, a)):
                with self.subTest(x=x, y=y):
                    self.assertIn(_codes(x, y)[0], ("review_required", "fail"))

    def test_another_spelling_of_the_same_value_is_clean(self):
        for a, b in self.SAME:
            for x, y in ((a, b), (b, a)):
                with self.subTest(x=x, y=y):
                    self.assertEqual(_codes(x, y), ("no_deterministic_issues", set()))

    def test_only_a_swap_counts(self):
        a = "Em agosto, a padaria do primeiro andar fecha. O dono viaja para o norte."
        for b in ("A padaria do primeiro andar fecha em agosto. O dono viaja para o norte.",
                  "O dono viaja para o norte. Em agosto, a padaria do primeiro andar fecha."):
            self.assertNotIn("closed_value_changed", _codes(a, b)[1])

    def test_a_word_that_is_also_something_else(self):
        for a, b in (("Os clientes têm direito a troca, segundo o gerente.", "Segundo o gerente, os clientes têm direito a troca."),
                     ("O gerente sul-coreano verá a loja, e os clientes verão a vitrine.",
                      "Os clientes verão a vitrine, e o gerente sul-coreano verá a loja.")):
            self.assertNotIn("closed_value_changed", _codes(a, b)[1])

    def test_a_day_of_the_month_is_not_a_rate(self):
        self.assertNotIn("qualifier_dropped", _codes("O prazo vai do dia 2 ao dia 5 de maio.", "O prazo vai de 2 a 5 de maio.")[1])

    def test_a_month_inside_a_date_is_compared_as_a_date(self):
        self.assertNotIn("closed_value_changed", _codes("Abriu em 5 de maio de 2024.", "Abriu em 5 de junho de 2024.")[1])

    def test_a_date_cut_by_the_line_does_not_break_the_comparison(self):
        """The replay of a literary set found it: the month is in the sentence, and in the whole text it is part of a date."""
        from voznativa.compare import _closed_value_issues
        whole = "Lecionou na vila até dezembro de\n 1860.\n\nDepois mudou."
        other = whole.replace("dezembro", "maio")
        self.assertEqual(_closed_value_issues("Lecionou na vila até dezembro de", "Lecionou na vila até maio de", whole, other), [])
        self.assertEqual(compare(whole, other)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
