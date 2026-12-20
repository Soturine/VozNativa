"""The judge-qualification summary must not report an acceptance rate it could not have measured.

Integral round: two qualification runs were made without ``--relation``; the default ``unknown`` accepts
nothing by contract, so every legitimate pair came out "held" and the summary printed an acceptance rate
of 0.0, which reads as a judge that never accepts. Rejections stay meaningful under any relation;
acceptances do not.
"""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "v013_judge_qualification.py"
spec = importlib.util.spec_from_file_location("v013_judge_qualification", SCRIPT)
qual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qual)


def rows(relation):
    out = [{"id": "v", "label": "violation", "phenomenon": "p", "outcome": "rejected"},
           {"id": "a", "label": "legit", "phenomenon": "p", "outcome": "accepted"},
           {"id": "h", "label": "legit", "phenomenon": "p", "outcome": "held"}]
    if relation is not None:
        for r in out:
            r["relation"] = relation
    return out


class AcceptanceNeedsAnAcceptingRelation(unittest.TestCase):
    def test_accepting_relation_reports_the_rate(self):
        for relation in ("different_model", "different_provider", None):  # None: records before the field
            with self.subTest(relation=relation):
                legit = qual.summarize(rows(relation))["legit"]
                self.assertEqual(legit["accept_rate"], 0.5)
                self.assertNotIn("accept_rate_note", legit)

    def test_relation_that_accepts_nothing_reports_no_rate(self):
        for relation in ("unknown", "same_model", "same_agent"):
            with self.subTest(relation=relation):
                summary = qual.summarize(rows(relation))
                self.assertIsNone(summary["legit"]["accept_rate"])
                self.assertIn(relation, summary["legit"]["accept_rate_note"])
                self.assertEqual(summary["violations"]["false_accept_rate"], 0.0)  # rejections still count

    def test_a_run_without_relation_is_refused_before_any_call(self):
        with self.assertRaises(SystemExit):
            qual.main(["--out", "never-written.jsonl", "--judge-cmd", "echo"])
        self.assertFalse(Path("never-written.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
