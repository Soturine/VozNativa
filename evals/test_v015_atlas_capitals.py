"""v0.15 F5: the atlas covers a second referent from a verified source, beyond the Centro-Sul, at capital granularity.

Source: Sanches & Razky (2021), DELTA 37(2), CC BY 4.0, ALiB QSL 101 in the 25 capitals of the ALiB network.
Capital data speak for the city, not for the state: a request for the capital matches exactly, a request for the
state or region sees them as finer evidence and is answered at its own granularity.
"""
import unittest

from voznativa import atlas

REF = "pessoa-fala-pelo-nariz"


def setUpModule():
    atlas._load.cache_clear()


class CapitalGranularity(unittest.TestCase):
    def test_the_set_is_valid_and_covers_every_macro_region(self):
        rows = [a for a in atlas.attestations() if a["referent_id"] == REF]
        regions = {a["locality"].get("macro_region") for a in rows if a["granularity"] == "macro_region"}
        self.assertEqual(regions, {"norte", "nordeste", "centro-oeste", "sudeste", "sul"})
        capitals = {a["locality"]["state"] for a in rows if a["granularity"] == "capital"}
        self.assertEqual(len(capitals), 25)
        self.assertNotIn("DF", capitals)
        self.assertNotIn("TO", capitals)

    def test_a_capital_request_is_answered_by_that_capital(self):
        s = atlas.suggest(REF, "Belém")
        self.assertEqual(s["status"], "option")
        self.assertEqual(s["form"], "fanhoso")
        self.assertEqual(s["evidence"][0]["locality"], {"state": "PA", "capital": True})
        self.assertEqual(s["evidence"][0]["place_match"], "exact")

    def test_a_regional_form_in_its_capital(self):
        s = atlas.suggest(REF, "Maceió")
        self.assertEqual((s["status"], s["form"]), ("option", "fonhém"))

    def test_a_state_request_does_not_stretch_the_capital_to_the_state(self):
        q = atlas.query(referent=REF, place="Pará")
        capital = [a for a in q["attestations"] if a["granularity"] == "capital"]
        self.assertTrue(capital)
        self.assertTrue(all(a["place_match"] == "finer" for a in capital))
        s = atlas.suggest(REF, "Pará")
        self.assertEqual(s["evidence"][0]["locality"], {"macro_region": "norte"})
        self.assertEqual(s["evidence"][0]["place_match"], "coarser")

    def test_capital_data_say_nothing_about_another_place_in_the_state(self):
        q = atlas.query(referent=REF, place="Petrolina, PE")
        self.assertFalse([a for a in q["attestations"] if a["granularity"] == "capital"])

    def test_a_near_tie_in_the_region_is_ambiguous(self):
        # Nordeste: fanho 31% and fanhoso 30% as printed
        s = atlas.suggest(REF, "Nordeste")
        self.assertEqual(s["status"], "ambiguous")

    def test_zero_share_is_not_absence(self):
        rows = [a for a in atlas.attestations() if a["referent_id"] == REF and a["share"] == 0]
        self.assertTrue(rows)
        self.assertTrue(all("não quer dizer que não exista" in (a["note"] or "") for a in rows))

    def test_a_capital_without_its_state_is_rejected(self):
        data = {"schema_version": 1, "kind": "voznativa.attestation_set", "id": "x", "evidence_level": "E2",
                "source": {"citation": "c", "url": "https://example.org", "verification": "VERBATIM_TEXT"},
                "study": {"referent": "r", "referent_id": "r", "modality": "spoken", "population": "p",
                          "period": {"kind": "published", "from": 2020, "to": 2020}},
                "review_status": "x", "rights": {},
                "attestations": [{"form": "f", "locality": {"macro_region": "norte", "capital": True}}]}
        self.assertTrue(any("capital needs its state" in p for p in atlas.validate_set(data)))


if __name__ == "__main__":
    unittest.main()
