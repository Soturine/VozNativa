"""v0.10.5 R18: the Observatory page only draws; every number comes from scripts/v0105_observatory.py. These tests
pin the derived metrics (interval, edit decision, sanitised agent steps, headline) and the escaping of the payload.
Fixtures are invented; no corpus text."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("v0105_observatory", ROOT / "scripts" / "v0105_observatory.py")
obs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(obs)


class DerivedMetrics(unittest.TestCase):
    def test_wilson_interval(self):
        self.assertIsNone(obs.wilson(0, 0))
        lo, hi = obs.wilson(236, 239)
        self.assertTrue(lo < 236 / 239 < hi <= 1.0)
        self.assertEqual(obs.wilson(10, 10)[1], 1.0)
        self.assertEqual(obs.wilson(0, 10)[0], 0.0)
        a, b = obs.wilson(5, 10), obs.wilson(50, 100)
        self.assertLess(b[1] - b[0], a[1] - a[0])          # more cases, narrower interval

    def test_edit_decision_against_frozen_expectation(self):
        self.assertEqual(obs.decision("no_change_expected", True), "unnecessary_edit")
        self.assertEqual(obs.decision("no_change_expected", False), "ok")
        self.assertEqual(obs.decision("edit_required", False), "missed_edit")
        self.assertEqual(obs.decision("edit_required", True), "ok")
        self.assertEqual(obs.decision("edit_allowed", True), "open")
        self.assertEqual(obs.decision("constrained_edit", False), "open")
        self.assertEqual(obs.decision("edit_required", None), "failed")   # no output is never a correct decision

    def test_agent_steps_keep_only_subcommand_names(self):
        calls = ['cd "D:\\scratch\\run-17\\project" && VN="python .claude/skills/voznativa/'
                 'scripts/voznativa_cli.py"; $VN route texto.txt --genre literary; $VN diagnose texto.txt',
                 'python .claude/skills/voznativa/scripts/voznativa_cli.py compare a.txt b.txt --protect "Fulano"',
                 'python .claude/skills/voznativa/scripts/voznativa_cli.py compare a.txt c.txt',
                 'ls -la']
        steps = obs.cli_steps(calls)
        self.assertEqual(steps, ["route", "diagnose", "compare"])
        self.assertNotIn("scratch", json.dumps(steps))
        self.assertEqual(obs.cli_steps(None), [])

    def test_run_record_changed_and_failed(self):
        base = {"label": "v0105", "task": "T01", "rep": 1, "cost_usd": 0.01, "seconds": 3.0}
        same = obs._run_record(dict(base, arm="A1_direct", output="Texto.\n"), "Texto.", "no_change_expected")
        self.assertIs(same["changed"], False)
        self.assertEqual(same["decision"], "ok")
        moved = obs._run_record(dict(base, arm="A1_direct", output="Outro texto."), "Texto.", "no_change_expected")
        self.assertEqual(moved["decision"], "unnecessary_edit")
        empty = obs._run_record(dict(base, arm="A1_direct", output=None), "Texto.", "edit_required")
        self.assertIsNone(empty["changed"])
        self.assertEqual(empty["decision"], "failed")
        kept = obs._run_record(dict(base, arm="A3_engine", output="Texto.", outcome="no_change"), "Texto.", "edit_required")
        self.assertEqual(kept["decision"], "missed_edit")
        self.assertNotIn("output", kept)                     # the text itself never enters a run record

    def test_headline_counts_misses_and_alarms_separately(self):
        off = lambda flag_ok, clean_ok: {"kinds": {"neg": {"correct": flag_ok, "total": 10, "expected": "flag"},
                                                   "wrap": {"correct": clean_ok, "total": 5, "expected": "clean"}},
                                         "confirmed_items": 1, "plans": {"edit": 2}}
        data = {"offline": {"v0.10.0": off(6, 3), "v0.10.5": off(9, 2)}, "live": {"arms": {}},
                "perf_17600_cpu_min_s": {"base": [10.0, 11.0], "cand": [10.5, 12.0]}}
        h = obs._headline(data)
        self.assertEqual(h["offline_missed"], [4, 1])
        self.assertEqual(h["offline_false_alarms"], [2, 3])
        self.assertEqual([k["kind"] for k in h["kinds_improved"]], ["neg"])
        self.assertEqual([k["kind"] for k in h["kinds_worse"]], ["wrap"])   # a worse measure is reported, not hidden
        self.assertEqual(h["perf_ratio_17600"], 1.05)


    def test_judge_r6_needs_two_of_three_and_skips_unjudged(self):
        def run(label, rep, score):
            return {"label": label, "task": "T01", "rep": rep, "arm": "A2_skill",
                    "judge": None if score is None else {"fidelity": score, "request": 3, "naturalness": 3}}
        runs = [run("v0100", 1, 3), run("v0105", 1, 4), run("v0100", 2, 3), run("v0105", 2, 4),
                run("v0100", 3, 4), run("v0105", 3, 3)]
        r6 = obs.judge_r6(runs)
        self.assertEqual(r6["A2_skill|fidelity"]["gain"], ["T01"])          # better in 2 of 3
        self.assertEqual(r6["A2_skill|request"]["tie"], ["T01"])
        one = [run("v0100", 1, 3), run("v0105", 1, 5), run("v0100", 2, None), run("v0105", 2, 5)]
        self.assertEqual(obs.judge_r6(one)["A2_skill|fidelity"]["tie"], ["T01"])   # one judged pair is not a gain
        self.assertEqual(obs.judge_r6([run("v0100", 1, None)])["A2_skill|fidelity"],
                         {"gain": [], "loss": [], "tie": []})               # never judged: left out


class AfterV0105(unittest.TestCase):
    """Integral round (CP9): later versions sit in one table only for the offline campaign, whose protocol is the
    same; the figures come from the same ``_offline`` summary the v0.10.5 section uses."""

    def report(self, outcomes):
        rows = [{"family": "academico", "confirmed_types": ["x"] if n == 0 else [], "plan": "edit" if n == 0 else
                 "no_change", "routed_genre": "unknown",
                 "metamorphic": [{"kind": k, "expected": e, "correct": c} for k, e, c in outs]}
                for n, outs in enumerate(outcomes)]
        return {"cpu_s": 1.5, "rows": rows}

    def test_offline_line_separates_misses_from_false_alarms(self):
        line = obs.offline_line(obs._offline(self.report([
            [("negation_removed", "flag", False), ("rewrapped", "clean", True)],
            [("negation_removed", "flag", True), ("rewrapped", "clean", False), ("unicode_nfd", "clean", True)]])))
        self.assertEqual((line["correct"], line["total"]), (3, 5))
        self.assertEqual((line["missed"], line["false_alarms"]), (1, 1))
        self.assertEqual((line["confirmed_items"], line["edit_plans"], line["items"]), (1, 1, 2))
        self.assertTrue(line["ci"][0] < 0.6 < line["ci"][1])

    def test_gates_of_10_come_from_the_matrix_with_not_applicable(self):
        gates = obs._gates_10()
        self.assertEqual(len(gates), 9)
        self.assertEqual(gates[-1]["status"], "NOT_APPLICABLE")
        self.assertTrue(all(g["status"] in {"PASS", "PARTIAL", "NOT_RUN", "NOT_APPLICABLE", "FAIL", "BLOCKED",
                                            "ACCEPTED_RISK", "MEASURED_SMALL"}
                            for g in gates))

    def test_dated_vocabularies_are_shown_apart_from_present_use(self):
        atlas = obs.context_studio("2026-12-24")["atlas"]
        self.assertEqual([d["year"] for d in atlas["dated"]], [1853, 1889, 1898, 1928, 1931])
        self.assertFalse({d["id"] for d in atlas["dated"]} & {s["id"] for s in atlas["sets"]})
        self.assertNotIn("cavalo-bom", [r["id"] for r in atlas["referents"]])

    def test_history_in_the_repository_has_no_local_path_and_same_protocol(self):
        history = json.loads(obs.HISTORY.read_text(encoding="utf-8"))
        text = json.dumps(history)
        self.assertNotRegex(text, r"[A-Za-z]:\\\\|/Users/|AppData")
        self.assertTrue(all(r["total"] == history["offline"][0]["total"] for r in history["offline"]))


class PayloadEscaping(unittest.TestCase):
    def test_payload_cannot_close_its_script_tag(self):
        template = obs.TEMPLATE_PATH.read_text(encoding="utf-8")
        self.assertIn("__PAYLOAD__", template)
        page = obs.render()
        start = page.index('<script type="application/json" id="payload">')
        end = page.index("</script>", start)
        body = page[start:end]
        self.assertNotIn("</", body[50:])
        self.assertNotIn("<", body[len('<script type="application/json" id="payload">'):])
        json.loads(body[len('<script type="application/json" id="payload">'):])

    def test_page_is_self_contained(self):
        import re
        page = obs.render()
        # anything that would load a resource over the network (an SVG namespace or a DOI in the data is not a load)
        loads = re.findall(r"<script[^>]+src=|<link[^>]+rel=.stylesheet|@import|url\(\s*['\"]?https?:|"
                           r"(?:src|srcset)=[\"']https?:|fetch\(|XMLHttpRequest|navigator\.sendBeacon|document\.cookie", page)
        self.assertEqual(loads, [])


if __name__ == "__main__":
    unittest.main()
