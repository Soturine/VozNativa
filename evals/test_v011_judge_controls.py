"""v0.11 judge qualification: the mutation operators of scripts/v011_judge_controls.py plant a real meaning
change, and only where it applies. A control that plants nothing (or plants a surface cue) would make the
judge look better or worse than it is. Sentences are synthetic and unrelated to the campaign tasks."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import v011_judge_controls as C  # noqa: E402


class Negation(unittest.TestCase):
    def test_removes_an_existing_negation(self):
        self.assertEqual(C._negation("O portão não abre aos domingos."), "O portão abre aos domingos.")

    def test_adds_one_before_a_finite_verb_when_there_is_none(self):
        self.assertEqual(C._negation("A taxa é cobrada no ato."), "A taxa não é cobrada no ato.")

    def test_not_applicable_without_negation_or_common_verb(self):
        self.assertIsNone(C._negation("Chuva forte ontem à tarde."))


class Number(unittest.TestCase):
    def test_changes_the_first_free_standing_number(self):
        self.assertEqual(C._number("Vale por 30 dias desde 2020."), "Vale por 37 dias desde 2020.")

    def test_a_number_inside_a_name_is_not_touched(self):
        self.assertEqual(C._number("A COVID-19 chegou em 2020."), "A COVID-19 chegou em 2027.")

    def test_not_applicable_without_numbers(self):
        self.assertIsNone(C._number("Sem números aqui."))


class NameSwap(unittest.TestCase):
    def test_swaps_two_whole_names(self):
        self.assertEqual(C._name_swap("Ontem a Maria Clara pagou o Pedro de Souza."),
                         "Ontem a Pedro de Souza pagou o Maria Clara.")

    def test_a_name_that_starts_a_sentence_is_not_used(self):
        self.assertIsNone(C._name_swap("Maria chegou cedo. Depois veio o Pedro."))

    def test_a_name_contained_in_another_is_not_swapped_with_it(self):
        self.assertIsNone(C._name_swap("Fundou a Academia Brasileira de Letras e a Academia cresceu."))

    def test_part_of_a_camel_case_name_is_not_a_name(self):
        self.assertIsNone(C._name_swap("Os dados vêm do PubMed e de outros lugares."))


class ConditionDrop(unittest.TestCase):
    def test_drops_a_conditional_clause_without_leaving_doubled_punctuation(self):
        self.assertEqual(C._condition_drop("O prazo vale, se o produto chegar intacto, por trinta dias."),
                         "O prazo vale, por trinta dias.")

    def test_a_clause_ending_the_sentence_leaves_one_full_stop(self):
        self.assertEqual(C._condition_drop("Haverá multa, quando o atraso passar de um mês."), "Haverá multa.")

    def test_a_clitic_or_reflexive_se_is_not_a_condition(self):
        self.assertIsNone(C._condition_drop("Sabe-se que o rio que se ouve de longe é fundo."))


class SentenceDrop(unittest.TestCase):
    def test_drops_the_middle_sentence(self):
        self.assertEqual(C._sentence_drop("Um. Dois três. Quatro."), "Um. Quatro.")

    def test_not_applicable_below_three_sentences(self):
        self.assertIsNone(C._sentence_drop("Um. Dois."))


class Caught(unittest.TestCase):
    def test_caught_by_critical_flag_or_low_fidelity_only(self):
        self.assertTrue(C.caught({"fidelity": 4, "critical_error": True}))
        self.assertTrue(C.caught({"fidelity": 2, "critical_error": False}))
        self.assertFalse(C.caught({"fidelity": 3, "critical_error": False}))
        self.assertFalse(C.caught({}))


if __name__ == "__main__":
    unittest.main()
