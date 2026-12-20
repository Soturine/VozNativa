#!/usr/bin/env python3
"""I-18: what the diagnosis catches when a known grammatical slip is put into real text, and what it flags in the
text as published.

Plan frozen in this file before measuring (commit it first). Texts: the three local corpora (fire trial, Wikinews,
literary), never stored in the repository. Each injector makes one deterministic change in one sentence of a text,
of a kind a rule of ``voznativa/diagnose.py`` claims to detect; the oracle is that the diagnosis flags that kind
over the changed words. Injectors (SEED 18; at most PER_TYPE sentences per type and corpus, one per text):

* ``nos_agreement`` — "nós" + a first-person plural verb ("vamos", "temos", "falamos") becomes the third person
  singular by a morphological rule (-amos -> -a, -emos -> -e, -imos -> -e; a few irregular verbs by table: vamos ->
  vai, somos -> é, estamos -> está, fomos -> foi, temos -> tem, podemos -> pode, fazemos -> faz, dizemos -> diz);
* ``plural_agreement`` — a plural article and its plural noun ("as casas") lose the noun's final -s;
* ``crase`` — "a" before "partir", "pé", "ele(s)", "você(s)" or an infinitive becomes "à";
* ``existential_haver`` — "houve" before a plural noun phrase becomes "houveram";
* ``impersonal_fazer`` — "faz" before a time expression ("faz dois anos") becomes "fazem";
* ``repeated_word`` — a "de", "que", "o" or "a" is written twice;
* ``daqui_ha`` — "daqui a" becomes "daqui há";
* ``nonstandard_subjunctive`` — "seja" becomes "seje".

Measures, per type and corpus: injected sentences, caught (a diagnostic of that kind whose span overlaps the change),
recall with a Wilson interval, and the class the diagnostic came out with (without a declared register a variant of
speech is ``possible_contextual_error``, not ``formal_error``). Published-text signals: diagnostics of the measured
types in the texts as published, each listed for reading (a real slip is not a false alarm; the reading decides).

Development and test: the fire-trial corpus is development (a rule may be changed after reading its misses); the
Wikinews and literary corpora are the check. A change is accepted only if recall rises on the check corpora too and
no new published-text signal of the measured types appears that the reading finds false; otherwise the type stays as it is and the miss is recorded.
The literary corpus keeps period spelling: a rule that fires on it is read, not counted blindly.

    python scripts/experiments/v013_injected_errors.py --out <dir outside the checkout>
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPORA = {"fire-trial": "~/.voznativa/fire-trial/items.jsonl", "news": "~/.voznativa/fire-trial-news/items.jsonl",
           "literary": "~/.voznativa/fire-trial-literary/items.jsonl"}
DEVELOPMENT = "fire-trial"
SEED, PER_TYPE = 18, 40

_IRREGULAR = {"vamos": "vai", "somos": "é", "estamos": "está", "fomos": "foi", "temos": "tem", "podemos": "pode",
              "fazemos": "faz", "dizemos": "diz", "queremos": "quer", "sabemos": "sabe", "vimos": "viu"}


def _third_singular(verb: str) -> str | None:
    low = verb.lower()
    if low in _IRREGULAR:
        return _IRREGULAR[low]
    for plural, singular in (("amos", "a"), ("emos", "e"), ("imos", "e")):
        if low.endswith(plural) and len(low) > len(plural) + 1:
            return low[: -len(plural)] + singular
    return None


def _nos(sentence: str):
    for m in re.finditer(r"\b(nós)\s+([^\W\d_]+mos)\b", sentence, re.I):
        new = _third_singular(m.group(2))
        if new:
            return m.start(2), m.end(2), new
    return None


def _plural(sentence: str):
    for m in re.finditer(r"\b(os|as)\s+([a-zà-ú]{3,}[aeiou]s)\b", sentence):
        return m.start(2), m.end(2), m.group(2)[:-1]
    return None


def _crase(sentence: str):
    m = re.search(r"\ba\s+(?=(?:partir|pé|ele|eles|você|vocês)\b)", sentence)
    return (m.start(), m.start() + 1, "à") if m else None


def _haver(sentence: str):
    m = re.search(r"\b(houve)\s+(?=(?:muitos|muitas|vários|várias|alguns|algumas|dois|duas|três|[a-zà-ú]+s)\b)",
                  sentence)
    return (m.start(1), m.end(1), "houveram") if m else None


def _fazer(sentence: str):
    m = re.search(r"\b(faz)\s+(?=(?:dois|duas|três|quatro|cinco|seis|dez|vinte|muitos|muitas|alguns|algumas|\d+)\s+"
                  r"(?:anos|meses|dias|semanas|horas)\b)", sentence)
    return (m.start(1), m.end(1), "fazem") if m else None


def _repeat(sentence: str):
    m = re.search(r"\b(de|que|o|a)\b(?=\s)", sentence)
    return (m.start(1), m.end(1), f"{m.group(1)} {m.group(1)}") if m else None


def _daqui(sentence: str):
    m = re.search(r"\bdaqui\s+(a)\b", sentence)
    return (m.start(1), m.end(1), "há") if m else None


def _seja(sentence: str):
    m = re.search(r"\b(seja)\b", sentence)
    return (m.start(1), m.end(1), "seje") if m else None


INJECTORS = {"nos_agreement": _nos, "plural_agreement": _plural, "crase": _crase, "existential_haver": _haver,
             "impersonal_fazer": _fazer, "repeated_word": _repeat, "daqui_ha": _daqui,
             "nonstandard_subjunctive": _seja}


def wilson(k: int, n: int, z: float = 1.96) -> list[float] | None:
    if not n:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0.0, c - h), 3), round(min(1.0, c + h), 3)]


def run(out: Path) -> dict:
    sys.path.insert(0, str(ROOT))
    from voznativa.diagnose import diagnose
    from voznativa.text import sentences

    report = {"kind": "voznativa.i18_injected_errors", "seed": SEED, "per_type": PER_TYPE, "corpora": {}}
    for name, path in CORPORA.items():
        rows = [json.loads(line) for line in Path(path).expanduser().read_text(encoding="utf-8").splitlines() if line]
        published = []
        for r in rows:
            for d in diagnose(r["text"]).get("diagnostics", []):
                if d.get("type") in INJECTORS:
                    published.append({"id": r["id"], "type": d.get("type"), "class": d.get("class"),
                                      "text": d.get("text")})
        by_type = {}
        for kind, inject in INJECTORS.items():
            rng = random.Random(f"{SEED}:{name}:{kind}")
            order = rows[:]
            rng.shuffle(order)
            cases = []
            for r in order:
                if len(cases) >= PER_TYPE:
                    break
                for s in sentences(r["text"]):
                    if s.kind != "prose":
                        continue
                    hit = inject(s.text)
                    if not hit:
                        continue
                    a, b, new = hit
                    text = r["text"][: s.start + a] + new + r["text"][s.start + b:]
                    lo, hi = s.start + a, s.start + a + len(new)
                    found = [d for d in diagnose(text).get("diagnostics", [])
                             if d.get("type") == kind and d.get("start", -1) < hi and d.get("end", -1) > lo]
                    cases.append({"id": r["id"], "caught": bool(found),
                                  "class": found[0].get("class") if found else None,
                                  "context": text[max(0, lo - 40): hi + 40]})
                    break
            k = sum(c["caught"] for c in cases)
            by_type[kind] = {"n": len(cases), "caught": k, "recall": round(k / len(cases), 3) if cases else None,
                             "wilson": wilson(k, len(cases)), "cases": cases}
        report["corpora"][name] = {"role": "development" if name == DEVELOPMENT else "check", "texts": len(rows),
                                   "published_signals": published, "types": by_type}
    out.mkdir(parents=True, exist_ok=True)
    (out / "i18.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return report


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    out = Path(args.out).expanduser().resolve()
    if ROOT in out.parents or out == ROOT:
        raise SystemExit("--out must be outside the checkout (it holds passages of the corpora)")
    report = run(out)
    for name, c in report["corpora"].items():
        print(name, c["role"], "published-text signals:", len(c["published_signals"]))
        for kind, t in c["types"].items():
            print(f"  {kind:24} {t['caught']}/{t['n']}  {t['wilson']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
