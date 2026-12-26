"""v0.12: the round's qualification record is evidence (V011-GAP-30 applied before the final CI).

docs/releases/v0.12/QUALIFICATION.md receives the result of the final CI and of qualify after the code is
frozen; it must not count as a code change. The other v0.12 documents stay non-evidence."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ci_evidence_v012", ROOT / "scripts" / "ci_evidence.py")
ci = importlib.util.module_from_spec(spec)
sys.modules["ci_evidence_v012"] = ci
spec.loader.exec_module(ci)
is_evidence = ci.is_evidence_path


class V012EvidencePaths(unittest.TestCase):
    def test_qualification_is_evidence(self):
        self.assertTrue(is_evidence("docs/releases/v0.12/QUALIFICATION.md"))

    def test_other_round_documents_are_not(self):
        for path in ("docs/releases/v0.12/PLAN.md", "docs/releases/v0.12/TRACEABILITY.md",
                     "docs/releases/v0.12/RESEARCH.md", "docs/releases/v0.12/word_check.json"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v013_queue_is_evidence_and_its_other_documents_are_not(self):
        # found by the Derivanta Engine dogfood of the integral round: the v0.13 queue, which records the final CI,
        # was not registered before that CI (the V011-GAP-30 lesson)
        self.assertTrue(is_evidence("docs/releases/v0.13/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.13/PLAN.md", "docs/releases/v0.13/AUDIT.md",
                     "docs/releases/v0.13/TRACEABILITY.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v014_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.14/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.14/AUDIT.md", "docs/releases/v0.14/PROMISE_MATRIX.md",
                     "docs/releases/v0.14/C1_PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))


    def test_v015_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.15/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.15/AUDIT.md", "docs/releases/v0.15/PLAN_F1_F2.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v016_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.16/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.16/AUDIT.md", "docs/releases/v0.16/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v017_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.17/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.17/AUDIT.md", "docs/releases/v0.17/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v018_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.18/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.18/AUDIT.md", "docs/releases/v0.18/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v019_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.19/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.19/AUDIT.md", "docs/releases/v0.19/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v020_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.20/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.20/AUDIT.md", "docs/releases/v0.20/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v021_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.21/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.21/AUDIT.md", "docs/releases/v0.21/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v022_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.22/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.22/AUDIT.md", "docs/releases/v0.22/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v023_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.23/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.23/AUDIT.md", "docs/releases/v0.23/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v024_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.24/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.24/AUDIT.md", "docs/releases/v0.24/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v025_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.25/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.25/AUDIT.md", "docs/releases/v0.25/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v027_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.27/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.27/AUDIT.md", "docs/releases/v0.27/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v028_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.28/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.28/AUDIT.md", "docs/releases/v0.28/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v036_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.36/EXECUTION_STATE.md"))
        self.assertTrue(is_evidence("docs/releases/v0.37/EXECUTION_STATE.md"))
        self.assertTrue(is_evidence("docs/releases/v0.38/EXECUTION_STATE.md"))
        self.assertTrue(is_evidence("docs/releases/v0.39/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.36/AUDIT.md", "docs/releases/v0.36/PLAN.md", "docs/releases/v0.37/AUDIT.md", "docs/releases/v0.37/PLAN.md",
                     "docs/releases/v0.38/AUDIT.md", "docs/releases/v0.38/PLAN.md", "docs/releases/v0.39/AUDIT.md", "docs/releases/v0.39/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v035_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.35/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.35/AUDIT.md", "docs/releases/v0.35/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v034_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.34/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.34/AUDIT.md", "docs/releases/v0.34/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v033_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.33/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.33/AUDIT.md", "docs/releases/v0.33/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v032_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.32/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.32/AUDIT.md", "docs/releases/v0.32/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v031_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.31/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.31/AUDIT.md", "docs/releases/v0.31/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v030_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.30/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.30/AUDIT.md", "docs/releases/v0.30/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v029_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.29/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.29/AUDIT.md", "docs/releases/v0.29/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))

    def test_v026_queue_is_evidence_and_its_other_documents_are_not(self):
        self.assertTrue(is_evidence("docs/releases/v0.26/EXECUTION_STATE.md"))
        for path in ("docs/releases/v0.26/AUDIT.md", "docs/releases/v0.26/PLAN.md"):
            with self.subTest(path=path):
                self.assertFalse(is_evidence(path))


if __name__ == "__main__":
    unittest.main()
