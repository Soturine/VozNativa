#!/usr/bin/env python3
"""Real Word check of a correction made inside a formatted paragraph (v0.99) and inside its footnote (v0.101). Qualification instrument, never part of the product: it needs Windows with
Microsoft Word.

Word writes a paragraph with a word in italics, a note, a link and a field; ``docx.apply`` corrects two words of it, and one of the note, in a copy; Word opens both files read-only,
without repair, and says what it finds. PASS when the text is the one planned and the italics, the note, the link and the field are as they were. Word not
available -> NOT_RUN, never PASS. Only synthetic text.

    python scripts/v099_word_check.py --work <empty folder outside the repository> [--out report.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from v012_word_check import PS_HEAD, PS_TAIL, powershell  # noqa: E402
from voznativa import docx  # noqa: E402

CREATE = PS_HEAD + r"""
  $d = $w.Documents.Add()
  $s = $w.Selection
  $s.TypeText('O conceito de '); $s.Font.Italic = 1; $s.TypeText('habitat'); $s.Font.Italic = 0
  $s.TypeText(' explica o tranporte dos peixe na foz ')
  [void]$d.Fields.Add($s.Range, -1, 'QUOTE "(MARES, 2020)"', $false); [void]$s.EndKey(6)
  $s.TypeText(', como mostra o ')
  [void]$d.Hyperlinks.Add($s.Range, 'https://example.org/', $m, $m, 'mapa'); [void]$s.EndKey(6)
  $s.TypeText(' da baía.')
  [void]$d.Footnotes.Add($d.Paragraphs.Item(1).Range.Words.Item(4), $m, 'Nota sobre os termo.')
  $d.SaveAs2($env:VN_ORIGINAL, 16)
  $d.Close([ref]0)
  $out.created = $true
""" + PS_TAIL
INSPECT = PS_HEAD + r"""
  foreach ($pair in @(@('original', $env:VN_ORIGINAL), @('copy', $env:VN_COPY))) {
    $d = $w.Documents.Open($pair[1], $false, $true, $false, $m, $m, $m, $m, $m, $m, $m, $false, $false)
    $r = $d.Paragraphs.Item(1).Range
    $slanted = ''
    foreach ($c in $r.Characters) { if ($c.Font.Italic -eq -1) { $slanted += $c.Text } }
    $out[$pair[0]] = @{ text = ($r.Text -replace "[\r\a]", ''); italics = $slanted; notes = $d.Footnotes.Count; note = $d.Footnotes.Item(1).Range.Text;
                        fields = $d.Fields.Count; links = $d.Hyperlinks.Count; paragraphs = $d.Paragraphs.Count }
    $d.Close([ref]0)
  }
""" + PS_TAIL
CORRECTIONS = {"tranporte": "transporte", "peixe ": "peixes "}
NOTE = ("os termo", "os termos")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", required=True, help="empty working directory outside the repository")
    ap.add_argument("--out")
    args = ap.parse_args()
    work = Path(args.work).resolve()
    if work.is_relative_to(ROOT):
        ap.error("--work must be outside the repository")
    work.mkdir(parents=True, exist_ok=True)
    original, copy = work / "original.docx", work / "copy.docx"
    for stale in (original, copy):
        stale.unlink(missing_ok=True)
    env = {"VN_ORIGINAL": str(original), "VN_COPY": str(copy)}
    report = {"kind": "voznativa.word_check", "instrument": "scripts/v099_word_check.py"}
    made = powershell(CREATE, env)
    if not made.get("created"):
        report.update(status="NOT_RUN", reason=f"Word did not create the original: {made.get('word_error')}")
    else:
        element = docx.extract(original)["elements"][0]
        new = element["text"]
        for wrong, right in CORRECTIONS.items():
            new = new.replace(wrong, right)
        report.update(word_version=made.get("word_version"), protected_reasons=element["protected_reasons"], in_place=element.get("in_place"), fixed=element.get("fixed"))
        note = next(e for e in docx.extract(original, other_parts=True)["other_parts"] if e["kind"] == "footnote")
        written = docx.apply(original, {element["id"]: new, note["id"]: note["text"].replace(*NOTE)}, copy)
        seen = powershell(INSPECT, env)
        a, b = seen.get("original"), seen.get("copy")
        planned = a and a["text"]
        for wrong, right in CORRECTIONS.items():
            planned = planned and planned.replace(wrong, right)
        same = bool(a and b) and all(a[k] == b[k] for k in ("italics", "notes", "fields", "links", "paragraphs"))
        ok = same and b["note"] == a["note"].replace(*NOTE) != a["note"] and b["text"] == planned and b["text"] != a["text"] and a["italics"].strip() == "habitat" and (a["notes"], a["fields"], a["links"]) == (1, 2, 1)
        report.update(verified=written["verified"]["status"], word=seen, status="PASS" if ok and written["verified"]["status"] == "PASS" else "FAIL")
    text = json.dumps(report, ensure_ascii=False, indent=1)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if report["status"] in ("PASS", "NOT_RUN") else 1


if __name__ == "__main__":
    raise SystemExit(main())
