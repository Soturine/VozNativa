"""v0.22 P3 and P4: false alarms of the v0.21 conference, with invented sentences.

P3: after "à", a word in -ar/-er/-ir is a name (capital mid-sentence) or an adjective (a feminine noun follows), not
an infinitive. P4: "os"/"as" after a coordinator, before a word in -a/-e followed by a preposition of place or goal,
is the clitic.
"""
import unittest

from voznativa.diagnose import diagnose


def kinds(text: str, kind: str) -> list[str]:
    return [d["text"] for d in diagnose(text)["diagnostics"] if d["type"] == kind]


class CraseBeforeAnAdjectiveOrAName(unittest.TestCase):
    def test_defect_an_adjective_before_a_feminine_noun(self):
        self.assertEqual(kinds("O relatório dá atenção à regular manutenção das bombas.", "crase"), [])
        self.assertEqual(kinds("Todos estranharam à singular cerimônia do clube.", "crase"), [])

    def test_defect_a_name_mid_sentence(self):
        self.assertEqual(kinds("O treinador entregou a medalha à Valdemar.", "crase"), [])

    def test_control_an_infinitive_is_still_an_error(self):
        self.assertEqual(kinds("Ela começou à usar o carro novo.", "crase"), ["à"])
        self.assertEqual(kinds("A turma voltou à estudar depois do almoço.", "crase"), ["à"])
        self.assertEqual(kinds("As aulas valem à partir de março.", "crase"), ["à"])


class CliticAfterACoordinator(unittest.TestCase):
    def test_defect_the_clitic_before_a_verb_and_a_preposition(self):
        self.assertEqual(kinds("O técnico recebe as atletas e as leva ao ginásio.", "plural_agreement"), [])
        self.assertEqual(kinds("A escola acolhe os alunos e os coloca em turmas pequenas.", "plural_agreement"), [])

    def test_control_a_noun_before_de_is_still_an_error(self):
        self.assertEqual(kinds("Vendemos o carro e as casa da praia.", "plural_agreement"), ["as casa"])

    def test_control_a_noun_before_com_or_para_and_a_noun_stem(self):
        self.assertEqual(kinds("Ele anotou o placar e as falha com a rede.", "plural_agreement"), ["as falha"])
        self.assertEqual(kinds("Ele anotou o placar e as variaçõe em cada set.", "plural_agreement"), ["as variaçõe"])

    def test_control_without_a_preposition_after_it(self):
        self.assertEqual(kinds("Ele pintou a cerca e as janela ficaram azuis.", "plural_agreement"), ["as janela"])


if __name__ == "__main__":
    unittest.main()
