"""v0.81: the rules of each exam come from its own official document, and a rule of one year is never used for another.

Texts below are invented. The registered criteria are paraphrased; the official files stay outside the repository and are named by hash."""
import contextlib
import io
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

from voznativa import rubric, standards
from voznativa.cli import main

ESSAY = "A falta de creches pesa sobre as mães. Por isso, os municípios precisam abrir vagas perto do trabalho."


def zeros(year: int) -> dict:
    report = rubric.evaluate(ESSAY, {"document_type": "redacao-enem", "event_year": year})
    return {c["criterion"]: c for c in report["criteria"] if c.get("effect")}


def run(*args: str) -> tuple[int, dict]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(list(args))
    return code, json.loads(out.getvalue())


class EachYearItsOwnRules(unittest.TestCase):
    def test_human_rights_led_to_a_zero_only_while_the_rule_stood(self):
        self.assertEqual(zeros(2016)["zero-direitos-humanos"]["effect"], "zero")
        self.assertEqual(zeros(2017)["zero-direitos-humanos"]["effect"], "suspended")
        for year in (2018, 2019, 2020, 2022, 2023, 2024, 2025, 2026):
            self.assertNotIn("zero-direitos-humanos", zeros(year), year)

    def test_a_zero_says_that_it_is_of_the_whole_text(self):
        for criterion in zeros(2019).values():
            self.assertEqual("effect_scope" in criterion, criterion["effect"] == "zero", criterion["criterion"])
        self.assertNotIn("effect_scope", zeros(2017)["zero-direitos-humanos"])

    def test_copied_lines_stop_being_a_reason_of_their_own_in_2024(self):
        self.assertIn("8 lines", zeros(2023)["zero-copia"]["statement"])
        self.assertNotIn("zero-copia", zeros(2024))

    def test_the_year_of_the_exam_names_the_edition_without_a_date(self):
        found = standards.resolve({"document_type": "redacao-enem", "event_year": 2019})
        self.assertEqual((found["decision"], found["selected"]), ("APPLICABLE", ["inep-enem-redacao-cartilha-2019"]))

    def test_a_year_without_an_official_file_stays_without_rules(self):
        for year in (1997, 2027, 2028):
            report = rubric.evaluate(ESSAY, {"document_type": "redacao-enem", "event_year": year})
            self.assertEqual((report["resolution"]["decision"], report["criteria"]), ("NOT_APPLICABLE", []))

    def test_every_exam_has_the_rules_of_its_own_year(self):
        for year in range(1998, 2027):
            found = standards.resolve({"document_type": "redacao-enem", "event_year": year})
            self.assertEqual((found["decision"], len(found["selected"])), ("APPLICABLE", 1), year)
            self.assertTrue(found["selected"][0].endswith(f"-{year}"), found["selected"])

    def test_the_booklet_of_2013_does_not_govern_2014(self):
        found = standards.resolve({"document_type": "redacao-enem", "submission_date": "2014-11-09"})
        self.assertEqual(found["selected"], ["inep-enem-redacao-edital-2014"])
        self.assertEqual(standards.resolve({"document_type": "redacao-enem", "submission_date": "2027-11-08"})["decision"], "UNKNOWN")

    def test_no_grade_is_ever_given(self):
        report = rubric.evaluate(ESSAY, {"document_type": "redacao-enem", "event_year": 2026})
        self.assertEqual({c["status"] for c in report["criteria"]}, {"NEEDS_JUDGMENT", "NOT_ENFORCED"})
        self.assertFalse({"score", "grade", "total", "nota"} & set(report))

    def test_exams_do_not_share_rules(self):
        kinds = {"redacao-enem": 2026, "redacao-encceja-medio": 2026, "redacao-encceja-fundamental": 2026, "redacao-fuvest": 2027}
        found = {k: standards.resolve({"document_type": k, "event_year": y})["selected"] for k, y in kinds.items()}
        self.assertEqual(len({i for ids in found.values() for i in ids}), 4)
        weights = [c.get("weight") for c in next(e for e in standards.load() if e["id"] == "fuvest-guia-provas-2027")["criteria"] if c.get("weight")]
        self.assertEqual(sorted(weights), [2, 2, 3, 3])
        fundamental = next(e for e in standards.load() if e["id"] == "inep-encceja-redacao-fundamental-2026")
        self.assertNotIn("competencia-5", [c["id"] for c in fundamental["criteria"]])


class BetweenEditions(unittest.TestCase):
    def test_what_changed(self):
        code, said = run("standards", "changes", "inep-enem-redacao-cartilha-2017", "inep-enem-redacao-cartilha-2018")
        self.assertEqual(code, 0)
        self.assertEqual([c["id"] for c in said["left"]], ["zero-direitos-humanos"])
        self.assertIn("zero-lingua-estrangeira", [c["id"] for c in said["changed"]])

    def test_an_unknown_edition_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertNotEqual(main(["standards", "changes", "inep-enem-redacao-cartilha-2017", "nao-existe"]), 0)


class University(unittest.TestCase):
    TEXT = ("RESUMO\n" + "palavra " * 200 + "\n\nPALAVRAS-CHAVE: feira; preço; bairro.\n\nABSTRACT\n" + "word " * 180
            + "\n\nREFERÊNCIAS\nSILVA, J. A feira. Lagoa Verde: Moinho, 2001.\n")

    def profile(self, authority: str) -> dict:
        return {"document_type": "tcc", "authority": authority, "submission_date": date.today().isoformat()}

    def test_a_manual_governs_only_its_own_university(self):
        found = standards.resolve({"document_type": "tcc", "submission_date": date.today().isoformat()})
        self.assertEqual((found["decision"], found["selected"]), ("NOT_FOUND", []))
        self.assertEqual(found["destinations"], ["UFMG", "UFPR", "UFRJ", "UFV"])

    def test_what_can_be_counted_is_counted(self):
        for authority in ("UFMG", "UFPR", "UFRJ", "UFV"):
            with self.subTest(authority):
                self.assertEqual(rubric.evaluate(self.TEXT, self.profile(authority))["counts"]["NOT_MET"], 0)
                short = rubric.evaluate(self.TEXT.replace("palavra " * 200, "palavra " * 40).replace("ABSTRACT", "OUTRO"), self.profile(authority))
                self.assertEqual({c["criterion"] for c in short["criteria"] if c["status"] == "NOT_MET"}, {"resumo-tamanho", "partes-obrigatorias"})


class YourOwnManual(unittest.TestCase):
    def folder(self, tmp: str, **over) -> Path:
        base = next(e for e in standards.load() if e["id"] == "ufmg-trabalhos-academicos-2025")
        entry = {**base, "id": "manual-do-curso", **over}
        entry["criteria"] = [{"id": "resumo-curto", "kind": "objective", "verification": "VERIFIED", "statement": "abstract of at most 100 words",
                              "source": "manual of the course (invented)", "check": {"type": "labelled_block_words", "label": "RESUMO", "max": 100}}]
        Path(tmp, entry["id"] + ".yml").write_text(yaml.safe_dump(entry, allow_unicode=True), encoding="utf-8")
        return Path(tmp)

    def test_it_stands_in_the_place_of_the_registered_one_only_when_it_says_so(self):
        profile = {"document_type": "tcc", "authority": "UFMG", "submission_date": date.today().isoformat()}
        with tempfile.TemporaryDirectory() as tmp:
            both = standards.with_own(self.folder(tmp))
            self.assertEqual(standards.resolve(profile, both)["decision"], "CONFLICTED")
        with tempfile.TemporaryDirectory() as tmp:
            own = standards.with_own(self.folder(tmp, replaces="ufmg-trabalhos-academicos-2025"))
            self.assertEqual(standards.resolve(profile, own)["selected"], ["manual-do-curso"])
            report = rubric.evaluate(University.TEXT, profile, own)
            self.assertEqual([(c["criterion"], c["status"]) for c in report["criteria"]], [("resumo-curto", "NOT_MET")])

    def test_what_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            standards.with_own(self.folder(tmp, id="ufmg-trabalhos-academicos-2025"))
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(ValueError):
            standards.with_own(self.folder(tmp, replaces="nao-existe"))
        with self.assertRaises(ValueError):
            standards.with_own(Path("pasta-que-nao-existe"))

    def test_from_the_command_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = self.folder(tmp, replaces="ufmg-trabalhos-academicos-2025")
            text = folder / "tcc.txt"
            text.write_text(University.TEXT, encoding="utf-8")
            code, said = run("rubric", str(text), "--document-type", "tcc", "--authority", "UFMG", "--own", str(folder))
            self.assertEqual((code, said["counts"]["NOT_MET"]), (1, 1))
            code, said = run("standards", "--own", str(folder), "list")
            self.assertIn("manual-do-curso", [s["id"] for s in said["sources"]])


if __name__ == "__main__":
    unittest.main()
