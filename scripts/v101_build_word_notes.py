#!/usr/bin/env python3
"""Public Word files with footnotes for the conference of v0.101 (docs/releases/v0.101/PLAN.md). Zenodo, language Portuguese, licence CC BY, the most recent
first, without the records of v0.99; the first ``.docx`` of each record, up to 30 files with at least one note of five words. The files stay in
``~/.voznativa/docx-v101/``, outside the repository; the manifest keeps the record, the licence and the size, no title and no name. Prints counts only.

    python scripts/v101_build_word_notes.py [second]        "second": the next ten, for the confirmation
"""
from __future__ import annotations

import json
import sys
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from v099_build_word_files import LARGEST, SEARCH, _get  # noqa: E402
from voznativa import docx  # noqa: E402

SECOND = sys.argv[1:] == ["second"]
OUT, WANTED, PAGES = Path("~/.voznativa/docx-v101" + ("-second" if SECOND else "")).expanduser(), 10 if SECOND else 30, 40
BEFORE = ["v099/WORD_FILES_MANIFEST.json", *(["v101/WORD_NOTES_MANIFEST.json"] if SECOND else [])]


def has_notes(path: Path) -> bool:
    return any(e["kind"] in ("footnote", "endnote") and len(e["text"].split()) >= 5 for e in docx.extract(path, other_parts=True).get("other_parts", []))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    before = {i["record"] for name in BEFORE for i in json.loads((ROOT / "evals" / name).read_text(encoding="utf-8"))["items"]}
    kept, seen, refused, late, plain, page = [], 0, 0, 0, 0, 10 if SECOND else 1        # the first draw stopped at page 10
    while len(kept) < WANTED and page < PAGES:
        for record in json.loads(_get(f"{SEARCH}&page={page}"))["hits"]["hits"]:
            if len(kept) == WANTED:
                break
            meta = record["metadata"]
            file = next((f for f in record["files"] if f["key"].lower().endswith(".docx") and f["size"] <= LARGEST), None)
            if record["id"] in before | {k["record"] for k in kept} or not file or not (meta.get("license") or {}).get("id", "").startswith("cc-by-4"):
                continue
            seen += 1
            path = OUT / f"{record['id']}.docx"
            if not path.exists():
                try:
                    path.write_bytes(_get(file["links"]["self"]))
                except urllib.error.HTTPError:
                    late += 1
                    continue
            try:
                noted = has_notes(path)
            except docx.DocxError:
                refused += 1
                continue
            if not noted:
                plain += 1
                path.unlink()
                continue
            kept.append({"record": record["id"], "doi": record.get("doi") or meta.get("doi"), "url": f"https://zenodo.org/records/{record['id']}", "license": "CC-BY-4.0", "bytes": path.stat().st_size})
        page += 1
    out = ROOT / "evals" / "v101" / f"WORD_NOTES{'_SECOND' if SECOND else ''}_MANIFEST.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"kind": "voznativa.corpus_manifest", "source": "zenodo-docx-por", "license": "CC-BY-4.0", "role": "unread_until_the_plan",
                               "attribution": "the authors of each record, https://zenodo.org", "selection": {"rule": "scripts/v101_build_word_notes.py", "kept": len(kept), "without_notes": plain, "not_opened": refused, "not_downloaded": late}, "items": kept},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"with_the_licence": seen, "kept": len(kept), "without_notes": plain, "not_opened": refused, "not_downloaded": late, "pages": page - 1}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
