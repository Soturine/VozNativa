"""No registered source is not the same as "no rule applies" (v0.14, A4).

On 0.13.0rc1, ``standards.resolve`` answered NOT_APPLICABLE for any document type the registry had never heard
of (a dissertation, a technical report), which reads as "nothing governs this document". The registry holds a
handful of sources; its silence is NOT_FOUND. NOT_APPLICABLE stays for what the registry can show: a source
registered for this document type that governs another event year.
"""
import unittest
from datetime import date

from voznativa import rubric, standards


def entry(eid, document_types, event_year=None, series="manual-x", authority="inst-x"):
    return {"schema_version": 1, "kind": standards.KIND, "id": eid, "authority": authority, "series": series,
            "category": "manual", "title": eid, "urls": {"official": "https://example.org/x"}, "edition": "1",
            "published": "2025-01-01", "validity": {"from": "2025-01-01", "until": None},
            "applies_to": {"document_types": list(document_types), "event_year": event_year},
            "rights": {"text": "metadata_only"},
            "verification": {"status": "SOURCE_CITED", "checked_at": "2025-02-01", "evidence": "seen"},
            "criteria": []}


ENTRIES = (entry("manual-tcc", ["tcc"]), entry("edital-2026", ["artigo"], event_year=2026, series="edital"))


class SilenceIsNotFound(unittest.TestCase):
    def test_unregistered_document_type_is_not_found(self):
        result = standards.resolve({"document_type": "dissertacao", "submission_date": "2026-03-01"}, ENTRIES)
        self.assertEqual(result["decision"], "NOT_FOUND")
        self.assertIn("not evidence", result["reason"])
        self.assertEqual(result["selected"], [])

    def test_unknown_authority_is_not_found(self):
        result = standards.resolve({"document_type": "tcc", "authority": "other-university",
                                    "submission_date": "2026-03-01"}, ENTRIES)
        self.assertEqual(result["decision"], "NOT_FOUND")

    def test_a_registered_source_for_another_year_is_not_applicable(self):
        result = standards.resolve({"document_type": "artigo", "event_year": 2024,
                                    "submission_date": "2026-03-01"}, ENTRIES)
        self.assertEqual(result["decision"], "NOT_APPLICABLE")
        self.assertEqual([c["id"] for c in result["candidates"]], ["edital-2026"])
        self.assertIn("2026", result["reason"])

    def test_rubric_never_reads_not_found_as_compliance(self):
        report = rubric.evaluate("Texto.", {"document_type": "dissertacao", "submission_date": "2026-03-01"},
                                 ENTRIES)
        self.assertEqual(report["resolution"]["decision"], "NOT_FOUND")
        self.assertEqual(report["criteria"], [])

    def test_real_registry_answers_not_found_for_an_academic_norm_it_does_not_hold(self):
        result = standards.resolve({"document_type": "artigo-cientifico", "authority": "ABNT",
                                    "submission_date": date.today().isoformat()})
        self.assertEqual(result["decision"], "NOT_FOUND")


if __name__ == "__main__":
    unittest.main()
