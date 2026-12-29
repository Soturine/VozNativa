#!/usr/bin/env python3
"""Public Word and PDF files for the conference of v0.108 (docs/releases/v0.108/PLAN.md). Zenodo, language Portuguese, licence CC BY, after the pages where the draws
of v0.105 and v0.106 stopped and without their records; the first file of the format in each record, up to 25 of each that open and have text. The files stay in
``~/.voznativa/files-v108/``, outside the repository; the manifests keep the record, the licence and the size, no title and no name. Prints counts only.
"""
from __future__ import annotations

import http.client
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from v099_build_word_files import SEARCH, _get  # noqa: E402
from voznativa import documents  # noqa: E402

WANTED, LARGEST, LAST = 25, 6_000_000, 60
FIRST = {"docx": 12, "pdf": 4}                                  # the page of the search where each draw stopped
BEFORE = ("v099/WORD_FILES", "v101/WORD_NOTES", "v101/WORD_NOTES_SECOND", "v105/PDF_FILES", "v106/WORD_FILES")


def main() -> int:
    before = {i["record"] for name in BEFORE for i in json.loads((ROOT / "evals" / f"{name}_MANIFEST.json").read_text(encoding="utf-8"))["items"]}
    for kind, page in FIRST.items():
        folder = Path("~/.voznativa/files-v108").expanduser() / kind
        folder.mkdir(parents=True, exist_ok=True)
        kept, unread, late = [], 0, 0
        while len(kept) < WANTED and page < LAST:
            for record in json.loads(_get(f"{SEARCH.replace('file_type=docx', 'file_type=' + kind)}&page={page}"))["hits"]["hits"]:
                meta = record["metadata"]
                file = next((f for f in record["files"] if f["key"].lower().endswith("." + kind) and f["size"] <= LARGEST), None)
                if len(kept) == WANTED or record["id"] in before | {k["record"] for k in kept} or not file or not (meta.get("license") or {}).get("id", "").startswith("cc-by-4"):
                    continue
                path = folder / f"{record['id']}.{kind}"
                try:
                    if not path.exists():
                        path.write_bytes(_get(file["links"]["self"]))
                    documents.read(path)
                except (OSError, http.client.HTTPException):
                    late += 1
                    continue
                except ValueError:
                    unread += 1
                    path.unlink()
                    continue
                kept.append({"record": record["id"], "doi": record.get("doi") or meta.get("doi"), "url": f"https://zenodo.org/records/{record['id']}", "license": "CC-BY-4.0", "bytes": path.stat().st_size})
            page += 1
        out = ROOT / "evals" / "v108" / f"{kind.upper()}_FILES_MANIFEST.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"kind": "voznativa.corpus_manifest", "source": f"zenodo-{kind}-por", "license": "CC-BY-4.0", "role": "unread_until_the_plan",
                                   "attribution": "the authors of each record, https://zenodo.org",
                                   "selection": {"rule": "scripts/v108_build_files.py", "kept": len(kept), "without_text": unread, "not_downloaded": late}, "items": kept}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(json.dumps({"kind": kind, "kept": len(kept), "without_text": unread, "not_downloaded": late, "last_page": page - 1}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
