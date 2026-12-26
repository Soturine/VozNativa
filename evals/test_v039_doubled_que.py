"""v0.39 (C10): "disse que que há" was never named, for the sake of "o que que é isso?". Now only the spoken form is left alone."""
import unittest

from voznativa.diagnose import diagnose, proofread

SPOKEN = ("O que que a baiana leva na cesta.", "Não sei o que que houve com o barco.", "Perguntou por que que a ponte caiu.",
          "Que que você achou do barco?", "Falou do que que gosta.", "Ela riu: “Que que eu faço agora”.", "De que que adianta correr?",
          "— Que que há, vizinho.")
SLIPS = ("O fiscal disse que que há risco na ponte.", "A lancha que que levava o sal afundou.", "Uma vez que que choveu, a feira parou.",
         "O mestre pediu calma, que que o barco virava.", "Saiu no dia em que que a ponte caiu. Voltou depois?")


def named(text, context=None):
    return [d for d in diagnose(text, context)["diagnostics"] if d["type"] == "repeated_word"]


class DoubledQue(unittest.TestCase):
    def test_the_spoken_form_is_left_alone(self):
        for text in SPOKEN:
            with self.subTest(text):
                self.assertEqual(named(text), [])

    def test_the_slip_is_suggested_and_never_fixed(self):
        for text in SLIPS:
            with self.subTest(text):
                self.assertEqual([d["action"] for d in named(text)], ["suggest"])
                self.assertEqual(proofread(text, diagnose(text), "PROOFREAD")["text"], text)

    def test_informal_and_literary_text_are_left_alone(self):
        for context in ({"register": {"value": "colloquial", "source": "explicit"}}, {"genre": {"value": "literary", "source": "explicit"}}):
            with self.subTest(context):
                self.assertEqual(named(SLIPS[0], context), [])


if __name__ == "__main__":
    unittest.main()
