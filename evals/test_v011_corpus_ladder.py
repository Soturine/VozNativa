"""v0.11 A-20: the status ladder of corpus sources moves only with evidence (prepare, verify).

Coverage showed voznativa.corpus.prepare and .verify at 0%: both reach the network. The network
is replaced here by fakes, so what is tested is the decision each record justifies."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from voznativa.corpus import prepare as prepare_mod
from voznativa.corpus import verify
from voznativa.corpus.connectors import AccessError


def local_entry(status="ACCESS_VERIFIED"):
    return {"id": "toy", "name": "Toy", "status": status,
            "connector": {"id": "local-files", "reader": {"format": "jsonl"},
                          "assets": [{"name": "a.jsonl", "format": "jsonl"}]}}


class Prepare(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_records_read_promote_to_connector_ready_with_a_hash(self):
        (self.root / "a.jsonl").write_text('{"text": "um"}\n{"text": "dois"}\n', encoding="utf-8")
        updated, report = prepare_mod.prepare(local_entry(), self.root, today="2026-12-07", fetch=False)
        self.assertEqual(updated["status"], "CONNECTOR_READY")
        self.assertEqual(report["records_read"], 2)
        self.assertEqual(updated["verification"]["connector"]["result"], "read")
        self.assertRegex(updated["connector"]["assets"][0]["sha256"], r"^[0-9a-f]{64}$")

    def test_an_empty_read_does_not_promote(self):
        (self.root / "a.jsonl").write_text("", encoding="utf-8")
        updated, report = prepare_mod.prepare(local_entry(), self.root, today="2026-12-07", fetch=False)
        self.assertEqual(updated["status"], "ACCESS_VERIFIED")
        self.assertEqual(updated["verification"]["connector"]["result"], "empty")

    def test_a_lower_rung_is_not_skipped(self):
        (self.root / "a.jsonl").write_text('{"text": "um"}\n', encoding="utf-8")
        updated, _ = prepare_mod.prepare(local_entry("CATALOGUED"), self.root, today="2026-12-07", fetch=False)
        self.assertEqual(updated["status"], "CATALOGUED")

    def test_missing_asset_is_an_error_not_a_status(self):
        with self.assertRaises(FileNotFoundError):
            prepare_mod.prepare(local_entry(), self.root, fetch=False)

    def test_other_connectors_are_refused(self):
        entry = dict(local_entry(), connector={"id": "api", "assets": []})
        with self.assertRaises(ValueError):
            prepare_mod.prepare(entry, self.root, fetch=False)


def site_entry(status="CATALOGUED", kind="project_site", **urls):
    return {"id": "toy", "name": "Corpus Toy", "status": status, "identity_terms": ["Corpus Toy"],
            "urls": {"official": "https://toy.example/", "official_kind": kind, **urls}}


class VerifySource(unittest.TestCase):
    def page(self, status, text):
        return mock.patch.object(verify, "fetch", return_value={"status": status, "text": text,
                                                                 "url": "https://toy.example/"})

    def test_page_naming_the_source_verifies(self):
        with self.page(200, "<h1>Corpus Toy</h1>"):
            record = verify.verify_source(site_entry(), today="2026-12-07")
        self.assertEqual(record["result"], "verified")

    def test_page_without_the_identity_is_not_verified(self):
        with self.page(200, "<h1>Domain for sale</h1>"):
            self.assertEqual(verify.verify_source(site_entry())["result"], "not_identified")

    def test_refused_host_is_a_recorded_failure(self):
        with mock.patch.object(verify, "fetch", side_effect=AccessError("host", "not allowed")):
            record = verify.verify_source(site_entry())
        self.assertEqual((record["result"], record["failure"]), ("failed", "host"))


class VerifyAccess(unittest.TestCase):
    def test_github_root_without_data_files_fails(self):
        listing = json.dumps([{"type": "file", "name": "README.md", "path": "README.md", "size": 10,
                               "download_url": "https://raw.githubusercontent.com/o/r/README.md"}])
        with mock.patch.object(verify, "fetch", return_value={"text": listing}):
            record = verify.verify_access(site_entry(repo="https://github.com/o/r"))
        self.assertEqual(record["result"], "failed")

    def test_github_reads_the_largest_data_file(self):
        listing = json.dumps([
            {"type": "file", "name": "small.csv", "path": "small.csv", "size": 5, "download_url": "https://x/s"},
            {"type": "file", "name": "big.jsonl", "path": "big.jsonl", "size": 900, "download_url": "https://x/b"},
            {"type": "file", "name": "LICENSE.txt", "path": "LICENSE.txt", "size": 9000, "download_url": "https://x/l"}])
        answers = iter([{"text": listing}, {"bytes": 512, "truncated": True}])
        with mock.patch.object(verify, "fetch", side_effect=lambda *a, **k: next(answers)):
            record = verify.verify_access(site_entry(repo="https://github.com/o/r"))
        self.assertEqual((record["result"], record["detail"]["file"]), ("data_read", "big.jsonl"))

    def test_gated_dataset_is_reported_as_gated(self):
        info = json.dumps({"gated": "manual", "sha": "abc"})
        with mock.patch.object(verify, "fetch", return_value={"text": info}):
            record = verify.verify_access(site_entry(huggingface="https://huggingface.co/datasets/o/toy"))
        self.assertEqual(record["result"], "gated")

    def test_no_readable_host_gives_none(self):
        self.assertIsNone(verify.verify_access(site_entry()))


class Apply(unittest.TestCase):
    def test_verified_source_and_data_read_climb_two_rungs(self):
        out = verify.apply(site_entry(), {"result": "verified"}, {"result": "data_read"})
        self.assertEqual(out["status"], "ACCESS_VERIFIED")

    def test_failed_access_stops_at_source_verified(self):
        out = verify.apply(site_entry(), {"result": "verified"}, {"result": "failed"})
        self.assertEqual(out["status"], "SOURCE_VERIFIED")

    def test_data_read_without_a_verified_source_does_not_promote(self):
        out = verify.apply(site_entry(), {"result": "not_identified"}, {"result": "data_read"})
        self.assertEqual(out["status"], "CATALOGUED")

    def test_citation_only_entry_is_never_promoted(self):
        out = verify.apply(site_entry(kind="paper"), {"result": "verified"}, {"result": "data_read"})
        self.assertEqual(out["status"], "CATALOGUED")
        self.assertEqual(out["verification"]["source"]["result"], "verified")

    def test_gated_dataset_waits_for_permission(self):
        out = verify.apply(site_entry(), {"result": "verified"}, {"result": "gated"})
        self.assertEqual(out["status"], "AWAITING_PERMISSION")

    def test_higher_rungs_are_not_touched(self):
        out = verify.apply(site_entry("CONNECTOR_READY"), {"result": "not_identified"}, None)
        self.assertEqual(out["status"], "CONNECTOR_READY")


class DataFileNames(unittest.TestCase):
    def test_metadata_files_are_not_data(self):
        for name in ("README.txt", "LICENSE.csv", "dataset_info.json", "checksums.txt", "x.jsonl.sha256"):
            self.assertFalse(verify._is_data(name), name)
        for name in ("train.jsonl", "corpus.xml.gz", "audio.flac"):
            self.assertTrue(verify._is_data(name), name)


if __name__ == "__main__":
    unittest.main()
