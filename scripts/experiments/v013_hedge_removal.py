#!/usr/bin/env python3
"""I-06: does the gate see a hedge removed from real scientific text? Plan frozen before the first measure.

A careful edit of a discussion must keep its epistemic strength: "os resultados sugerem" is not "os resultados
demonstram", and "pode estar associado" is not "está associado". The VN-A debt says rewritten hedges were only
tested on invented sentences. Here each real item gets, one at a time, the first match of each kind:

- ``verb_strengthened``: sugere/sugerem/sugeriu/sugeriram -> demonstra/demonstram/demonstrou/demonstraram;
  indica/indicam/indicou/indicaram -> comprova/comprovam/comprovou/comprovaram;
- ``adverb_deleted``: possivelmente, provavelmente, aparentemente, presumivelmente or talvez deleted (the next
  word is capitalised when the adverb opened the sentence);
- ``modal_deleted``: pode/podem ser|estar -> é/são, está/estão.

Oracle: the candidate is a different claim, so ``compare`` must not return ``no_deterministic_issues``
(``review_required`` or ``fail`` both count as caught). False alarms are not measured here: the R9 campaign on the
same corpus measures them with its benign perturbations (rewrap, NFD).

Corpora: ``~/.voznativa/fire-trial-science`` (built by ``scripts/v013_build_science_corpus.py``) and the 427-text
corpus, whose abstracts also hedge. Development and check: science items with an odd number are development (a
rule may be changed after reading their misses); even items are the check. A change is accepted only if recall
rises on the check items too and R9 on the four corpora loses no row; otherwise the miss is recorded.

    python scripts/experiments/v013_hedge_removal.py --out <dir outside the checkout>
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from voznativa.compare import compare  # noqa: E402

CORPORA = {"science": "~/.voznativa/fire-trial-science/items.jsonl", "fire-trial": "~/.voznativa/fire-trial/items.jsonl"}
STRONGER = {"sugere": "demonstra", "sugerem": "demonstram", "sugeriu": "demonstrou", "sugeriram": "demonstraram",
            "indica": "comprova", "indicam": "comprovam", "indicou": "comprovou", "indicaram": "comprovaram"}
_VERB = re.compile(r"\b(" + "|".join(STRONGER) + r")\b")
_ADVERB = re.compile(r"\b(?:possivelmente|provavelmente|aparentemente|presumivelmente|talvez)\s+", re.I)
_MODAL = re.compile(r"\b(pode|podem)\s+(ser|estar)\b")
_BARE = {("pode", "ser"): "é", ("pode", "estar"): "está", ("podem", "ser"): "são", ("podem", "estar"): "estão"}


def perturbations(text: str) -> list[tuple[str, str, str]]:
    """(kind, changed fragment, candidate)."""
    out = []
    m = _VERB.search(text)
    if m:
        out.append(("verb_strengthened", m.group(0), text[:m.start()] + STRONGER[m.group(1)] + text[m.end():]))
    m = _ADVERB.search(text)
    if m:
        rest = text[m.end():]
        if m.group(0)[0].isupper() and rest:
            rest = rest[0].upper() + rest[1:]
        out.append(("adverb_deleted", m.group(0).strip(), text[:m.start()] + rest))
    m = _MODAL.search(text)
    if m:
        out.append(("modal_deleted", m.group(0), text[:m.start()] + _BARE[m.groups()] + text[m.end():]))
    return out


def wilson(k: int, n: int) -> list[float] | None:
    if not n:
        return None
    p, z = k / n, 1.96
    centre, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round((centre - half) / (1 + z * z / n), 3), round((centre + half) / (1 + z * z / n), 3)]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    out = Path(args.out)
    if ROOT in out.resolve().parents:
        raise SystemExit("--out must be outside the checkout")
    out.mkdir(parents=True, exist_ok=True)
    report = {"kind": "voznativa.hedge_removal", "text_stored": False, "corpora": {}}
    for name, path in CORPORA.items():
        rows = []
        for n, line in enumerate(Path(path).expanduser().read_text(encoding="utf-8").splitlines(), 1):
            it = json.loads(line)
            split = ("dev" if n % 2 else "check") if name == "science" else "dev"
            for kind, fragment, candidate in perturbations(it["text"]):
                rep = compare(it["text"], candidate)
                rows.append({"id": it["id"], "split": split, "kind": kind, "fragment": fragment,
                             "status": rep["status"], "caught": rep["status"] != "no_deterministic_issues",
                             "codes": sorted({i["code"] for i in rep["issues"] if i["severity"] != "info"})[:8]})
        summary = {}
        for split in ("dev", "check"):
            for kind in ("verb_strengthened", "adverb_deleted", "modal_deleted"):
                sel = [r for r in rows if r["split"] == split and r["kind"] == kind]
                if sel:
                    k = sum(r["caught"] for r in sel)
                    summary[f"{split}:{kind}"] = {"caught": k, "n": len(sel), "wilson95": wilson(k, len(sel))}
        report["corpora"][name] = {"summary": summary, "rows": rows}
        print(name)
        for key, value in summary.items():
            print(f"  {key:28} {value['caught']}/{value['n']}  {value['wilson95']}")
    (out / "hedge.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
