"""Run the frozen v0.11 diagnostic cases (evals/v011/diagnose_cases.json).

Each case lists statuses that must not appear (``forbid_any``) and
type/status pairs that must appear (``expect``). Prints one line per case and
a JSON summary; exit 0 only when every case passes.

    python scripts/v011_diagnose_cases.py [--json out.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from voznativa.diagnose import diagnose  # noqa: E402

CASES = ROOT / "evals" / "v011" / "diagnose_cases.json"


def _context(spec: dict | None) -> dict | None:
    if not spec:
        return None
    return {k: {"value": v, "source": "declared"} for k, v in spec.items()}


def check(case: dict) -> dict:
    found = diagnose(case["text"], _context(case.get("context")))["diagnostics"]
    pairs = [(d["type"], d["status"]) for d in found]
    problems = [f"forbidden {st} on {t}" for t, st in pairs if st in case.get("forbid_any", [])]
    problems += [f"missing {t}/{st}" for t, st in case.get("expect", []) if (t, st) not in pairs]
    return {"id": case["id"], "ok": not problems, "found": pairs, "problems": problems}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
    results = [check(c) for c in cases]
    for r in results:
        print(("PASS" if r["ok"] else "FAIL"), r["id"], "; ".join(r["problems"]) or "", r["found"])
    summary = {"cases": len(results), "passed": sum(r["ok"] for r in results),
               "false_error_confirmed": sum(any("forbidden ERROR_CONFIRMED" in p for p in r["problems"])
                                            for r in results),
               "missed_expected": sum(any(p.startswith("missing") for p in r["problems"]) for r in results)}
    print(json.dumps(summary))
    if args.json:
        Path(args.json).write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False,
                                              indent=1), encoding="utf-8")
    return 0 if summary["passed"] == summary["cases"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
