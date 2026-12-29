#!/usr/bin/env python3
"""v0.102 conference: changes written as tracked changes in public Word files, and what accepting or refusing them all gives, read by a second program
(docs/releases/v0.102/PLAN.md). Prints counts only.

    python scripts/experiments/v102_word_track.py --before <checkout of v0.101> [--out report.json]
"""
from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts" / "experiments")]
from v101_word_notes import FILES, letter, sentence  # noqa: E402
from voznativa import docx  # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
AUTHOR = "VozNativa"
HINTS = {W + "proofErr", W + "lastRenderedPageBreak"}         # Word writes these two again by itself: where its speller stopped, and where a page ended
PLAIN = "import json,sys; sys.path.insert(0,sys.argv[1]); from voznativa import docx; docx.apply(sys.argv[2],json.load(open(sys.argv[3],encoding='utf-8')),sys.argv[4])"


def view(path: Path, side: str = "") -> dict:
    """part -> each paragraph as letters with their format and other tags in order, after ``side`` ("accept" or "refuse"). Reads with ElementTree, not with the program."""
    out = {}
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not name.endswith(("document.xml", "footnotes.xml", "endnotes.xml")):
                out[name] = z.read(name)
                continue
            rows: list = []

            def walk(node, look):
                for child in node:
                    tag = child.tag
                    new = child.get(W + "author") == AUTHOR              # the marks the author of the file had put there are not touched
                    if tag in HINTS or (new and ((side == "accept" and tag == W + "del") or (side == "refuse" and tag == W + "ins"))):
                        continue
                    if side and new and tag in (W + "ins", W + "del"):
                        walk(child, look)
                    elif tag == W + "r":
                        own = child.find(W + "rPr")
                        walk(child, "" if own is None else ElementTree.tostring(own))
                    elif tag in (W + "t", W + "delText"):
                        rows.extend((look, letter) for letter in child.text or "")
                    elif tag != W + "rPr" or node.tag != W + "r":
                        rows.append((tag, tuple(sorted(child.attrib.items())), (child.text or "").strip()))
                        walk(child, look)
            walk(ElementTree.fromstring(z.read(name)), "")
            out[name] = rows
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--before", required=True)
    ap.add_argument("--out")
    args = ap.parse_args()
    rnd, total, errors = random.Random(102), {"letter": Counter(), "sentence": Counter()}, {}
    for item in json.loads((ROOT / "evals" / "v101" / "WORD_NOTES_MANIFEST.json").read_text(encoding="utf-8"))["items"]:
        path = FILES / f"{item['record']}.docx"
        try:
            ir = docx.extract(path, other_parts=True)
            elements = [e for e in [*ir["elements"], *ir["other_parts"]] if e.get("editable") or e.get("in_place")]
            for kind, change in (("letter", letter), ("sentence", sentence)):
                fit, _ = docx.fitting(path, {e["id"]: new for e in elements if (new := change(e, rnd))})
                if not fit:
                    continue
                with tempfile.TemporaryDirectory() as folder:
                    marked, plain, old, edits = (Path(folder) / n for n in ("marked.docx", "plain.docx", "old.docx", "edits.json"))
                    refused = 0
                    try:
                        docx.apply(path, fit, marked, track=AUTHOR)
                    except docx.DocxError:                      # one that does not fit stops the file: find which
                        good = {}
                        for pid, text in fit.items():
                            try:
                                docx.apply(path, {pid: text}, marked, overwrite=True, track=AUTHOR)
                                good[pid] = text
                            except docx.DocxError:
                                refused += 1
                        docx.apply(path, good, marked, overwrite=True, track=AUTHOR)
                        total[kind].update(tried=len(fit), refused=refused)
                        fit = good
                    else:
                        total[kind].update(tried=len(fit))
                    docx.apply(path, fit, plain)
                    edits.write_text(json.dumps(fit, ensure_ascii=False), encoding="utf-8")
                    subprocess.run([sys.executable, "-c", PLAIN, str(Path(args.before).resolve()), str(path), str(edits), str(old)], check=True)
                    total[kind].update(files=1, accept_wrong=view(marked, "accept") != view(plain), refuse_wrong=view(marked, "refuse") != view(path),
                                       differs_from_v0101=plain.read_bytes() != old.read_bytes(), check_failed=docx.check(path, marked)["status"] != "PASS")
        except Exception as error:  # noqa: BLE001 - the conference counts what was not handled
            errors[str(item["record"])] = f"{type(error).__name__}: {error}"[:200]
    report = {**{k: dict(v) for k, v in total.items()}, "errors": errors}
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
