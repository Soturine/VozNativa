"""v0.89: a foreign word nearby no longer silences a missing accent when the sentence is Portuguese beyond doubt."""
import unittest

from voznativa.diagnose import diagnose

SEEN = {
    "Eu nao posso usar isso aqui, mas ela pode.": "nao",
    "Fiz um exemplo no jsfiddle, porem ele não abriu quando testei.": "porem",
    "Desativei o firewall e também ja configurei os arquivos do meu computador.": "ja",
    "Não sei como trocar o conteudo da div quando alguém clica no botão.": "conteudo",
    "Tenho um site com varias divs, e preciso que uma delas não apareça.": "varias",
    "Preciso explicar o codigo quando for fazer a apresentação para uma turma.": "codigo",
    "Eu so quero trocar a imagem, mas não consigo.": "so",
    "Eu proprio já fiz isso no meu projeto, mas não ficou bom.": "proprio",
    "Ele não mostra o 4º digito quando eu uso isso no campo.": "digito",
    "A conversão deve ser feita digito a dígito, mas eu não consigo.": "digito",
    "O campo só aparece em um so lugar e não nos dois que eu preciso.": "so",
    "Eu tambem queria fazer isso no meu projeto, mas não consigo.": "tambem",
}
LEFT = (
    "Eu digito o endereço no meu navegador, mas ele não abre.",
    "Eu publico o texto quando ele ficar pronto, mas não hoje.",
    "Quando digito isso no meu navegador, ele não abre.",
    "Não sei qual comando serve para o meu so, mas vou procurar.",
    "Ele escreveu isso, and so on, mas não explicou o que era.",
    "A canção se chama La historia sin fin del mundo.",
    "Ele não conhece a planta Hosta vitoria nem a outra.",
)


class Accents(unittest.TestCase):
    def test_seen_beside_a_foreign_word(self):
        for text, word in SEEN.items():
            with self.subTest(text):
                found = [d for d in diagnose(text)["diagnostics"] if d["text"] == word]
                self.assertEqual([(d["type"], d["action"]) for d in found], [("missing_accent", "suggest")])

    def test_what_is_right_stays(self):
        for text in LEFT:
            with self.subTest(text):
                self.assertEqual([d["text"] for d in diagnose(text)["diagnostics"]], [])


if __name__ == "__main__":
    unittest.main()
