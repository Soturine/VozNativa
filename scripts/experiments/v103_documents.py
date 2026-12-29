#!/usr/bin/env python3
"""v0.103 conference: ``diagnose`` and ``compare`` on public Word files give what they give on their text, and each warning points to its word
(docs/releases/v0.103/PLAN.md). Prints counts only.

    python scripts/experiments/v103_documents.py [--out report.json]
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import random
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voznativa import cli, documents, docx  # noqa: E402

SETS = {"v099": "WORD_FILES_MANIFEST.json", "v101": "WORD_NOTES_MANIFEST.json"}


def said(*args: str) -> dict:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        cli.main([str(a) for a in args])
    return json.loads(out.getvalue())


def one(path: Path, folder: Path, rnd: random.Random) -> Counter:
    text = folder / "text.txt"
    text.write_text(documents.read(path)[0], encoding="utf-8")
    whole, plain = said("diagnose", path), said("diagnose", text)
    row, ir = Counter(files=1, warnings=len(whole["diagnostics"])), docx.extract(path, other_parts=True)
    paragraphs = {e["id"]: e["text"] for e in [*ir["elements"], *ir["other_parts"]]}
    places = [d.pop("place") for d in whole["diagnostics"]]
    row["warnings_differ"] += whole["diagnostics"] != plain["diagnostics"]
    source = text.read_text(encoding="utf-8")
    for d, place in zip(whole["diagnostics"], places):
        end = min(d["end"], d["start"] + len(paragraphs[place["paragraph"]]) - place["at"])
        row["misplaced"] += paragraphs[place["paragraph"]][place["at"]:place["at"] + end - d["start"]] != source[d["start"]:end]
    open_ = [e for e in ir["elements"] if (e["editable"] or e.get("in_place")) and len(e["text"].split()) >= 12]
    if open_:
        e = rnd.choice(open_)
        words = e["text"].split(" ")
        fit, _ = docx.fitting(path, {e["id"]: " ".join(words[:5] + ["não"] + words[5:])})
        if fit:
            copy, other = folder / "copy.docx", folder / "other.txt"
            docx.apply(path, fit, copy, overwrite=True)
            other.write_text(documents.read(copy)[0], encoding="utf-8")
            a, b = said("compare", path, copy), said("compare", text, other)
            a.pop("sources")
            row.update(compared=1, comparison_differs=a != b, not_seen=a["status"] == "no_deterministic_issues")
    return row


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out")
    args = ap.parse_args()
    rnd, total, errors = random.Random(103), {}, {}
    for home, manifest in SETS.items():
        rows = Counter()
        for item in json.loads((ROOT / "evals" / home / manifest).read_text(encoding="utf-8"))["items"]:
            path = Path(f"~/.voznativa/docx-{home}").expanduser() / f"{item['record']}.docx"
            with tempfile.TemporaryDirectory() as folder:
                try:
                    rows.update(one(path, Path(folder), rnd))
                except Exception as error:  # noqa: BLE001 - the conference counts what was not handled
                    errors[path.stem] = f"{type(error).__name__}: {error}"[:200]
        total[home] = dict(rows)
    report = {**total, "errors": errors}
    if args.out:
        Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
