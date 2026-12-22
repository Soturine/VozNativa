"""v0.16 G5: two planner reasons the v0.15 F3 reading found wrong every time.

* ``orality_in_formal``: "TB" (tuberculose) read as the "tb" of chat, 10 of 10 proposals unjustified. A chat
  abbreviation written all in capitals is an acronym.
* ``anglicism_out_of_domain``: "log" inside a formula and a word of an English exam name, 3 of 3. A term before a
  parenthesis or after an operator is a function; a capitalised term inside a run of capitalised words is part of a
  name.

Sentences invented, in other domains. Defect tests fail on 0.15.0rc1; controls pass on both.
"""
import unittest

from voznativa.ptbr import findings


def ids(text, fid, genre="academic", register="academic"):
    return [f["text"] for f in findings(text, genre=genre, register=register) if f["id"] == fid]


class AcronymIsNotChat(unittest.TestCase):
    def test_defect_capital_acronym(self):
        text = "Os casos de TB caíram na região serrana, e o controle da TB passou às equipes de saúde da família."
        self.assertEqual(ids(text, "orality_in_formal"), [])

    def test_control_chat_abbreviation_in_lower_case(self):
        text = "Os casos caíram na região serrana, e tb as visitas às famílias ficaram mais curtas."
        self.assertEqual(ids(text, "orality_in_formal"), ["tb"])


class TermInFormulaOrName(unittest.TestCase):
    def test_defect_log_in_a_formula(self):
        for text in ("A dose foi ajustada por log(peso) em cada grupo de bezerros.",
                     "Para cada lote ajustou-se y = log x antes da comparação."):
            self.assertEqual(ids(text, "anglicism_out_of_domain"), [], text)

    def test_defect_word_of_an_english_name(self):
        text = "O exame Interferon-Gamma Release Assay confirmou a infecção latente nos bovinos."
        self.assertEqual(ids(text, "anglicism_out_of_domain"), [])

    def test_control_log_as_a_word(self):
        text = "O técnico abriu o log do servidor para ver a falha."
        self.assertEqual(ids(text, "anglicism_out_of_domain"), ["log"])


if __name__ == "__main__":
    unittest.main()
