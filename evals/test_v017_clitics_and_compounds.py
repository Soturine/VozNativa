"""v0.17 K3: the plural-agreement false alarms read in the v0.16 conference, by spelling and by position.

Shapes from the published-text signals of G6 (docs/releases/v0.16/AUDIT.md); every sentence here is invented, in
other domains. Defect tests fail on 0.16.0rc1; controls pass on both.
"""
import unittest

from voznativa.diagnose import diagnose
from voznativa.router import route


def plural(text):
    return [d["text"] for d in diagnose(text, route(text, genre="news"))["diagnostics"]
            if d["type"] == "plural_agreement"]


class MixedCaseAcronym(unittest.TestCase):
    def test_defect_a_capital_inside_the_word_is_an_acronym_or_a_brand(self):
        for text in ("A prefeitura ampliou as eMulti do distrito.",
                     "Os técnicos revisaram os iPhone da loja.",
                     "O consórcio comprou dos eVTOL importados."):
            self.assertEqual(plural(text), [], text)

    def test_control_lowercase_noun_still_flagged(self):
        self.assertEqual(plural("A prefeitura ampliou as escola do distrito."), ["as escola"])


class ForeignCompound(unittest.TestCase):
    def test_defect_the_modifier_of_an_english_compound(self):
        for text in ("A loja vendeu os smart watches do estoque.",
                     "O curso falou dos social workers da região."):
            self.assertEqual(plural(text), [], text)

    def test_control_portuguese_noun_before_a_portuguese_word(self):
        self.assertEqual(plural("O curso falou dos resultado do workshop."), ["dos resultado"])


class ImperfectWithAccentedHiatus(unittest.TestCase):
    def test_defect_clitic_before_an_imperfect_in_ia(self):
        for text in ("Um guarda os instruía antes da prova.",
                     "O maestro os distribuía pelo palco.",
                     "A chuva as atraía para a varanda."):
            self.assertEqual(plural(text), [], text)

    def test_control_accented_nouns_still_flagged(self):
        for text, found in (("As família do bairro chegaram cedo.", "As família"),
                            ("O guarda conferiu os documento da prova.", "os documento")):
            self.assertEqual(plural(text), [found], text)


class CoordinatedClitic(unittest.TestCase):
    def test_defect_the_second_pronoun_of_a_coordination(self):
        for text in ("A fome que as castiga e as acompanha não acabou.",
                     "O vento que os empurra e os arrasta veio do sul.",
                     "Os pescadores, diante das marés que os cerca e os isola, recolhem as redes."):
            self.assertEqual(plural(text), [], text)

    def test_control_a_noun_phrase_after_the_coordination(self):
        for text, found in (("Ela os chamou e as menina vieram correndo.", "as menina"),
                            ("Os pais e as criança chegaram.", "as criança"),
                            ("Eu os chamo e os menino vêm.", "os menino")):
            self.assertEqual(plural(text), [found], text)


if __name__ == "__main__":
    unittest.main()
