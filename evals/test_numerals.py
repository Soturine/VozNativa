"""PT-BR number words, durations and the digit/word boundary (v0.3.0 M1.3)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from voznativa.compare import compare
from voznativa.spans import extract


def keys(text):
    return [s.key for s in extract(text) if s.type != "entity"]


class NumberWords(unittest.TestCase):
    def test_compounds(self):
        self.assertEqual(keys("vinte e três pessoas"), ["number:23"])
        self.assertEqual(keys("cento e vinte currículos"), ["number:120"])
        self.assertEqual(keys("duzentos e cinquenta convidados"), ["number:250"])
        self.assertEqual(keys("dois mil e trezentos"), ["number:2300"])
        self.assertEqual(keys("meia dúzia de pães"), ["number:6"])
        self.assertEqual(keys("uma dúzia"), ["number:12"])

    def test_ranges_and_articles_are_not_compounds(self):
        self.assertEqual(keys("entre três e quatro pessoas"), ["number:3", "number:4"])
        self.assertEqual(keys("Um carro chegou."), [])

    def test_words_and_digits_with_currency(self):
        self.assertEqual(keys("mil e quinhentos reais"), ["money:BRL:1500"])
        self.assertEqual(keys("3 mil reais"), ["money:BRL:3000"])
        self.assertEqual(keys("5 milhões de reais"), ["money:BRL:5000000"])
        self.assertEqual(keys("17 por cento"), ["percent:17"])

    def test_equivalence_and_change(self):
        self.assertEqual(compare("Tem trinta e oito alunos.", "Tem 38 alunos.")["status"], "no_deterministic_issues")
        self.assertEqual(compare("Tem trinta e oito alunos.", "Tem 83 alunos.")["status"], "fail")
        self.assertEqual(compare("Custa dois mil e trezentos reais.", "Custa R$ 2.300.")["status"],
                         "no_deterministic_issues")


class Durations(unittest.TestCase):
    def test_durations_compare_in_seconds(self):
        self.assertEqual(keys("meia hora"), ["quantity:1800:s"])
        self.assertEqual(keys("leva 2 horas"), keys("leva 120 minutos"))
        self.assertEqual(compare("O teste leva meia hora.", "O teste leva 30 minutos.")["status"],
                         "no_deterministic_issues")

    def test_minutos_is_not_a_million(self):
        # Pre-existing v0.2.0 bug: "mi" (milhão) matched the start of "minutos".
        self.assertEqual(keys("120 minutos"), ["quantity:7200:s"])
        self.assertEqual(keys("3 mi de usuários"), ["number:3000000"])

    def test_clock_time_needs_a_preposition(self):
        self.assertEqual(keys("chego às 18 horas"), ["time:18:00"])
        self.assertEqual(keys("dura 18 horas"), ["quantity:64800:s"])


class MeasureNames(unittest.TestCase):
    """Integral round (CP4): time units already matched their names ("segundos" = s); mass, length,
    volume and Celsius did not, so "5 miligramas" for "5 mg" was a critical span_missing."""

    def test_a_unit_name_is_its_symbol(self):
        for name, symbol in (("5 miligramas", "5 mg"), ("2 gramas", "2 g"), ("1 quilograma", "1 kg"),
                             ("3 quilos", "3 kg"), ("10 quilômetros", "10 km"), ("4 metros", "4 m"),
                             ("12 centímetros", "12 cm"), ("8 milímetros", "8 mm"), ("2 litros", "2 l"),
                             ("250 mililitros", "250 ml"), ("80 graus Celsius", "80 °C")):
            with self.subTest(name=name):
                self.assertEqual(keys(name), keys(symbol))
                self.assertTrue(keys(name)[0].startswith("quantity:"))

    def test_magnitude_still_differs(self):
        self.assertNotEqual(keys("5 miligramas"), keys("5 gramas"))
        self.assertNotEqual(keys("4 metros"), keys("4 milímetros"))
        self.assertEqual(compare("A dose foi de 5 mg por quilo.", "A dose foi de 5 miligramas por quilo.")["status"],
                         "no_deterministic_issues")
        self.assertEqual(compare("A dose foi de 5 mg por quilo.", "A dose foi de 5 gramas por quilo.")["status"],
                         "fail")

    def test_a_word_that_starts_like_a_unit_is_not_one(self):
        self.assertEqual(keys("5 metas"), ["number:5"])
        self.assertEqual(keys("3 litorais"), ["number:3"])


class ClockTimeInWords(unittest.TestCase):
    """Integral round (I-17 pilot): "às oito horas" for "às 8h" was a critical span_missing; digits after
    às/das/pelas were a clock time, the same hour in words was a duration of eight hours."""

    def test_an_hour_in_words_is_the_same_clock_time(self):
        for words, digits in (("às oito horas", "às 8h"), ("às oito horas", "às 8 horas"),
                              ("das dezoito horas", "das 18h"), ("pelas duas horas e meia", "pelas 2h30"),
                              ("às oito da manhã", "às 8h"), ("às três da tarde", "às 15h"),
                              ("às nove horas da noite", "às 21h")):
            with self.subTest(words=words):
                self.assertEqual(keys(words), keys(digits))
                self.assertEqual(compare(f"A feira abre {words} no sábado.", f"A feira abre {digits} no sábado.")
                                 ["status"], "no_deterministic_issues")

    def test_a_different_hour_or_a_duration_still_differs(self):
        self.assertEqual(compare("A feira abre às oito horas.", "A feira abre às 9h.")["status"], "fail")
        self.assertEqual(compare("A feira abre às três da tarde.", "A feira abre às 3h.")["status"], "fail")
        self.assertEqual(keys("A viagem leva oito horas."), keys("A viagem leva 8 horas."))
        self.assertNotEqual(keys("A viagem leva oito horas."), keys("A viagem leva 8h."))



class OneAndHalfHours(unittest.TestCase):
    """v0.11 technical debt: "uma hora e meia" produced no span (a lone "uma" is skipped as an article) and "às duas e
    meia" was the number 2.5, so "1,5 hora" or "às 2h30" in a rewrite read as added or missing information."""

    def test_one_before_a_unit_is_a_quantity(self):
        self.assertEqual(keys("A reunião dura uma hora e meia."), keys("A reunião dura 1,5 hora."))
        self.assertEqual(keys("A reunião dura uma hora."), keys("A reunião dura 60 minutos."))
        self.assertEqual(keys("Comprei um quilo de feijão."), keys("Comprei 1 kg de feijão."))
        self.assertEqual(compare("A reunião dura uma hora e meia.", "A reunião dura 90 minutos.")["status"],
                         "no_deterministic_issues")
        # an article stays an article, also after a word that ends like a preposition ("ainda uma", found by R9)
        self.assertEqual(keys("Comprei uma casa."), [])
        self.assertEqual(keys("Resta porém ainda uma dificuldade."), [])

    def test_a_half_hour_in_words_after_a_preposition_is_a_clock_time(self):
        for words, digits in (("às duas e meia", "às 2h30"), ("à uma e meia", "à 1h30"), ("à uma hora", "à 1h")):
            with self.subTest(words=words):
                self.assertEqual(keys(f"O ônibus sai {words}."), keys(f"O ônibus sai {digits}."))
        self.assertEqual(compare("O ônibus sai às duas e meia.", "O ônibus sai às 3h30.")["status"], "fail")
        # a distance of one hour is a duration, not a clock time
        self.assertEqual(keys("A cidade fica a uma hora daqui."), keys("A cidade fica a 60 minutos daqui."))

if __name__ == "__main__":
    unittest.main()


class NumberGluedToLetters(unittest.TestCase):
    """v0.15 F4 (fresh SciELO 2023 discussions, R9): "imagens 2D e 3D" -> "imagens 9D e 3D" passed with no alert. A
    number with letters glued after it names a thing ("2D", "4K", "1080p"), the mirror of "L1"; changing the number
    changes the referent. Sentences invented."""

    BASE = "O laboratório gerou imagens 2D e 3D do casco e gravou o ensaio em 4K a 1080p."

    def test_defect_changed_number_is_caught(self):
        for old, new in (("2D", "9D"), ("3D", "4D"), ("4K", "8K"), ("1080p", "720p")):
            self.assertNotEqual(compare(self.BASE, self.BASE.replace(old, new))["status"],
                                "no_deterministic_issues", new)

    def test_control_same_text_reflowed(self):
        self.assertEqual(compare(self.BASE, self.BASE.replace(" e gravou", "\ne gravou"))["status"],
                         "no_deterministic_issues")

    def test_control_old_ordinal_spelling_still_an_ordinal(self):
        self.assertEqual([x.type for x in extract("a 7a companhia chegou")], ["ordinal"])

    def test_control_quantity_with_unit_stays_a_quantity(self):
        self.assertEqual([x.type for x in extract("o casco pesa 10kg")], ["quantity"])


class CitationYearWithLetter(unittest.TestCase):
    """v0.13 I-07 (science corpus, R9): an author-date citation tells apart two works of the same year with a letter
    ("Prado, 1998a"); changing the year or the letter cites another work, and the year glued to its letter was not
    read at all. Sentences invented."""

    BASE = "A poda tardia reduziu a colheita (Prado, 1998a, p. 13). Outros estudos confirmam o efeito (Lima, 2015b)."

    def test_defect_changed_year_or_letter_is_caught(self):
        for old, new in (("1998a", "1999a"), ("1998a", "1998b"), ("2015b", "2015")):
            self.assertNotEqual(compare(self.BASE, self.BASE.replace(old, new))["status"],
                                "no_deterministic_issues", new)

    def test_control_same_citations_reflowed(self):
        self.assertEqual(compare(self.BASE, self.BASE.replace(". Outros", ".\nOutros"))["status"],
                         "no_deterministic_issues")
