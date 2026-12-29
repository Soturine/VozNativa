#!/usr/bin/env python3
"""Public PDF files for the conference of v0.105 (docs/releases/v0.105/PLAN.md). Zenodo, language Portuguese, licence CC BY, the most recent first, without the
records already used for Word; the first ``.pdf`` of each record, up to 40 files of 3 to 80 pages with text on most of them. The files stay in
``~/.voznativa/pdf-v105/``, outside the repository; the manifest keeps the record, the licence and the size, no title and no name. Prints counts only.
"""
from __future__ import annotations

import http.client
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from v099_build_word_files import SEARCH, _get  # noqa: E402
from voznativa import pdf  # noqa: E402

OUT, WANTED, PAGES, LARGEST = Path("~/.voznativa/pdf-v105").expanduser(), 40, 20, 6_000_000
SEARCH_PDF = SEARCH.replace("file_type=docx", "file_type=pdf")
BEFORE = ("v099/WORD_FILES_MANIFEST.json", "v101/WORD_NOTES_MANIFEST.json", "v101/WORD_NOTES_SECOND_MANIFEST.json")


def fits(path: Path) -> bool:
    ir = pdf.extract(path)
    text = " ".join(e["text"] for e in ir["elements"]).lower().split()
    ours = sum(w in ("de", "que", "não", "uma", "para", "com", "dos", "das") for w in text)
    return 3 <= ir["source"]["pages"] <= 80 and len(ir["pages_without_text"]) * 2 < ir["source"]["pages"] and ours > .06 * len(text)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    before = {i["record"] for name in BEFORE for i in json.loads((ROOT / "evals" / name).read_text(encoding="utf-8"))["items"]}
    kept, seen, refused, late, unfit, page = [], 0, 0, 0, 0, 1
    while len(kept) < WANTED and page <= PAGES:
        for record in json.loads(_get(f"{SEARCH_PDF}&page={page}"))["hits"]["hits"]:
            if len(kept) == WANTED:
                break
            meta = record["metadata"]
            file = next((f for f in record["files"] if f["key"].lower().endswith(".pdf") and f["size"] <= LARGEST), None)
            if record["id"] in before | {k["record"] for k in kept} or not file or not (meta.get("license") or {}).get("id", "").startswith("cc-by-4"):
                continue
            seen += 1
            path = OUT / f"{record['id']}.pdf"
            if not path.exists():
                try:
                    path.write_bytes(_get(file["links"]["self"]))
                except (OSError, http.client.HTTPException):          # refused, or cut in the middle
                    late += 1
                    continue
            try:
                good = fits(path)
            except ValueError:
                refused += 1
                path.unlink()
                continue
            if not good:
                unfit += 1
                path.unlink()
                continue
            kept.append({"record": record["id"], "doi": record.get("doi") or meta.get("doi"), "url": f"https://zenodo.org/records/{record['id']}", "license": "CC-BY-4.0", "bytes": path.stat().st_size})
        page += 1
    out = ROOT / "evals" / "v105" / "PDF_FILES_MANIFEST.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"kind": "voznativa.corpus_manifest", "source": "zenodo-pdf-por", "license": "CC-BY-4.0", "role": "unread_until_the_plan",
                               "attribution": "the authors of each record, https://zenodo.org", "selection": {"rule": "scripts/v105_build_pdf_files.py", "kept": len(kept), "too_short_long_or_scanned": unfit, "not_opened": refused, "not_downloaded": late}, "items": kept},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"with_the_licence": seen, "kept": len(kept), "too_short_long_or_scanned": unfit, "not_opened": refused, "not_downloaded": late, "pages": page - 1}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
