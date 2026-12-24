"""v0.24 F5: dated regional vocabularies of 1853, 1898 and 1928 beside the one of 1889.

Before, a text set in 1853 or in the 1920s got "evidence exists only for other periods". What must not change: a
request about today or without a period, and the rule that a dictionary entry is presence, never an option.
"""
import unittest
from pathlib import Path

import yaml

from voznativa import atlas

FOLDER = Path(atlas.DATA) / "attestations"
NEW = {"rubim-1853": 1853, "romaguera-correa-1898": 1898, "callage-1928": 1928}
DATED = {**NEW, "beaurepaire-rohan-1889": 1889}
TEXT = "O capataz deixou o pala no rancho e foi ver a carreira na cancha, montado no pingo."


def load(name):
    return yaml.safe_load((FOLDER / f"{name}.yml").read_text(encoding="utf-8"))


class DatedVocabularies(unittest.TestCase):
    def test_defect_a_place_and_a_date_have_an_answer(self):
        for form, place, year in (("jagunço", "BA", 1853), ("mangueira", "RS", 1898), ("carreira", "RS", 1928)):
            found = atlas.query(form=form, place=place, period=year)["attestations"]
            self.assertEqual([a["period"]["from"] for a in found], [year], form)
            self.assertIsNone(found[0]["share"])

    def test_defect_a_text_of_the_twentieth_century_reads_1928(self):
        got = {r["referent_id"]: r for r in atlas.in_text(TEXT, "RS", period="1920-1940")}
        self.assertIn("corrida-de-cavalos-em-linha-reta", got)
        self.assertEqual({r["status"] for r in got.values()}, {"abstain"})
        self.assertTrue(all("keep the author's form" in r["decision"] for r in got.values()))

    def test_the_same_thing_is_followed_from_one_date_to_another(self):
        years = {a["period"]["from"] for a in atlas.query(referent="cavalo-bom", place="RS")["attestations"]}
        self.assertEqual(years, {1889, 1898, 1928})
        forms = {(a["form"], a["period"]["from"]) for a in atlas.query(referent="curral", place="RS")["attestations"]}
        self.assertTrue({("encerra", 1853), ("mangueira", 1898)} <= forms)

    def test_a_shared_referent_has_one_wording(self):
        senses = {}
        for name in DATED:
            for r in load(name)["referents"]:
                senses.setdefault(r["id"], set()).add(r["referent"])
        self.assertEqual({k: v for k, v in senses.items() if len(v) > 1}, {})

    def test_control_today_does_not_read_them(self):
        for period in (None, "atual", 2014):
            self.assertEqual(atlas.in_text(TEXT, "RS", period=period), [], period)
        for referent in ("cavalo-bom", "curral"):
            self.assertEqual(atlas.suggest(referent, "RS", 1928)["status"], "abstain")

    def test_sets_are_valid_and_declare_their_limits(self):
        for name, year in NEW.items():
            data = load(name)
            self.assertEqual(atlas.validate_set(data), [], name)
            self.assertEqual(data["evidence_level"], "E1")
            self.assertIn(str(year), data["source"]["citation"])
            self.assertTrue((Path(atlas.DATA).parent / "corpora" / f"{name}.yml").exists())
            for r in data["referents"]:
                self.assertTrue(all(f.get("entry") and f.get("states") for f in r["forms"]), r["id"])
        self.assertTrue(any("uma digitalização só" in x for x in load("callage-1928")["study"]["limitations"]))

    def test_present_coverage_is_unchanged(self):
        c = atlas.coverage()
        self.assertEqual(c["states_without_evidence"], ["DF"])
        self.assertNotIn("cavalo-bom", c["states"]["RS"]["referents"])
        self.assertEqual(c["historical"]["RS"]["periods"], [[1853, 1853], [1889, 1889], [1898, 1898], [1928, 1928]])


if __name__ == "__main__":
    unittest.main()
