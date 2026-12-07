"""v0.11 CP6 (V105-GAP-16, cause found in the v0.10.5 sessions): the plan honours the declared mode.

In the v0.10.5 fire trial, Skill runs that called ``plan`` scored lower on "meets the request" (2.69 vs 3.62)
and naturalness (3.77 vs 4.50) on editing tasks. For "Revise este resumo para clareza e concisão" the plan
said ``decision: no_change`` with every sentence ``keep``, and the agent followed it. The agent interprets
the request and declares the mode (as ``rewrite --mode`` already does since V105-GAP-08); the plan follows.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from voznativa.planner import plan
from voznativa.router import route

ROOT = Path(__file__).resolve().parents[1]
ABSTRACT = ("Este estudo teve como objetivo analisar a adesão ao tratamento em 120 pacientes atendidos em 2022. "
            "Os dados foram coletados por meio de questionário aplicado pela equipe. "
            "Os resultados indicaram que 64% dos pacientes mantiveram o tratamento por seis meses. "
            "Conclui-se que o acompanhamento mensal pode estar associado a maior adesão.")
POEM = "Chove, chove, chove.\nE a tarde não acaba.\nNa janela, o vidro chora\no que a casa não fala."


def ctx(text, **kw):
    return route(text, **kw)


class PlanMode(unittest.TestCase):
    def test_without_mode_nothing_changes(self):
        p = plan(ABSTRACT, ctx(ABSTRACT, genre="academic"))
        self.assertEqual(p["decision"], "no_change")
        self.assertNotIn("mode", p)

    def test_polish_allows_every_prose_sentence_to_change(self):
        p = plan(ABSTRACT, ctx(ABSTRACT, genre="academic"), mode="POLISH")
        self.assertEqual(p["decision"], "edit")
        self.assertEqual(p["mode"], "POLISH")
        prose = [r for r in p["sentences"] if r["kind"] == "prose"]
        self.assertTrue(prose)
        self.assertTrue(all(r["op"] != "keep" for r in prose))
        self.assertTrue(all(any(x["id"] == "requested_mode" for x in r["reasons"]) for r in prose))
        # the request is not a detector finding: the summary keeps counting findings only
        self.assertEqual(p["summary"]["findings_used"], 0)
        # (audit: ">= 0" was always true) the mode adds no finding: the same total as without the mode
        without = plan(ABSTRACT, ctx(ABSTRACT, genre="academic"))["summary"]
        self.assertEqual(p["summary"]["findings_ignored"],
                         without["findings_used"] + without["findings_ignored"])
        # values still listed for preservation
        self.assertTrue(any("64%" in v for r in prose for v in r["preserve"]))

    def test_adapt_is_a_document_transformation(self):
        p = plan(ABSTRACT, ctx(ABSTRACT, genre="academic"), mode="ADAPT")
        self.assertEqual((p["decision"], p["scope"]), ("transform", "document"))

    def test_review_and_preserve_never_edit_and_keep_findings_as_suggestions(self):
        text = "Vale ressaltar que fazem dois anos que o sistema funciona. Em suma, tudo certo."
        base = plan(text, ctx(text, genre="corporate"))
        self.assertEqual(base["decision"], "edit")
        for mode in ("REVIEW", "PRESERVE"):
            p = plan(text, ctx(text, genre="corporate"), mode=mode)
            self.assertEqual(p["decision"], "no_change", mode)
            self.assertTrue(all(r["op"] == "keep" for r in p["sentences"]), mode)
            self.assertTrue(p["suggestions"], mode)

    def test_proofread_acts_only_on_formal_errors(self):
        text = "Vale ressaltar que fazem dois anos que o sistema funciona. Em suma, tudo certo."
        p = plan(text, ctx(text, genre="corporate"), mode="PROOFREAD")
        acted = [r for r in p["sentences"] if r["op"] != "keep"]
        self.assertTrue(acted)
        for r in acted:
            self.assertTrue(all(x["family"] == "grammar" for x in r["reasons"]))
        self.assertTrue(any(s["family"] != "grammar" for s in p["suggestions"]))

    def test_code_is_never_opened_by_a_mode(self):
        text = "Para instalar, rode o comando abaixo.\n\n```\npip install voznativa\n```\n\nDepois confira a versão."
        p = plan(text, ctx(text, genre="technical"), mode="POLISH")
        self.assertTrue(all(r["op"] == "keep" for r in p["sentences"] if r["kind"] == "code"))

    def test_verse_needs_more_than_review(self):
        self.assertEqual(plan(POEM, ctx(POEM, genre="literary"), mode="REVIEW")["decision"], "no_change")

    def test_unknown_mode_is_refused(self):
        with self.assertRaises(ValueError):
            plan(ABSTRACT, ctx(ABSTRACT), mode="REWRITE_EVERYTHING")

    def test_cli_passes_the_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.txt"
            path.write_text(ABSTRACT, encoding="utf-8")
            done = subprocess.run([sys.executable, "-m", "voznativa", "plan", str(path), "--mode", "POLISH",
                                   "--genre", "academic"], cwd=ROOT, capture_output=True)
            self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
            self.assertEqual(json.loads(done.stdout.decode("utf-8"))["decision"], "edit")


if __name__ == "__main__":
    unittest.main()
