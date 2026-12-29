#!/usr/bin/env python3
"""Real Word check of tracked changes (v0.102). Qualification instrument, never part of the product: it needs Windows with Microsoft Word.

Word writes a paragraph with a word in italics, a note, a link and a field (``scripts/v099_word_check.py``); ``docx.apply(track=...)`` corrects the paragraph
and the note in a copy, as tracked changes; Word opens the copy read-only, without repair, counts the changes, accepts them all, and opens it once more to
refuse them all. PASS when accepting gives the text planned and refusing gives the original, with the italics, the note, the link and the field as they were.
Word not available -> NOT_RUN, never PASS. Only synthetic text.

    python scripts/v102_word_check.py --work <empty folder outside the repository> [--out report.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from v012_word_check import PS_HEAD, PS_TAIL, powershell  # noqa: E402
from v099_word_check import CORRECTIONS, CREATE, NOTE  # noqa: E402
from voznativa import docx  # noqa: E402

INSPECT = PS_HEAD + r"""
  foreach ($case in @(@('original', $env:VN_ORIGINAL, ''), @('accepted', $env:VN_COPY, 'accept'), @('refused', $env:VN_COPY, 'reject'))) {
    $d = $w.Documents.Open($case[1], $false, $true, $false, $m, $m, $m, $m, $m, $m, $m, $true, $false)
    $marks = @(); $who = @()
    foreach ($story in $d.StoryRanges) { foreach ($v in $story.Revisions) { $marks += $v.Range.Text; $who += $v.Author } }
    if ($case[2] -eq 'accept') { foreach ($story in $d.StoryRanges) { $story.Revisions.AcceptAll() } }
    if ($case[2] -eq 'reject') { foreach ($story in $d.StoryRanges) { $story.Revisions.RejectAll() } }
    $r = $d.Paragraphs.Item(1).Range
    $slanted = ''
    foreach ($c in $r.Characters) { if ($c.Font.Italic -eq -1) { $slanted += $c.Text } }
    $out[$case[0]] = @{ text = ($r.Text -replace "[\r\a]", ''); italics = $slanted; notes = $d.Footnotes.Count; note = $d.Footnotes.Item(1).Range.Text;
                        fields = $d.Fields.Count; links = $d.Hyperlinks.Count; paragraphs = $d.Paragraphs.Count; marks = $marks; authors = @($who | Select-Object -Unique) }
    $d.Close([ref]0)
  }
""" + PS_TAIL


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", required=True, help="empty working directory outside the repository")
    ap.add_argument("--out")
    args = ap.parse_args()
    work = Path(args.work).resolve()
    if work.is_relative_to(ROOT):
        ap.error("--work must be outside the repository")
    work.mkdir(parents=True, exist_ok=True)
    original, copy = work / "original.docx", work / "tracked.docx"
    for stale in (original, copy):
        stale.unlink(missing_ok=True)
    env = {"VN_ORIGINAL": str(original), "VN_COPY": str(copy)}
    report = {"kind": "voznativa.word_check", "instrument": "scripts/v102_word_check.py"}
    made = powershell(CREATE, env)
    if not made.get("created"):
        report.update(status="NOT_RUN", reason=f"Word did not create the original: {made.get('word_error')}")
    else:
        ir = docx.extract(original, other_parts=True)
        element, note = ir["elements"][0], next(e for e in ir["other_parts"] if e["kind"] == "footnote")
        new = element["text"]
        for wrong, right in CORRECTIONS.items():
            new = new.replace(wrong, right)
        written = docx.apply(original, {element["id"]: new, note["id"]: note["text"].replace(*NOTE)}, copy, track="Revisora de teste")
        seen = powershell(INSPECT, env)
        a, yes, no = (seen.get(k) or {} for k in ("original", "accepted", "refused"))
        planned = a.get("text", "")
        for wrong, right in CORRECTIONS.items():
            planned = planned.replace(wrong, right)
        frame = ("italics", "notes", "fields", "links", "paragraphs")
        ok = (bool(a) and yes.get("text") == planned != a["text"] and yes.get("note") == a["note"].replace(*NOTE) != a["note"]
              and all(no.get(k) == a[k] for k in (*frame, "text", "note")) and all(yes.get(k) == a[k] for k in frame)
              and len(yes.get("marks") or []) == 6 and yes.get("authors") == ["Revisora de teste"])
        report.update(word_version=made.get("word_version"), verified=written["verified"]["status"], word=seen,
                      status="PASS" if ok and written["verified"]["status"] == "PASS" else "FAIL")
    text = json.dumps(report, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["status"] in ("PASS", "NOT_RUN") else 1


if __name__ == "__main__":
    raise SystemExit(main())
