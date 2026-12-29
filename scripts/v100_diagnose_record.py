#!/usr/bin/env python3
"""How often each kind of warning of ``diagnose`` was wrong in whole revised texts, counted in the readings kept outside the repository (v0.100). Writes
``voznativa/data/diagnose_record.json``: counts by kind and by reading, and no word of any text.

    python scripts/v100_diagnose_record.py ../v012-integral-evidence
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "voznativa" / "data" / "diagnose_record.json"
# reading -> its texts, the warnings, the labels
READINGS = {"v0.91": ("news, essays, laws and speeches", None, "v091-conf/labels.json"), "v0.91, second": ("news, essays, laws and speeches", None, "v091-conf/labels2.json"),
            "v0.93": ("180 scientific articles", "v093-conf/new.json", "v093-conf/labels-eighth.json"),
            "v0.93, second": ("180 scientific articles", "v093-conf/new2.json", "v093-conf/labels-ninth.json"),
            "v0.98": ("180 scientific articles", "v098-conf/new.json", "v098-conf/labels.json"),
            "v0.100": ("180 scientific articles", "v100-conf/new.json", "v100-conf/labels.json")}


def reading(home: Path, warnings: str | None, labels: str) -> list[tuple[str, bool]]:
    """(kind, whether it was wrong) of each warning read."""
    said = json.loads((home / labels).read_text(encoding="utf-8"))
    if warnings is None:
        return [(d["type"], not d["right"]) for d in said]
    wrong = {int(n) for n in said["false"]}
    return [(d["type"], n in wrong) for n, d in enumerate(json.loads((home / warnings).read_text(encoding="utf-8")))]


def main() -> int:
    home, read, wrong, readings = Path(sys.argv[1]), Counter(), Counter(), []
    for name, (texts, warnings, labels) in READINGS.items():
        rows = reading(home, warnings, labels)
        read.update(kind for kind, _ in rows)
        wrong.update(kind for kind, bad in rows if bad)
        readings.append({"reading": name, "texts": texts, "read": len(rows), "wrong": sum(bad for _, bad in rows)})
    OUT.write_text(json.dumps({
        "schema_version": "1.0", "kind": "voznativa.diagnose_record",
        "evidence": {"level": "project_measurement", "note": "each warning read by the agent that wrote the rules, in whole texts that somebody had revised; doubtful counts as wrong"},
        "readings": readings, "types": {kind: [wrong[kind], read[kind]] for kind in sorted(read)}}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"read": sum(read.values()), "wrong": sum(wrong.values()), "kinds": len(read)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
