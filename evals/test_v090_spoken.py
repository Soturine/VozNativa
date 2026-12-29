"""v0.90: slips of who writes as one speaks: "referente a linha", "o código em baixo", "um projeto aonde uso", "haviam erros"."""
import unittest

from voznativa.diagnose import diagnose

FOUND = {
    "O erro é referente a linha 22 do código.": ("singular_crase", "a", "à"),
    "Eu não tenho acesso a função que gera o arquivo.": ("singular_crase", "a", "à"),
    "A página trava devido a quantidade de pedidos.": ("singular_crase", "a", "à"),
    "Cheguei a conclusão de que o erro é meu.": ("singular_crase", "a", "à"),
    "Estou a procura de uma solução.": ("lost_crase", "a", "à"),
    "O programa as vezes demora a abrir.": ("lost_crase", "as vezes", "às vezes"),
    "Você viu que o código em baixo não funciona?": ("connective", "em baixo", "embaixo"),
    "O exemplo a cima não abre.": ("word_division", "a cima", "acima"),
    "Tenho um projeto aonde uso esse programa.": ("onde_aonde", "aonde", "onde"),
    "Vi no registro que haviam erros de leitura.": ("existential_haver", "haviam", "havia"),
    "Se houverem mudanças, eu aviso.": ("existential_haver", "houverem", "houver"),
    "Neste site existe vários campos iguais.": None,
    "Dentro da pasta existe outras pastas.": ("verb_first", "existe", "existem"),
    "Não sei se isso e possível.": ("e_is", "e", "é"),
    "Ele copia a lista ao invez de usar a original.": ("misspelling", "invez", "invés"),
}
RIGHT = (
    "Quando eu acesso a página, ela abre.", "O preço é referente a cada linha.", "Ele estava a procurar uma solução.", "Aonde você vai agora?", "Não sei aonde ele quer chegar.",
    "Os alunos haviam chegado cedo.", "Eles haviam muitas vezes pedido ajuda.", "Se isso existe, muitos não sabem.", "Existe muitas vezes um erro aqui.", "Um relevo em baixo contraste.", "O sinal vem em baixo nível.",
    "Ele está comigo aonde quer que eu vá.", "A questão a que se refere a primeira nota é outra.", "O código em baixo não funciona.",
    "O utilizador vê o ficheiro lá em baixo.", "Contei todas as vezes que ele caiu.", "Repetiu as vezes necessárias.", "Fui de cima a baixo.", "Falou sobre isso e muito mais.", "Isso e muito mais você vê aqui.",
)


class Spoken(unittest.TestCase):
    def test_what_is_pointed_at(self):
        for text, expected in FOUND.items():
            with self.subTest(text):
                found = diagnose(text)["diagnostics"]
                self.assertTrue(found)
                if expected:
                    self.assertIn(expected, [(d["type"], d["text"], d.get("fix")) for d in found])

    def test_what_is_right_stays(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([(d["type"], d["text"]) for d in diagnose(text)["diagnostics"]], [])


if __name__ == "__main__":
    unittest.main()
