#!/usr/bin/env python3
"""Real Word check of a delivered DOCX copy (v0.12 VN12-04, criterion D2). Qualification instrument, never part
of the product: it needs Windows with Microsoft Word and drives Word through PowerShell COM.

1. **Word writes the original** (so the package is Word's own, not a hand-built fixture): a heading, plain
   paragraphs, a comment, a table, a footnote, a header and a tracked change, all with synthetic text.
2. ``voznativa.docx.apply`` edits one editable paragraph into a new copy (the original is never written).
3. Word opens the original and the copy **read-only**, alerts off, without repair, and reads back paragraphs,
   revisions, comments, footnotes, pages and every paragraph's text, and exports each to PDF (the render).

Word not available -> NOT_RUN, never PASS. The report names files only and holds only synthetic text.

    python scripts/v012_word_check.py --work <empty dir outside the repo> [--out report.json]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

TARGET = "A compra do regador foi aprovada por unanimidade."
NEW_TEXT = "A compra do regador foi aprovada por todos os presentes."

PS_HEAD = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding $false
$m = [Type]::Missing
$out = @{}
$w = $null
try {
  $w = New-Object -ComObject Word.Application
  $w.Visible = $false
  $w.DisplayAlerts = 0
  $out.word_version = $w.Version
"""
PS_TAIL = r"""
} catch {
  $out.word_error = $_.Exception.Message.Split("`n")[0]
} finally {
  if ($w -ne $null) { try { $w.Quit() } catch {} ; [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($w) }
}
$out | ConvertTo-Json -Depth 4 -Compress
"""
CREATE = PS_HEAD + r"""
  $d = $w.Documents.Add()
  $s = $w.Selection
  $s.Style = $d.Styles.Item(-2)
  $s.TypeText('Ata da assembleia da horta'); $s.TypeParagraph()
  $s.Style = $d.Styles.Item(-1)
  $s.TypeText('A compra do regador foi aprovada por unanimidade.'); $s.TypeParagraph()
  $s.TypeText('O caixa fechou o mês com saldo positivo.'); $s.TypeParagraph()
  $s.TypeText('O mutirão será no sábado de manhã.'); $s.TypeParagraph()
  $s.TypeText('As sementes chegam na quinta-feira.'); $s.TypeParagraph()
  [void]$d.Comments.Add($d.Paragraphs.Item(3).Range, 'Conferir com a tesouraria.')
  [void]$d.Footnotes.Add($d.Paragraphs.Item(5).Range.Characters.Last, $m, 'Nota sobre a doação de sementes.')
  $t = $d.Tables.Add($s.Range, 2, 2)
  $t.Cell(1,1).Range.Text = 'Canteiro'; $t.Cell(1,2).Range.Text = 'Responsável'
  $t.Cell(2,1).Range.Text = 'Cebolinha'; $t.Cell(2,2).Range.Text = 'Turma B'
  $d.Sections.Item(1).Headers.Item(1).Range.Text = 'Cooperativa Horta Viva'
  $d.TrackRevisions = $true
  $f = $d.Paragraphs.Item(4).Range.Find
  [void]$f.Execute('sábado', $false, $true, $false, $false, $false, $true, 0, $false, 'domingo', 1)
  $d.TrackRevisions = $false
  $d.SaveAs2($env:VN_ORIGINAL, 16)
  $d.Close([ref]0)
  $out.created = $true
""" + PS_TAIL
INSPECT = PS_HEAD + r"""
  foreach ($pair in @(@('original', $env:VN_ORIGINAL), @('copy', $env:VN_COPY))) {
    $label = $pair[0]; $path = $pair[1]
    try {
      # FileName, ConfirmConversions, ReadOnly, AddToRecentFiles, ..., Visible (12th), OpenAndRepair (13th) = false
      $d = $w.Documents.Open($path, $false, $true, $false, $m, $m, $m, $m, $m, $m, $m, $false, $false)
      $texts = @()
      foreach ($p in $d.Paragraphs) { $texts += ($p.Range.Text -replace "[\r\a]", '') }
      $pdf = [System.IO.Path]::ChangeExtension($path, '.render.pdf')
      $d.ExportAsFixedFormat($pdf, 17)
      $out[$label] = @{ opened = $true; paragraphs = $d.Paragraphs.Count; revisions = $d.Revisions.Count;
                        comments = $d.Comments.Count; footnotes = $d.Footnotes.Count; tables = $d.Tables.Count;
                        pages = $d.ComputeStatistics(2); texts = $texts; render = [System.IO.Path]::GetFileName($pdf) }
      $d.Close([ref]0)
    } catch {
      $out[$label] = @{ opened = $false; error = $_.Exception.Message.Split("`n")[0] }
    }
  }
""" + PS_TAIL


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def powershell(script: str, env: dict, timeout: int = 240) -> dict:
    try:
        done = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                              env=dict(os.environ, **env), capture_output=True, text=True, encoding="utf-8", timeout=timeout)
        lines = done.stdout.strip().splitlines()
        return json.loads(lines[-1]) if lines else {"word_error": (done.stderr.strip().splitlines() or ["?"])[-1]}
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as error:
        return {"word_error": type(error).__name__}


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
    report = {"kind": "voznativa.word_check", "instrument": "scripts/v012_word_check.py",
              "documents": {"original": original.name, "copy": copy.name}}

    created = powershell(CREATE, env)
    if created.get("word_error") or not original.exists():
        report.update(status="NOT_RUN", reason=f"Word did not create the original: {created.get('word_error')}")
        return finish(report, args.out)
    report["word_version"] = created.get("word_version")

    from voznativa import docx
    ir = docx.extract(original)
    report["voznativa_extract"] = {"summary": ir["summary"], "text_complete": ir["coverage"]["text_complete"],
                                   "body": {k: v for k, v in ir["coverage"]["body"].items() if v},
                                   "unread_parts": [p["part"] for p in ir["coverage"]["parts"] if not p["read"]],
                                   "protected_reasons": sorted({r for e in ir["elements"]
                                                                for r in e["protected_reasons"]})}
    target = next((e for e in ir["elements"] if e["text"] == TARGET), None)
    if target is None or not target["editable"]:
        report.update(status="FAIL", reason=f"target paragraph not editable: {target and target['protected_reasons']}")
        return finish(report, args.out)
    before = sha(original)
    applied = docx.apply(original, {target["id"]: NEW_TEXT}, copy)
    report.update(edited=applied["edited"], voznativa_verified=applied["verified"]["status"])

    word = powershell(INSPECT, env)
    report["source_intact"] = sha(original) == before
    orig, cp = word.get("original") or {}, word.get("copy") or {}
    if word.get("word_error"):
        report.update(status="NOT_RUN", reason=word["word_error"])
        return finish(report, args.out)
    try:
        import pypdf
        pages = {label: len(pypdf.PdfReader(str(work / info["render"])).pages)
                 for label, info in (("original", orig), ("copy", cp)) if info.get("render")}
    except ImportError:
        pages = {}
    keys = ("paragraphs", "revisions", "comments", "footnotes", "tables", "pages")
    checks = {
        "original_opens": bool(orig.get("opened")),
        "copy_opens_without_repair": bool(cp.get("opened")),
        **{f"same_{k}": orig.get(k) == cp.get(k) for k in keys},
        "edit_read_back_by_word": NEW_TEXT in (cp.get("texts") or []),
        "other_paragraphs_identical": [t for t in (orig.get("texts") or []) if t != TARGET]
                                      == [t for t in (cp.get("texts") or []) if t != NEW_TEXT],
        "render_pages_equal": bool(pages) and pages.get("original") == pages.get("copy"),
        "source_intact": report["source_intact"],
    }
    report.update(observed={label: {k: info.get(k) for k in ("opened", "error") + keys}
                            for label, info in (("original", orig), ("copy", cp))},
                  render_pages=pages, checks=checks, status="PASS" if all(checks.values()) else "FAIL")
    return finish(report, args.out)


def finish(report: dict, out: str | None) -> int:
    text = json.dumps(report, ensure_ascii=False, indent=1)
    if out:
        Path(out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return {"PASS": 0, "FAIL": 1}.get(report["status"], 2)


if __name__ == "__main__":
    raise SystemExit(main())
