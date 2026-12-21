#!/usr/bin/env python3
"""F2 (v0.15, A7 part 2): a hedge rewritten with the same epistemic strength must not fail the comparison.

Plan: ``docs/releases/v0.15/PLAN_F1_F2.md`` (frozen before the first run). The 0.13 experiment
(``v013_hedge_removal.py``) measured hedges removed or strengthened, which must be caught. This one measures the
other side: rewrites a careful editor would accept. ``review_required`` asks the agent to judge and is acceptable;
``fail`` on a legitimate rewrite is a false alarm. Each item gets the first match of each kind:

- ``evidential_swap``: sugere/sugerem/sugeriu/sugeriram <-> indica/indicam/indicou/indicaram (both in the lexicon);
- ``evidential_outside_list``: sugere(m)/indica(m)/sugeriu/indicou + "que" -> aponta(m)/apontou + "que";
- ``modal_to_talvez``: pode/podem ser|estar -> talvez seja/sejam|esteja/estejam, not after "não"/"nem";
- ``possibility_paraphrase``: "é possível que" -> "pode ser que";
- ``parece_outside_list``: parece/parecem + ser/estar/ter -> aparenta/aparentam + the same verb.

Splits: ``science`` (discussions processed in 2024) and ``fire-trial`` are development; ``science-2023`` is the
conference, run once after any change is fixed (``--conference``). Output outside the checkout; no text stored.

    python scripts/experiments/v015_legit_hedge.py --out <dir> [--conference]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from voznativa.compare import compare  # noqa: E402

DEVELOPMENT = {"science": "~/.voznativa/fire-trial-science/items.jsonl",
               "fire-trial": "~/.voznativa/fire-trial/items.jsonl"}
CONFERENCE = {"science-2023": "~/.voznativa/fire-trial-science-2023/items.jsonl"}
KINDS = ("evidential_swap", "evidential_outside_list", "modal_to_talvez", "possibility_paraphrase",
         "parece_outside_list")

_SWAP = {"sugere": "indica", "sugerem": "indicam", "sugeriu": "indicou", "sugeriram": "indicaram"}
_SWAP.update({v: k for k, v in list(_SWAP.items())})
_SWAP_RE = re.compile(r"\b(" + "|".join(_SWAP) + r")\b")
_APONTA = {"sugere": "aponta", "sugerem": "apontam", "indica": "aponta", "indicam": "apontam",
           "sugeriu": "apontou", "indicou": "apontou"}
_APONTA_RE = re.compile(r"\b(" + "|".join(_APONTA) + r")(\s+que)\b")
_MODAL_RE = re.compile(r"(?<![Nn]ão )(?<![Nn]em )\b(pode|podem)\s+(ser|estar)\b")
_TALVEZ = {("pode", "ser"): "talvez seja", ("pode", "estar"): "talvez esteja",
           ("podem", "ser"): "talvez sejam", ("podem", "estar"): "talvez estejam"}
_POSSIVEL_RE = re.compile(r"\b(é possível que)\b")
_PARECE_RE = re.compile(r"\b(parece|parecem)(\s+(?:ser|estar|ter))\b")


def _keep_case(old: str, new: str) -> str:
    return new[0].upper() + new[1:] if old[:1].isupper() else new


def rewrites(text: str) -> list[tuple[str, str, str]]:
    """(kind, changed fragment, candidate)."""
    out = []
    m = _SWAP_RE.search(text)
    if m:
        out.append(("evidential_swap", m.group(0), text[:m.start()] + _SWAP[m.group(1)] + text[m.end():]))
    m = _APONTA_RE.search(text)
    if m:
        out.append(("evidential_outside_list", m.group(0),
                    text[:m.start()] + _APONTA[m.group(1)] + m.group(2) + text[m.end():]))
    m = _MODAL_RE.search(text)
    if m:
        new = _keep_case(m.group(1), _TALVEZ[(m.group(1).lower(), m.group(2))])
        out.append(("modal_to_talvez", m.group(0), text[:m.start()] + new + text[m.end():]))
    m = _POSSIVEL_RE.search(text)
    if m:
        out.append(("possibility_paraphrase", m.group(0), text[:m.start()] + "pode ser que" + text[m.end():]))
    m = _PARECE_RE.search(text)
    if m:
        new = {"parece": "aparenta", "parecem": "aparentam"}[m.group(1)]
        out.append(("parece_outside_list", m.group(0), text[:m.start()] + new + m.group(2) + text[m.end():]))
    return out


def measure(corpora: dict, split: str) -> dict:
    report = {}
    for name, path in corpora.items():
        rows = []
        for line in Path(path).expanduser().read_text(encoding="utf-8").splitlines():
            it = json.loads(line)
            for kind, fragment, candidate in rewrites(it["text"]):
                rep = compare(it["text"], candidate)
                rows.append({"id": it["id"], "kind": kind, "fragment": fragment, "status": rep["status"],
                             "codes": sorted({f"{i['code']}:{i['severity']}" for i in rep["issues"]
                                              if i["severity"] != "info"})[:8]})
        summary = {k: dict(Counter(r["status"] for r in rows if r["kind"] == k)) for k in KINDS}
        report[name] = {"split": split, "summary": summary, "rows": rows}
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--conference", action="store_true", help="run the conference corpus (once, after any change)")
    args = ap.parse_args(argv)
    out = Path(args.out).expanduser().resolve()
    if ROOT in out.parents or out == ROOT:
        raise SystemExit("--out must be outside the checkout")
    out.mkdir(parents=True, exist_ok=True)
    corpora, split = (CONFERENCE, "conference") if args.conference else (DEVELOPMENT, "development")
    report = {"kind": "voznativa.v015_f2_legit_hedge", "text_stored": False, "corpora": measure(corpora, split)}
    (out / f"f2-{split}.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for name, c in report["corpora"].items():
        print(name, c["split"])
        for kind, counts in c["summary"].items():
            print(f"  {kind:26} {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
