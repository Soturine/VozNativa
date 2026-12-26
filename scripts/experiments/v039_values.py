#!/usr/bin/env python3
"""v0.39 C3: values of closed classes swapped, written another way, and in rewrites of a model
(docs/releases/v0.39/PLAN_VALUES.md, frozen before the rule).

    python -X utf8 scripts/experiments/v039_values.py build --out <dir>                    # texts, from the local dumps
    python -X utf8 scripts/experiments/v039_values.py rewrite --out <dir>                  # 120 rewrites, `claude -p`
    python -X utf8 scripts/experiments/v039_values.py measure --code <checkout> --out <dir> --name frozen|new
    python -X utf8 scripts/experiments/v039_values.py summary --out <dir> [--labels evals/v039/VALUES_LABELS.json]

``<dir>`` is outside the repository: it holds text (Wikivoyage and Wikipedia, CC BY-SA 4.0).
"""
from __future__ import annotations

import argparse
import bz2
import json
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DUMPS = {"voyage": "ptwikivoyage-20261201-pages-articles.xml.bz2", "wiki": "ptwiki-20261201-pages-articles5.xml-p4380805p5024908.bz2"}
DUMPS_2 = {"voyage": DUMPS["voyage"], "wiki": "ptwiki-20261201-pages-articles6.xml-p5024909p6524908.bz2"}   # second attempt
DUMPS_3 = {"voyage": DUMPS["voyage"], "wiki": "ptwiki-20261201-pages-articles6.xml-p6524909p8024908.bz2"}   # PLAN_FAITHFUL.md
DUMPS_4 = {"voyage": DUMPS["voyage"], "wiki": "ptwiki-20261201-pages-articles4.xml-p1629225p2880804.bz2"}     # its second attempt
DRAWS = {1: (DUMPS, 120, 90), 2: (DUMPS_2, 120, 90), 3: (DUMPS_3, 200, 100), 4: (DUMPS_4, 200, 100)}   # dumps, rewrites, how many of them with a form
EARLIER = {1: (), 2: ("v039-values",), 3: ("v039-values", "v039-values2"), 4: ("v039-values", "v039-values2", "v039-faithful")}
SEED, PER_CLASS, PAGES = 39, 40, 60000
_MONTHS = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
_N = r"\d+(?:[.,]\d+)?"


def _other(*members):
    """Another member of the set, the next one, in the case of the word that leaves."""
    low = [m.lower() for m in members]

    def swap(w):
        new = members[(low.index(w.lower()) + 1) % len(members)]
        return new.capitalize() if w[:1].isupper() else new
    return "|".join(sorted(members, key=len, reverse=True)), swap


def _class(before, members, after=r"(?![\w-])", flags=re.I):
    alt, swap = _other(*members)
    return re.compile(rf"{before}(?P<v>{alt}){after}", flags), swap


# Written from the plan, apart from the patterns of the product.
SWAPS = {
    "month": _class(rf"(?<!\d de )(?<!\dº de )(?<!rio de )\b", _MONTHS, r"(?! de \d)(?![\w-])"),
    "season": _class(r"\b(?:o|no|do|a|na|da) ", ["verão", "outono", "inverno", "primavera"]),
    "part_of_day": _class(r"\b(?:da|pela) ", ["manhã", "tarde", "noite", "madrugada"]),
    "ordinal_m": _class(r"\b(?:o|no|do|ao) ", ["primeiro", "segundo", "terceiro", "quarto", "último"], r"(?= [a-zà-ú]{3,})"),
    "ordinal_f": _class(r"\b(?:a|na|da|à) ", ["primeira", "segunda", "terceira", "última"], r"(?= [a-zà-ú]{3,})"),
    "cardinal_point": _class(r"\b(?:ao|a|no|do) ", ["norte", "leste", "sul", "oeste"]),
    "side": _class(r"\b(?:à|a|da|na) ", ["direita", "esquerda"]),
    "bound": _class(r"\b", ["máxima", "mínima"]),
    "comparison": _class(r"\b", ["maior", "menor"]),
    "judgement": _class(r"\b", ["melhor", "pior"]),
    "level": _class(r"\b", ["superior", "inferior"]),
    "vertical": _class(r"\b", ["acima", "abaixo"]),
    "in_or_out": _class(r"\b", ["dentro", "fora"]),
    "may_or_must": _class(r"\b", ["pode-se", "deve-se"]),
    "relative": _class(r"\b(?:o|do|seu|ao) ", ["filho", "pai", "irmão", "tio"]),
    "rate_of_time": _class(rf"(?:{_N}|%|R\$ ?{_N}|vezes|\w+) por ", ["dia", "semana", "mês", "ano", "hora"], r"(?!\w)(?! \d| de )"),
    "rate_with_a_bar": _class(r"(?<=[\w²³]/)", ["h", "s", "dia", "mês", "ano", "kg", "l", "ha"], r"(?![\w/²³-])", 0),
    "unit_symbol": _class(rf"(?<=\d) ?", ["km", "m", "cm", "mm", "kg", "g", "t", "ha", "km²", "m²", "m³", "kW", "V"], r"(?![\w/²³-])", 0),
    "unit_name": _class(rf"(?<=\d) ", ["quilômetros", "metros", "centímetros", "hectares", "toneladas", "quilos", "litros", "gramas"]),
    "unit_of_area": _class(rf"(?<=\d) ", ["metros quadrados", "quilômetros quadrados", "metros cúbicos"]),
}
SAME = {
    "bar_and_por": (re.compile(rf"(?<=\d) (km|m)/h(?!\w)"), lambda m: f" {m.group(1)} por hora"),
    "speed_in_words": (re.compile(r"(?<=\d) ?km/h(?!\w)"), lambda m: " quilômetros por hora"),
    "speed_in_symbols": (re.compile(r"(?<=\d) quilômetros por hora"), lambda m: " km/h"),
    "square_metre": (re.compile(r"(?<=\d) ?m²"), lambda m: " metros quadrados"),
    "square_kilometre": (re.compile(r"(?<=\d) ?km²"), lambda m: " quilômetros quadrados"),
    "area_in_symbols": (re.compile(r"(?<=\d) (quilômetros|metros) quadrados"), lambda m: " km²" if m.group(1)[0] == "q" else " m²"),
    "hectare": (re.compile(r"(?<=\d) hectares"), lambda m: " ha"),
    "tonne": (re.compile(r"(?<=\d) toneladas"), lambda m: " t"),
    "por_and_ao": (re.compile(r"(?<=%) ao (ano|mês)(?! de)"), lambda m: f" por {m.group(1)}"),
    "per_year": (re.compile(r"(?<=\w) por (ano|mês|dia)(?=[.,;)])"), lambda m: f" ao {m.group(1)}"),
    "yearly": (re.compile(r"(?<=\w) por ano(?=[.,;)])"), lambda m: " anualmente"),
}


def _text(source: str):
    """Paragraphs of running prose of a page, without its markup; one with markup left over is dropped."""
    sys.path[:0] = [str(ROOT / "scripts")]
    for _ in range(5):
        source = re.sub(r"\{\{[^{}]*\}\}|\{\|(?:(?!\{\|).)*?\|\}", " ", source, flags=re.S)
    source = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->|<(gallery|table|math)\b.*?</\1>", "", source, flags=re.S | re.I)
    source = re.sub(r"\[\[(?:[^\]|:]*:)[^\[\]]*(?:\[\[[^\]]*\]\][^\[\]]*)*\]\]", "", source)
    source = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]", r"\1", source)
    source = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", re.sub(r"'{2,}|<[^>]+>", "", source)).replace("&nbsp;", " ")
    for line in source.split("\n"):
        line = " ".join(line.split())
        if (re.match(r"[A-ZÀ-Ú“\"]", line) and line.endswith((".", "!", "?")) and 25 <= len(line.split()) <= 160
                and not re.search(r"[{}\[\]|<>=]|http|\(\s*[,;)]|\s,", line)):
            yield line


def build(out: Path, draw: int) -> None:
    out.mkdir(parents=True, exist_ok=True)
    rng, rows, used = random.Random(SEED + draw - 1), [], set()
    dumps, rewrites, with_a_form = DRAWS[draw]
    for before in EARLIER[draw]:                                                     # the pages an earlier draw used
        used |= {j["id"] for f in ("jobs.json", "to-rewrite.json") for j in json.loads((out.parent / before / f).read_text(encoding="utf-8"))}
    for corpus, name in dumps.items():
        n = 0
        for _, page in ElementTree.iterparse(bz2.open(Path("~/.voznativa/dumps-20261201").expanduser() / name)):
            if page.tag.endswith("}page"):
                if page.find("{*}ns").text == "0" and page.find("{*}redirect") is None:
                    found = list(_text(page.find("{*}revision/{*}text").text or ""))
                    if found and f"{corpus}:{page.find('{*}id').text}" not in used:
                        n += 1
                        rows.append({"id": f"{corpus}:{page.find('{*}id').text}", "rev": page.find("{*}revision/{*}id").text,
                                     "text": rng.choice(found)})
                page.clear()
                if n >= PAGES:
                    break
        print(corpus, n, flush=True)
    rng.shuffle(rows)
    (out / "texts.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    jobs = []
    for table, what in ((SWAPS, "swap"), (SAME, "same")):
        for kind, (pattern, new) in table.items():
            hits = Counter()
            for r in rows:
                corpus = r["id"].split(":")[0]
                if hits[corpus] >= PER_CLASS:
                    continue
                m = pattern.search(r["text"])
                if m:
                    a, b = m.span("v") if what == "swap" else m.span()
                    after = r["text"][:a] + (new(m.group("v")) if what == "swap" else new(m)) + r["text"][b:]
                    jobs.append({"what": what, "kind": kind, "id": r["id"], "original": r["text"], "changed": after})
                    hits[corpus] += 1
            print(what, kind, dict(hits), flush=True)
    forms = [r for r in rows if any(p.search(r["text"]) for p, _ in list(SWAPS.values()) + list(SAME.values()))]
    chosen = {r["id"]: r for r in forms[:with_a_form]}
    for r in rows:
        if len(chosen) == rewrites:
            break
        chosen.setdefault(r["id"], r)
    (out / "jobs.json").write_text(json.dumps(jobs, ensure_ascii=False), encoding="utf-8")
    (out / "to-rewrite.json").write_text(json.dumps(list(chosen.values()), ensure_ascii=False), encoding="utf-8")


ASK = ("Reescreva cada parágrafo numerado abaixo em português do Brasil, com outras palavras e outra ordem quando couber, mantendo todo o "
       "conteúdo. Responda só com um objeto JSON que leva cada número ao parágrafo reescrito.\n\n")


def rewrite(out: Path) -> None:
    rows, done = json.loads((out / "to-rewrite.json").read_text(encoding="utf-8")), {}

    def ask(batch):
        prompt = ASK + "\n\n".join(f"{n}. {rows[n]['text']}" for n in batch)
        ran = subprocess.run([sys.executable, "-X", "utf8", str(HERE / "claude_cost_provider.py"), "haiku"], input=prompt.encode("utf-8"),
                             capture_output=True, timeout=600)
        answer = ran.stdout.decode("utf-8")
        try:
            return {int(k): v for k, v in json.loads(answer[answer.index("{"):answer.rindex("}") + 1]).items()}
        except ValueError:
            print("lost", batch, ran.stderr.decode("utf-8", "replace")[:200], flush=True)
            return {}
    with ThreadPoolExecutor(4) as pool:
        for got in pool.map(ask, [range(i, min(i + 10, len(rows))) for i in range(0, len(rows), 10)]):
            done.update(got)
    pairs = [{"id": rows[n]["id"], "original": rows[n]["text"], "changed": t} for n, t in sorted(done.items()) if isinstance(t, str)]
    (out / "rewrites.json").write_text(json.dumps(pairs, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(pairs), "rewrites")


def _start(code):
    sys.path[:0] = [code]


def _compare(pair):
    from voznativa.compare import compare
    r = compare(*pair)
    return {"status": r["status"], "issues": [{k: i.get(k) for k in ("code", "severity", "type", "text", "value_set", "qualifier_set",
                                                                     "source_value", "candidate_value", "message")}
                                              for i in r["issues"]]}


def measure(out: Path, code: str, name: str) -> None:
    jobs = json.loads((out / "jobs.json").read_text(encoding="utf-8"))
    kept = out / "rewrites.json"
    pairs = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else []
    with ProcessPoolExecutor(5, initializer=_start, initargs=(code,)) as pool:
        got = list(pool.map(_compare, [(j["original"], j["changed"]) for j in jobs + pairs], chunksize=20))
    (out / f"{name}.json").write_text(json.dumps({"jobs": got[:len(jobs)], "rewrites": got[len(jobs):]}, ensure_ascii=False), encoding="utf-8")


def _alerts(r):
    return Counter((i["code"], i["severity"], i["type"], i["text"]) for i in r["issues"] if i["severity"] != "info")


def summary(out: Path, labels: Path | None) -> dict:
    load = lambda n: json.loads((out / n).read_text(encoding="utf-8"))
    jobs, frozen, new = load("jobs.json"), load("frozen.json"), load("new.json")
    table, lost, dirty = defaultdict(Counter), [], []
    for j, a, b in zip(jobs, frozen["jobs"], new["jobs"]):
        seen = [r["status"] in ("review_required", "fail") for r in (a, b)]
        gone = _alerts(a) - _alerts(b)
        table[f"{j['what']}:{j['kind']}"].update(n=1, frozen=seen[0], new=seen[1], frozen_fail=a["status"] == "fail",
                                                 new_fail=b["status"] == "fail", new_alert=bool(_alerts(b) - _alerts(a)))
        if gone:
            lost.append({"kind": j["kind"], "id": j["id"], "gone": [list(k) for k in gone], "now": b["status"]})
        if (j["what"] == "same") == seen[1]:
            dirty.append({"what": j["what"], "kind": j["kind"], "id": j["id"], "status": b["status"], "codes": [list(k) for k in _alerts(b)]})
    extra = []
    kept = out / "rewrites.json"
    pairs = load("rewrites.json") if kept.exists() else []
    for n, (p, a, b) in enumerate(zip(pairs, frozen["rewrites"], new["rewrites"])):
        more, less = _alerts(b) - _alerts(a), _alerts(a) - _alerts(b)
        if less:
            lost.append({"kind": "rewrite", "id": p["id"], "gone": [list(k) for k in less], "now": b["status"]})
        for i in b["issues"]:
            if (i["code"], i["severity"], i["type"], i["text"]) in more:
                extra.append({"n": len(extra), "id": p["id"], "code": i["code"], "message": i["message"], "was": a["status"],
                              "original": p["original"], "changed": p["changed"]})
    (out / "extra.json").write_text(json.dumps(extra, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "lost.json").write_text(json.dumps(lost, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "open.json").write_text(json.dumps(dirty, ensure_ascii=False, indent=1), encoding="utf-8")
    body = {"table": table, "rewrites": len(pairs), "status_of_rewrites": {k: Counter(r["status"] for r in v["rewrites"]) for k, v in
                                                                           (("frozen", frozen), ("new", new))},
            "alerts_only_new_on_rewrites": len(extra), "changes_that_lost_an_alert": len(lost)}
    if labels:
        said = json.loads(labels.read_text(encoding="utf-8"))
        body["read"] = {"false": len(said["false"]), "right": len(extra) - len(said["false"]) - len(said["in_doubt"]), "in_doubt": len(said["in_doubt"]),
                        "rewrites_with_a_false_one": len({extra[n]["id"] for n in said["false"]})}
    return body


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=("build", "rewrite", "measure", "summary"))
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--draw", type=int, choices=(1, 2, 3, 4), default=1)
    ap.add_argument("--code")
    ap.add_argument("--name")
    ap.add_argument("--labels", type=Path)
    args = ap.parse_args()
    if args.what == "build":
        build(args.out, args.draw)
    elif args.what == "rewrite":
        rewrite(args.out)
    elif args.what == "measure":
        measure(args.out, args.code, args.name)
    else:
        r = summary(args.out, args.labels)
        for k, c in r.pop("table").items():
            print(f"{k:26} n {c['n']:3}  seen {c['frozen']:3} -> {c['new']:3}   refused {c['frozen_fail']:3} -> {c['new_fail']:3}   new alert {c['new_alert']}")
        print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
