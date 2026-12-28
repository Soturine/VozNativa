"""v0.71: the false alarms found by reading every warning of ``diagnose`` on two million words of published text, each beside the slip it must still tell."""
import unittest

from voznativa.diagnose import diagnose


def kinds(text, kind=None):
    found = [d for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]]
    return [d for d in found if d["type"] == kind] if kind else {d["type"] for d in found}


class Acronyms(unittest.TestCase):
    def test_the_same_thing_said_a_little_otherwise(self):
        for first, second in (("A Liga dos Pescadores (LP)", "a Liga Mineira dos Pescadores (LP)"), ("O Centro de Integração Pública (CIP)", "o Centro de Integracao Publica (CIP)"),
                              ("O Índice de Cheia do Rio (ICR)", "o Índice de Cheias do Rio (ICR)")):
            with self.subTest(second=second):
                self.assertFalse(kinds(f"{first} abriu a sessão. Depois, {second} publicou a ata.", "acronym_redefined"))

    def test_two_things_are_still_told(self):
        self.assertTrue(kinds("O Centro de Distribuição (CD) recebeu a carga. Depois, o Controle de Despesas (CD) aprovou o frete.", "acronym_redefined"))
        self.assertTrue(kinds("O Fundo de Apoio Rural (FAR) abriu o edital. O Fórum de Artistas da Região (FAR) contestou.", "acronym_redefined"))


class Agreement(unittest.TestCase):
    def test_words_of_another_language_and_prefixes(self):
        for text in ("O grupo aprendeu a tocar os mbirangu antes da festa.", "O crédito atende as micro e pequenas empresas do vale.", "A regra vale às micro, pequenas e médias fábricas.",
                     "O decreto congela os bens dos sócios e os proíbe de viajar."):
            with self.subTest(text=text):
                self.assertNotIn("plural_agreement", kinds(text))

    def test_the_slips_are_still_told(self):
        for text in ("Chegaram as informaçõe sobre a obra.", "A loja fechou os caixa mais cedo.", "Ele leu a ata e as prova de matemática."):
            with self.subTest(text=text):
                self.assertIn("plural_agreement", kinds(text))

    def test_the_sign_language(self):
        self.assertNotIn("number_clash", kinds("O curso trata dos sinais da libras e do seu ensino."))
        self.assertIn("number_clash", kinds("O curso trata dos sinais da crianças e do seu ensino."))


class Repetition(unittest.TestCase):
    def test_a_subspecies_a_list_and_a_name(self):
        for text in ("Foram coletadas operárias de A. sexdens sexdens no pomar.", "São eles: a) o ensino na escola; e e) a formação dos mestres.", "O peixe, chamado de “cação rola rola”, vive no fundo."):
            with self.subTest(text=text):
                self.assertNotIn("repeated_word", kinds(text))
        self.assertIn("repeated_word", kinds("O peixe vive no fundo fundo do rio."))
        self.assertIn("repeated_word", kinds("O pescador disse que a rede chegou com com furos."))

    def test_captions_repeat_on_purpose(self):
        note = "Médias seguidas de mesma letra não diferem entre si pelo teste usado."
        key = "AB = adubo de boi; AC = adubo de cabra; TA = torta de algodão."
        caption = "Janeiro de 1998 a dezembro de 1999, vale do rio."
        for line in (note, key, caption):
            with self.subTest(line=line):
                self.assertFalse(kinds(f"Figura 1 Peso das mudas. {line}\n\nA colheita foi boa naquele ano.\n\nFigura 2 Altura das mudas. {line}", "repeated_sentence"))

    def test_a_passage_twice_is_one_warning(self):
        passage = "O barco saiu do cais antes da primeira luz do dia. A tripulação dormiu pouco naquela semana de chuva. O mestre anotou no diário a direção do vento."
        found = kinds(f"{passage}\n\nNinguém reparou na cópia.\n\n{passage}", "repeated_sentence")
        self.assertEqual([d["text"] for d in found], [passage])
        self.assertEqual(len(kinds("O barco saiu do cais antes da primeira luz do dia. Choveu. O barco saiu do cais antes da primeira luz do dia.", "repeated_sentence")), 1)


class OtherVoices(unittest.TestCase):
    def test_spanish_and_english_passages(self):
        for text in ("• when the judge says that that the papers will be sent to the court, it means that they are ready", "Ella escribió que en el taller hay una mesa y que todos con sus libros trabajan muy bien."):
            with self.subTest(text=text):
                self.assertFalse({"repeated_word", "plural_agreement"} & kinds("A nota do jornal saiu ontem de manhã e foi lida para os alunos, que não gostaram do que ouviram na sala.\n\n" + text))

    def test_how_a_person_spoke(self):
        self.assertNotIn("ter_existential", kinds("“O bairro mudou muito. Tem gente que nem reconhece a rua”, disse a moradora."))
        self.assertIn("ter_existential", kinds("O bairro mudou muito. Tem gente que nem reconhece a rua."))

    def test_an_answer_does_not_switch_the_tense(self):
        self.assertNotIn("tense_switch", kinds("Ele me chamou e perguntou: “então, ninguém vai sair daqui?”"))
        self.assertIn("tense_switch", kinds("Ana abriu a porta. Ana entra na sala e acende a luz."))


class Words(unittest.TestCase):
    def test_a_verb_after_its_object(self):
        for text in ("Faltou entender o que os angustia nesta fase.", "A lei do estado as distancia das outras escolas."):
            with self.subTest(text=text):
                self.assertNotIn("missing_accent", kinds(text))
        self.assertIn("missing_accent", kinds("A angustia dos alunos cresceu neste ano."))

    def test_a_word_cut_in_two(self):
        self.assertNotIn("missing_accent", kinds("Os índices de p so das aves foram iguais."))
        self.assertIn("missing_accent", kinds("Os índices so subiram no fim do ano."))

    def test_before_and_after_with_a_small_word(self):
        self.assertNotIn("written_apart", kinds("Os exames foram feitos tanto no pré quanto no pós-operatório."))
        self.assertIn("written_apart", kinds("Os exames foram feitos no período pós operatório."))


if __name__ == "__main__":
    unittest.main()
