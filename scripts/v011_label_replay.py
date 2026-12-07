"""Replay the gate over labelled outputs and join each alert to its label by a stable fingerprint.

The first replay joined the n-th alert of a code to the n-th label of that code and skipped alerts below
``major``; after a demotion to info the labels of the same code shifted one place (v0.11 audit, A-21). A
fingerprint names an alert by its code and its anchors (type, text, key, sentences), never by its
position, severity or message counts; identical fingerprints in one output are told apart by occurrence.

usage:
    python scripts/v011_label_replay.py enrich --labels L.json --data D.json --out L2.json
        rebuild the fingerprints of a label file written before they were stored; a row is enriched only
        when the code that runs now raises the same (code, severity) sequence the judge labelled
    python scripts/v011_label_replay.py replay --labels L2.json --data D.json [--with-anchors]
        table (code, severity, label) for the code that runs now, and an integrity report
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

ANCHORS = ("type", "text", "key", "sentence", "source_sentence", "candidate_sentence", "clause",
           "removed_from", "added_to")


def anchor_of(issue: dict) -> dict:
    found = {k: issue[k] for k in ANCHORS if issue.get(k) not in (None, "", [])}
    loc = issue.get("location") or {}
    found.update({f"location.{k}": v for k, v in loc.items() if k in ANCHORS and v})
    where = issue.get("where")
    if isinstance(where, dict) and where.get("sentences"):
        found["where"] = [where.get("side"), list(where["sentences"])]
    if not found:
        # no anchor: the message without its numbers ("length ratio 0.31" and "0.33" are the same alert)
        found["message"] = re.sub(r"\d+(?:[.,]\d+)?", "#", issue.get("message", ""))
    return found


def fingerprints(issues: list[dict]) -> list[str]:
    """One id per issue, in order; the n-th identical alert of an output gets ``#n``."""
    seen: Counter = Counter()
    out = []
    for issue in issues:
        base = hashlib.sha256(json.dumps([issue["code"], anchor_of(issue)], ensure_ascii=False,
                                         sort_keys=True).encode("utf-8")).hexdigest()[:16]
        seen[base] += 1
        out.append(f"{base}#{seen[base]}")
    return out


def labelled(issues: list[dict]) -> list[dict]:
    return [i for i in issues if i["severity"] in ("critical", "major")]


def candidates(data: dict, with_anchors: bool):
    from v011_judge import broken, sha
    for tid, t in data["texts"].items():
        cands = {}
        for out in t["outputs"].values():
            if out and out.strip() != t["original"].strip():
                cands.setdefault(sha(out), out)
        if with_anchors:
            bad = broken(t["original"])
            cands.setdefault(sha(bad), bad)
        for k, text in cands.items():
            yield tid, k, t["original"], text


def enrich(labels: dict, data: dict, compare) -> tuple[dict, dict]:
    rows = {(r["task"], r["sha"]): r for r in labels["rows"]}
    texts = {(tid, k): (o, c) for tid, k, o, c in candidates(data, with_anchors=True)}
    report = Counter()
    for key, row in rows.items():
        if key not in texts:
            report["row_without_text"] += 1
            continue
        flagged = labelled(compare(*texts[key])["issues"])
        n = len(row["alerts"])
        if [(i["code"], i["severity"]) for i in flagged[:n]] != [(a["code"], a["severity"]) for a in row["alerts"]]:
            report["sequence_mismatch"] += 1
            row["fingerprint_status"] = "sequence_mismatch"
            continue
        for alert, issue, fp in zip(row["alerts"], flagged, fingerprints(flagged)):
            alert["fingerprint"], alert["message"] = fp, issue.get("message", "")
        row["alerts_total"] = len(flagged)
        row["fingerprint_status"] = "rebuilt"
        report["rebuilt"] += 1
        report["truncated_rows"] += len(flagged) > n
        report["alerts_never_labelled"] += max(0, len(flagged) - n)
    return labels, dict(report)


def replay(labels: dict, data: dict, compare, with_anchors: bool = False) -> dict:
    rows = {(r["task"], r["sha"]): r for r in labels["rows"]}
    table: Counter = Counter()
    integrity: Counter = Counter()
    status: Counter = Counter()
    seen_rows = set()
    for tid, k, original, text in candidates(data, with_anchors):
        row = rows.get((tid, k))
        if not row:
            integrity["output_without_labels"] += 1
            continue
        seen_rows.add((tid, k))
        if row.get("fingerprint_status") != "rebuilt" and not all(a.get("fingerprint") for a in row["alerts"]):
            integrity["row_without_fingerprints"] += 1
            continue
        gate = compare(original, text)
        status[(row["gate_status"], gate["status"])] += 1
        by_fp = {a["fingerprint"]: a for a in row["alerts"]}
        if len(by_fp) != len(row["alerts"]):
            integrity["duplicate_fingerprint_in_labels"] += 1
        issues = gate["issues"]
        used, fresh = set(), []
        for issue, fp in zip(issues, fingerprints(issues)):
            alert = by_fp.get(fp)
            if alert is None:
                if issue["severity"] in ("critical", "major") or issue.get("rewording"):
                    fresh.append(issue)
                continue
            used.add(fp)
            if alert["code"] != issue["code"]:
                integrity["fingerprint_code_mismatch"] += 1
            table[(issue["code"], issue["severity"], alert.get("label") or "no_answer")] += 1
        # an alert whose anchor changed (a count that gained a location): paired with the label of the same
        # code only when, in this output, the gone labels and the new alerts of that code are equally many
        gone = [a for fp, a in by_fp.items() if fp not in used]
        for code in {i["code"] for i in fresh}:
            new_c = [i for i in fresh if i["code"] == code]
            gone_c = [a for a in gone if a["code"] == code]
            if len(new_c) == len(gone_c):
                for issue, alert in zip(new_c, gone_c):
                    table[(code, issue["severity"], alert.get("label") or "no_answer")] += 1
                    used.add(alert["fingerprint"])
                integrity["relocated"] += len(new_c)
            else:
                for issue in new_c:
                    table[(code, issue["severity"], "new_or_unlabelled")] += 1
        integrity["labels_gone"] += len(set(by_fp) - used)
        integrity["labels_without_answer"] += sum(not a.get("label") for a in row["alerts"])
        integrity["alerts_never_labelled_at_labelling"] += max(0, row.get("alerts_total", 0) - len(row["alerts"]))
    integrity["label_rows_not_in_data"] = len(set(rows) - seen_rows) if with_anchors else \
        sum(1 for key in set(rows) - seen_rows if not rows[key].get("arms") == ["A9_broken"])
    return {"status_old_to_new": {f"{a}->{b}": n for (a, b), n in sorted(status.items())},
            "table": {f"{c}|{s}|{lab}": n for (c, s, lab), n in sorted(table.items())},
            "integrity": dict(integrity)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=("enrich", "replay"))
    ap.add_argument("--labels", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out")
    ap.add_argument("--with-anchors", action="store_true")
    ap.add_argument("--root", help="code root whose voznativa.compare runs (enrich: the labelling version)")
    args = ap.parse_args(argv)
    if args.root:
        sys.path.insert(0, str(Path(args.root).resolve()))
        for name in [m for m in sys.modules if m == "voznativa" or m.startswith("voznativa.")]:
            del sys.modules[name]
    from voznativa.compare import compare
    labels = json.loads(Path(args.labels).read_text(encoding="utf-8"))
    data = json.loads(Path(args.data).read_text(encoding="utf-8-sig"))
    if args.action == "enrich":
        labels, report = enrich(labels, data, compare)
        Path(args.out).write_text(json.dumps(labels, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=1))
        return 0 if not report.get("sequence_mismatch") else 3
    print(json.dumps(replay(labels, data, compare, args.with_anchors), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
