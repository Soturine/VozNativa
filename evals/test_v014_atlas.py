"""Atlas: consult attested variation by place and period, abstain where the evidence does not reach (v0.14, B1/B2).

Data are cited from published sources (``voznativa/data/atlas``); the tests check behaviour the contract
promises, not a preferred word: an option only from E2+ evidence for an explicitly requested place, the
granularity of the evidence said out loud, no extrapolation to another period, no exclusivity read into a
share, and dated spelling markers as signals, never errors. Sentences below are SYNTHETIC.
"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from voznativa import atlas, cli

REFERENT = "crianca-masculina-5-10"


def run_cli(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = cli.main(list(argv))
    return code, (json.loads(out.getvalue()) if out.getvalue().strip() else None)


class Places(unittest.TestCase):
    def test_every_state_capital_and_region_is_addressable(self):
        data = atlas.places()
        self.assertEqual(len(data["states"]), 27)
        for uf, state in data["states"].items():
            with self.subTest(uf=uf):
                self.assertEqual(atlas.resolve_place(uf)["state"], uf)
                self.assertEqual(atlas.resolve_place(state["name"])["state"], uf)
        self.assertEqual(atlas.resolve_place("Natal")["granularity"], "capital")
        self.assertEqual(atlas.resolve_place("Nordeste")["granularity"], "macro_region")

    def test_smaller_place_keeps_its_words_and_resolves_to_its_state(self):
        for text, uf in (("Petrolina, PE", "PE"), ("interior do Ceará", "CE"), ("Médio Tietê, SP", "SP")):
            with self.subTest(text=text):
                place = atlas.resolve_place(text)
                self.assertEqual((place["granularity"], place["state"]), ("locality", uf))

    def test_unknown_place_is_never_guessed(self):
        place = atlas.resolve_place("vila sem nome")
        self.assertEqual(place["granularity"], "unknown")
        result = atlas.query(referent=REFERENT, place="vila sem nome")
        self.assertEqual(result["attestations"], [])
        self.assertIn("never guesses", result["gaps"][0])


class Suggestion(unittest.TestCase):
    def test_option_with_its_evidence_for_a_requested_state(self):
        s = atlas.suggest(REFERENT, "RS")
        self.assertEqual(s["status"], "option")
        top = s["evidence"][0]
        self.assertEqual(top["form"], s["form"])
        self.assertEqual(top["evidence_level"], "E2")
        self.assertIn("scielo", top["source"]["url"])
        self.assertIn("not absent", s["note"])

    def test_close_shares_are_ambiguous_not_a_winner(self):
        self.assertEqual(atlas.suggest(REFERENT, "PR")["status"], "ambiguous")

    def test_capital_uses_state_evidence_and_says_so(self):
        result = atlas.query(referent=REFERENT, place="Porto Alegre")
        self.assertTrue(result["attestations"])
        self.assertTrue(all(a["place_match"] == "coarser" for a in result["attestations"]))
        self.assertTrue(any("granularity" in g for g in result["gaps"]))

    def test_state_without_evidence_abstains(self):
        s = atlas.suggest(REFERENT, "Petrolina, PE")
        self.assertEqual((s["status"], s["form"]), ("abstain", None))

    def test_no_place_no_suggestion(self):
        self.assertEqual(atlas.suggest(REFERENT, None)["status"], "abstain")

    def test_another_period_is_not_extrapolated(self):
        result = atlas.query(form="macaxeira", place="AM", period=1935)
        self.assertEqual(result["attestations"], [])
        self.assertTrue(result["out_of_period"])
        self.assertIn("nothing is extrapolated", result["gaps"][0])


class EvidenceIsNotExclusivity(unittest.TestCase):
    def test_a_form_in_a_named_region_is_finer_than_the_state(self):
        result = atlas.query(form="piá", place="SP")
        self.assertEqual([a["place_match"] for a in result["attestations"]], ["finer"])
        self.assertEqual(result["attestations"][0]["locality"]["place"], "vale-do-ribeira")

    def test_zero_share_is_reported_as_not_attested_in_the_sample(self):
        zero = [a for a in atlas.query(form="guri", place="RJ")["attestations"] if a["share"] == 0.0]
        self.assertTrue(zero)
        self.assertIn("não quer dizer que não exista", zero[0]["note"])

    def test_unrecorded_form_is_unknown_not_nonexistent(self):
        result = atlas.query(form="boy", place="Natal")
        self.assertEqual(result["attestations"], [])
        self.assertTrue(any("unknown" in g for g in result["gaps"]))

    def test_regional_pack_and_study_share_one_contract(self):
        sets = {a["set"] for a in atlas.attestations()}
        self.assertIn("br-norte-lex-mandioca", sets)
        self.assertIn("alib-qsl132-romano-seabra-2014", sets)
        for a in atlas.attestations():
            self.assertEqual(a["kind"], "voznativa.attestation")
            for key in ("form", "locality", "period", "modality", "source", "evidence_level", "review_status"):
                self.assertIn(key, a)

    def test_coverage_names_states_without_evidence(self):
        cov = atlas.coverage()
        # v0.15: PE gained capital data (Recife, F5). v0.20: the ALiB interior set of QSL 85 reaches TO and the
        # interior of PE; DF is still outside every source, and AC has capital data only
        self.assertIn("DF", cov["states_without_evidence"])
        self.assertNotIn("TO", cov["states_without_evidence"])
        self.assertNotIn("RS", cov["states_without_evidence"])
        self.assertIn("AC", cov["states_with_capital_only"])
        self.assertNotIn("PE", cov["states_with_capital_only"])
        self.assertNotIn("RS", cov["states_with_capital_only"])


class Validation(unittest.TestCase):
    def base(self):
        return {"schema_version": 1, "kind": "voznativa.attestation_set", "id": "x",
                "source": {"citation": "c", "url": "https://example.org", "verification": "VERBATIM_TEXT"},
                "study": {"referent": "r", "referent_id": "r", "modality": "spoken", "population": "p",
                          "period": {"kind": "published", "from": 2000, "to": 2000}},
                "evidence_level": "E2", "review_status": "x", "rights": {},
                "attestations": [{"form": "a", "locality": {"state": "SP"}, "share": 0.5}]}

    def test_valid_set(self):
        self.assertEqual(atlas.validate_set(self.base()), [])

    def test_problems_are_named(self):
        for mutate, needle in ((lambda d: d["source"].pop("url"), "https url"),
                               (lambda d: d["attestations"][0].update(share=1.5), "share"),
                               (lambda d: d["attestations"][0].update(locality={"state": "XX"}), "unknown state"),
                               (lambda d: d["attestations"][0].update(locality={}), "state or macro region"),
                               (lambda d: d.update(evidence_level="E9"), "evidence_level"),
                               (lambda d: d["source"].update(verification="TRUST_ME"), "verification")):
            data = self.base()
            mutate(data)
            with self.subTest(needle=needle):
                self.assertTrue(any(needle in p for p in atlas.validate_set(data)))


class Orthography(unittest.TestCase):
    def test_period_spelling_in_a_contemporary_text_is_a_signal(self):
        found = {s["marker"] for s in atlas.anachronisms("A idéia era boa, e êle chegou sòmente à noite.", 2024)}
        self.assertEqual(found, {"acordo-1990-old", "differential-circumflex"})

    def test_same_spelling_is_fine_in_its_own_time(self):
        self.assertEqual(atlas.anachronisms("A idéia era boa, e êle chegou sòmente à noite.", 1960), [])

    def test_modern_spelling_in_an_old_text_carries_the_european_note(self):
        found = atlas.anachronisms("A ideia do voo parecia absurda.", 1950)
        self.assertEqual([s["marker"] for s in found], ["acordo-1990-new"])
        self.assertIn("português europeu", found[0]["note"])
        self.assertIn("European Portuguese", found[0]["legitimate_if"])

    def test_window_from_markers(self):
        w = atlas.orthography_window("Era uma idéia de lingüiça e êle chegou.")
        self.assertEqual((w["compatible_from"], w["compatible_until"], w["mixed"]), (1943, 1971, False))

    def test_mixed_regimes_are_reported(self):
        self.assertTrue(atlas.orthography_window("A pharmacia vendia a ideia nova.")["mixed"])

    def test_names_and_foreign_words_are_not_markers(self):
        self.assertEqual(atlas.orthography("Sophia viu um thriller na Philips."), [])

    def test_unverified_rule_says_so(self):
        trema = [h for h in atlas.orthography("Comprou lingüiça.") if h["marker"] == "acordo-1990-trema"]
        self.assertEqual(trema[0]["verification"], "PROBABLE")


class CommandLine(unittest.TestCase):
    def test_suggest_and_abstention_exit_codes(self):
        code, out = run_cli("atlas", "suggest", "--referent", REFERENT, "--place", "RS")
        self.assertEqual((code, out["status"]), (0, "option"))
        code, out = run_cli("atlas", "suggest", "--referent", REFERENT, "--place", "Recife")
        self.assertEqual((code, out["status"]), (2, "abstain"))

    def test_bad_period_is_a_usage_error(self):
        code, _ = run_cli("atlas", "query", "--form", "guri", "--period", "ontem")
        self.assertEqual(code, 64)

    def test_orthography_with_year(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "carta.txt"
            path.write_text("Recebi a sua carta e a idéia me agradou.", encoding="utf-8")
            code, out = run_cli("atlas", "orthography", str(path), "--year", "2020")
        self.assertEqual(code, 0)
        self.assertEqual(out["signals"][0]["marker"], "acordo-1990-old")


if __name__ == "__main__":
    unittest.main()


class InTextAndRegionalCheck(unittest.TestCase):
    """v0.14 (C1 finding): the agent asked for Curitiba used `regional check`, saw no pack and never reached the
    atlas. The attested forms the text already uses are now read for the requested place."""
    TEXT = "O menino da vizinha chegou da escola às cinco."

    def test_clear_option_ambiguity_and_no_place(self):
        by_place = {p: atlas.in_text(self.TEXT, p)[0] for p in ("RS", "curitiba")}
        self.assertEqual((by_place["RS"]["status"], by_place["RS"]["form"]), ("option", "guri"))
        self.assertIn("cite the source", by_place["RS"]["decision"])
        self.assertEqual(by_place["curitiba"]["status"], "ambiguous")
        self.assertIn("keep the author's form", by_place["curitiba"]["decision"])
        self.assertEqual(atlas.in_text(self.TEXT, None)[0]["status"], "abstain")

    def test_text_without_attested_forms_says_nothing(self):
        self.assertEqual(atlas.in_text("A reunião foi adiada para quinta.", "RS"), [])

    def test_regional_check_carries_the_atlas_block(self):
        import json, subprocess, sys, tempfile
        from pathlib import Path
        path = Path(tempfile.mkdtemp(), "t.txt")
        path.write_text(self.TEXT, encoding="utf-8")
        out = subprocess.run([sys.executable, "-X", "utf8", "-m", "voznativa", "regional", "check", str(path),
                              "--region", "RS"], capture_output=True, text=True, encoding="utf-8",
                             cwd=Path(__file__).resolve().parents[1])
        self.assertEqual(out.returncode, 0, out.stderr)
        block = json.loads(out.stdout)["atlas"]
        self.assertEqual(block["referents"][0]["form"], "guri")
        self.assertIn("not exclusive", block["note"])
