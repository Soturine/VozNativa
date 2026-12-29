#!/usr/bin/env python3
"""v0.100: the warnings of ``diagnose`` on the public Word files of v0.99, for a person to read without seeing ``trust`` (docs/releases/v0.100/PLAN.md).

    python scripts/experiments/v100_word_warnings.py <out.json>        # outside the repository: it has excerpts
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voznativa import docx  # noqa: E402
from voznativa.diagnose import diagnose  # noqa: E402

FILES, MOST = Path("~/.voznativa/docx-v099").expanduser(), 200


def main() -> int:
    found, words = [], 0
    items = json.loads((ROOT / "evals" / "v099" / "WORD_FILES_MANIFEST.json").read_text(encoding="utf-8"))["items"]
    for item in items:
        text = "\n\n".join(e["text"] for e in docx.extract(FILES / f"{item['record']}.docx")["elements"] if e["text"].strip())
        words += len(text.split())
        for d in diagnose(text, {"register": {"value": "professional-formal"}})["diagnostics"]:
            around = text[max(0, d["start"] - 130):d["start"]] + "[[" + text[d["start"]:d["end"]][:200] + "]]" + text[d["end"]:d["end"] + 80]
            found.append({"id": item["record"], "type": d["type"], "trust": d["trust"], "action": d["action"], "fix": d.get("fix"), "start": d["start"], "around": " ".join(around.split())})
    drawn = found if len(found) <= MOST else sorted(random.Random(100).sample(found, MOST), key=lambda d: (d["type"], d["id"], d["start"]))
    Path(sys.argv[1]).write_text(json.dumps(drawn, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(json.dumps({"files": len(items), "words": words, "warnings": len(found), "to_read": len(drawn)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
