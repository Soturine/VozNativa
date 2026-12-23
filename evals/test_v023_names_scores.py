"""v0.23: a scientific name is not a doubled word (T3), numbers glued by "x" are protected (T4), and the clitic after
a divine name (T5). Synthetic sentences; no corpus text."""
from __future__ import annotations

import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread


def found(text: str, kind: str) -> list[tuple[str, str]]:
    return [(d["text"], d["action"]) for d in diagnose(text)["diagnostics"] if d["type"] == kind]


def status(before: str, after: str) -> str:
    return compare(before, after)["status"]


class RepeatedName(unittest.TestCase):
    def test_a_name_in_a_bracket_inside_the_sentence_is_not_signalled(self):
        for text in ("As aves do estudo (Coturnix coturnix) foram pesadas.",
                     "O frango (Gallus gallus domesticus) foi pesado.",
                     "As tartarugas [Caretta caretta] voltaram à praia.",
                     "As aves do estudo ( Coturnix coturnix ) foram pesadas."):
            self.assertEqual(found(text, "repeated_word"), [], text)

    def test_at_the_start_of_a_sentence_a_content_word_is_only_a_suggestion(self):
        for text in ("Gallus gallus foi a espécie estudada.", "A praia é vigiada. Caretta caretta desova ali."):
            self.assertEqual([a for _, a in found(text, "repeated_word")], ["suggest"], text)
            self.assertEqual(proofread(text, diagnose(text), "PROOFREAD")["text"], text)

    def test_a_doubled_function_word_is_still_fixed(self):
        for text, fixed in (("Mas mas o barco saiu cedo.", "Mas o barco saiu cedo."),
                            ("Para para o time, foi pouco.", "Para o time, foi pouco."),
                            ("(Mas mas o barco saiu cedo.)", "(Mas o barco saiu cedo.)"),
                            ("O barco saiu do do porto.", "O barco saiu do porto.")):
            self.assertEqual(proofread(text, diagnose(text), "PROOFREAD")["text"], fixed)

    def test_a_doubled_word_in_lower_case_is_still_fixed_in_a_bracket(self):
        self.assertEqual(found("O barco (que saiu saiu cedo) voltou.", "repeated_word"), [("saiu saiu", "auto_fix")])


class GluedNumbers(unittest.TestCase):
    def test_a_changed_side_is_caught(self):
        for before, after in (("O time venceu por 1x0.", "O time venceu por 8x0."),
                              ("O time venceu por 1x0.", "O time venceu por 0x1."),
                              ("A escala 6x1 acabou.", "A escala 5x2 acabou."),
                              ("A votação ficou em 9X2.", "A votação ficou em 9X1."),
                              ("Foto de 10x15 cm.", "Foto de 10x18 cm."),
                              ("A caixa tem 10x15x20 cm.", "A caixa tem 10x16x20 cm."),
                              ("O time venceu por 1x0.", "O time venceu ontem.")):
            self.assertNotEqual(status(before, after), "no_deterministic_issues", (before, after))

    def test_another_way_of_writing_the_same_pair_is_not(self):
        for before, after in (("O time venceu por 1x0.", "O time venceu por 1 x 0."),
                              ("O time venceu por 1x0.", "O time venceu por 1 a 0."),
                              ("O time venceu por 1x0.", "O time venceu por 1×0."),
                              ("Foto de 10x15 cm.", "Foto de 10 x 15 cm."),
                              ("Mesa de 1,5x2 m.", "Mesa de 1,5 x 2 m."),
                              ("Subiu por 2 a 3% ao ano.", "Subiu 2 a 3% ao ano."),
                              ("Durou por 3 a 4 anos.", "Durou 3 a 4 anos.")):
            self.assertEqual(status(before, after), "no_deterministic_issues", (before, after))

    def test_a_multiplier_and_a_hexadecimal_keep_their_reading(self):
        self.assertNotEqual(status("Rende 3x mais.", "Rende 4x mais."), "no_deterministic_issues")
        self.assertEqual(status("O endereço 0x1F está livre.", "O endereço 0x1F ficou livre."), "no_deterministic_issues")


class CliticAfterDivineName(unittest.TestCase):
    def test_the_wish_is_not_an_agreement_error(self):
        for text in ("Que Deus os abençoe sempre.", "Desejo que o Senhor as console.", "Nossa Senhora as proteja."):
            self.assertEqual(found(text, "plural_agreement"), [], text)

    def test_the_slip_elsewhere_is_still_signalled(self):
        for text in ("Ele abençoou as criança da vila.", "O senhor viu as casa da rua.", "Deus ama os pobre da terra."):
            self.assertEqual(len(found(text, "plural_agreement")), 1, text)


if __name__ == "__main__":
    unittest.main()
