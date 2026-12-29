"""v0.87: everyday slips that passed unseen when they were planted in published sentences."""
import unittest

from voznativa.diagnose import diagnose

FOUND = {
    "A cidade tornou se famosa.": ("clitic_hyphen", "tornou se", "tornou-se"),
    "Trata se de um caso raro.": ("clitic_hyphen", "Trata se", "Trata-se"),
    "Percebe se que o problema é grave.": ("clitic_hyphen", "Percebe se", "Percebe-se"),
    "As imagens encontram se protegidas.": ("clitic_hyphen", "encontram se", "encontram-se"),
    "A lei que tornou se famosa caiu.": ("clitic_hyphen", "tornou se", None),
    "Já existe outros artigos sobre isso.": ("verb_first", "existe", "existem"),
    "Não existe provas contra ele.": ("verb_first", "existe", "existem"),
    "Fui lá ontem a tarde.": ("lost_crase", "a", "à"),
    "As vezes, ele chora.": ("lost_crase", "As", "Às"),
    "Estou a disposição para ajudar.": ("lost_crase", "a", "à"),
    "As bases foram feita por ele.": ("participle_number", "feita", "feitas"),
    "Em 1991 eles foi para a escola.": ("verb_agreement", "foi", "foram"),
    "O vilarejo esta em festa.": ("esta_estar", "esta", "está"),
    "O problema e que ele não veio.": ("e_is", "e", "é"),
    "Isso e muito ruim.": ("e_is", "e", "é"),
    "Os outros tem razão.": ("plural_accent", "tem", "têm"),
    "O filme é bom, mais acabou cedo.": ("mais_mas", "mais", "mas"),
    "Porque eu não posso entrar?": ("why_form", "Porque", "Por que"),
    "Ele comprou pão envez de bolo.": ("fixed_expression", "envez", "em vez"),
    "O proceço foi longo.": ("misspelling", "proceço", "processo"),
    "Não esqueça-se de votar.": ("pronoun_place", "esqueça-se", "se esqueça"),
}
RIGHT = ("Ele perguntou se que dia era.", "Ele pode se tornar médico.", "Não sei onde ele encontra se procurar.", "A mudança se deve ao frio.", "Para eles é difícil.",
         "Dar créditos a elas é importante.", "O gerente falou com eles e está bem.", "Hoje a noite é nossa.", "Todas as vezes, ele vence.", "Ele aprovou a medida que proíbe o fumo.",
         "O artigo existe noutras línguas.", "Existe apenas um caso.", "Ainda existe ônibus na rua.", "Eles são feito cão e gato.", "O problema e que solução ele deu?",
         "Fora o povo, mais ninguém tem esse direito.", "Conheço eles faz algum tempo.", "Na escola esta semana tem aula.",
         "Eles saíram quando a chama se apagou.", "Só falta termos o açúcar.", "O lago existe graças a uma planície.", "Já existe Acadêmicos de Niterói.", "Ele negou o fato e que a ajuda veio.",
         "Este é, em alguns aspectos, mais preciso.", "Mesmo você citando elas não é possível conferir.")


class EverydaySlips(unittest.TestCase):
    def test_what_is_pointed_at(self):
        for text, (kind, words, fix) in FOUND.items():
            with self.subTest(text):
                got = [(d["type"], d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"]]
                self.assertIn((kind, words, fix), got)

    def test_what_is_right_stays(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([(d["type"], d["text"]) for d in diagnose(text)["diagnostics"]], [])

    def test_nothing_is_corrected_by_itself(self):
        for text in FOUND:
            with self.subTest(text):
                self.assertEqual({d["action"] for d in diagnose(text)["diagnostics"]}, {"suggest"})


if __name__ == "__main__":
    unittest.main()
