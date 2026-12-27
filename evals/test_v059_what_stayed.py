"""v0.59: in a cut somebody asked for, `compare` asks about what stayed in the text. Every text here is invented."""
import unittest

from voznativa.compare import compare
from voznativa.plain import page

SOURCE = ("A cooperativa de Vila Serena reabriu o moinho nesta quarta-feira. A obra custou cerca de 40 mil reais e durou sete meses. "
          "O telhado, talvez o ponto mais frágil do prédio, foi trocado antes das chuvas. Segundo a presidente Lúcia Prado, o moinho pode atender até 90 famílias por semana. "
          "Todos os sócios ajudaram na pintura, porque o dinheiro tinha acabado. A visita guiada não será cobrada.")
SHORT = "A cooperativa de Vila Serena reabriu o moinho nesta quarta-feira. Segundo a presidente Lúcia Prado, o moinho pode atender até 90 famílias por semana."


def asked(text: str, source: str = SOURCE) -> list[str]:
    return [i.get("label") or i["code"] for i in compare(source, text, omission_allowed=True)["issues"] if i["severity"] in ("major", "critical")]


class WhatStayed(unittest.TestCase):
    def test_defect_a_word_that_left_with_its_sentence_is_no_question(self):
        self.assertEqual([], [a for a in asked(SHORT) if a.startswith(("quantifier", "modality", "condition", "causality")) or a == "length_ratio"])

    def test_the_word_gone_from_what_stayed_is_still_asked(self):
        self.assertIn("quantifier.upper_bound", asked(SHORT.replace("até 90", "90")))
        self.assertIn("modality.possibility", asked(SHORT.replace("pode atender", "atende")))

    def test_the_word_that_came_is_still_asked(self):
        self.assertIn("quantifier.restrictive", asked(SHORT.replace("pode atender", "só pode atender")))

    def test_a_denial_that_is_gone_is_always_asked(self):
        text = SHORT + " A visita guiada será cobrada."
        self.assertTrue(any("negation" in a or "polarity" in a for a in asked(text)), asked(text))

    def test_a_cut_nobody_asked_for_is_asked_as_before(self):
        codes = {i["code"] for i in compare(SOURCE, SHORT)["issues"] if i["severity"] in ("major", "critical")}
        self.assertIn("quantifier_changed", codes)

    def test_a_greeting_and_a_signature_are_no_claim(self):
        for around in ("Olá, pessoal,", "Prezados pais e responsáveis,", "Olá, [nome da chefe],", "Aviso para a turma", "Resumo do texto:", "Atenciosamente,\n[Seu nome]", "Fico à disposição para dúvidas."):
            with self.subTest(around):
                self.assertNotIn("possible_addition", asked(f"{around}\n\n{SHORT}"))

    def test_a_claim_in_the_place_of_the_greeting_is_asked(self):
        for claim in ("Olá, pessoal, o diretor saiu.", "Aviso aos moradores: a água acabou.", "Prezados, a padaria fechou."):
            with self.subTest(claim):
                self.assertIn("possible_addition", asked(f"{claim}\n\n{SHORT}"))

    def test_the_page_puts_what_was_left_out_in_one_line(self):
        shown = page(compare(SOURCE, SHORT, omission_allowed=True), True)
        self.assertEqual(1, sum(line.startswith("Frases e trechos do original que ficaram de fora") for line in shown.splitlines()))
        self.assertIn("O telhado", shown)
        self.assertNotIn("- frase do original que não aparece", shown)


if __name__ == "__main__":
    unittest.main()
