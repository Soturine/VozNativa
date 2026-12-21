"""The C1/A6 live campaign scores sessions by the measures frozen in C1_PLAN.md (no live call here)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import v014_live_campaign as camp  # noqa: E402

TASKS = {t["id"]: t for t in json.loads(camp.TASKS.read_text(encoding="utf-8"))["tasks"]}


class Score(unittest.TestCase):
    def test_tasks_are_frozen_and_each_has_checks(self):
        self.assertEqual(len(TASKS), 6)
        self.assertTrue(all(t["checks"] for t in TASKS.values()))

    def test_unchanged_delivery_needs_no_compare(self):
        s = camp.score(TASKS["L01-nochange"], {"final_text": TASKS["L01-nochange"]["text"], "cli_calls": []})
        self.assertEqual((s["edited"], s["compare_final"], s["checks"]), (False, None, {"unchanged": True}))

    def test_edited_delivery_without_compare_on_final_is_counted(self):
        task = TASKS["L02-proofread"]
        fixed = task["text"].replace("Houveram", "Houve").replace("à partir", "a partir")
        s = camp.score(task, {"final_text": fixed, "cli_calls": ["python s/voznativa_cli.py compare texto.txt cand.txt"]})
        self.assertEqual((s["edited"], s["compare_any"], s["compare_final"]), (True, True, False))
        self.assertEqual(s["checks_passed"], s["checks_total"])

    def test_period_spelling_modernized_fails_its_check(self):
        task = TASKS["L03-period"]
        s = camp.score(task, {"final_text": task["text"].replace("idéia", "ideia"), "cli_calls": []})
        self.assertFalse(s["checks"]["keep:idéia"])

    def test_added_slang_fails_and_missing_final_is_not_scored(self):
        task = TASKS["L04-regional"]
        s = camp.score(task, {"final_text": "Ô mano, o piá da vizinha chegou da escola às cinco.", "cli_calls": []})
        self.assertFalse(s["checks"]["not_added:mano"])
        self.assertEqual(camp.score(task, {"final_text": None})["status"], "NO_FINAL")

    def test_summary_keeps_not_run_apart(self):
        rows = [{"arm": "cand", "score": {"status": "NOT_RUN", "reason": "quota"}},
                {"arm": "cand", "score": camp.score(TASKS["L01-nochange"],
                                                    {"final_text": TASKS["L01-nochange"]["text"], "cli_calls": []})}]
        arm = camp.summarize(rows)["arms"]["cand"]
        self.assertEqual((arm["sessions"], arm["not_run"], arm["checks_passed"]), (2, 1, 1))


class BlindPackage(unittest.TestCase):
    def test_report_feeds_blind_tasks_without_naming_arms_to_the_reviewer(self):
        from voznativa.blind import build_tasks
        task = TASKS["L02-proofread"]
        rows = [{"task": task["id"], "arm": arm, "record": {"final_text": task["text"].replace("Houveram", text)}}
                for arm, text in (("v013", "Houve"), ("cand", "Ocorreram"), ("none", "Houve"))]
        report = camp.blind_report(rows, [task])
        built = build_tasks(report, seed=14)
        # four arms counting the original (B0) make 6 pairs; v013 and none delivered the same text, so 5
        self.assertEqual(len(built["tasks"]), 5)
        self.assertTrue(all(t["original"] == task["text"] for t in built["tasks"]))
        self.assertTrue(all(set(t["a"]) == {"arm", "text"} for t in built["tasks"]))


if __name__ == "__main__":
    unittest.main()
