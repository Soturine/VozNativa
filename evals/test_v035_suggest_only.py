"""v0.35, two decisions of the maintainer: a word written twice is suggested and never deleted alone, because a third of those
fixes spoiled published text; and "Tem" for "há" is named only when what follows shows it."""
import unittest

from voznativa.cli import _mode_result
from voznativa.diagnose import diagnose, proofread

FORMAL = {"register": {"value": "academic", "source": "explicit"}}
SLIPS = ("O contrato foi enviado para o o cliente ontem.", "A equipe disse que que voltaria cedo depois de de almoçar.",
         "O treinador leu leu os relatórios.")
OF_THE_TEXT = ("A densidade é o dobro da da Rússia.", "A biografia de de Havilland saiu ontem.")
HAVE = ("A cientista nasceu em Belém. Tem um diploma de química.", "O sítio fica no vale. Tem cerca de dois hectares.",
        "O pintor casou cedo. Teve quatro filhos.", "A regente mudou de cidade. Tinha medo que a esquecessem.",
        "O ator sumiu do palco. Tem recebido convites do exterior.", "O livro vendeu bem. Teve várias edições.")
THERE_IS = ("Tem muita gente na praça.", "Tem gente que prefere o trem.", "Tem alguém aí?", "Teve quem reclamasse do preço.",
            "Tem médico que receita chá.", "Tem algo errado com o motor.", "Tem um cachorro ali.")


def _proofread(text):
    return _mode_result(text, {}, "PROOFREAD", [], [])


def _of(kind, text, context=None):
    return [d for d in diagnose(text, context)["diagnostics"] if d["type"] == kind]


class ADoubledWordIsSuggested(unittest.TestCase):
    def test_it_is_named_and_never_fixed_alone(self):
        for text in (*SLIPS, *OF_THE_TEXT):
            for context in (None, FORMAL):
                with self.subTest(text, context=context):
                    found = _of("repeated_word", text, context)
                    self.assertTrue(found)
                    self.assertEqual({(d["class"], d["status"], d["action"]) for d in found},
                                     {("possible_contextual_error", "CONTEXT_DEPENDENT", "suggest")})
                    self.assertEqual(proofread(text, diagnose(text, context), "PROOFREAD")["text"], text)

    def test_proofread_says_what_it_left_for_a_person(self):
        result = _proofread(SLIPS[0])
        self.assertEqual((result["outcome"], result["text"]), ("no_change", SLIPS[0]))
        self.assertEqual([(d["type"], d["text"]) for d in result["left_to_a_person"]], [("repeated_word", "o o")])
        self.assertIn("'o o'", result["reason"])

    def test_another_error_is_still_fixed_and_the_doubled_word_stays_named(self):
        result = _proofread("O prazo vale à partir de hoje para o o cliente.")
        self.assertEqual(result["text"], "O prazo vale a partir de hoje para o o cliente.")
        self.assertEqual([d["text"] for d in result["left_to_a_person"]], ["o o"])

    def test_no_other_fix_touches_a_word_that_waits_for_a_person(self):
        # first conference: "Mas à à partir do século XVI" came out as "à a partir"
        for text, slip in (("Mas à à partir do século XVI tudo mudou.", "crase"), ("Fazem fazem dois anos que o contrato venceu.", "impersonal_fazer"),
                           ("Na feira houveram houveram muitas filas.", "existential_haver"), ("O curso começa daqui daqui há dois meses.", "daqui_ha"),
                           ("A turma quer que ele seje seje aprovado.", "nonstandard_subjunctive"), ("A sala tem menas menas cadeiras.", "menas")):
            with self.subTest(text):
                found = diagnose(text, FORMAL)
                self.assertIn("repeated_word", {d["type"] for d in found["diagnostics"]})
                self.assertEqual({d["action"] for d in found["diagnostics"] if d["type"] == slip}, {"suggest"})
                self.assertEqual(proofread(text, found, "PROOFREAD")["text"], text)

    def test_a_fix_beside_the_doubled_word_is_still_made(self):
        text = "O barco saiu do do porto à partir das oito."
        self.assertEqual(_proofread(text)["text"], "O barco saiu do do porto a partir das oito.")

    def test_nothing_is_left_when_there_is_no_doubled_word(self):
        self.assertNotIn("left_to_a_person", _proofread("O prazo vale à partir de hoje."))


class TemForHa(unittest.TestCase):
    def test_somebody_having_something_is_not_a_warning(self):
        for text in HAVE:
            with self.subTest(text):
                self.assertEqual(_of("ter_existential", text), [])

    def test_there_is_still_warns(self):
        for text in THERE_IS:
            with self.subTest(text):
                self.assertEqual(len(_of("ter_existential", text)), 1)


if __name__ == "__main__":
    unittest.main()
