"""v0.65: words put for others that look or sound like them. Every sentence here is invented."""
import unittest

from voznativa.compare import compare
from voznativa.diagnose import diagnose, proofread

FOUND = {                                                                # sentence: (type, what is wrong, the form offered)
    "A ponte esta sendo pintada.": ("esta_estar", "esta", "está"),
    "O portão já esta fechado.": ("esta_estar", "esta", "está"),
    "A praça que esta em obras reabre hoje.": ("esta_estar", "esta", "está"),
    "O jogo foi bom, mais ele não gostou.": ("mais_mas", "mais", "mas"),
    "Mais eu não fui à feira.": ("mais_mas", "Mais", "Mas"),
    "O caminho não e possível de carro.": ("e_is", "e", "é"),
    "Isso não e verdade.": ("e_is", "e", "é"),
    "A chuva não tem nada haver com o atraso.": ("a_ver", "haver", "a ver"),
    "O livro trás uma receita antiga.": ("tras_traz", "trás", "traz"),
    "O gato ficou para traz.": ("tras_traz", "traz", "trás"),
    "A loja abriu mais cedo afim de vender mais.": ("fixed_expression", "afim", "a fim"),
    "Concerteza vai chover.": ("fixed_expression", "Concerteza", "Com certeza"),
    "O guarda interviu na briga.": ("fixed_expression", "interviu", "interveio"),
    "O horário muda apartir de junho.": ("fixed_expression", "apartir", "a partir"),
    "Os vizinhos deve chegar cedo.": ("verb_agreement", "deve", "devem"),
    "Elas vai ao mercado.": ("verb_agreement", "vai", "vão"),
    "Os moradores da rua tem um plano.": ("plural_accent", "tem", "têm"),
    "Vizinhos tem direito a voto.": ("plural_accent", "tem", "têm"),
}
RIGHT = (
    "Venceu a prova, esta sendo a primeira medalha dela.", "Ele perguntou e esta sorrindo respondeu.", "Quero esta em particular.", "Nesta casa esta entrada fica fechada.",
    "Quanto maior a casa, mais ele gasta.", "Não só canta, mais eu diria que encanta.", "Comeu mais que o irmão.", "Disse que não e a moça saiu.", "Respondeu sim ou não e uma razão.", "Os livros pode ser que cheguem.",
    "Neves tem dois filhos.", "Wells tem dois filhos.", "Morales tem razão.", "Em casos como esta em que a ponte cai, ligue.", "Há palavras mais longas do que esta na lista.", "Saiu o livro Por Encima de Todo.", "Os temas eram espada e poesia.", "Falou do não e uma parte riu.", "Ouvimos o Grande Serão organizado pela rádio.", "Ela nasceu em Trás os Montes.", "Os segredos de quem tem barco são poucos.", "A vila como todas as vilas possui uma praça.", "Os atrasos são devido à chuva.", "Tenho, aliás, mais o que fazer.",
    "Deve haver com urgência uma reunião.", "Ele correu para trás o tempo todo.", "Por trás das cortinas havia um gato.", "Ele é afim do teatro.", "A praça encima o morro.",
    "Foram rápida e profundamente mudados.", "Os guardas foram soldado e capitão.", "Foi realizada duas vezes.", "Foi feita as pressas.", "Os alunos é que pagam.", "Todos os dias tem feira.",
    "Os dados que o setor tem são antigos.", "Mas tem gente que gosta.", "O programa Agora Tem Vagas abriu.", "As vezes tem festa.", "Uma das regras da casa tem exceção.", "O dono dos barcos do porto tem pressa.",
)
TYPES = {kind for kind, _, _ in FOUND.values()}


class Mixups(unittest.TestCase):
    def test_defect_each_one_is_seen_with_its_form(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                self.assertEqual([expected], [(d["type"], d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"]])

    def test_right_sentences_are_left_alone(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([], [(d["type"], d["text"]) for d in diagnose(text)["diagnostics"] if d["type"] in TYPES])

    def test_all_are_suggestions_and_nothing_changes_alone(self):
        for text in FOUND:
            with self.subTest(text):
                report = diagnose(text)
                self.assertEqual({"suggest"}, {d["action"] for d in report["diagnostics"]})
                self.assertEqual(text, proofread(text, report, "PROOFREAD")["text"])

    def test_the_text_with_the_form_offered_passes_the_comparison(self):
        for text in FOUND:
            with self.subTest(text):
                at = diagnose(text)["diagnostics"][0]
                self.assertNotEqual("fail", compare(text, text[:at["start"]] + at["fix"] + text[at["end"]:])["status"])

    def test_defect_a_cause_put_in_the_plural_is_the_same_cause(self):
        self.assertEqual("no_deterministic_issues", compare("Os atrasos são ocasionado por obras.", "Os atrasos são ocasionados por obras.")["status"])
        self.assertEqual("no_deterministic_issues", compare("Os gastos são gerado por obras.", "Os gastos são gerados por obras.")["status"])

    def test_the_form_that_fits_after_a_helping_verb(self):
        self.assertEqual(["estar"], [d.get("fix") for d in diagnose("Você pode esta enviando a foto.")["diagnostics"]])

    def test_defect_a_word_that_looks_like_a_name_gets_no_form(self):
        found = [(d["type"], d.get("fix")) for d in diagnose("Ela viu o programa Tô Afim de Saber na praça.")["diagnostics"]]
        self.assertEqual([("fixed_expression", None)], found)

    def test_an_old_book_keeps_its_spelling(self):
        old = "Então ella olhou para traz, afim de ver a aldeia, e chorou pela mãe que ficára."
        self.assertFalse({"fixed_expression", "tras_traz"} & {d["type"] for d in diagnose(old)["diagnostics"]})
        self.assertIn("fixed_expression", {d["type"] for d in diagnose("Ela parou afim de ver a aldeia.")["diagnostics"]})

    def test_defect_the_first_word_after_the_marks_of_a_reply_is_not_a_name(self):
        self.assertEqual("no_deterministic_issues", compare("::Derrepente a luz caiu.", "::De repente a luz caiu.")["status"])
        self.assertEqual("no_deterministic_issues", compare("*Derrepente a loja fechou.", "*De repente a loja fechou.")["status"])


if __name__ == "__main__":
    unittest.main()
