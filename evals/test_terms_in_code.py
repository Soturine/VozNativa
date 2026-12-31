"""A term inside code is not a word to replace.

``anglicism_out_of_domain`` pointed at "POST /api/v1/pedidos" in a code block of a software project's documentation and
offered 'post' in its place. Code is a protected value. It still tells the domain of the text.

Sentences invented. Defect tests fail on 0.110.0rc1; controls pass on both.
"""
import unittest

from voznativa.ptbr import findings


def anglicisms(text):
    return [f["text"] for f in findings(text, genre="unknown") if f["id"] == "anglicism_out_of_domain"]


class CodeIsNotProse(unittest.TestCase):
    def test_defect_term_in_a_code_block(self):
        self.assertEqual(anglicisms("O cliente cria o pedido assim:\n\n```text\nPOST /api/v1/pedidos\n```\n\nDepois consulta."), [])

    def test_defect_term_in_inline_code(self):
        self.assertEqual(anglicisms("O cliente cria o pedido com `POST /pedidos` e depois consulta o estado."), [])

    def test_control_the_same_term_in_prose(self):
        text = "A equipe publicou um post sobre o pedido e depois consultou o estado."
        self.assertEqual(anglicisms(text), ["post"])

    def test_control_code_still_tells_the_domain(self):
        text = "Rode `git branch`, faça o `deploy` do `backend` e avise a equipe. O deploy leva dez minutos."
        self.assertEqual(anglicisms(text), [])


if __name__ == "__main__":
    unittest.main()
