"""v0.57: slips of agreement and of "a" that the diagnosis did not see. Every sentence here is invented."""
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread

FOUND = {                                                                # sentence: (type, what is wrong, the form offered)
    "A feira atrasou devido o mau tempo na serra.": ("devido_a", "o", "ao"),
    "A balsa parou devido as chuvas da semana.": ("devido_a", "as", "às"),
    "Devido os buracos da estrada, o ônibus atrasou.": ("devido_a", "os", "aos"),
    "Ela se mudou para a vila a dois anos atrás.": ("ha_time", "a", "há"),
    "Não vejo o ferreiro a muito tempo.": ("ha_time", "a", "há"),
    "As oficinas usam os mesmo moldes de barro.": ("plural_agreement", "mesmo", "mesmos"),
    "Surgiram ali as primeira padarias da rua.": ("plural_agreement", "primeira", "primeiras"),
    "Uma vez definida as rotas, o ônibus partiu.": ("participle_agreement", "definida", "definidas"),
    "Dado os resultados da colheita, o preço subiu.": ("participle_agreement", "Dado", "Dados"),
    "Depois de lavado as peças, guarde o torno.": ("participle_agreement", "lavado", "lavadas"),
    "Na vila existe muitos ateliês.": ("verb_agreement", "existe", "existem"),
}
RIGHT = (
    "É devido o pagamento do aluguel.", "Será devido o benefício em caso de doença.", "O valor devido os sócios já pagaram.", "A feira atrasou devido ao mau tempo.",
    "A média caiu em relação a duas semanas atrás.", "A tradição remonta a muitos anos atrás.", "O pote tem de 20 a 30 mil anos atrás de si.", "Daqui a muito tempo ninguém lembra.",
    "O forno mais antigo foi datado a 5 mil anos atrás.", "As primeira e segunda etapas acabaram.", "O valor das outra será somado.", "Eles tinham dado os livros à escola.",
    "Dados os resultados, o preço subiu.", "Existe muitas vezes uma saída.", "Existem muitos ateliês na vila.", "Ordene as segundo a cor.",
)
TYPES = {kind for kind, _, _ in FOUND.values()}


class Slips(unittest.TestCase):
    def test_defect_each_one_is_seen_once_with_its_form(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                self.assertEqual([expected], [(d["type"], d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"]])

    def test_right_sentences_are_left_alone(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([], [d for d in diagnose(text)["diagnostics"] if d["type"] in TYPES])

    def test_only_devido_is_put_right_alone(self):
        for text, (kind, _, fix) in FOUND.items():
            with self.subTest(text):
                mended = proofread(text, diagnose(text), "PROOFREAD")["text"]
                self.assertEqual(kind == "devido_a", mended != text)
                self.assertNotEqual("fail", compare(text, mended)["status"])

    def test_first_conference_what_is_no_slip(self):
        """The nine participles and the hours that were wrong, in sentences of our own."""
        for text in ("O sino tocou cedo, dado os padeiros se recusarem a abrir.",
                     "Prefiro esperar, visto os prazos para isso são curtos.",
                     "Depois de iniciada as obras já estavam pagas.",
                     "O livro cita o fato de ter mais uma vez cobrado os moleiros.",
                     "A oficina havia trocado o telhado e, em dois dias, concluído as portas.",
                     "Só serás bom oleiro daí a muito tempo.",
                     "A espera varia de alguns meses a muitos anos.",
                     "A lenda quer remeter a 2000 anos atrás."):
            with self.subTest(text):
                self.assertEqual([], [d for d in diagnose(text)["diagnostics"] if d["type"] in TYPES])

    def test_first_conference_a_clause_after_devido_is_only_suggested(self):
        text = "Ontem, devido o forno quebrou de novo, não houve pão."
        self.assertEqual([("devido_a", "suggest", "ao")], [(d["type"], d["action"], d["fix"]) for d in diagnose(text)["diagnostics"]])

    def test_first_conference_what_is_put_right_passes_the_comparison(self):
        """A text all between quotation marks is the text to review, and `compare` still holds its words."""
        text = "“A feira fechou devido o temporal da semana, e o padeiro perdeu a massa toda.”"
        self.assertEqual([("devido_a", "suggest", "ao")], [(d["type"], d["action"], d["fix"]) for d in diagnose(text)["diagnostics"]])
        accent = "“Os alunos voltaram à estudar cedo.”"
        mended = proofread(accent, diagnose(accent), "PROOFREAD")["text"]
        self.assertNotEqual(accent, mended)
        self.assertNotEqual("fail", compare(accent, mended)["status"])

    def test_a_quotation_and_a_story_keep_their_words(self):
        said = "O dono disse: “A feira fechou devido as chuvas da semana.”"
        self.assertEqual(said, proofread(said, diagnose(said), "PROOFREAD")["text"])
        story = diagnose("A feira fechou devido as chuvas.", {"genre": {"value": "literary", "source": "explicit"}})
        self.assertEqual(["preserve"], [d["action"] for d in story["diagnostics"]])


if __name__ == "__main__":
    unittest.main()
