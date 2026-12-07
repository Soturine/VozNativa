"""v0.11 A-21: the label replay is a measuring instrument; these controls show it measures right.

The first replay joined labels by position and skipped info alerts, so a demotion shifted labels onto
other alerts. Each control below changes one thing a gate change can change (order, severity, message
numbers, a new alert, a new anchor, a duplicate, a truncated label set) and checks the join."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import v011_label_replay as R  # noqa: E402
from v011_judge import sha  # noqa: E402

ORIGINAL, OUTPUT = "texto original", "texto candidato"


def issue(code, severity="critical", **anchors):
    return {"code": code, "severity": severity, "message": anchors.pop("message", f"{code} 3 -> 2"), **anchors}


A = issue("span_missing", text="IV", type="entity")
B = issue("span_added", text="4", type="number")
C = issue("negation_changed", source_sentence="Não veio.", candidate_sentence="Veio.")


def data():
    return {"texts": {"T1": {"original": ORIGINAL, "outputs": {"arm": OUTPUT}}}}


def labels_for(issues, names, total=None):
    fps = R.fingerprints(issues)
    alerts = [{"code": i["code"], "severity": i["severity"], "label": n, "fingerprint": fp}
              for i, n, fp in zip(issues, names, fps)]
    return {"rows": [{"task": "T1", "sha": sha(OUTPUT), "arms": ["arm"], "gate_status": "fail",
                      "alerts": alerts, "alerts_total": total or len(alerts), "fingerprint_status": "rebuilt"}]}


def run(labels, issues):
    status = "fail" if any(i["severity"] == "critical" for i in issues) else "review_required"
    return R.replay(labels, data(), lambda o, c: {"status": status, "issues": issues})


class Join(unittest.TestCase):
    def setUp(self):
        self.labels = labels_for([A, B, C], ["acceptable", "contextual", "violation"])

    def test_reordered_alerts_keep_their_labels(self):
        t = run(self.labels, [C, B, A])["table"]
        self.assertEqual(t, {"negation_changed|critical|violation": 1, "span_added|critical|contextual": 1,
                             "span_missing|critical|acceptable": 1})

    def test_a_demotion_to_info_keeps_the_label_and_shifts_nothing(self):
        demoted = dict(A, severity="info", rewording="numeral_form")
        t = run(self.labels, [demoted, B, C])["table"]
        self.assertEqual(t["span_missing|info|acceptable"], 1)
        self.assertEqual(t["span_added|critical|contextual"], 1)
        self.assertEqual(t["negation_changed|critical|violation"], 1)

    def test_a_new_alert_is_reported_as_new_not_given_a_label(self):
        new = issue("possible_omission", "major", sentence="Outra frase.")
        r = run(self.labels, [A, new, B, C])
        self.assertEqual(r["table"]["possible_omission|major|new_or_unlabelled"], 1)
        self.assertEqual(r["integrity"].get("labels_gone", 0), 0)

    def test_an_alert_that_disappears_is_counted_gone(self):
        self.assertEqual(run(self.labels, [A, B])["integrity"]["labels_gone"], 1)

    def test_a_count_that_gains_a_location_is_paired_only_one_to_one(self):
        located = dict(C, source_sentence="Não veio ontem.")
        r = run(self.labels, [A, B, located])
        self.assertEqual(r["integrity"]["relocated"], 1)
        self.assertEqual(r["table"]["negation_changed|critical|violation"], 1)
        r = run(self.labels, [A, B, located, dict(C, source_sentence="Outra.")])
        self.assertNotIn("relocated", r["integrity"])
        self.assertEqual(r["table"]["negation_changed|critical|new_or_unlabelled"], 2)


class Fingerprint(unittest.TestCase):
    def test_position_severity_and_message_numbers_do_not_change_it(self):
        anchorless = issue("length_ratio", "major", message="length ratio 0.31 outside 0.5-1.8")
        moved = dict(anchorless, severity="info", message="length ratio 0.33 outside 0.5-1.8")
        self.assertEqual(R.fingerprints([A, anchorless])[1], R.fingerprints([moved])[0])

    def test_identical_alerts_are_told_apart_by_occurrence(self):
        self.assertEqual([fp.split("#")[1] for fp in R.fingerprints([A, A, B])], ["1", "2", "1"])

    def test_another_anchor_is_another_alert(self):
        self.assertNotEqual(R.fingerprints([A])[0], R.fingerprints([dict(A, text="IX")])[0])


class Enrich(unittest.TestCase):
    def old_labels(self, codes):
        return {"rows": [{"task": "T1", "sha": sha(OUTPUT), "arms": ["arm"], "gate_status": "fail",
                          "alerts": [{"code": c, "severity": s, "label": "acceptable"} for c, s in codes]}]}

    def test_rebuilt_only_when_the_sequence_is_the_one_labelled(self):
        good = self.old_labels([("span_missing", "critical"), ("span_added", "critical")])
        _, report = R.enrich(good, data(), lambda o, c: {"issues": [A, B]})
        self.assertEqual(report, {"rebuilt": 1, "truncated_rows": 0, "alerts_never_labelled": 0})
        bad = self.old_labels([("span_added", "critical"), ("span_missing", "critical")])
        labels, report = R.enrich(bad, data(), lambda o, c: {"issues": [A, B]})
        self.assertEqual(report["sequence_mismatch"], 1)
        self.assertNotIn("fingerprint", labels["rows"][0]["alerts"][0])

    def test_truncated_labelling_is_counted(self):
        old = self.old_labels([("span_missing", "critical")])
        _, report = R.enrich(old, data(), lambda o, c: {"issues": [A, B, C]})
        self.assertEqual((report["truncated_rows"], report["alerts_never_labelled"]), (1, 2))

    def test_a_row_without_fingerprints_is_not_joined_by_position(self):
        old = self.old_labels([("span_missing", "critical")])
        r = run(old, [A])
        self.assertEqual(r["integrity"]["row_without_fingerprints"], 1)
        self.assertEqual(r["table"], {})


if __name__ == "__main__":
    unittest.main()
