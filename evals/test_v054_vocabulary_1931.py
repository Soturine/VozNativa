"""v0.54 H3: the Amazon vocabulary of 1931, the first dated regional evidence between 1929 and 1993.

What must not change: a request about today or without a period, and the rule that a dictionary entry is presence, never
an option.
"""
import unittest
from pathlib import Path

import yaml

from voznativa import atlas

FOLDER = Path(atlas.DATA) / "attestations"
TEXT = "Ela risca o palito, acende o farol e arma a rede no copiar, que o banzeiro já passou."


class Vocabulary1931(unittest.TestCase):
    def test_defect_a_text_of_the_1930s_in_the_amazon_has_evidence(self):
        for form, place in (("regatão", "PA"), ("teréns", "AM"), ("gurupema", "PA")):
            found = atlas.query(form=form, place=place, period=1931)["attestations"]
            self.assertEqual([a["period"]["from"] for a in found], [1931], form)
            self.assertIsNone(found[0]["share"])
        got = {r["referent_id"]: r for r in atlas.in_text(TEXT, "PA", period="1925-1940")}
        self.assertTrue({"fosforo", "varanda-de-casa-do-interior", "agitacao-forte-das-aguas"} <= set(got))
        self.assertEqual({r["status"] for r in got.values()}, {"abstain"})

    def test_the_same_thing_is_followed_from_1889_to_1931(self):
        rows = atlas.query(referent="sem-sorte-na-caca-ou-pesca", place="PA")["attestations"]
        self.assertEqual({(a["form"], a["period"]["from"]) for a in rows}, {("panema", 1889), ("panema", 1931)})
        forms = {(a["form"], a["period"]["from"]) for a in atlas.query(referent="trabalho-em-ajuda-mutua", place="PA")["attestations"]}
        self.assertEqual(forms, {("putirom", 1889), ("putirum", 1931)})

    def test_a_shared_referent_has_one_wording(self):
        senses = {}
        for name in ("rubim-1853", "beaurepaire-rohan-1889", "romaguera-correa-1898", "callage-1928", "morais-1931"):
            for r in yaml.safe_load((FOLDER / f"{name}.yml").read_text(encoding="utf-8"))["referents"]:
                senses.setdefault(r["id"], set()).add(r["referent"])
        self.assertEqual({k: v for k, v in senses.items() if len(v) > 1}, {})

    def test_control_today_and_other_places_do_not_read_it(self):
        for period in (None, "atual", 2014):
            self.assertEqual(atlas.in_text(TEXT, "PA", period=period), [], period)
        self.assertEqual(atlas.suggest("fosforo", "PA", 1931)["status"], "abstain")
        self.assertEqual(atlas.query(form="regatão", place="RS", period=1931)["attestations"], [])

    def test_the_set_is_valid_and_declares_its_limits(self):
        data = yaml.safe_load((FOLDER / "morais-1931.yml").read_text(encoding="utf-8"))
        self.assertEqual(atlas.validate_set(data), [])
        self.assertEqual(data["evidence_level"], "E1")
        self.assertTrue(any("sem separar os estados" in x for x in data["study"]["limitations"]))
        self.assertTrue(all(f.get("entry") and set(f["states"]) <= {"AM", "PA"} for r in data["referents"] for f in r["forms"]))
        self.assertTrue((Path(atlas.DATA).parent / "corpora" / "morais-1931.yml").exists())


if __name__ == "__main__":
    unittest.main()
