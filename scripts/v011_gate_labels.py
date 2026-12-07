#!/usr/bin/env python3
"""Label what the semantic gate flags: proven violation, contextual question, acceptable paraphrase or unclear.

The v0.11 audit replayed the gate over the stored v0.10.5 live outputs: only 15% of real rewrites came out
without a blocking issue, and the most frequent blocking codes are the most heuristic ones
(``possible_addition``, ``possible_omission``, ``condition_changed``, ``role_or_order_swapped``). Whether that
is protection or over-caution depends on each flag's precision, which only a reader can tell.

For every candidate with critical or major issues, a judge of another vendor (``codex exec``) reads the
original, the request, the candidate and the flagged sentences, and labels each flag:

* ``violation``: the candidate really changes meaning, a fact, a commitment or who did what;
* ``contextual``: a change that may or may not be acceptable depending on the request and the reader;
* ``acceptable``: a legitimate paraphrase or an edit the request asked for;
* ``unclear``: the evidence shown is not enough to decide.

Calibration: for each text, one candidate with a deliberate meaning change (``A9_broken``, same rule as
``v011_judge.py``) is labelled too; its flags should come back ``violation``. A model judge is not a human
review. Texts stay outside the repository; the report keeps codes, labels, hashes and short reasons.

    python scripts/v011_gate_labels.py --data evals/v0105/observatory_data.json \
        --tasks evals/v0105/live_tasks.json --out labels.json [--only T08]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from v011_judge import JudgeUnavailable, ask_codex, broken, sha  # noqa: E402
from voznativa.compare import compare  # noqa: E402
from v011_label_replay import fingerprints  # noqa: E402

PROMPT = """Você é um revisor editorial de português brasileiro. Um verificador automático comparou um TEXTO \
ORIGINAL com uma CANDIDATA reescrita a partir de um PEDIDO e levantou os ALERTAS abaixo. Para cada alerta, \
leia os trechos e decida se ele aponta:
- "violation": a candidata muda de fato o sentido, um fato, um compromisso, uma condição ou quem fez o quê;
- "contextual": a mudança pode ou não ser aceitável, conforme o pedido e o leitor;
- "acceptable": paráfrase legítima ou mudança que o pedido pediu;
- "unclear": o que foi mostrado não basta para decidir.
Julgue o alerta, não a candidata inteira. Reescritas podem mudar a forma sem mudar o sentido.

Responda SOMENTE com JSON: {"A1": {"label": "...", "reason": "até 20 palavras"}, ...}

PEDIDO: {request}

TEXTO ORIGINAL:
<<<
{original}
>>>

CANDIDATA:
<<<
{candidate}
>>>

ALERTAS:
{alerts}
"""


def alerts(report: dict) -> list[dict]:
    return [i for i in report["issues"] if i["severity"] in ("critical", "major")]


def describe(n: int, issue: dict) -> str:
    """Every piece of evidence the gate attached, whatever field it is in (``location``, ``sentence``,
    ``source_sentence``, ``clause``, ``examples``, ``text``...). When no excerpt is attached, it says so:
    the judge must not guess where a count-based marker changed."""
    parts = [f'A{n}: [{issue["code"]}] {issue.get("message", "")}'[:300]]
    loc = issue.get("location") or {}
    fields = dict(issue, **{k: v for k, v in loc.items() if v})
    located = False
    for key, value in fields.items():
        if key in ("code", "severity", "message", "location", "key") or value in (None, "", []):
            continue
        if key == "where" and isinstance(value, dict):
            side = "no original" if value.get("side") == "source" else "na candidata"
            parts += [f'   marcador {side}: "{s[:300]}"' for s in value.get("sentences", [])]
            located = True
            continue
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value[:12])
        elif isinstance(value, dict):
            continue
        located |= key in ("sentence", "source_sentence", "candidate_sentence", "clause", "removed_from", "added_to")
        parts.append(f"   {key}: {str(value)[:300]}")
    if not located:
        parts.append("   (o verificador não indicou a frase)")
    return "\n".join(parts)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", required=True)
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", action="append")
    ap.add_argument("--max-alerts", type=int, default=12)
    args = ap.parse_args(argv)
    data = json.loads(Path(args.data).read_text(encoding="utf-8-sig"))
    requests = {t["task"]: t for t in json.loads(Path(args.tasks).read_text(encoding="utf-8-sig"))["tasks"]}
    out_path = Path(args.out)
    report = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {
        "kind": "voznativa.v011_gate_labels", "judge": "codex", "relation": "other_vendor",
        "evidence": "MODEL_JUDGED", "human_review": "NOT_RUN", "text_stored": False, "rows": []}
    done = {(r["task"], r["sha"]) for r in report["rows"]}
    for tid, t in data["texts"].items():
        if args.only and tid not in args.only:
            continue
        original = t["original"]
        cands = {}
        for key, out in t["outputs"].items():
            if out and out.strip() != original.strip():
                cands.setdefault(sha(out), {"text": out, "arms": []})["arms"].append(key)
        bad = broken(original)
        cands.setdefault(sha(bad), {"text": bad, "arms": []})["arms"].append("A9_broken")
        for k, c in sorted(cands.items()):
            if (tid, k) in done:
                continue
            gate = compare(original, c["text"])
            flagged = alerts(gate)[:args.max_alerts]
            if not flagged:
                continue
            prompt = (PROMPT.replace("{request}", requests[tid]["request"]).replace("{original}", original)
                      .replace("{candidate}", c["text"])
                      .replace("{alerts}", "\n".join(describe(n + 1, i) for n, i in enumerate(flagged))))
            try:
                labels, meta = ask_codex(prompt)
            except JudgeUnavailable as exc:
                print(tid, k, "JUDGE_UNAVAILABLE (not written; retried on resume):", exc, flush=True)
                return 75
            # v0.11 A-21: a stable fingerprint per alert (scripts/v011_label_replay.py joins by it, never by
            # position) and the count of alerts the cap left unlabelled
            prints = fingerprints(alerts(gate))
            report["rows"].append({
                "task": tid, "sha": k, "arms": c["arms"], "gate_status": gate["status"], "judge_meta": meta,
                "alerts_total": len(alerts(gate)), "fingerprint_status": "rebuilt",
                "alerts": [{"code": i["code"], "severity": i["severity"], "fingerprint": prints[n],
                            "message": i.get("message", ""),
                            "label": (labels.get(f"A{n + 1}") or {}).get("label"),
                            "reason": ((labels.get(f"A{n + 1}") or {}).get("reason") or "")[:160]}
                           for n, i in enumerate(flagged)]})
            out_path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(tid, k, gate["status"], len(flagged), meta.get("model"), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
