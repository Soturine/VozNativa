"""v0.72: the small word that does not fit the verb or the noun beside it, each beside a sentence that is right."""
import unittest

from voznativa.diagnose import diagnose


def said(text, kind):
    return [(d["text"], d.get("fix")) for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"] if d["type"] == kind]


class Usage(unittest.TestCase):
    def check(self, kind, slips, right):
        for text, form in slips.items():
            with self.subTest(text=text):
                self.assertIn(form, said(text, kind))
        for text in right:
            with self.subTest(text=text):
                self.assertEqual(said(text, kind), [])

    def test_a_case_is_not_a_place(self):
        self.check("time_where", {"Há casos onde a chuva atrasa a colheita.": ("onde", "em que"), "Foi uma época onde ninguém trancava a porta.": ("onde", "em que")},
                   ["Vi a casa onde o ferreiro morava.", "Mudou-se aos cinco anos onde o pai trabalhava.", "O sítio era onde ficavam os cavalos.", "Neste momento onde estou faz frio.", "E nesse caso onde guardo a chave?",
                    "Viveu nos Alpes Baixos mais de uma década onde foi pastora.", "Voltou à Holanda neste último ano onde trabalhou como padeiro.", "É o lugar ou situação onde vale tudo.", "Havia hortas, regadas nos fins de semana onde cresciam couves."])

    def test_it_was_me(self):
        self.check("it_was_me", {"Não foi eu que abri o portão.": ("foi", "fui"), "Foi nós que pintamos o muro.": ("Foi", "Fomos"), "É eu quem cuida da horta.": ("É", "Sou")},
                   ["Fui eu que abri o portão.", "Era eu quem cuidava da horta.", "Foi ele que me chamou."])

    def test_one_likes_of_something(self):
        self.check("missing_de", {"Escolha as canções que você gosta.": ("que", "de que"), "Achei algo que eu gosto, enfim.": ("que", "de que"), "Este é o quadro que eu mais gosto.": ("que", "de que"), "É uma coisa que eu gostei e respeitei muito.": ("que", None)},
                   ["Acho que ele não gosta.", "O que mais gostei foi o bolo.", "As pessoas que gostam compram.", "São canções de que eu gosto.", "São canções que eu gosto de ouvir.", "Nós esperamos que você goste.", "Uma coisa que eu gosto é de andar descalço.", "Gravou \"O samba que eu gosto\" em casa.", "Mesmo que eles gostem, fica assim.",
                    "Foi por esses motivos que eu gostei muito desse passeio."])

    def test_half_before_a_quality(self):
        self.check("half_adverb", {"A sala ficou meia escura.": ("meia", "meio"), "A explicação é meia confusa.": ("meia", "meio")},
                   ["Ela correu meia maratona.", "A reunião é meia hora antes.", "O gol foi do meia direita.", "A sala ficou meio escura."])

    def test_mal_and_its_hyphen(self):
        self.check("written_apart", {"O vizinho mal educado não respondeu.": ("mal educado", "mal-educado"), "Foi um mal entendido.": ("mal entendido", "mal-entendido"), "A viagem foi mal sucedida.": ("mal sucedida", "malsucedida")},
                   ["A frase foi mal entendida pelo grupo.", "O recado foi mal entendido.", "O quadro ficou mal pendurado."])

    def test_to_prefer(self):
        self.check("verb_government", {"Prefiro o chá do que o café.": ("do que o", None), "Ela prefere andar do que correr.": ("do que", None), "Prefiro viver no campo do que na cidade.": ("do que", None)},
                   ["Prefiro um livro mais curto do que este.", "Prefiro o chá ao café.", "Preferem águas mais quentes do que 20 °C."])

    def test_the_same_sentence_written_as_it_should(self):
        from voznativa.compare import compare
        self.assertEqual(compare("A viagem foi colocada na lista em abril, sendo mal sucedida, por falta de barco.", "A viagem foi colocada na lista em abril, sendo malsucedida, por falta de barco.")["status"], "no_deterministic_issues")

    def test_only_suggestions_and_quiet_beside_verse(self):
        for text in ("Há casos onde a chuva atrasa.", "Não foi eu que abri.", "Escolha as canções que você gosta.", "A sala ficou meia escura."):
            with self.subTest(text=text):
                self.assertFalse([d for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"] if d["action"] == "auto_fix"])


if __name__ == "__main__":
    unittest.main()
