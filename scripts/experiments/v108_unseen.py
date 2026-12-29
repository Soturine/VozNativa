#!/usr/bin/env python3
"""Conference of v0.108, part 2: the warnings of hidden text in the files of ``evals/v108/*_FILES_MANIFEST.json``. The text goes to OUT.json, outside the repository.

    python scripts/experiments/v108_unseen.py FOLDER OUT.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voznativa import docx, pdf  # noqa: E402

files = sorted(p for p in Path(sys.argv[1]).expanduser().rglob("*") if p.suffix in (".docx", ".pdf"))
found = {p.name: (docx if p.suffix == ".docx" else pdf).extract(p, **({"other_parts": True} if p.suffix == ".docx" else {})).get("hidden", []) for p in files}
Path(sys.argv[2]).write_text(json.dumps({k: v for k, v in found.items() if v}, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({kind: {"files": sum(n.endswith(kind) for n in found), "warned": sum(n.endswith(kind) and bool(v) for n, v in found.items())} for kind in ("docx", "pdf")}))
