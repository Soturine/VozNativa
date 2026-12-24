"""v0.24 F9: two readings found in a live session (L24-crase), where the right correction got two major alerts.

* "começa a partir de 12/04" was read as "start to depart": the lower bound was hidden behind an aspect that is not
  there, with or without the wrong accent;
* "começou à falar" was not read as "começou a falar", so correcting the accent changed the aspect.
"""
import unittest

from voznativa import signals
from voznativa.compare import compare


def labels(text):
    return [m.label for m in signals.markers(text)]


class StartingFrom(unittest.TestCase):
    def test_defect_a_partir_de_is_a_limit_not_an_event(self):
        for text in ("A reforma começa a partir de 12/04.", "O curso volta a partir de março.",
                     "A regra passou a partir do dia 3."):
            self.assertIn("quantifier.lower_bound", labels(text), text)
            self.assertFalse([x for x in labels(text) if x.startswith("aspect.")], text)

    def test_defect_losing_the_limit_is_named_as_such(self):
        report = compare("A reforma começa a partir de 12/04.", "A reforma começa em 12/04.")
        self.assertEqual([(i["code"], i["severity"]) for i in report["issues"]], [("quantifier_changed", "major")])


class WrongAccent(unittest.TestCase):
    PAIRS = ("A reforma começa {} partir de 12/04.", "Ele começou {} falar cedo.", "Ela voltou {} fazer o exame.",
             "O setor passou {} exigir a senha.", "Todos começaram {} se organizar.")

    def test_defect_the_correction_of_the_accent_raises_nothing(self):
        for text in self.PAIRS:
            report = compare(text.format("à"), text.format("a"))
            self.assertEqual(report["issues"], [], text)

    def test_the_aspect_is_still_compared(self):
        for wrong in ("a", "à"):
            report = compare(f"Ele começou {wrong} pagar a dívida.", "Ele pagou a dívida.")
            self.assertIn("aspect_changed", [i["code"] for i in report["issues"]], wrong)

    def test_control_a_noun_after_the_accent_is_not_an_event(self):
        for text in ("O time voltou à melhor fase.", "Ela passou à líder da turma o recado.", "Ele voltou à militar.",
                     "O caso voltou à escolar.", "Voltou à fazenda e passou à sala.", "O filme voltou à cor original."):
            self.assertFalse([x for x in labels(text) if x.startswith("aspect.")], text)


if __name__ == "__main__":
    unittest.main()
