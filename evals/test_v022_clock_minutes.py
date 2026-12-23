"""v0.22 O1: a clock time written "14h30min" was invisible to the gate.

Found by the first measure on transcribed speech (Câmara dos Deputados, stenographers' style): the offline campaign
changed "9h38min" to "16h38min" and the comparison answered ``no_deterministic_issues``. The time pattern read "14h30"
only when nothing followed, and no other pattern took the rest, so the span did not exist: changing it, or cutting it,
passed. Minutes and seconds glued together ("2min10s") had the same hole. Sentences are invented.
"""
import unittest

from voznativa.compare import compare

SENTENCE = "A visita ao farol começa às {} e termina antes do almoço, com o guia da cooperativa."


def status(a, b, sentence=SENTENCE):
    return compare(sentence.format(a), sentence.format(b))["status"]


class ClockWithMinutes(unittest.TestCase):
    def test_defect_a_changed_hour_or_minute_is_caught(self):
        for a, b in (("9h38min", "16h38min"), ("14h30min", "14h45min"), ("14h30 min", "15h30 min"),
                     ("20h10m", "20h40m"), ("8h05min", "8h50min"), ("14h30min.", "14h35min.")):
            self.assertEqual(status(a, b), "fail", (a, b))

    def test_defect_a_time_that_disappears_is_caught(self):
        a = "A visita ao farol começa às 9h38min, com o guia da cooperativa."
        self.assertEqual(compare(a, "A visita ao farol começa, com o guia da cooperativa.")["status"], "fail")

    def test_the_same_time_in_another_style_is_the_same_time(self):
        for a, b in (("14h30min", "14h30"), ("14h30min", "14:30"), ("14h30", "14h30 min"), ("9h05min", "9:05")):
            self.assertNotIn(status(a, b), ("fail", "review_required"), (a, b))

    def test_defect_long_durations_and_seconds(self):
        s = "A travessia do canal levou {} na maré baixa, segundo o caderno do barqueiro."
        for a, b in (("26h15min", "36h15min"), ("2min10s", "3min10s"), ("2min10s", "2min40s"),
                     ("1h02min10s", "1h02min50s")):
            self.assertEqual(status(a, b, s), "fail", (a, b))

    def test_control_nothing_else_moves(self):
        self.assertEqual(status("14h30", "14h45"), "fail")
        self.assertEqual(status("9h", "10h"), "fail")
        self.assertNotIn(status("9h38min", "9h38min"), ("fail", "review_required"))
        self.assertNotIn(compare("O muro tem 30min de caminhada até o cais.",
                                 "O muro tem 30 min de caminhada até o cais.")["status"], ("fail", "review_required"))


if __name__ == "__main__":
    unittest.main()
