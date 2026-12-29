"""v0.84: more entrance exams, the bar exam and three public contests, each from its own notice, and a short page for whoever reads the text.

Texts below are invented. The registered criteria are paraphrased; the official files stay outside the repository and are named by hash."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from voznativa import rubric, standards
from voznativa.cli import main

ESSAY = "A falta de creches pesa sobre as mães. Por isso, os municípios precisam abrir vagas perto do trabalho."


def criteria(kind: str, year: int) -> dict:
    return {c["criterion"]: c for c in rubric.evaluate(ESSAY, {"document_type": kind, "event_year": year})["criteria"]}


def printed(*args: str) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = main(list(args))
    return code, out.getvalue()


def page(kind: str, *args: str, text: str = ESSAY) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "texto.txt"
        file.write_text(text, encoding="utf-8")
        return printed("rubric", str(file), "--plain", "--document-type", kind, *args)[1]


class TheRuleOfEachExam(unittest.TestCase):
    def test_every_registered_year_resolves_to_one_edition(self):
        seen = 0
        for e in standards.load():
            applies = e["applies_to"]
            for year in [applies["event_year"]] if applies.get("event_year") else applies.get("event_years", []):
                found = standards.resolve({"document_type": applies["document_types"][0], "event_year": year})
                self.assertEqual((found["decision"], found["selected"]), ("APPLICABLE", [e["id"]]), (e["id"], year))
                seen += 1
        self.assertGreaterEqual(seen, 30)

    def test_unesp_takes_points_from_a_short_essay_in_one_criterion_more_from_2026_on(self):
        self.assertNotIn("cohesion", criteria("redacao-unesp", 2025)["quinze-linhas-ou-menos"]["effect"])
        self.assertIn("cohesion", criteria("redacao-unesp", 2026)["quinze-linhas-ou-menos"]["effect"])

    def test_uerj_gives_a_zero_for_foul_language_from_2026_on(self):
        self.assertNotIn("zero-palavras-ofensivas", criteria("redacao-uerj", 2025))
        self.assertEqual(criteria("redacao-uerj", 2026)["zero-palavras-ofensivas"]["effect"], "zero")

    def test_off_topic_is_not_a_zero_everywhere(self):
        self.assertIn("not zero", criteria("redacao-ufms", 2027)["fuga-ao-tema-nota-100"]["effect"])
        for kind in ("redacao-unb", "redacao-ufsc"):
            self.assertEqual(criteria(kind, 2027)["zero-fuga-ao-tema"]["effect"], "zero", kind)

    def test_a_notice_that_does_not_list_the_zeros_says_so(self):
        for kind, name in (("redacao-ufrgs", "zeros-nao-publicados"), ("redacao-uerj", "criterios-de-correcao-nao-publicados")):
            self.assertIn(name, criteria(kind, 2027))
        self.assertFalse([c for c in criteria("redacao-ufrgs", 2027).values() if c.get("effect") == "zero"])


class ADocumentWithoutAYearOfItsOwn(unittest.TestCase):
    def test_it_answers_only_for_the_years_an_official_source_uses_it(self):
        self.assertEqual(standards.resolve({"document_type": "redacao-unicamp", "event_year": 2027})["selected"], ["comvest-redacao-diretrizes-2025"])
        for year in (2024, 2026, 2030):
            self.assertEqual(standards.resolve({"document_type": "redacao-unicamp", "event_year": year})["decision"], "UNKNOWN", year)

    def test_years_and_a_year_do_not_go_together(self):
        entry = next(e for e in standards.load() if e["id"] == "comvest-redacao-diretrizes-2025")
        for applies in ({"event_year": 2025, "event_years": [2027]}, {"event_years": "2027"}):
            self.assertTrue(standards.validate_entry(dict(entry, applies_to={**entry["applies_to"], **applies})))


class ThePage(unittest.TestCase):
    def test_the_list_fits_in_a_page_and_names_every_type(self):
        code, said = printed("standards", "list", "--plain")
        self.assertEqual(code, 0)
        self.assertLess(len(said), 3000)
        for kind in {t for e in standards.load() for t in e["applies_to"]["document_types"]}:
            self.assertIn(kind, said)
        self.assertIn("redacao-enem: provas de 2013, 2016 a 2020, 2022 a 2026", said)

    def test_a_zero_is_told_from_the_other_consequences(self):
        said = page("redacao-ufms")
        zero, other = said.index("Dá zero na redação inteira"), said.index("Outra consequência")
        self.assertIn("preconceito", said[zero:other])
        self.assertIn("fica com 100 de 1.000, e não com zero", said[other:])
        self.assertIn("(peso oficial: 200)", said)

    def test_what_was_counted_comes_first(self):
        said = page("redacao-ufms")
        self.assertLess(said.index("Contado no texto, NÃO cumpre:"), said.index("Dá zero"))
        self.assertIn("palavras: 18", said)
        self.assertNotIn("NÃO cumpre", page("redacao-ufms", text="palavra " * 200))

    def test_without_a_rule_the_page_says_which_years_there_are(self):
        for args in (("redacao-enem", "--event-year", "2021"), ("redacao-unesp",)):
            said = page(*args)
            self.assertIn("Não use a regra de outro ano", said)
            self.assertIn("Anos registrados", said)
            self.assertNotIn("Dá zero", said)
        self.assertIn("UFMG", page("tcc"))
        self.assertIn("procure o documento oficial", page("redacao-que-nao-existe"))

    def test_the_exit_code_is_the_one_of_the_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "texto.txt"
            file.write_text(ESSAY, encoding="utf-8")
            args = ("rubric", str(file), "--document-type", "redacao-ufms", "--event-year", "2027")
            self.assertEqual([printed(*args)[0], printed(*args, "--plain")[0]], [1, 1])


if __name__ == "__main__":
    unittest.main()
