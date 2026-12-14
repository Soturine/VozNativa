"""Line wrapping inside a paragraph does not change what a marker means (v0.12, found by the offline campaign).

Capability (metamorphic): re-wrapping the lines of a paragraph (the benign change of the v0.10.5 campaign)
never changes the marker profile, so it never raises a gate signal. rc1 broke it on two real public-domain
texts: the homograph context of V011-GAP-31 treated a single line break as a sentence start, so a word that
ended one line and the homograph that began the next were read apart ("se era / preciso," counted as
necessity only when wrapped; "No / segundo," counted as attribution only when wrapped). Benign false alarms
in the campaign went from 1 (v0.10.5) to 3 (rc1); one of them was a critical failure.

Sentences here are synthetic. A blank line (paragraph break) and sentence punctuation stay boundaries."""
import unittest

from voznativa import signals
from voznativa.compare import compare

WRAPPED = [
    "O mutirão terminou cedo, e se era\npreciso, voltavam no domingo.",
    "Choveu muito no\nsegundo semestre, e a horta resistiu.",
    "A colheita foi\nsalvo engano a maior do ano.",
    "A planilha ficou com o cálculo\npreciso que a tesouraria pediu.",
]


def joined(text: str) -> str:
    return " ".join(text.split())


class WrapInvariance(unittest.TestCase):
    def test_wrapping_never_changes_the_marker_profile(self):
        for text in WRAPPED:
            with self.subTest(text=text):
                self.assertEqual(signals.profile(text), signals.profile(joined(text)))

    def test_rewrapping_a_paragraph_raises_no_signal(self):
        for text in WRAPPED:
            with self.subTest(text=text):
                report = compare(text, joined(text))
                self.assertEqual([i["code"] for i in report["issues"] if i["severity"] != "info"], [])

    def test_a_paragraph_break_and_punctuation_still_start_a_sentence(self):
        # "Segundo" opening a sentence keeps its attribution reading after a period or a blank line.
        for text in ("Choveu no fim de semana.\nSegundo a previsão, volta a chover.",
                     "Choveu no fim de semana\n\nSegundo a previsão, volta a chover."):
            with self.subTest(text=text):
                self.assertIn("attribution.source", signals.profile(text))


if __name__ == "__main__":
    unittest.main()
