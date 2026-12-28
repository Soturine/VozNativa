"""v0.75: words that do not agree, the mood after "embora", and words written wrong, each beside a sentence that is right."""
import unittest

from voznativa import concord
from voznativa.diagnose import diagnose


def said(text, kind):
    return [(d["text"], d.get("fix")) for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"] if d["type"] == kind]


class Concord(unittest.TestCase):
    def check(self, kind, slips, right):
        for text, form in slips.items():
            with self.subTest(text=text):
                self.assertIn(form, said(text, kind))
        for text in right:
            with self.subTest(text=text):
                self.assertEqual(said(text, kind), [])

    def test_whose_things(self):
        self.check("owner_number", {"Li sua mensagens ontem.": ("sua", "suas"), "Guardei meu livros na estante.": ("meu", "meus"), "A sua respostas chegaram.": ("sua", None)},
                   ["Li suas mensagens ontem.", "Li sua mensagem ontem.", "Meu lápis sumiu.", "Seu pais moram longe.", "Perdi meu óculos.", "Vi seu Matias na praça.", "Por culpa nossa alojados ali, saíram cedo."])

    def test_enough_things(self):
        self.check("bastante_plural", {"Vieram bastante pessoas.": ("bastante", "bastantes"), "Ele fez bastante perguntas.": ("bastante", "bastantes")},
                   ["Vieram bastantes pessoas.", "Elas são bastante simples.", "São ruas bastante escuras.", "Elas foram bastante críticas da peça.", "Choveu bastante."])

    def test_a_thousand_is_masculine(self):
        self.check("thousand_gender", {"As milhares de cartas chegaram.": ("As", "Os"), "Falou às milhares de moradoras.": ("às", "aos"), "Vendeu duas milhões de peças.": ("duas", "dois")},
                   ["Os milhares de cartas chegaram.", "Vendeu duas mil peças.", "Foram milhares de cartas."])

    def test_how_long_it_has_been(self):
        self.check("ha_time", {"Estou aqui a quatro anos.": ("a", "há"), "Moro em Olinda a mais de 20 anos.": ("a", "há"), "O portão está quebrado a três semanas.": ("a", "há")},
                   ["Estou aqui há quatro anos.", "A vila está a dois dias de barco.", "Ele limita o trabalho extra a 360 horas por ano.", "O bicho vive apenas seis a oito meses.", "A estrela está a 41 anos-luz daqui.", "O prazo vai de dois a três meses."])

    def test_the_mood(self):
        self.check("subjunctive", {"Embora ele é novo, sabe muito.": ("é", "seja"), "Talvez ela vai amanhã.": ("vai", "vá"), "Caso existe alguma dúvida, ligue.": ("existe", "exista"), "É importante que o texto tem um título.": ("tem", "tenha"),
                                   "Quero que você faz o bolo.": ("faz", "faça"), "Embora os cavalos pode correr, ficam.": ("pode", None), "Embora está cansado, trabalha.": ("está", "esteja"), "Eu desejo que ele tem sorte.": ("tem", "tenha")},
                   ["Embora ele seja novo, sabe muito.", "Ela foi embora é cedo.", "Ele vai embora está tarde.", "O caso é grave.", "Para que é que serve a chave?", "Embora a data precisa seja incerta, foi no verão.", "É um desejo que pode se realizar.",
                    "Embora há poucas horas tenha chovido, faz sol.", "Eu já disse antes que é tarde.", "São cinco, ou antes que são seis.", "Embora São Vicente tenha praia, ela prefere a serra.", "Não acho que está certo.", "Falou do grande desejo que ele tem de viajar.", "Embora está rejeite a ideia, a outra aceita.", "É dito pouco antes que o número é maior.", "Assine a carta, caso o contrário é melhor esperar.", "Isso sugere que a porta está aberta."])

    def test_words_and_a_phrase(self):
        self.check("misspelling", {"O juíz chegou cedo.": ("juíz", "juiz"), "Faltam dois ítens na lista.": ("ítens", "itens"), "Infelismente a chuva parou a festa da vila.": ("Infelismente", "Infelizmente"), "Quem fez isso está infrigindo a regra.": ("infrigindo", "infringindo")},
                   ["O juiz chegou cedo.", "Faltam dois itens na lista."])
        self.check("connective", {"Isso é uma perca de tempo.": ("perca", "perda")}, ["Não perca tempo.", "Não perca de vista o prazo.", "É uma perda de tempo."])

    def test_the_mood_put_right_is_not_another_time(self):
        from voznativa.compare import compare

        def asked(a, b):
            return [i["code"] for i in compare(a, b)["issues"] if i["code"] == "tense_changed"]
        self.assertEqual(asked("Embora ele é novo na oficina, sabe muito.", "Embora ele seja novo na oficina, sabe muito."), [])
        self.assertEqual(asked("Caso estão pintando o muro, avise.", "Caso estejam pintando o muro, avise."), [])
        self.assertTrue(asked("Ele é novo na oficina e sabe muito.", "Ele será novo na oficina e saberá muito."))

    def test_only_suggestions(self):
        for text in ("Li sua mensagens ontem.", "Vieram bastante pessoas.", "As milhares de cartas chegaram.", "Embora ele é novo, sabe muito.", "Isso é uma perca de tempo."):
            with self.subTest(text=text):
                found = diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]
                self.assertTrue(found)
                self.assertFalse([d for d in found if d["action"] == "auto_fix"])

    def test_what_the_second_reading_showed(self):
        for text in ("Embora há cerca de quinze anos que ele saiu, a casa está igual.", "Só peço que dá próxima vez avise.", "A vila está localizada a duas horas ao norte da capital."):
            self.assertEqual(concord.find(text), [], text)


if __name__ == "__main__":
    unittest.main()
