#!/usr/bin/env python3
"""Public Word files for the conference of v0.106 (docs/releases/v0.106/PLAN.md). Zenodo, language Portuguese, licence CC BY, from page 11 of the search on,
where the earlier draws stopped, without their records; the first ``.docx`` of each record, up to 25 files that open and have ten paragraphs of six words. The files
stay in ``~/.voznativa/docx-v106/``, outside the repository; the manifest keeps the record, the licence and the size, no title and no name. Prints counts only.
"""
from __future__ import annotations

import http.client
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from v099_build_word_files import LARGEST, SEARCH, _get  # noqa: E402
from voznativa import docx  # noqa: E402

OUT, WANTED, PAGES = Path("~/.voznativa/docx-v106").expanduser(), 25, 60
BEFORE = ("v099/WORD_FILES_MANIFEST.json", "v101/WORD_NOTES_MANIFEST.json", "v101/WORD_NOTES_SECOND_MANIFEST.json", "v105/PDF_FILES_MANIFEST.json")


def fits(path: Path) -> bool:
    return sum(len(e["text"].split()) >= 6 for e in docx.extract(path)["elements"]) >= 10


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    before = {i["record"] for name in BEFORE for i in json.loads((ROOT / "evals" / name).read_text(encoding="utf-8"))["items"]}
    kept, seen, refused, late, plain, page = [], 0, 0, 0, 0, 11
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
                except (OSError, http.client.HTTPException):
                    late += 1
                    continue
            try:
                good = fits(path)
            except docx.DocxError:
                refused += 1
                path.unlink()
                continue
            if not good:
                plain += 1
                path.unlink()
                continue
            kept.append({"record": record["id"], "doi": record.get("doi") or meta.get("doi"), "url": f"https://zenodo.org/records/{record['id']}", "license": "CC-BY-4.0", "bytes": path.stat().st_size})
        page += 1
    out = ROOT / "evals" / "v106" / "WORD_FILES_MANIFEST.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"kind": "voznativa.corpus_manifest", "source": "zenodo-docx-por", "license": "CC-BY-4.0", "role": "unread_until_the_plan",
                               "attribution": "the authors of each record, https://zenodo.org", "selection": {"rule": "scripts/v106_build_word_files.py", "kept": len(kept), "too_short": plain, "not_opened": refused, "not_downloaded": late}, "items": kept},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"with_the_licence": seen, "kept": len(kept), "too_short": plain, "not_opened": refused, "not_downloaded": late, "pages": page - 1}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
