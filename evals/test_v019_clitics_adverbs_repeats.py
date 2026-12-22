"""v0.19 L3 and L4: the false alarms read in the v0.18 conference, by spelling, position and closed class.

Shapes from the published-text signals of K5 (docs/releases/v0.18/AUDIT.md); every sentence here is invented, in
other domains. Defect tests fail on 0.18.0rc1; controls pass on both.
"""
import unittest

from voznativa.diagnose import diagnose
from voznativa.router import route


def found(text, kind="plural_agreement"):
    return [d["text"] for d in diagnose(text, route(text, genre="news"))["diagnostics"] if d["type"] == kind]


class CliticBeforeAVerbInEm(unittest.TestCase):
    def test_defect_the_pronoun_before_a_subjunctive_or_a_present_in_em(self):
        for text in ("O técnico pediu que os clubes, ao receberem as bolas, as devolvem limpas.",
                     "A prefeitura quer que as escolas, quando ganharem os livros, os utilizem logo.",
                     "Os pescadores guardam as redes e depois as recolhem no cais."):
            self.assertEqual(found(text), [], text)

    def test_control_nouns_in_em_stay_nouns(self):
        for text, hit in (("O guia mostrou as viagem do verão.", "as viagem"),
                          ("O clube premiou os jovem atletas.", "os jovem"),
                          ("A sala guardou os item do acervo.", "os item")):
            self.assertEqual(found(text), [hit], text)

    def test_control_after_a_preposition_it_is_an_article(self):
        self.assertEqual(found("O barco seguiu para as margem do rio."), ["as margem"])


class ModifierOfAnEnglishCompound(unittest.TestCase):
    def test_defect_the_next_word_has_a_plural_no_portuguese_word_has(self):
        for text in ("O congresso quer regular as big techs do setor.",
                     "A feira reuniu os fast foods da cidade.",
                     "O clube vendeu os smart chips da loja."):
            self.assertEqual(found(text), [], text)

    def test_control_a_plural_after_a_vowel_keeps_the_signal(self):
        self.assertEqual(found("O clube trocou as camisa novas."), ["as camisa"])


class AdverbOfTime(unittest.TestCase):
    def test_defect_an_adverb_of_time_after_a_determiner(self):
        for text in ("Os inscritos de março iam votar em maio. Esses agora votarão em abril.",
                     "Os sócios antigos pagavam taxa. Todos hoje pagam a mesma.",
                     "Os ingressos de todos ontem foram trocados."):
            self.assertEqual(found(text), [], text)

    def test_control_tarde_and_logo_are_nouns_too(self):
        for text, hit in (("O museu abre todas as tarde de domingo.", "as tarde"),
                          ("A gráfica imprimiu os logo dos clubes.", "os logo")):
            self.assertEqual(found(text), [hit], text)


class TodosAsObject(unittest.TestCase):
    def test_defect_todos_after_a_or_para_is_the_pronoun(self):
        for text in ("A vitória que tanto alegrou a todos trouxe ao clube um título.",
                     "O título que encantou a todas fez a cidade sair às ruas.",
                     "O mutirão que serviu para todos fez a diferença no bairro."):
            self.assertEqual(found(text), [], text)

    def test_control_todos_before_an_article_still_checks_the_noun(self):
        self.assertEqual(found("O prêmio coube a todos os atleta do clube."), ["os atleta"])


class InclusiveEndingAndSob(unittest.TestCase):
    def test_defect_a_slash_ending_and_the_preposition_sob(self):
        for text in ("O curso reuniu as/os monitores/as voluntárias/os sob a coordenação do museu.",
                     "Os barcos ficaram todos sob a ponte."):
            self.assertEqual(found(text), [], text)

    def test_control_an_article_after_a_space_is_still_checked(self):
        self.assertEqual(found("O curso ocupou as sala do museu."), ["as sala"])


class RepetitionRun(unittest.TestCase):
    def test_defect_a_run_of_three_or_more_is_deliberate(self):
        for text in ('Uma das mensagens do fórum era "teste teste teste teste" e mais nada.',
                     "No vídeo, o público gritou bis bis bis ao palhaço."):
            self.assertEqual(found(text, "repeated_word"), [], text)

    def test_control_a_doubled_word_is_still_a_slip(self):
        self.assertEqual(found("O treinador disse que leu leu os relatórios.", "repeated_word"), ["leu leu"])
        self.assertEqual(found("O clube fechou fechou a sede e reabriu reabriu depois.", "repeated_word"), ["fechou fechou",
                                                                                         "reabriu reabriu"])


if __name__ == "__main__":
    unittest.main()
