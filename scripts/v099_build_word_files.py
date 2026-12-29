#!/usr/bin/env python3
"""Public Word files for the conference of v0.99 (docs/releases/v0.99/PLAN.md). Zenodo, language Portuguese, licence CC BY, the most recent first; the first
``.docx`` of each record, up to 40 files that ``voznativa.docx`` opens. The files stay in ``~/.voznativa/docx-v099/``, outside the repository; the manifest
keeps the record, the licence and the size, no title and no name. Prints counts only.

    python scripts/v099_build_word_files.py
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from voznativa import docx  # noqa: E402

OUT, WANTED, LARGEST = Path("~/.voznativa/docx-v099").expanduser(), 40, 8_000_000
SEARCH = "https://zenodo.org/api/records?" + urllib.parse.urlencode({"q": "language:por", "file_type": "docx", "size": 25, "sort": "mostrecent"})


def _get(url: str) -> bytes:
    """One try more, half a minute later, when the site itself is late (502 to 504)."""
    for wait in (1.5, 30):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "corpus-research-client/1.0"}), timeout=90) as answer:
                return answer.read()
        except urllib.error.HTTPError as error:
            if error.code not in (502, 503, 504) or wait > 2:
                raise
    raise AssertionError


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    kept, seen, refused, late, page = [], 0, 0, 0, 1
    while len(kept) < WANTED and page < 30:
        for record in json.loads(_get(f"{SEARCH}&page={page}"))["hits"]["hits"]:
            if len(kept) == WANTED:
                break
            meta = record["metadata"]
            file = next((f for f in record["files"] if f["key"].lower().endswith(".docx") and f["size"] <= LARGEST), None)
            if not file or not (meta.get("license") or {}).get("id", "").startswith("cc-by-4"):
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
                docx.extract(path)
            except docx.DocxError:
                refused += 1
                continue
            kept.append({"record": record["id"], "doi": record.get("doi") or meta.get("doi"), "url": f"https://zenodo.org/records/{record['id']}", "license": "CC-BY-4.0", "bytes": path.stat().st_size})
        page += 1
    out = ROOT / "evals" / "v099" / "WORD_FILES_MANIFEST.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"kind": "voznativa.corpus_manifest", "source": "zenodo-docx-por", "license": "CC-BY-4.0", "role": "unread_until_the_plan",
                               "attribution": "the authors of each record, https://zenodo.org", "selection": {"rule": "scripts/v099_build_word_files.py", "kept": len(kept), "not_opened": refused, "not_downloaded": late}, "items": kept},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"with_the_licence": seen, "kept": len(kept), "not_opened": refused, "not_downloaded": late, "pages": page - 1}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
