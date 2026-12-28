"""v0.74: the "a" that lost its accent before one thing, and three slips that passed unseen, each beside a sentence that is right."""
import unittest

from voznativa.diagnose import diagnose


def said(text, kind, register="professional-formal"):
    return [(d["text"], d.get("fix")) for d in diagnose(text, {"register": {"value": register}})["diagnostics"] if d["type"] == kind]


class Crase(unittest.TestCase):
    def check(self, kind, slips, right):
        for text, form in slips.items():
            with self.subTest(text=text):
                self.assertIn(form, said(text, kind))
        for text in right:
            with self.subTest(text=text):
                self.assertEqual(said(text, kind), [])

    def test_a_noun_that_something_says_which_it_is(self):
        self.check("singular_crase", {"Quanto a história do bairro, falta contar o começo.": ("a", "à"), "Os dois pertencem a mesma turma.": ("a", "à"), "Devido a chuva da madrugada, a feira parou.": ("a", "à"),
                                      "O texto se refere a segunda reunião.": ("a", "à"), "Fizeram uma homenagem a cidade de Olinda.": ("a", "à"), "O sítio fica próximo a estação do trem.": ("a", "à")},
                   ["Quanto à história do bairro, falta contar o começo.", "Todos têm direito a educação de qualidade.", "Devido a chuva forte, a feira parou.", "Devido a problema da rede, o caixa parou.", "Devido a um defeito da bomba, faltou água.",
                    "Eu apoio a decisão da turma.", "Tanto o pai quanto a mãe do noivo vieram.", "É a gaveta à qual pertence a chave da porta.", "Tinha pela frente a favorita da prova.", "Isso mostra o quanto a área da pesquisa cresceu.",
                    "Ele se referiu a Ana de Souza.",
                    "Como no ano anterior a sede do clube mudou, houve festa.", "Receberam de volta a indiferença do prefeito.", "Desistiu devido a tamanha gravidade da doença.", "Vê como equivalentes a leitura do texto e a escrita."])

    def test_one_goes_to_a_place(self):
        self.check("singular_crase", {"Fomos a praia no domingo.": ("a", "à"), "Ele voltou cedo e vai a escola amanhã.": ("a", "à")},
                   ["Fomos à praia no domingo.", "Fomos até a praia no domingo.", "Voltamos a casa tarde.", "Vamos a Recife em maio.", "Vou a pé."])

    def test_a_distance_is_not_a_time(self):
        self.check("distance_a", {"A vila fica há 20 km da capital.": ("há", "a"), "Ela mora há duas quadras daqui.": ("há", "a"), "O barco afundou há cem metros da margem.": ("há", "a")},
                   ["A vila fica a 20 km da capital.", "Ela mora ali há dois anos.", "Há 20 km de estrada ruim.", "Na serra há 12 km de trilha."])

    def test_neither(self):
        self.check("tampouco", {"Ele não veio, e tão pouco avisou.": ("tão pouco", "tampouco"), "Não vi o filme nem tão pouco li o livro.": ("tão pouco", "tampouco")},
                   ["Não sabia que dormia tão pouco.", "Não veio, e tão pouco tempo depois ligou.", "É um lugar bonito e tão pouco conhecido.", "Ele não veio, tampouco avisou."])

    def test_the_short_participle(self):
        self.check("long_participle", {"O prêmio foi entregado ontem.": ("entregado", "entregue"), "As cartas foram entregadas cedo.": ("entregadas", "entregues"), "Ela foi elegida presidente.": ("elegida", "eleita"), "A porta foi abrida cedo.": ("abrida", "aberta")},
                   ["O prêmio foi entregue ontem.", "Eles tinham aceitado o convite.", "Havia gastado tudo.", "O valor foi pago."])

    def test_only_suggestions(self):
        for text, kind in (("Fomos a praia no domingo.", "singular_crase"), ("A vila fica há 20 km da capital.", "distance_a"), ("Ele não veio, e tão pouco avisou.", "tampouco"), ("O prêmio foi entregado ontem.", "long_participle")):
            with self.subTest(text=text):
                found = [d for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"] if d["type"] == kind]
                self.assertTrue(found)
                self.assertFalse([d for d in found if d["action"] == "auto_fix"])


if __name__ == "__main__":
    unittest.main()
