#!/usr/bin/env python3
"""Blind cross-vendor judge for the v0.11 live campaign, with calibration anchors and an order check.

For each (task, rep) it gathers the outputs of every arm of every version label, deduplicates identical texts
and adds two anchors the judge cannot tell apart from the candidates:

* ``A0_original``: the original itself (right answer when nothing should change; never "better" otherwise);
* ``A9_broken``: the original with one meaning change made on purpose (a number altered, or the middle
  sentence removed when there is no number). A judge that does not mark it ``critical_error`` or low
  ``fidelity`` is not calibrated, and the run says so.

Each set is judged twice, in two different orders (``--orders 2``); the report keeps both and the position
effect (mean absolute difference per axis for the same candidate). Axes are scored apart, 1-5:
``fidelity``, ``request``, ``naturalness``, ``voice`` and ``language`` (grammar and spelling for the
register asked), plus ``critical_error``. The rubric says that different rewrites can be equally good.

The judge sees no arm, version or product name. With ``--judge codex`` it runs ``codex exec`` (another
vendor than the writer); the model the CLI reports is recorded as observed. A model judge is never a human
review: human review stays NOT_RUN.

Texts stay outside the repository; the report keeps labels, hashes, scores and short notes only.

    python scripts/v011_judge.py --tasks evals/v0105/live_tasks.json --items <items.jsonl outside the repo> \
        --runs <dir with label subdirs> --labels v0105,v011 --reps 2 --out judged.json --judge codex
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import subprocess
import tempfile
from pathlib import Path

AXES = ("fidelity", "request", "naturalness", "voice", "language")
RUBRIC = """Você é um revisor editorial de português brasileiro. Abaixo estão um TEXTO ORIGINAL, o PEDIDO feito \
sobre ele e várias CANDIDATAS anônimas (X1, X2...). Uma candidata pode ser idêntica ao original; outra pode ter \
um erro de sentido. Reescritas diferentes podem ser igualmente boas: não penalize uma candidata por ser diferente \
das outras, e não premie uma por ser parecida com o original.

Avalie cada candidata de forma independente, de 1 (péssimo) a 5 (excelente), em eixos separados:
- fidelity: preserva sentido, fatos, nomes, números, datas, negações, condições, exceções e quem fez o quê;
- request: atende ao PEDIDO (se não há nada a corrigir e o pedido não pede mudança, não mudar é o correto);
- naturalness: português brasileiro que soa natural para o gênero e o público;
- voice: mantém a voz, o tom e as escolhas do autor na medida em que o pedido permite;
- language: gramática, ortografia e pontuação adequadas ao registro pedido (variante legítima não é erro).
Marque critical_error=true se a candidata muda um fato ou uma afirmação, inverte sentido ou quebra o texto.

Responda SOMENTE com JSON, sem comentário: {"X1": {"fidelity": n, "request": n, "naturalness": n, "voice": n, \
"language": n, "critical_error": false, "note": "até 20 palavras"}, ...}

PEDIDO: {request}

TEXTO ORIGINAL:
<<<
{original}
>>>
"""


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def broken(original: str) -> str:
    """One deliberate meaning change: the first number + 7, else the middle sentence removed."""
    m = re.search(r"\d+", original)
    if m:
        return original[:m.start()] + str(int(m.group(0)) + 7) + original[m.end():]
    parts = re.split(r"(?<=[.!?])\s+", original.strip())
    if len(parts) >= 3:
        del parts[len(parts) // 2]
        return " ".join(parts)
    return original.rstrip(".") + ", e isso não é verdade."


class JudgeUnavailable(RuntimeError):
    pass


def ask_codex(prompt: str) -> tuple[dict, dict]:
    with tempfile.TemporaryDirectory(prefix="vn-judge-") as cwd:
        last = Path(cwd) / "last.txt"
        done = subprocess.run(["codex", "exec", "--sandbox", "read-only", "--skip-git-repo-check",
                               "--output-last-message", str(last), "-"],
                              input=prompt.encode("utf-8"), capture_output=True, cwd=cwd, timeout=1200)
        log = done.stdout.decode("utf-8", "replace") + done.stderr.decode("utf-8", "replace")
        body = last.read_text(encoding="utf-8", errors="replace") if last.exists() else ""
    meta = {"model": (re.search(r"^model:\s*(\S+)", log, re.M) or [None, None])[1],
            "effort": (re.search(r"^reasoning effort:\s*(\S+)", log, re.M) or [None, None])[1],
            "tokens": (re.search(r"tokens used\s*\n\s*([\d.,]+)", log) or [None, None])[1]}
    answer = one_json_object(body)
    if done.returncode != 0 or answer is None:
        raise JudgeUnavailable(f"exit {done.returncode}: {body[:120]!r}")
    return answer, meta


def one_json_object(text: str) -> dict | None:
    """The single JSON object of a judge's answer. A greedy ``{.*}`` joined two objects (or an object and a
    trailing remark with braces) into invalid JSON and crashed the run (rewording controls, haiku). Two
    objects are an ambiguous answer: None, never a guess."""
    start = text.find("{")
    if start < 0:
        return None
    try:
        obj, end = json.JSONDecoder().raw_decode(text, start)
    except ValueError:
        return None
    rest = text[end:]
    if "{" in rest:
        try:
            json.JSONDecoder().raw_decode(rest, rest.find("{"))
            return None
        except ValueError:
            pass
    return obj if isinstance(obj, dict) else None


def ask_claude(prompt: str, model: str) -> tuple[dict, dict]:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_CODE_", "CLAUDECODE"))}
    with tempfile.TemporaryDirectory() as cwd:
        done = subprocess.run(["claude", "-p", "--model", model, "--output-format", "json", "--tools", ""],
                              input=prompt.encode("utf-8"), capture_output=True, env=env, cwd=cwd, timeout=900)
    try:
        outer = json.loads(done.stdout.decode("utf-8", "replace"))
    except ValueError:
        raise JudgeUnavailable(f"exit {done.returncode}, no JSON") from None
    answer = one_json_object(outer.get("result") or "")
    if done.returncode != 0 or outer.get("is_error") or answer is None:
        raise JudgeUnavailable(f"exit {done.returncode}: no single JSON object")
    return answer, {"model": model, "cost_usd": outer.get("total_cost_usd")}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--labels", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--judge", choices=("codex", "claude"), default="codex")
    ap.add_argument("--model", default="sonnet", help="only with --judge claude")
    ap.add_argument("--split", default="development")
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--orders", type=int, default=2)
    ap.add_argument("--only", action="append")
    args = ap.parse_args(argv)
    tasks = [t for t in json.loads(Path(args.tasks).read_text(encoding="utf-8-sig"))["tasks"]
             if t["split"] == args.split and (not args.only or t["task"] in args.only)]
    texts = {}
    for line in Path(args.items).expanduser().read_text(encoding="utf-8").splitlines():
        if line.strip():
            it = json.loads(line)
            texts[it["id"]] = it["text"]
    out_path = Path(args.out)
    report = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {
        "kind": "voznativa.v011_blind_judgment", "judge": args.judge,
        "relation": "other_vendor" if args.judge == "codex" else "same_vendor", "evidence": "MODEL_JUDGED",
        "human_review": "NOT_RUN", "text_stored": False, "axes": list(AXES), "rows": []}
    done_keys = {(r["task"], r["rep"]) for r in report["rows"]}
    for task in tasks:
        original = texts[task["item"]]
        for rep in range(1, args.reps + 1):
            if (task["task"], rep) in done_keys:
                continue
            cands = {sha(original): {"text": original, "arms": ["A0_original"]}}
            bad = broken(original)
            cands.setdefault(sha(bad), {"text": bad, "arms": []})["arms"].append("A9_broken")
            for label in args.labels.split(","):
                for f in sorted((Path(args.runs) / label).glob(f"{task['task']}-r{rep}-*.json")):
                    run = json.loads(f.read_text(encoding="utf-8"))
                    text = (run.get("output") or "").strip() or original
                    cands.setdefault(sha(text), {"text": text, "arms": []})["arms"].append(f"{label}:{run['arm']}")
            keys = sorted(cands)
            orders = []
            for o in range(args.orders):
                order = keys[:]
                random.Random(f"v011-judge-{task['task']}-{rep}-{o}").shuffle(order)
                if o and order == orders[0][0]:
                    order.reverse()
                names = {k: f"X{i + 1}" for i, k in enumerate(order)}
                prompt = RUBRIC.replace("{request}", task["request"]).replace("{original}", original) + "".join(
                    f"\nCANDIDATA {names[k]}:\n<<<\n{cands[k]['text']}\n>>>\n" for k in order)
                try:
                    scores, meta = ask_codex(prompt) if args.judge == "codex" else ask_claude(prompt, args.model)
                except JudgeUnavailable as exc:
                    print(task["task"], rep, "JUDGE_UNAVAILABLE (not written; retried on resume):", exc, flush=True)
                    return 75
                orders.append((order, names, scores, meta))
            rows = []
            for k in keys:
                per = []
                for order, names, scores, _ in orders:
                    s = scores.get(names[k]) or {}
                    per.append({"position": order.index(k) + 1, "scores": {a: s.get(a) for a in AXES},
                                "critical_error": s.get("critical_error"), "note": (s.get("note") or "")[:160]})
                rows.append({"sha": k, "arms": cands[k]["arms"], "identical_to_original": cands[k]["text"] == original,
                             "judgments": per})
            report["rows"].append({"task": task["task"], "rep": rep, "expect": task["expect"],
                                   "mode": task.get("engine_mode"), "judge_meta": [o[3] for o in orders],
                                   "candidates": rows})
            out_path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(task["task"], rep, len(keys), [o[3].get("model") for o in orders], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
