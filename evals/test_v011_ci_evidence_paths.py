"""v0.11 (V011-GAP-30, found reading test_v08_evidence_paths in the audit of inherited tests).

The post-CI record of a round lives in its own state and qualification files (V105-GAP-03). v0.11's were
not registered: writing the final CI result to docs/releases/v0.11/ would have counted as a code change and
left HEAD NOT_RUN. Other v0.11 documents (plan, audit, gap register) stay non-evidence."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ci_evidence_v011", ROOT / "scripts" / "ci_evidence.py")
ci = importlib.util.module_from_spec(spec)
sys.modules["ci_evidence_v011"] = ci
spec.loader.exec_module(ci)


class V011Records(unittest.TestCase):
    def test_state_and_qualification_are_evidence(self):
        for path in ("docs/releases/v0.11/EXECUTION_STATE.md", "docs/releases/v0.11/RELEASE_QUALIFICATION.md"):
            self.assertTrue(ci.is_evidence_path(path), path)
            self.assertTrue((ROOT / path).is_file(), path)

    def test_other_round_documents_are_not(self):
        for path in ("docs/releases/v0.11/AUDIT.md", "docs/releases/v0.11/PLAN.md",
                     "docs/releases/v0.11/GAP_REGISTER.md", "docs/releases/v0.11/CONDENSATION_CONTRACT.md"):
            self.assertFalse(ci.is_evidence_path(path), path)


if __name__ == "__main__":
    unittest.main()
