"""v0.24 F4: whether a record is historical depends on the record, not on the day the program runs.

Before, "historical" meant "older than today minus 100 years". A 1928 record would be read for a present-day text until
2029 and dropped after it, and a request for the twentieth century did not read records from 1901 to 1925. The set below
is synthetic (invented forms), so these tests do not change when the atlas grows.
"""
import copy
import tempfile
import unittest
from datetime import date as real_date
from pathlib import Path
from unittest import mock

import yaml

from voznativa import atlas

SET = {
    "schema_version": 1, "kind": "voznativa.attestation_set",
    "source": {"id": "x", "citation": "AUTOR. Glossário inventado.", "url": "https://example.org", "licence": "public domain",
               "accessed": "2026-12-24", "verification": "VERBATIM_TEXT"},
    "study": {"question": "q", "referent": "r", "referent_id": "r", "function": "lexical", "modality": "written",
              "genre_channel": "g", "population": "p", "limitations": ["l"]},
    "evidence_level": "E1", "review_status": "not_reviewed_by_speakers", "rights": {"facts_and_counts": "cite"},
}


def clock(year):
    class Fixed(real_date):
        @classmethod
        def today(cls):
            return cls(year, 6, 15)
    return mock.patch("datetime.date", Fixed)


class Periods(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "attestations").mkdir()
        for name in ("places.yml", "orthography.yml"):
            (self.dir / name).write_bytes((Path(atlas.DATA) / name).read_bytes())
        for year, form in ((1853, "zumbarela"), (1928, "farquilho"), (1949, "tremosca"), (1950, "bargueiro")):
            data = copy.deepcopy(SET)
            data["id"] = f"s{year}"
            data["study"]["period"] = {"kind": "published", "from": year, "to": year}
            data["referents"] = [{"id": f"ref-{year}", "referent": f"coisa de {year}",
                                  "forms": [{"form": form, "states": ["RS"], "entry": form}]}]
            (self.dir / "attestations" / f"s{year}.yml").write_text(yaml.safe_dump(data, allow_unicode=True),
                                                                   encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def read(self, period):
        text = "A zumbarela, o farquilho, a tremosca e o bargueiro ficaram no galpão."
        return {r["referent_id"] for r in atlas.in_text(text, "RS", directory=self.dir, period=period)
                if r["referent_id"].startswith("ref-")}

    def test_defect_a_record_of_1928_is_not_present_use(self):
        for year in (2026, 2030, 2100):
            with clock(year):
                for period in (None, "atual", 2014):
                    self.assertEqual(self.read(period), {"ref-1950"}, (year, period))

    def test_defect_a_period_that_covers_the_record_reads_it(self):
        for year in (2026, 2030, 2100):
            with clock(year):
                self.assertEqual(self.read("século XX"), {"ref-1928", "ref-1949", "ref-1950"}, year)
                self.assertEqual(self.read("1920-1960"), {"ref-1928", "ref-1949", "ref-1950"}, year)
                self.assertEqual(self.read(1928), {"ref-1853", "ref-1928", "ref-1949", "ref-1950"}, year)

    def test_boundary_years(self):
        self.assertNotIn("ref-1949", self.read(1950))
        self.assertIn("ref-1949", self.read(1949))
        self.assertIn("ref-1853", self.read("século XIX"))

    def test_defect_coverage_does_not_change_with_the_clock(self):
        got = []
        for year in (2026, 2030, 2100):
            with clock(year):
                got.append(atlas.coverage(self.dir))
        self.assertEqual(got[0], got[1])
        self.assertEqual(got[1], got[2])
        self.assertEqual(got[0]["historical"]["RS"]["periods"], [[1853, 1853], [1928, 1928], [1949, 1949]])
        self.assertIn("ref-1950", got[0]["states"]["RS"]["referents"])


if __name__ == "__main__":
    unittest.main()
