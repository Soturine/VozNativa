"""v0.22 A3/A4: dated regional vocabulary (1889) in the atlas, and the sense a form had at that time.

What 0.21.0rc1 could not do: nothing in the atlas was older than 1994, so a text set in the nineteenth century got
"evidence exists only for other periods" for every form, and a word whose sense changed was not flagged.

What must not change: a request about today, or without a period, reads exactly what it read before; a dictionary entry
is a record, not a frequency, so it never becomes an option to insert. Sentences are invented.
"""
import copy
import unittest
from pathlib import Path

import yaml

from voznativa import atlas

SET = Path(atlas.DATA) / "attestations" / "beaurepaire-rohan-1889.yml"


def item(result, ref):
    return next((r for r in result if r["referent_id"] == ref), None)


class DatedRegionalVocabulary(unittest.TestCase):
    def test_defect_a_nineteenth_century_question_has_an_answer(self):
        q = atlas.query(form="matuto", place="Pernambuco", period="século XIX")
        self.assertEqual([a["locality"]["state"] for a in q["attestations"]], ["PE"])
        a = q["attestations"][0]
        self.assertEqual((a["period"]["from"], a["period"]["to"], a["share"]), (1889, 1889, None))
        self.assertIn("1889", a["source"]["citation"])
        self.assertEqual(a["evidence_level"], "E1")

    def test_one_referent_has_different_names_by_state(self):
        names = {}
        for a in atlas.query(referent="habitante-do-campo", period=1889)["attestations"]:
            names.setdefault(a["locality"]["state"], set()).add(a["form"])
        self.assertIn("caipira", names["SP"])
        self.assertIn("matuto", names["MG"])
        self.assertIn("tabaréu", names["BA"])
        self.assertNotIn("caipira", names["PE"])

    def test_a_dictionary_entry_is_never_an_option(self):
        s = atlas.suggest("habitante-do-campo", "PE", 1889)
        self.assertEqual((s["status"], s["form"]), ("abstain", None))

    def test_the_record_is_not_stretched_to_another_year(self):
        q = atlas.query(form="matuto", place="PE", period=1750)
        self.assertEqual(q["attestations"], [])
        self.assertTrue(any("nothing is extrapolated" in g for g in q["gaps"]), q["gaps"])

    def test_every_entry_names_its_headword(self):
        data = yaml.safe_load(SET.read_text(encoding="utf-8"))
        for r in data["referents"]:
            for f in r["forms"]:
                self.assertTrue(f.get("entry"), f)
                self.assertTrue(f.get("states"), f)


class SenseOfTheTime(unittest.TestCase):
    TEXT = "O garimpeiro fugiu para a serra antes da chegada dos soldados."

    def test_defect_a_text_set_then_gets_the_recorded_sense(self):
        r = item(atlas.in_text(self.TEXT, "MG", period="século XIX"), "contrabandista-de-diamantes")
        self.assertIsNotNone(r)
        self.assertIn("diamantes", r["referent"])
        self.assertEqual(r["status"], "abstain")
        self.assertEqual(r["other_senses"], ["garimpeiro"])
        self.assertIn("keep the author's form", r["decision"])

    def test_the_forms_recorded_in_the_place_are_named_with_their_date(self):
        r = item(atlas.in_text("O caipira chegou à feira com dois burros.", "PE", period=1889), "habitante-do-campo")
        self.assertEqual(r["recorded_here"], [{"form": "matuto", "state": "PE", "from": 1889, "to": 1889,
                                               "in_period": True}])
        self.assertEqual(r["author_forms"], ["caipira"])
        self.assertIn("matuto", r["decision"])
        self.assertIn("no frequency", r["decision"])

    def test_an_older_period_sees_the_record_as_out_of_period(self):
        r = item(atlas.in_text("O caipira chegou à feira.", "PE", period=1750), "habitante-do-campo")
        self.assertFalse(r["recorded_here"][0]["in_period"])
        self.assertIn("1889", r["decision"])

    def test_control_today_and_no_period_do_not_read_the_historical_set(self):
        for period in (None, "atual", 2014):
            got = atlas.in_text(self.TEXT + " A chácara e a ata da reunião.", "MG", period=period)
            self.assertEqual(got, [], period)

    def test_control_existing_answers_are_unchanged(self):
        r = item(atlas.in_text("O menino brincava no quintal.", "RS", period="2010-2020"), "crianca-masculina-5-10")
        self.assertEqual((r["status"], r["form"]), ("option", "guri"))
        self.assertNotIn("recorded_here", r)


class CoverageAndContract(unittest.TestCase):
    def test_a_historical_record_does_not_count_as_present_coverage(self):
        c = atlas.coverage()
        self.assertEqual(c["states_without_evidence"], ["DF"])
        self.assertNotIn("habitante-do-campo", c["states"]["PE"]["referents"])
        self.assertIn("habitante-do-campo", c["historical"]["PE"]["referents"])
        self.assertIn([1889, 1889], c["historical"]["PE"]["periods"])        # v0.24 added other dates

    def test_the_grouped_format_is_validated(self):
        data = yaml.safe_load(SET.read_text(encoding="utf-8"))
        self.assertEqual(atlas.validate_set(data), [])
        broken = copy.deepcopy(data)
        broken["referents"][0]["forms"][0]["states"] = ["XX"]
        self.assertTrue(any("XX" in p for p in atlas.validate_set(broken)))
        broken = copy.deepcopy(data)
        del broken["referents"][0]["referent"]
        self.assertTrue(any("referent" in p for p in atlas.validate_set(broken)))

    def test_coverage_of_the_dated_set(self):
        states = {a["locality"]["state"] for a in atlas.attestations() if a["set"] == "beaurepaire-rohan-1889"}
        self.assertGreaterEqual(len(states), 17)


if __name__ == "__main__":
    unittest.main()
