#!/usr/bin/env python3
"""v0.39 C5: the diagnosis of VozNativa beside LanguageTool, on the same texts and the same slips.

Plan, kinds of slip and criteria frozen in docs/releases/v0.39/BENCHMARK_PLAN.md before any run. LanguageTool runs on this
machine; no text leaves it:

    java -Xmx2g -cp languagetool-server.jar org.languagetool.server.HTTPServer --port 8081
    python -X utf8 scripts/experiments/v039_tools_benchmark.py run --out <dir outside the checkout>
    python -X utf8 scripts/experiments/v039_tools_benchmark.py summary --out <dir> [--labels evals/v039/TOOLS_LABELS.json]

``run`` writes ``result.json`` (with corpus text: it stays outside the repository) and ``to-read.json``, the alerts drawn for
reading, shuffled and without the name of the tool; ``key.json`` says which is which.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(HERE)]

import languagetool_probe as lt
from v013_injected_errors import INJECTORS, wilson

SETS = ("news-seventeenth", "science-2025d", "speech-2024")
SEED, PER_KIND, TO_READ = 39, 40, 80
NOT_AN_ERROR = {"style", "register", "locale-violation", "whitespace", "formatting"}          # LanguageTool's issueType
OURS = {"formal_error", "possible_contextual_error", "internal_contradiction"}                 # what VozNativa says may be wrong
_W = r"[^\W\d_]"


def _typo(s):
    for m in re.finditer(rf"\b[a-zà-ú]{{8,}}\b", s):
        w, i = m.group(0), len(m.group(0)) // 2
        if w[i] != w[i + 1]:
            return m.start(), m.end(), w[:i] + w[i + 1] + w[i] + w[i + 2:]


def _accent(s):
    m = re.search(rf"\b{_W}+(?:ção|ções)\b|\bnão\b", s)
    return m and (m.start(), m.end(), m.group(0).replace("ç", "c").replace("ã", "a").replace("õ", "o"))


def _verb(s):
    one = {"são": "é", "foram": "foi", "estão": "está", "eram": "era", "podem": "pode", "devem": "deve", "têm": "tem", "tinham": "tinha"}
    m = re.search(rf"\b(?:os|as)\s+{_W}+s\s+({'|'.join(one)})\b", s, re.I)
    return m and (m.start(1), m.end(1), one[m.group(1).lower()])


def _gender(s):
    m = re.search(rf"\b(a)\s+{_W}+(?:ção|dade)\b", s)
    return m and (m.start(1), m.end(1), "o")


def _mas(s):
    m = re.search(r",\s+(mas)\s", s)
    return m and (m.start(1), m.end(1), "mais")


def _ha(s):
    m = re.search(rf"\b(há)\s+(?:\d+|dois|duas|três|quatro|cinco|dez|vinte|muitos|alguns|poucos)\s+(?:anos|dias|meses|semanas)\b", s)
    return m and (m.start(1), m.end(1), "a")


KINDS = {**INJECTORS, "typo": _typo, "missing_accent": _accent, "verb_agreement": _verb, "gender_agreement": _gender,
         "mas_mais": _mas, "ha_a": _ha}


def ours(text):
    from voznativa.diagnose import diagnose
    return [{"start": d["start"], "end": d["end"], "kind": d["type"], "severity": d["severity"], "auto": d["action"] == "auto_fix",
             "fix": d.get("fix")} for d in diagnose(text, {})["diagnostics"] if d["class"] in OURS]


def _utf16(text):
    """LanguageTool counts UTF-16 units."""
    at, units = {}, 0
    for i, c in enumerate(text):
        at[units] = i
        units += 2 if ord(c) > 0xFFFF else 1
    at[units] = len(text)
    return at


def theirs(text, url):
    raw = {}

    def keep(request):
        raw["body"] = lt.urllib.request.urlopen(request, timeout=120).read()
        return raw["body"]
    lt.check(text, url, transport=keep)
    at, out = _utf16(text), []
    for m in json.loads(raw["body"])["matches"]:
        if m["rule"].get("issueType") not in NOT_AN_ERROR:
            out.append({"start": at[m["offset"]], "end": at[m["offset"] + m["length"]], "kind": m["rule"]["id"],
                        "category": m["rule"]["category"]["id"], "issue": m["rule"].get("issueType"),
                        "fix": (m["replacements"] or [{}])[0].get("value")})
    return out


def _new(before, after, start, end, shift):
    """An alert over the change that the text as published did not have there."""
    old = {(a["kind"], a["start"], a["end"]) for a in before}
    return [a for a in after if a["start"] < end and start < a["end"]
            and (a["kind"], a["start"], a["end"] - shift) not in old and (a["kind"], a["start"], a["end"]) not in old]


def run(out: Path, url: str) -> None:
    from voznativa.text import sentences
    out.mkdir(parents=True, exist_ok=True)
    jobs, published = [], []
    for name in SETS:
        rows = [json.loads(x) for x in Path(f"~/.voznativa/fire-trial-{name}/items.jsonl").expanduser().open(encoding="utf-8")]
        paragraphs = [(r["id"], p) for r in rows for p in re.split(r"\n\s*\n", r["text"]) if len(p.split()) >= 5]
        published += [(name, i, p) for i, p in paragraphs]
        for kind, inject in KINDS.items():
            rng, seen, n = random.Random(f"{SEED}:{name}:{kind}"), set(), 0
            for i, p in rng.sample(paragraphs, len(paragraphs)):
                if i in seen or n >= PER_KIND:
                    continue
                for s in sentences(p):
                    hit = s.kind == "prose" and inject(s.text)
                    if hit:
                        a, b, new = s.start + hit[0], s.start + hit[1], hit[2]
                        jobs.append({"set": name, "id": i, "kind": kind, "text": p, "changed": p[:a] + new + p[b:],
                                     "start": a, "end": a + len(new), "shift": len(new) - (b - a)})
                        seen.add(i)
                        n += 1
                        break
    theirs(published[0][2], url)                                                  # the first call loads the language
    clock = {}
    for tool, check in (("voznativa", ours), ("languagetool", lambda t: theirs(t, url))):
        begun = time.perf_counter()
        with ThreadPoolExecutor(4 if tool == "languagetool" else 1) as pool:
            found = list(pool.map(check, [p for _, _, p in published]))
        clock[tool] = round(time.perf_counter() - begun, 1)
        whole = {(i, p): f for (_, i, p), f in zip(published, found)}
        with ThreadPoolExecutor(4 if tool == "languagetool" else 1) as pool:
            after = list(pool.map(check, [j["changed"] for j in jobs]))
        for j, a in zip(jobs, after):
            j[tool] = _new(whole[(j["id"], j["text"])], a, j["start"], j["end"], j["shift"])
        clock[tool + "_alerts"] = [{**a, "set": s, "id": i, "text": p} for (s, i, p), f in zip(published, found) for a in f]
    alerts = {t: clock.pop(t + "_alerts") for t in ("voznativa", "languagetool")}
    rng, drawn = random.Random(SEED), []
    for tool, found in alerts.items():
        drawn += [{**a, "tool": tool} for a in rng.sample(found, min(TO_READ, len(found)))]
    rng.shuffle(drawn)
    read = [{"n": n, "before": a["text"][max(0, a["start"] - 110):a["start"]], "marked": a["text"][a["start"]:a["end"]],
             "after": a["text"][a["end"]:a["end"] + 90], "fix": a["fix"]} for n, a in enumerate(drawn)]
    words = Counter()
    for s, _, p in published:
        words[s] += len(p.split())
    dump = lambda name, body: (out / name).write_text(json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")
    dump("result.json", {"words": words, "seconds": clock, "jobs": jobs, "alerts": alerts})
    dump("to-read.json", read)
    dump("key.json", [{"n": n, "tool": a["tool"], "kind": a["kind"], "category": a.get("category")} for n, a in enumerate(drawn)])
    print(dict(words), clock, {t: len(a) for t, a in alerts.items()}, len(jobs))


def summary(out: Path, labels: Path | None) -> dict:
    r = json.loads((out / "result.json").read_text(encoding="utf-8"))
    kinds = defaultdict(lambda: Counter())
    for j in r["jobs"]:
        v, l = bool(j["voznativa"]), bool(j["languagetool"])
        kinds[j["kind"]].update(n=1, voznativa=v, languagetool=l, either=v or l)
    total = sum(r["words"].values())
    body = {"kind": "voznativa.v039_tools_benchmark", "words": r["words"], "seconds": r["seconds"],
            "slips": {k: {**{x: int(c[x]) for x in ("n", "voznativa", "languagetool", "either")},
                          "covered_by_voznativa": k in INJECTORS} for k, c in kinds.items()},
            "alerts_as_published": {t: {"n": len(a), "per_1000_words": round(1000 * len(a) / total, 2),
                                        "kinds": dict(Counter(x["kind"] for x in a).most_common(15)),
                                        **({"categories": dict(Counter(x["category"] for x in a))} if t == "languagetool" else {})}
                                    for t, a in r["alerts"].items()}}
    if labels:
        said = json.loads(labels.read_text(encoding="utf-8"))
        key = json.loads((out / "key.json").read_text(encoding="utf-8"))
        read = defaultdict(Counter)
        by_kind = defaultdict(Counter)
        for k in key:
            label = "right" if k["n"] in said["right"] else "doubt" if k["n"] in said["in_doubt"] else "false"
            read[k["tool"]][label] += 1
            by_kind[f"{k['tool']}:{k['category'] or k['kind']}"][label] += 1
        body["read"] = {t: {**c, "wilson_right": wilson(c["right"], c["right"] + c["false"])} for t, c in read.items()}
        body["read_by_kind"] = {k: dict(c) for k, c in sorted(by_kind.items())}
    return body


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("run", "summary"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--url", default="http://127.0.0.1:8081")
    ap.add_argument("--labels", type=Path)
    args = ap.parse_args()
    if args.what == "run":
        run(args.out, args.url)
    else:
        print(json.dumps(summary(args.out, args.labels), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
