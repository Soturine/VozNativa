"""v0.11 A-19: a span alert for a change of form only is demoted; a change of content stays critical.

Each class is tested both ways: the form change (demoted, with ``rewording``) and a content
change of the same shape (still critical). Texts are synthetic."""
import unittest

from voznativa.compare import compare


def spans(original, candidate):
    return [i for i in compare(original, candidate)["issues"] if i["code"] in ("span_missing", "span_added")]


def critical(original, candidate):
    return [i for i in spans(original, candidate) if i["severity"] == "critical"]


class QuoteMarks(unittest.TestCase):
    def test_dialogue_moved_from_dash_to_quotes_is_info(self):
        original = "O velho parou na porta.\n— Ninguém sai daqui sem pagar a conta, gritou ele."
        candidate = 'O velho parou na porta e gritou: "Ninguém sai daqui sem pagar a conta!"'
        found = [i for i in spans(original, candidate) if i.get("type") == "quote"]
        self.assertTrue(found)
        self.assertTrue(all(i["severity"] == "info" and i["rewording"] == "quote_marks_on_source_words"
                            for i in found))

    def test_quote_with_a_changed_word_stays_critical(self):
        original = "O velho parou na porta.\n— Ninguém sai daqui sem pagar a conta, gritou ele."
        candidate = 'O velho parou na porta e gritou: "Ninguém sai daqui sem pagar a multa!"'
        self.assertTrue(any(i.get("type") == "quote" for i in critical(original, candidate)))

    def test_quoted_words_not_in_the_source_stay_critical(self):
        original = "A diretora encerrou a reunião às pressas."
        candidate = 'A diretora encerrou a reunião às pressas e disse "voltem amanhã cedo".'
        self.assertTrue(any(i.get("type") == "quote" for i in critical(original, candidate)))

    def test_a_comma_dropped_inside_the_speech_is_a_question(self):
        # "Não, espere." (answer, then a request) is not "Não espere." (do not wait)
        original = "Ela olhou para ele.\n— Não, espere."
        candidate = 'Ela olhou para ele e disse: "Não espere."'
        found = [i for i in spans(original, candidate) if i.get("type") == "quote"]
        self.assertEqual([(i["severity"], i.get("form_differs")) for i in found], [("major", True)])

    def test_closing_mark_and_capital_are_not_a_difference(self):
        original = "Ela olhou para ele.\n— não, espere."
        candidate = 'Ela olhou para ele e disse: "Não, espere!"'
        found = [i for i in spans(original, candidate) if i.get("type") == "quote"]
        self.assertEqual([i["severity"] for i in found], ["info"])

    def test_accents_changed_inside_a_kept_quote_are_reported(self):
        # the quote key folds accents: "já é dia" and "ja e dia" had the same key and no alert
        issues = compare('O sabiá cantou: "já é dia".', 'O sabiá cantou: "ja e dia".')["issues"]
        self.assertEqual([(i["code"], i["severity"]) for i in issues if i["code"] == "quote_form_changed"],
                         [("quote_form_changed", "major")])
        self.assertEqual(compare('O sabiá cantou: "já é dia".', 'O sabiá cantou: “já é dia”.')["status"],
                         "identical")

    def test_words_must_be_in_the_same_order(self):
        original = "Ele disse que a conta seria paga amanhã."
        candidate = 'Ele disse: "amanhã a conta seria paga".'
        self.assertTrue(any(i.get("type") == "quote" for i in critical(original, candidate)))


class NumeralForm(unittest.TestCase):
    def test_roman_to_digits_is_a_question(self):
        # same value, another convention: "Pio IX" -> "Pio 9" is not presumed equivalent
        original = "O episódio está no capítulo XII do livro de Ester."
        candidate = "O episódio está no capítulo 12 do livro de Ester."
        found = spans(original, candidate)
        self.assertEqual({i["rewording"] for i in found}, {"numeral_form"})
        self.assertTrue(all(i["severity"] == "major" for i in found))
        self.assertEqual(compare(original, candidate)["summary"]["critical"], 0)

    def test_roman_to_another_number_stays_critical(self):
        original = "O episódio está no capítulo XII do livro de Ester."
        candidate = "O episódio está no capítulo 13 do livro de Ester."
        self.assertTrue(critical(original, candidate))

    def test_single_letter_is_not_read_as_a_numeral(self):
        # "V" (5) is too often an initial: losing it is not explained by a 5 elsewhere
        original = "A carta foi assinada por V. Moreira em cinco vias."
        candidate = "A carta foi assinada por Moreira em 5 vias."
        self.assertFalse(any(i.get("rewording") == "numeral_form" and i["text"] == "V"
                             for i in spans(original, candidate)))


class Acronym(unittest.TestCase):
    def test_name_replaced_by_its_acronym_is_a_question_not_a_failure(self):
        original = "Os dados vieram do Instituto Nacional de Meteorologia e foram revistos."
        candidate = "Os dados vieram do INM e foram revistos."
        found = [i for i in spans(original, candidate) if i["code"] == "span_missing"]
        self.assertTrue(found)
        self.assertTrue(all(i["severity"] == "major" and i["rewording"] == "acronym" for i in found))

    def test_acronym_defined_in_the_source_is_info(self):
        original = ("Os dados vieram do Instituto Nacional de Meteorologia (INM). "
                    "O Instituto Nacional de Meteorologia revisou a série.")
        candidate = "Os dados vieram do Instituto Nacional de Meteorologia (INM). O INM revisou a série."
        self.assertEqual(critical(original, candidate), [])

    def test_unrelated_acronym_does_not_explain_a_lost_name(self):
        original = "Os dados vieram do Instituto Nacional de Meteorologia e foram revistos."
        candidate = "Os dados vieram do IBGE e foram revistos."
        self.assertTrue(critical(original, candidate))


class SpellingVariant(unittest.TestCase):
    def test_historical_spelling_is_a_question(self):
        original = "Dona Philomena chegou cedo à missa e sentou-se ao lado da filha."
        candidate = "Dona Filomena chegou cedo à missa e sentou-se ao lado da filha."
        missing = [i for i in spans(original, candidate) if i["code"] == "span_missing"]
        self.assertTrue(missing)
        self.assertTrue(all(i["severity"] == "major" and i["rewording"] == "spelling_variant" for i in missing))

    def test_another_name_stays_critical(self):
        original = "Dona Mariana chegou cedo à missa e sentou-se ao lado da filha."
        candidate = "Dona Marina chegou cedo à missa e sentou-se ao lado da filha."
        self.assertTrue(critical(original, candidate))

    def test_one_letter_changed_is_another_name(self):
        original = "Seu Mario chegou cedo à missa e sentou-se ao lado da filha."
        candidate = "Seu Maria chegou cedo à missa e sentou-se ao lado da filha."
        self.assertTrue(critical(original, candidate))


if __name__ == "__main__":
    unittest.main()
