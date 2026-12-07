"""V011-GAP-01: 'nós' + third-person singular verb.

Formal text: an agreement error (ERROR_CONFIRMED, suggestion only, never auto-fixed:
the person may be representing speech on purpose). Informal chat: an acceptable
variant. Literary text: the author's choice. Controls are grammatical sentences
where 'nós' is followed by a singular verb that does not agree with it.
"""
import unittest

from voznativa.diagnose import diagnose, proofread


def ctx(genre):
    return {"genre": {"value": genre, "source": "declared"}} if genre else None


def found(text, genre=None):
    return [(d["type"], d["status"], d["action"]) for d in diagnose(text, ctx(genre))["diagnostics"]
            if d["type"] == "nos_agreement"]


class NosAgreement(unittest.TestCase):
    def test_formal_is_error_but_only_suggested(self):
        self.assertEqual(found("Nós vai entregar o relatório na sexta-feira.", "corporate"),
                         [("nos_agreement", "ERROR_CONFIRMED", "suggest")])
        self.assertEqual(found("Ontem nós foi ao banco resolver isso.", "corporate"),
                         [("nos_agreement", "ERROR_CONFIRMED", "suggest")])

    def test_informal_is_variant(self):
        self.assertEqual(found("nóis vai chegar mais tarde hj", "whatsapp"),
                         [("nos_agreement", "ACCEPTABLE_VARIANT", "suggest")])

    def test_literary_is_choice(self):
        self.assertEqual(found("— Nóis vai amanhã cedo pra roça — disse o velho.", "literary"),
                         [("nos_agreement", "LITERARY_CHOICE", "preserve")])

    def test_proofread_never_rewrites_it(self):
        text = "Nós vai entregar o relatório na sexta-feira."
        out = proofread(text, diagnose(text, ctx("corporate")), "PROOFREAD")
        self.assertEqual(out["text"], text)

    def test_controls_are_not_flagged(self):
        controls = [
            "Nós vamos entregar o relatório na sexta-feira.",
            "Para nós é difícil aceitar esse prazo.",            # object of a preposition
            "Entre nós ficou combinado que ninguém sairia.",
            "Nós é que pagamos a conta no fim do mês.",          # cleft 'é que'
            "Nós mesmos fizemos o levantamento.",
            "Nós dois chegamos cedo.",
            "Eles vieram até nós e foi uma surpresa.",           # 'nós' ends the clause
            "A nós cabe decidir o que fazer agora.",
        ]
        for text in controls:
            with self.subTest(text=text):
                self.assertEqual(found(text, "corporate"), [])

    def test_other_forms_of_nos(self):
        # 'nos' without accent is a clitic ('nos vai ajudar' = 'will help us')
        self.assertEqual(found("Ele nos vai ajudar amanhã.", "corporate"), [])


if __name__ == "__main__":
    unittest.main()
