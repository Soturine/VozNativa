"""v0.16 G3: the diagnosis false alarms of the v0.15 conference (F1), by word class, and one recall gap.

Shapes from the published-text signals and the injected misses of F1 (docs/releases/v0.15/AUDIT.md); every sentence
here is invented, in other domains. Defect tests fail on 0.15.0rc1; controls pass on both.
"""
import unittest

from voznativa.diagnose import diagnose
from voznativa.router import route


def flags(text, kind):
    return [d["text"] for d in diagnose(text, route(text, genre="news"))["diagnostics"] if d["type"] == kind]


def plural(text):
    return flags(text, "plural_agreement")


class PrepositionAfterDeterminer(unittest.TestCase):
    def test_defect_a_preposition_is_not_the_noun(self):
        for text in ("Os pescadores relataram impactos diversos sobre a safra do camarão.",
                     "Vimos os até então raros pássaros do brejo.",
                     "Houve atrasos vários durante a obra da ponte."):
            self.assertEqual(plural(text), [], text)

    def test_control_agreement_errors_still_flagged(self):
        for text in ("Os resultado da colheita animaram a cooperativa.", "Diversos problema surgiram na ponte."):
            self.assertEqual(len(plural(text)), 1, text)


class ForeignSpelling(unittest.TestCase):
    def test_defect_english_words_after_a_portuguese_article(self):
        for text in ("O debate sobre as fake news chegou à escola de música.",
                     "A proposta veio dos think tanks da capital.",
                     "Coube aos advocacy groups a defesa do parque.",
                     "Os loci estudados variaram pouco entre as abelhas."):
            self.assertEqual(plural(text), [], text)

    def test_control_portuguese_noun_still_flagged(self):
        self.assertEqual(plural("As bicicleta ficaram no galpão."), ["As bicicleta"])


class SymbolBeforeTheSameWord(unittest.TestCase):
    def test_defect_capital_symbol_mid_sentence(self):
        for text in ("A razão Al/Na na mistura caiu depois do aquecimento.",
                     "O teor de Co co-precipitado subiu."):
            self.assertEqual(flags(text, "repeated_word"), [], text)

    def test_control_slips_still_flagged(self):
        for text in ("Ele levou a a encomenda até o porto.", "Mas mas o barco saiu cedo.",
                     "Choveu muito. Mas mas o barco saiu cedo."):
            self.assertEqual(len(flags(text, "repeated_word")), 1, text)


class AccentedDiphthongIsANoun(unittest.TestCase):
    def test_defect_feminine_nouns_in_ia_after_as(self):
        for text, found in (("As família do bairro chegaram cedo.", "As família"),
                            ("Disse que as prévia saem amanhã.", "as prévia"),
                            ("Muitas história do porto se perderam.", "Muitas história"),
                            ("Os início de obra atrasaram.", "Os início")):
            self.assertEqual(plural(text), [found], text)

    def test_control_clitic_before_an_imperfect_or_a_present(self):
        for text in ("Ele as fazia com cuidado.", "Disse que as copia à mão.", "Ela os conhecia desde a escola."):
            self.assertEqual(plural(text), [], text)


if __name__ == "__main__":
    unittest.main()
