"""v0.20 atlas: what ``in_text`` says about the forms a text already uses, with the period and the sense honest.

Two defects of 0.19.0rc1:
- ``in_text`` took no period, so a text set in 1850 got an option from a survey published in 2014, with no warning;
- it matched surface forms, and said nothing about whether the text uses the form for the atlas's referent
  ("a cigarra cantou" is the insect, not the ALiB name for the dragonfly).

Sentences are invented. The new set alib-qsl085 is presence-only, so ``suggest`` abstains on it.
"""
import unittest

from voznativa import atlas


def item(result, ref):
    return next(r for r in result if r["referent_id"] == ref)


class InTextPeriod(unittest.TestCase):
    def test_defect_a_period_outside_the_evidence_abstains(self):
        r = item(atlas.in_text("Em 1850, o menino brincava no quintal.", "RS", period=1850), "crianca-masculina-5-10")
        self.assertEqual(r["status"], "abstain")
        self.assertIn("keep the author's form", r["decision"])
        self.assertTrue(any("other periods" in x for x in r["reasons"]), r["reasons"])

    def test_defect_no_period_says_when_the_evidence_is_from(self):
        r = item(atlas.in_text("O menino brincava no quintal.", "RS"), "crianca-masculina-5-10")
        self.assertEqual(r["status"], "option")
        self.assertEqual(r["evidence_period"], {"from": 2014, "to": 2014})
        self.assertTrue(any("no period requested" in x for x in r["reasons"]), r["reasons"])

    def test_control_a_period_the_evidence_covers_keeps_the_option(self):
        r = item(atlas.in_text("O menino brincava no quintal.", "RS", period="2010-2020"), "crianca-masculina-5-10")
        self.assertEqual(r["status"], "option")
        self.assertEqual(r["form"], "guri")


class InTextSense(unittest.TestCase):
    def test_defect_every_item_says_the_sense_is_not_checked(self):
        for r in atlas.in_text("O menino viu a cigarra e a libélula no lago.", "SP"):
            self.assertIs(r["sense_checked"], False, r["referent_id"])
            self.assertIn("sense", r["match"])

    def test_defect_a_form_with_other_senses_is_named(self):
        r = item(atlas.in_text("A cigarra cantou a tarde toda.", "SP"), "libelula-inseto")
        self.assertIn("cigarra", r["other_senses"])

    def test_control_presence_only_evidence_never_gives_an_option(self):
        r = item(atlas.in_text("O cambito pousou na água.", "TO"), "libelula-inseto")
        self.assertEqual(r["status"], "abstain")
        self.assertEqual(r["author_forms"], ["cambito"])


class QueryPresenceOnly(unittest.TestCase):
    def test_the_interior_set_answers_where_a_form_was_recorded(self):
        q = atlas.query(form="cambito", place="TO")
        self.assertEqual([a["form"] for a in q["attestations"]], ["cambito"])
        self.assertIsNone(q["attestations"][0]["share"])

    def test_coverage_now_reaches_tocantins(self):
        self.assertNotIn("TO", atlas.coverage()["states_without_evidence"])


class ContemporaryPeriod(unittest.TestCase):
    """Live test Q1 (v0.20): asked for "hoje em Porto Alegre", the agent passed --period atual (an error) and then
    2026, which no published survey covers, so the atlas could never support a request for today."""

    def test_defect_atual_is_an_open_interval(self):
        from datetime import date
        p = atlas.resolve_period("atual")
        self.assertTrue(p["contemporary"])
        self.assertEqual(p["to"], date.today().year)
        self.assertEqual(p["to"] - p["from"], atlas.CONTEMPORARY_WINDOW)
        for word in ("hoje", "contemporâneo", "current"):
            self.assertTrue(atlas.resolve_period(word)["contemporary"], word)

    def test_defect_today_in_a_capital_gets_the_option_with_its_age(self):
        r = item(atlas.in_text("O menino jogou bola na rua.", "Porto Alegre", period="atual"), "crianca-masculina-5-10")
        self.assertEqual((r["status"], r["form"]), ("option", "guri"))
        self.assertTrue(any("not re-verified" in x for x in r["reasons"]), r["reasons"])

    def test_control_a_bare_year_stays_a_year(self):
        self.assertEqual(atlas.resolve_period("2026"), {"from": 2026, "to": 2026})
        r = item(atlas.in_text("O menino jogou bola na rua.", "RS", period=1850), "crianca-masculina-5-10")
        self.assertEqual(r["status"], "abstain")


class PacksResolveCapitals(unittest.TestCase):
    def test_defect_a_capital_resolves_to_its_state_for_the_packs(self):
        from voznativa.regional import normalize_region
        for place in ("Porto Alegre", "Porto Alegre, RS", "Belém"):
            r = normalize_region(place)
            self.assertEqual(r["kind"], "state", place)
        self.assertEqual(normalize_region("Porto Alegre")["code"], "RS")
        self.assertEqual(normalize_region("Belém")["code"], "PA")

    def test_control_an_unknown_place_still_matches_nothing(self):
        from voznativa.regional import normalize_region
        self.assertEqual(normalize_region("Atlântida")["kind"], "unknown")


if __name__ == "__main__":
    unittest.main()
