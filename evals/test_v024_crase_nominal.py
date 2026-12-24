"""v0.24 T3: after "à", a word in -ar/-er/-ir is a verb, an adjective or a noun of two genders, and only the verb is an
error. Until v0.23 every one was a verb, so the auto-fix removed a correct crase ("entregue à líder"); and the v0.22
exception for adjectives let real errors through whenever a feminine-looking word followed ("à ser usada")."""
import unittest

from voznativa.diagnose import diagnose, proofread


def crase(text):
    return [(d["class"], d["action"]) for d in diagnose(text)["diagnostics"] if d["type"] == "crase"]


def fixed(text):
    return proofread(text, diagnose(text), "PROOFREAD")["text"]


ERROR = [("formal_error", "auto_fix")]
SUGGESTION = [("possible_contextual_error", "suggest")]


class CraseBeforeANominal(unittest.TestCase):
    def test_a_noun_of_two_genders_keeps_its_crase(self):
        for text in ("O troféu foi entregue à líder da equipe.", "O guarda respondeu à repórter com calma.",
                     "O cofre pertence à titular do cartório.", "A praça presta homenagem à mártir da vila.",
                     "O embaixador escreveu à chanceler ontem.", "O recurso se opõe à liminar do juiz.",
                     "À líder coube abrir o desfile."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), [])
                self.assertEqual(fixed(text), text)

    def test_an_adjective_with_its_noun_understood_keeps_its_crase(self):
        for text in ("A merenda caseira perde para a industrial, mas supera a sopa servida junto à escolar.",
                     "A rede elétrica foi ligada à solar em maio.", "A clínica cirúrgica se juntou à cardiovascular.",
                     "A dança erudita deve muito à popular.", "A equipe técnica se uniu à multidisciplinar."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), [])

    def test_a_verb_with_the_same_ending_as_a_prefixed_adjective_is_an_error(self):
        for text in ("O artesão voltou à extrapolar o prazo.", "A turma começou à assimilar o ritmo.",
                     "O padeiro passou à consolidar as contas."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), ERROR)

    def test_a_homograph_is_silent_alone_and_a_suggestion_before_an_object(self):
        for text in ("O remédio foi dado à auxiliar de cozinha.", "A medalha coube à militar aposentada.",
                     "A lei ordinária cede à complementar."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), [])
        for text in ("O relojoeiro voltou à regular o pêndulo.", "Ela passou à auxiliar os vizinhos.",
                     "O bonde voltou à circular no centro."):       # "circular" is a verb more often
            with self.subTest(text=text):
                self.assertEqual(crase(text), SUGGESTION)
                self.assertEqual(fixed(text), text)

    def test_a_prefix_written_apart_or_a_foreign_noun_keeps_its_crase(self):
        # first conference of v0.24: "à super terça-feira" lost its crase, because -er was taken for verbs only
        for text in ("O bairro se prepara para dar adeus à super quinta das ofertas.", "A dieta deu lugar à hiper dose.",
                     "O convite foi enviado à newsletter do museu.", "A vaga coube à designer da oficina.",
                     "O prêmio foi dado à speaker da noite.", "A oficina agradeceu à trainee e à outsider."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), [])
                self.assertEqual(fixed(text), text)

    def test_adjectives_the_first_list_did_not_have(self):
        for text in ("A camada externa se une à ciliar.", "A fase polar se junta à apolar.",
                     "A cirurgia abdominal cedeu a vez à cardiopulmonar."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), [])
        self.assertEqual(crase("A rádio passou à veicular o boletim."), SUGGESTION)


class CraseBeforeAVerb(unittest.TestCase):
    def test_native_verbs_in_er_and_ir_are_still_errors(self):
        for text in ("O rio voltou à correr forte.", "A massa começou à crescer.", "O grupo chegou à romper o lacre.",
                     "Ela aprendeu à coser botões.", "O circo está prestes à partir.", "O chá começou à ferver."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), ERROR)

    def test_a_feminine_looking_word_after_the_verb_does_not_hide_the_error(self):
        for text in ("A ponte começou à ser usada em abril.", "O gato ficou à olhar para a janela.",
                     "O sino voltou à bater nesta semana.", "Ele se opõe à qualquer medida.",
                     "O grupo chegou à fazer cerâmica."):
            with self.subTest(text=text):
                self.assertEqual(crase(text), ERROR)

    def test_an_unlisted_word_before_a_feminine_noun_is_only_a_suggestion(self):
        # it may be an adjective the list does not have, so nothing is removed without a person
        text = "O vaqueiro começou à tomar limonada."
        self.assertEqual(crase(text), SUGGESTION)
        self.assertEqual(fixed(text), text)

    def test_the_plain_cases_do_not_change(self):
        self.assertEqual(crase("Ela começou à usar o carro novo."), ERROR)
        self.assertEqual(crase("As aulas valem à partir de março."), ERROR)
        self.assertEqual(crase("Fomos à lugar nenhum."), ERROR)
        self.assertEqual(crase("O relatório dá atenção à regular manutenção das bombas."), [])
        self.assertEqual(crase("O kit foi entregue à mulher da portaria."), [])


if __name__ == "__main__":
    unittest.main()
