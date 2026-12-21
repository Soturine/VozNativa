"""A second destination template, read from its official page, audited by configuration (v0.14, B5).

The registry held only the Enem. The journal's author guidelines are now an entry, with criteria paraphrased
from the official page; the page has no date, so it is valid only from the day it was read and the resolver
says the criteria must be rechecked. Mechanical criteria are checked on plain text; layout and judgment
criteria are listed, never scored. A new template needs only a registry file: no code. Texts are SYNTHETIC.
"""
import copy
import unittest
from datetime import date

from voznativa import rubric, standards

PROFILE = {"document_type": "artigo-cientifico", "authority": "Alfa: Revista de Linguística (UNESP)",
           "submission_date": date.today().isoformat()}


def manuscript(abstract_words=170, keywords=4, english=True, idem=False):
    abstract = " ".join(["palavra"] * abstract_words)
    kws = "; ".join(f"termo{i}" for i in range(keywords))
    parts = ["TÍTULO DO ARTIGO", "", f"RESUMO: {abstract}", "", f"PALAVRAS-CHAVE: {kws}.", ""]
    if english:
        parts += [f"ABSTRACT: {' '.join(['word'] * 160)}", "", "KEYWORDS: term1; term2.", ""]
    parts.append("Como mostra Silva (2001, p. 3), o efeito é pequeno." + (" Idem, p. 4." if idem else ""))
    return "\n".join(parts)


def statuses(text):
    report = rubric.evaluate(text, PROFILE)
    return {c["criterion"]: c["status"] for c in report["criteria"]}, report


class JournalTemplate(unittest.TestCase):
    def test_resolves_as_found_with_the_recheck_note(self):
        result = standards.resolve(PROFILE)
        self.assertEqual((result["decision"], result["discovery"]), ("APPLICABLE_UNVERIFIED", "FOUND"))
        self.assertEqual(result["undated_sources"], ["alfa-instrucoes-autores"])
        self.assertIn("must be rechecked", result["reason"])

    def test_one_journal_does_not_govern_every_article(self):
        result = standards.resolve({"document_type": "artigo-cientifico", "submission_date": PROFILE["submission_date"]})
        self.assertEqual((result["decision"], result["selected"]), ("NOT_FOUND", []))
        self.assertEqual(result["destinations"], ["Alfa: Revista de Linguística (UNESP)"])
        report = rubric.evaluate(manuscript(), {k: v for k, v in PROFILE.items() if k != "authority"})
        self.assertEqual(report["criteria"], [])

    def test_an_earlier_submission_is_not_governed_by_a_page_read_later(self):
        result = standards.resolve(dict(PROFILE, submission_date="2020-01-10"))
        self.assertEqual(result["decision"], "UNKNOWN")

    def test_compliant_manuscript(self):
        got, report = statuses(manuscript())
        for criterion in ("resumo-150-200-palavras", "ate-cinco-palavras-chave",
                          "titulo-resumo-palavras-chave-em-ingles", "sem-idem-ibidem"):
            self.assertEqual(got[criterion], "MET", criterion)
        self.assertEqual(got["citacao-autor-data-abnt"], "NEEDS_JUDGMENT")
        self.assertEqual(got["espacamento-1-5"], "NOT_ENFORCED")
        self.assertNotIn("score", report)

    def test_each_mechanical_violation_is_named(self):
        for kwargs, criterion in (({"abstract_words": 120}, "resumo-150-200-palavras"),
                                  ({"abstract_words": 230}, "resumo-150-200-palavras"),
                                  ({"keywords": 7}, "ate-cinco-palavras-chave"),
                                  ({"english": False}, "titulo-resumo-palavras-chave-em-ingles"),
                                  ({"idem": True}, "sem-idem-ibidem")):
            with self.subTest(criterion=criterion, **kwargs):
                self.assertEqual(statuses(manuscript(**kwargs))[0][criterion], "NOT_MET")

    def test_the_enem_template_is_not_applied_to_a_journal_article(self):
        got, report = statuses(manuscript())
        self.assertTrue(all(c["source"] == "alfa-instrucoes-autores" for c in report["criteria"]))


class TemplateByConfiguration(unittest.TestCase):
    def test_a_new_template_is_a_registry_entry_not_code(self):
        entry = copy.deepcopy(next(e for e in standards.load() if e["id"] == "alfa-instrucoes-autores"))
        entry.update(id="revista-x-normas", authority="Revista X", series="revista-x-normas")
        entry["criteria"] = [{"id": "resumo-ate-100", "kind": "objective", "verification": "SOURCE_CITED",
                              "statement": "abstract up to 100 words",
                              "check": {"type": "labelled_block_words", "label": "Resumo", "max": 100}}]
        self.assertEqual(standards.validate_entry(entry), [])
        profile = dict(PROFILE, authority="Revista X")
        report = rubric.evaluate("Resumo: " + "x " * 120, profile, (entry,))
        self.assertEqual(report["criteria"][0]["status"], "NOT_MET")

    def test_access_dated_entry_must_start_when_it_was_read(self):
        entry = copy.deepcopy(next(e for e in standards.load() if e["id"] == "alfa-instrucoes-autores"))
        entry["validity"]["from"] = "2019-01-01"
        self.assertTrue(any("dated by access" in p for p in standards.validate_entry(entry)))

    def test_discovery_vocabulary_covers_every_decision(self):
        self.assertEqual(set(standards.DISCOVERY), set(standards.DECISIONS))


if __name__ == "__main__":
    unittest.main()


class RubricWithoutProfileFile(unittest.TestCase):
    """v0.14 (C1 finding): an agent can audit against a registered destination without writing a JSON file."""

    def test_document_type_and_authority_flags(self):
        import json, subprocess, sys, tempfile
        from pathlib import Path
        path = Path(tempfile.mkdtemp(), "m.txt")
        path.write_text(manuscript(abstract_words=120, keywords=7, english=False), encoding="utf-8")
        out = subprocess.run([sys.executable, "-X", "utf8", "-m", "voznativa", "rubric", str(path), "--document-type",
                              "artigo-cientifico", "--authority", PROFILE["authority"]], capture_output=True, text=True,
                             encoding="utf-8", cwd=Path(__file__).resolve().parents[1])
        self.assertEqual(out.returncode, 1, out.stderr)
        got = {c["criterion"]: c["status"] for c in json.loads(out.stdout)["criteria"]}
        for criterion in ("resumo-150-200-palavras", "ate-cinco-palavras-chave", "titulo-resumo-palavras-chave-em-ingles"):
            self.assertEqual(got[criterion], "NOT_MET")


class StandardsListAndShow(unittest.TestCase):
    def test_list_names_document_types_and_show_prints_criteria(self):
        import json, subprocess, sys
        from pathlib import Path
        run = lambda *a: subprocess.run([sys.executable, "-X", "utf8", "-m", "voznativa", "standards", *a],
                                        capture_output=True, text=True, encoding="utf-8",
                                        cwd=Path(__file__).resolve().parents[1])
        listed = {s["id"]: s for s in json.loads(run("list").stdout)["sources"]}
        self.assertIn("artigo-cientifico", listed["alfa-instrucoes-autores"]["document_types"])
        self.assertTrue(listed["alfa-instrucoes-autores"]["requires_authority"])
        shown = json.loads(run("show", "alfa-instrucoes-autores").stdout)
        self.assertEqual(len(shown["criteria"]), 9)
        self.assertNotEqual(run("show", "nao-existe").returncode, 0)
