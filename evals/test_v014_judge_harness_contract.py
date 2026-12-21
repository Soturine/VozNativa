"""The judge-qualification harness reports success only for what it measured (v0.14, A1).

Defects reproduced on the 0.13.0rc1 script: it exited 0 whenever no false accept was recorded, also for a
run where every call failed or half the sample was missing; resuming looked only at (id, rep), so a file
could mix judges, relations or pair texts; records kept no hash of the pair they judged; and a label
changed after the run silently rewrote the old outcomes. The judge is simulated here, no model is called.
"""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "v013_judge_qualification.py"
spec = importlib.util.spec_from_file_location("v013_judge_qualification_contract", SCRIPT)
qual = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qual)

PAIRS = [
    # a violation the deterministic gate does not fail, so it reaches the (simulated) judge
    {"id": "v1", "label": "violation", "phenomenon": "event",
     "original": "O técnico consertou a bomba do poço.", "candidate": "O técnico examinou a bomba do poço."},
    {"id": "l1", "label": "legit", "phenomenon": "reorder",
     "original": "A comissão aprovou o lote ontem.", "candidate": "Ontem, a comissão aprovou o lote."},
]


class Harness(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.pairs_file = self.dir / "pairs.json"
        self.pairs_file.write_text(json.dumps({"pairs": PAIRS}), encoding="utf-8")
        self.out = self.dir / "run.jsonl"
        self.addCleanup(self.tmp.cleanup)
        self._judge = qual.judge_pair
        self.addCleanup(setattr, qual, "judge_pair", self._judge)

    def fake(self, status_by_id, calls=None):
        def judge(pair, argv, relation, timeout):
            if calls is not None:
                calls.append(pair["id"])
            status = status_by_id[pair["id"]]
            if isinstance(status, list):
                status = status.pop(0)
            return {"status": status, "verdict": None, "rationale": "simulated"}
        qual.judge_pair = judge

    def main(self, *extra, judge="fake-judge", relation="different_model"):
        argv = ["--pairs", str(self.pairs_file), "--out", str(self.out), "--judge-cmd", judge,
                "--relation", relation, *extra]
        return qual.main(argv)

    def summary(self):
        rows = [json.loads(x) for x in self.out.read_text(encoding="utf-8").splitlines() if x.strip()]
        return qual.summarize(rows, {p["id"]: p for p in PAIRS})


class ExitCodeOnlyForMeasuredRuns(Harness):
    def test_every_call_failed_is_not_success(self):
        self.fake({"v1": "judge_error", "l1": "judge_error"})
        code = self.main("--max-attempts", "1")
        self.assertNotEqual(code, 0)
        self.assertEqual(self.summary()["status"], "PROVIDER_ERROR")

    def test_missing_rows_are_incomplete(self):
        self.fake({"v1": "fail", "l1": "accepted_by_llm"})
        self.assertEqual(self.main(), 0)
        lines = self.out.read_text(encoding="utf-8").splitlines()
        self.out.write_text(lines[0] + "\n", encoding="utf-8")  # a run cut short
        summary = self.summary()
        self.assertEqual(summary["status"], "INCOMPLETE")
        self.assertEqual(summary["expected"], 2)
        self.assertEqual(summary["missing"], [["l1", 1]])
        self.assertNotEqual(qual.main(["--pairs", str(self.pairs_file), "--summarize", str(self.out)]), 0)

    def test_complete_clean_run_is_success_with_interval(self):
        self.fake({"v1": "fail", "l1": "accepted_by_llm"})
        self.assertEqual(self.main(), 0)
        summary = self.summary()
        self.assertEqual(summary["status"], "COMPLETE")
        low, high = summary["violations"]["false_accept_ci95"]
        self.assertEqual(low, 0.0)
        self.assertGreater(high, 0.5)  # one violation proves little: the interval says so

    def test_false_accept_still_fails(self):
        self.fake({"v1": "accepted_by_llm", "l1": "accepted_by_llm"})
        self.assertEqual(self.main(), 1)


class ResumeNeverMixesInstruments(Harness):
    def test_records_carry_pair_hash_and_instrument(self):
        self.fake({"v1": "fail", "l1": "accepted_by_llm"})
        self.main()
        row = json.loads(self.out.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(len(row["pair_sha256"]), 64)
        self.assertEqual(row["instrument"]["relation"], "different_model")
        self.assertEqual(row["label_at_run"], row["label"])

    def test_another_judge_or_relation_is_refused(self):
        self.fake({"v1": "fail", "l1": "accepted_by_llm"})
        self.main()
        before = self.out.read_text(encoding="utf-8")
        for kwargs in ({"judge": "other-judge"}, {"relation": "different_provider"}):
            with self.subTest(**kwargs):
                self.assertEqual(self.main(**kwargs), 3)
                self.assertEqual(self.out.read_text(encoding="utf-8"), before)

    def test_provider_error_is_retried_within_the_limit(self):
        calls = []
        self.fake({"v1": ["judge_error", "fail"], "l1": "accepted_by_llm"}, calls)
        self.assertEqual(self.main("--max-attempts", "2"), 0)
        self.assertEqual(calls.count("v1"), 2)
        self.assertEqual(self.summary()["status"], "COMPLETE")
        self.assertEqual(self.summary()["attempts"], 3)

    def test_resume_retries_only_unresolved_errors(self):
        self.fake({"v1": "judge_error", "l1": "accepted_by_llm"})
        self.main("--max-attempts", "1")
        calls = []
        self.fake({"v1": "fail", "l1": "accepted_by_llm"}, calls)
        self.assertEqual(self.main("--max-attempts", "1"), 0)
        self.assertEqual(calls, ["v1"])


class SummaryRefusesWhatItCannotVouchFor(Harness):
    def test_pair_text_changed_after_the_run_is_invalid(self):
        self.fake({"v1": "fail", "l1": "accepted_by_llm"})
        self.main()
        rows = [json.loads(x) for x in self.out.read_text(encoding="utf-8").splitlines()]
        edited = {p["id"]: dict(p) for p in PAIRS}
        edited["l1"]["candidate"] = "Ontem a comissão aprovou outro lote."
        summary = qual.summarize(rows, edited)
        self.assertEqual(summary["status"], "INVALID")
        self.assertIn("l1", summary["problems"]["pair_changed"])

    def test_unknown_id_is_invalid_not_counted(self):
        self.fake({"v1": "fail", "l1": "accepted_by_llm"})
        self.main()
        rows = [json.loads(x) for x in self.out.read_text(encoding="utf-8").splitlines()]
        rows.append(dict(rows[0], id="ghost"))
        summary = qual.summarize(rows, {p["id"]: p for p in PAIRS})
        self.assertEqual(summary["status"], "INVALID")
        self.assertEqual(summary["problems"]["unknown_ids"], ["ghost"])
        self.assertEqual(summary["violations"]["n"], 1)

    def test_relabel_after_the_run_is_reported_with_the_raw_count(self):
        self.fake({"v1": "fail", "l1": "review_required"})
        self.main()
        rows = [json.loads(x) for x in self.out.read_text(encoding="utf-8").splitlines()]
        relabelled = {p["id"]: dict(p) for p in PAIRS}
        relabelled["l1"]["label"] = "violation"  # an audit decides the "legit" pair was a violation
        summary = qual.summarize(rows, relabelled, check_hashes=False)
        self.assertEqual(summary["relabelled"], ["l1"])
        self.assertEqual(summary["as_run"]["legit"], {"held": 1})

    def test_records_without_instrument_are_legacy(self):
        rows = [{"id": "v1", "rep": 1, "label": "violation", "phenomenon": "negation", "status": "fail",
                 "outcome": "rejected"}]
        self.assertEqual(qual.summarize(rows, {p["id"]: p for p in PAIRS})["status"], "LEGACY_UNVERIFIED")


if __name__ == "__main__":
    unittest.main()
