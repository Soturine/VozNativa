"""v0.34: "Tem um diploma." is somebody having something, and "é difícil para mim aceitar" is the standard form: no warning."""
import unittest

from voznativa.diagnose import diagnose

RULES = ("ter_existential", "para_mim_infinitive")
HAVE = ("A cientista nasceu em Belém. Tem um diploma de química.", "O sítio fica no vale. Tem cerca de dois hectares.",
        "O pintor casou cedo. Teve quatro filhos.", "A regente mudou de cidade. Tinha medo que a esquecessem.",
        "O ator sumiu do palco. Tem recebido convites do exterior.", "O livro vendeu bem. Teve várias edições.",
        "A costureira voltou. Tinha descoberto que o tecido era falso.", "O museu reabriu. Tem sede no antigo mercado.",
        "O primo mora na serra. Tem ido lá?")
THERE_IS = ("Tem muita gente na praça.", "Tem gente que prefere o trem.", "Tem alguém aí?", "Teve quem reclamasse do preço.",
            "Tem médico que receita chá.", "Tem dias que o rio sobe.", "Teve uma vez que o circo não veio.", "Tem algo errado com o motor.",
            "Tem uma festa rolando na rua de cima. Tem uma briga rolando.", "Tem um cachorro ali.", "Tinha pessoas esperando desde cedo.")
STANDARD = ("É difícil para mim aceitar essa proposta.", "Foi uma honra para mim conhecer a poetisa.", "Era um sonho para mim cantar ali.",
            "Seria muito importante para mim terminar o curso.", "Foi mais fácil para mim explicar do que para eles.",
            "O dia foi longo para mim por causa do calor.")
SPOKEN = ("O gerente mandou o contrato para mim assinar.", "Trouxeram a lista pra mim conferir.", "Isso é para mim fazer amanhã?")


def _found(text, context=None):
    return [d["type"] for d in diagnose(text, context)["diagnostics"] if d["type"] in RULES]


class TerAndParaMim(unittest.TestCase):
    def test_somebody_having_something_is_not_a_warning(self):
        for text in HAVE:
            with self.subTest(text):
                self.assertEqual(_found(text), [])

    def test_there_is_still_warns(self):
        for text in THERE_IS:
            with self.subTest(text):
                self.assertEqual(_found(text), ["ter_existential"])

    def test_the_standard_form_with_para_mim_is_not_a_warning(self):
        for text in STANDARD:
            with self.subTest(text):
                self.assertEqual(_found(text), [])

    def test_para_mim_for_para_eu_still_warns(self):
        for text in SPOKEN:
            with self.subTest(text):
                self.assertEqual(_found(text), ["para_mim_infinitive"])


if __name__ == "__main__":
    unittest.main()
