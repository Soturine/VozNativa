"""v0.88: what people write in a hurry and passed unseen, because the word exists without the accent too."""
import unittest

from voznativa.diagnose import diagnose

FOUND = {
    "Eu carrego a lista no inicio do programa.": ("accent_in_context", "inicio", "início"),
    "Preciso de um diretório especifico para isso.": ("accent_in_context", "especifico", "específico"),
    "Ele guarda uma referencia do objeto.": ("accent_in_context", "referencia", "referência"),
    "O programa roda bem na maquina dele.": ("accent_in_context", "maquina", "máquina"),
    "Não ha nenhuma diferença entre os dois.": ("accent_in_context", "ha", "há"),
    "O arquivo já está la no servidor.": ("accent_in_context", "la", "lá"),
    "Troquei a senha, ai deu certo.": ("accent_in_context", "ai", "aí"),
    "Instalei o programa e esta funcionando.": ("esta_estar", "esta", "está"),
    "O problema e que ele não abre.": ("e_is", "e", "é"),
    "Todos os campos tem o mesmo nome.": ("plural_accent", "tem", "têm"),
    "Se alguém poder me ajudar, agradeço.": ("future_subjunctive", "poder", "puder"),
    "Se poderem ajudar, agradeço.": ("future_subjunctive", "poderem", "puderem"),
}
RIGHT = ("Eu inicio o servidor cedo.", "Quando especifico o tipo, funciona.", "Peço que analise o texto.", "Ele referencia o artigo dela.", "O agendador publica a data no canal.",
         "Li um livro em que a personagem canta.", "Comprou dez ha de terra.", "O fato e que nome ele deu?", "Ele passou, esta sendo a última vez.", "Para todos se poderem pronunciar, esperamos.", "Convém não se fazer isso.",
         "Dos dados vem a resposta.", "A praia é mais limpa do que os rios tem sido.", "O leite e seus derivados tem peso.", "Não sei se você saber o nome ajuda.", "O ponto fica ali e ai para i = 1.", "O OAuth especifica fluxos.", "Quem canta em lá maior canta la la la.")


class HurriedWriting(unittest.TestCase):
    def test_what_is_pointed_at(self):
        for text, (kind, words, fix) in FOUND.items():
            with self.subTest(text):
                self.assertIn((kind, words, fix), [(d["type"], d["text"], d.get("fix")) for d in diagnose(text)["diagnostics"]])
                self.assertEqual({d["action"] for d in diagnose(text)["diagnostics"]}, {"suggest"})

    def test_what_is_right_stays(self):
        for text in RIGHT:
            with self.subTest(text):
                self.assertEqual([(d["type"], d["text"]) for d in diagnose(text)["diagnostics"]], [])

    def test_what_an_older_rule_said_is_still_said(self):
        text = "Algumas páginas tem redirecionamentos, e o puppeteer ajuda."      # "puppeteer" looks like an old spelling
        self.assertIn("plural_accent", [d["type"] for d in diagnose(text)["diagnostics"]])


if __name__ == "__main__":
    unittest.main()
