#!/usr/bin/env python3
"""Conference of v0.109, part 2: what one version reads in sound files, to be compared with another. Run it in the folder of each version.

    python scripts/experiments/v109_whole.py OUT.json FOLDER...
"""
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from voznativa import docx, pdf  # noqa: E402

out, spent = {}, {"docx": 0.0, "pdf": 0.0}
for path in sorted(p for f in sys.argv[2:] for p in Path(f).expanduser().rglob("*") if p.suffix in (".docx", ".pdf")):
    kind, best = path.suffix[1:], 9e9
    for _ in range(3 if kind == "docx" else 1):
        start = time.process_time()
        try:
            ir = docx.extract(path, other_parts=True) if kind == "docx" else pdf.extract(path)
            said = hashlib.sha256(json.dumps([ir["elements"], ir.get("other_parts"), ir["coverage"], ir.get("hidden")], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        except ValueError as error:
            said = f"refused: {error}"
        best = min(best, time.process_time() - start)
    spent[kind] += best
    out[path.name] = said
Path(sys.argv[1]).write_text(json.dumps({"files": out, "seconds": spent}, ensure_ascii=False), encoding="utf-8")
print(len(out), {k: round(v, 1) for k, v in spent.items()})
