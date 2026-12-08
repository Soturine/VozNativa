"""v0.11 (V011-GAP-28): published evidence stays checkable after a sanitization.

Five integration reports carried the absolute path of the model CLI, with the user's profile folder; six assurance
reports carried a privacy fixture whose user folder was a real first name. Both were rewritten in a new commit (the
history keeps the originals), and each rewrite records the previous hash. These tests keep the records honest: a
manifest hash that no longer matches its file, a sanitization without the previous hash, or an absolute path in a
recorded command fails here.
"""
import hashlib
import json
import unittest
from pathlib import Path

from voznativa.redact import strip_paths

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "evals" / "assurance" / "runs"
INTEGRATION = ROOT / "evals" / "integration"


def lf_bytes(path: Path) -> bytes:
    # Git stores LF; a Windows checkout may have CRLF in the working copy.
    return path.read_bytes().replace(b"\r\n", b"\n")


class AssuranceManifests(unittest.TestCase):
    def test_every_published_hash_matches_its_file(self):
        checked = 0
        for manifest in sorted(RUNS.glob("*/MANIFEST.json")):
            for entry in json.loads(manifest.read_text(encoding="utf-8")).get("entries", []):
                if "published_sha256" not in entry:
                    continue
                with self.subTest(file=f"{manifest.parent.name}/{entry['file']}"):
                    self.assertEqual(hashlib.sha256(lf_bytes(manifest.parent / entry["file"])).hexdigest(),
                                     entry["published_sha256"])
                    checked += 1
        self.assertGreater(checked, 20)

    def test_a_resanitized_entry_keeps_the_previous_hash_and_the_reason(self):
        found = 0
        for manifest in sorted(RUNS.glob("*/MANIFEST.json")):
            for entry in json.loads(manifest.read_text(encoding="utf-8")).get("entries", []):
                if "resanitized" in entry:
                    found += 1
                    record = entry["resanitized"]
                    self.assertRegex(record["previous_published_sha256"], r"^[0-9a-f]{64}$")
                    self.assertNotEqual(record["previous_published_sha256"], entry["published_sha256"])
                    self.assertTrue(record["replaced"] and record["occurrences"] > 0)
        self.assertEqual(found, 6)


class IntegrationReports(unittest.TestCase):
    def test_no_absolute_path_in_a_recorded_command(self):
        reports = sorted(INTEGRATION.glob("*.json"))
        self.assertGreater(len(reports), 4)
        for path in reports:
            report = json.loads(path.read_text(encoding="utf-8"))
            for arg in report.get("command") or []:
                with self.subTest(report=path.name):
                    self.assertEqual(strip_paths(arg), arg)

    def test_a_sanitized_report_says_what_changed(self):
        sanitized = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(INTEGRATION.glob("*.json"))]
        sanitized = [r["sanitization"] for r in sanitized if "sanitization" in r]
        self.assertEqual(len(sanitized), 5)
        for record in sanitized:
            self.assertEqual(record["fields"], ["command[0]"])
            self.assertRegex(record["original_sha256"], r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()
