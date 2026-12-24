"""v0.24 F8: the review pages a person can open, and what their files may and may not say."""
import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("human_review_package", ROOT / "scripts" / "human_review_package.py")
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)


def tasks(n, arms=("skill-x", "plain-y")):
    return {"kind": "voznativa.blind_tasks", "tasks": [
        {"task": f"T{i}:{arms[i % 2]}:{arms[1 - i % 2]}", "case": f"caso-secreto-{i}", "original": f"Texto {i} </script>",
         "a": {"arm": arms[i % 2], "text": f"Versão um {i}"}, "b": {"arm": arms[1 - i % 2], "text": f"Versão dois {i}"}}
        for i in range(n)]}


def person(ts, arm="skill-x", skip=0, name="p"):
    package, pairs = pkg.form_pairs(ts)
    answers = {p["id"]: {q: "A" if t["a"]["arm"] == arm else "B" for q, _ in pkg.QUESTIONS}
               for p, t in list(zip(pairs, ts["tasks"]))[skip:]}
    return {"kind": "voznativa.blind_form_answers", "package": package, "reviewer": name, "answers": answers}


class Pages(unittest.TestCase):
    def test_the_reviewer_never_receives_an_arm_or_a_task_name(self):
        for html in pkg.build(tasks(4)).values():
            for hidden in ("skill-x", "plain-y", "caso-secreto", "T0:"):
                self.assertNotIn(hidden, html)

    def test_pages_are_self_contained_and_the_text_cannot_close_the_data_block(self):
        for name, html in pkg.build(tasks(2)).items():
            self.assertIsNone(re.search(r"https?://|<link|src=|fetch\(|XMLHttp", html), name)
            self.assertIn('lang="pt-BR"', html)
        html = pkg.build(tasks(2))["revisao-cega.html"]
        data = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S).group(1)
        self.assertEqual(json.loads(data)["pairs"][0]["original"], "Texto 0 </script>")


class Summary(unittest.TestCase):
    def test_a_small_review_is_a_pilot_without_shares(self):
        ts = tasks(17)
        s = pkg.summary(ts, [person(ts), person(ts, skip=1)])
        self.assertEqual((s["status"], s["people"]), ("PILOT", 2))
        cell = s["by_arms"]["plain-y x skill-x"]["meaning"]
        self.assertEqual((cell["skill-x"], cell["plain-y"], cell["pairs"]), (17, 0, 17))
        self.assertNotIn("interval_95", cell)

    def test_thirty_pairs_need_two_people(self):
        ts = tasks(30)
        self.assertEqual(pkg.summary(ts, [person(ts)])["status"], "PILOT")
        s = pkg.summary(ts, [person(ts), person(ts, skip=1)])
        self.assertEqual(s["status"], "MEASURED")
        self.assertLess(s["by_arms"]["plain-y x skill-x"]["meaning"]["interval_95"][0], 1)

    def test_people_who_disagree_make_a_tie(self):
        ts = tasks(3)
        s = pkg.summary(ts, [person(ts), person(ts, arm="plain-y")])
        self.assertEqual(s["by_arms"]["plain-y x skill-x"]["send"]["equal"], 3)
        self.assertEqual(s["unanimous"], 0)

    def test_another_package_a_repeated_file_and_other_files_are_left_out(self):
        ts = tasks(3)
        s = pkg.summary(ts, [person(ts), person(ts, name="outra"), person(tasks(4)), {"kind": "x"}])
        self.assertEqual(s["people"], 1)
        self.assertEqual([r["file"] for r in s["rejected"]], [1, 2, 3])


class Holdout(unittest.TestCase):
    def test_requests_become_a_task_file(self):
        got = pkg.holdout([{"requests": [
            {"request": "Revise.", "text": "O prazo é dia 5.", "keep": "dia 5\ndia 6", "good": True},
            {"request": "Encurte.", "text": "Texto longo.", "wrong": "mudar o tom"}]}])
        self.assertEqual([t["expect"] for t in got["tasks"]], ["no_change", "edit"])
        self.assertEqual(got["tasks"][0]["checks"], {"keep": ["dia 5"], "unchanged": True})
        self.assertEqual(got["problems"], [{"task": "LH-001", "not_in_the_text": 1}])
        self.assertTrue(all(t["id"].startswith("L") for t in got["tasks"]))      # the campaign reads L*__*.json


if __name__ == "__main__":
    unittest.main()
