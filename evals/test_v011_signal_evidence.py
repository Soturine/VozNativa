"""v0.11 audit A-04: a marker-count signal points to its evidence.

Replaying the gate over 127 real rewrites of the v0.10.5 fire trial, count-based signals
(``negation_changed``, ``causality_changed``, ``quantifier_changed``...) often came out with
``location: null`` and only "marker removed (17 -> 16)": in a heavy rewrite no aligned pair is similar
enough to localise it. A blocking signal that does not say where it comes from cannot be contested by
the judge or by a person. ``where`` lists the sentences holding the marker; it is evidence only and
never changes the severity, which still depends on ``location``.
"""
import unittest

from voznativa.compare import compare

ORIGINAL = "O cliente não aceitou a proposta porque o preço estava alto. Depois ele pediu outra reunião com a equipe."
HEAVY = "Achando o valor caro, o cliente recusou a oferta e marcou um novo encontro com o time."


def issue(report, code):
    return next(i for i in report["issues"] if i["code"] == code)


class SignalEvidence(unittest.TestCase):
    def test_removed_marker_without_location_names_the_source_sentence(self):
        neg = issue(compare(ORIGINAL, HEAVY), "negation_changed")
        self.assertIsNone(neg["location"])
        self.assertEqual(neg["where"]["side"], "source")
        self.assertIn("não aceitou", neg["where"]["sentences"][0])

    def test_added_marker_without_location_names_the_candidate_sentence(self):
        neg = issue(compare(HEAVY, ORIGINAL), "negation_changed")
        self.assertIsNone(neg["location"])
        self.assertEqual(neg["where"]["side"], "candidate")
        self.assertIn("não aceitou", neg["where"]["sentences"][0])

    def test_where_does_not_change_severity_or_status(self):
        report = compare(ORIGINAL, HEAVY)
        self.assertEqual(issue(report, "negation_changed")["severity"], "major")
        self.assertEqual(report["status"], "review_required")

    def test_localised_signal_keeps_location_and_has_no_where(self):
        cand = "O cliente aceitou a proposta porque o preço estava alto. Depois ele pediu outra reunião com a equipe."
        neg = issue(compare(ORIGINAL, cand), "negation_changed")
        self.assertIsNotNone(neg["location"])
        self.assertNotIn("where", neg)


if __name__ == "__main__":
    unittest.main()
