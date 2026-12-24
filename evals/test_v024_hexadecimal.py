"""v0.24 F2: a hexadecimal literal that mixes digits and letters ("0x1F") is protected like the others.

"0xFF" and "0x10" were already read (an identifier; a number on each side of the "x"). "0x1F" was neither, so a
changed or missing address passed in silence.
"""
import unittest

from voznativa.compare import compare


def status(a, b):
    return compare(a, b)["status"]


class Hexadecimal(unittest.TestCase):
    A = "O registro 0x1F guarda o estado do sensor."

    def test_defect_changed_removed_added(self):
        self.assertEqual(status(self.A, self.A.replace("0x1F", "0x2F")), "fail")
        self.assertEqual(status(self.A, self.A.replace("0x1F ", "")), "fail")
        self.assertEqual(status(self.A.replace("0x1F ", ""), self.A), "fail")
        self.assertEqual(status(self.A, self.A.replace("0x1F", "0x10")), "fail")
        self.assertEqual(status("O erro 0x80070B está no log.", "O erro 0x80070C está no log."), "fail")

    def test_control_kept(self):
        self.assertEqual(status(self.A, "O estado do sensor é guardado pelo registro 0x1F."), "no_deterministic_issues")

    def test_control_scores_and_sizes(self):
        self.assertEqual(status("O time venceu por 1x0.", "O time venceu por 1 a 0."), "no_deterministic_issues")
        self.assertEqual(status("A foto é 3x4.", "A foto é 3 x 4."), "no_deterministic_issues")
        self.assertEqual(status("O time venceu por 1x0.", "O time venceu por 2x0."), "fail")


if __name__ == "__main__":
    unittest.main()
