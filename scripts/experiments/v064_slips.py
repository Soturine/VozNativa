#!/usr/bin/env python3
"""v0.64: "ainda sim passou", "existe a séculos", "graças as doações", "os alunos tem", "pelo metais", "destaca-se as obras".
Are the new suggestions right in text nobody opened for these rules?

    python scripts/experiments/v064_slips.py collect --split dev|conf|second --dir <folder outside the checkout>
    python scripts/experiments/v064_slips.py measure --src <checkout> --name old|new [--share N] --dir <folder>
    python scripts/experiments/v064_slips.py sample --dir <folder>
    python scripts/experiments/v064_slips.py reach --dir <folder>
    python scripts/experiments/v064_slips.py score --labels <file> --dir <folder>

The Wikipedia of 01/12/2026: articles, and the pages where readers and editors talk to each other. "conf" and "second" share their files and
no page: one has the even page numbers, the other the odd ones.
"""
from __future__ import annotations

import argparse
import bz2
import hashlib
import json
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from v055_accents import HOME, _load, changes, measure  # noqa: E402

DUMPS, TALK = "dumps-20261201/", ("1", "3", "5")
LATER = [("articles", DUMPS + "ptwiki-20261201-pages-articles6.xml-p5024909p6524908.bz2", ("0",)), ("talk", "content-20261201/ptwiki-2026-12-01-p220p4946062.xml.bz2", TALK)]
SPLITS = {"dev": [(name[2:], DUMPS + f"{name}-pages-articles.xml.bz2", ("0", *TALK)) for name in
                  ("ptwikibooks-20261201", "ptwikiversity-20261201", "ptwikinews-latest", "ptwikivoyage-20261201")]
          + [("articles", DUMPS + "ptwiki-20261201-pages-articles5.xml-p4380805p5024908.bz2", ("0",)), ("talk", "content-20261201/ptwiki-2026-12-01-p4946064p8031690.xml.bz2", TALK)],
          "conf": [(*f, 0) for f in LATER], "second": [(*f, 1) for f in LATER]}
WANTS_A = r"(?:graças|(?:em|com)\s+relação|em\s+comparação|referentes?|rumo|quanto|iguai?s?|semelhantes?|relativ[oa]s?|relacionad[oa]s?|pertencentes?|equivalentes?|inferiore?s?|superiore?s?|anteriore?s?|posteriore?s?|devid[ao]s)"
CANDIDATE = re.compile(rf"\bainda\s+sim\b|(?<![\w-])a\s+(?:(?:algum|bastante|pouco|tanto)\s+tempo|(?:anos|séculos|décadas|milênios|meses|semanas|dias|tempos))\b(?!-)|\b{WANTS_A}\s+(?:as|os)\s"
                       r"|\b(?:[oa]s|muit[oa]s|vári[oa]s|algu(?:ns|mas)|divers[oa]s|ess[ea]s|est[ea]s|outr[oa]s)\s+[a-zà-ú-]+s\s+(?:[a-zà-ú-]+s\s+)?(?:(?:também|já|não|só|ainda|sempre|nunca)\s+)?(?:tem|vem|contém|mantém|obtém|detém|provém)\b"
                       r"|\b(?:eles|elas|vocês|todos|todas|ambos|ambas)\s+(?:(?:também|já|não|só|ainda|sempre|nunca)\s+)?(?:tem|vem|contém|mantém|obtém|detém|provém)\b"
                       r"|(?<![\w-])(?:d[oa]|n[oa]|pel[oa]|ao|ess[ea]|est[ea]|um|uma)\s+[a-zà-ú]{3,}(?:ões|ães|[aeou]is|ores|dades|gens|entos|antes|entes|istas|[ai]d[oa]s)\b"
                       r"|\b[a-zà-ú]{3,}(?:a|e|ou|eu|iu|ava|ia)-se\s+(?:[oa]s|algu(?:ns|mas)|muit[oa]s|vári[oa]s|divers[oa]s|dois|duas|três)\s"
                       r"|\b(?:foi|é|será|seria|sendo|ser|está|estava|tenha sido)\s+[a-zà-ú]+(?:[aií]d|it|st|us)o\s+a\s+[a-zà-ú]+(?:ção|são|dade|agem|ência|ância|ura|ise)\b"
                       r"|(?<![\w-])de\s+d[ao]s?\s+[a-zà-ú]|\bem\s+n[ao]s?\s+[a-zà-ú]", re.I)
TAKE = 40                                                               # of each kind of suggestion and source


def _collect(job: tuple) -> list[dict]:
    sys.path[:0] = [str(HERE.parent.parent), str(HERE.parent), str(HERE)]
    from v030_doubled import _clean
    (source, name, spaces, *half), found, root = job, [], None
    for event, page in ElementTree.iterparse(bz2.open(HOME / name), events=("start", "end")):
        if root is None:
            root = page
        if event == "start" or not page.tag.endswith("}page"):
            continue
        pageid = page.find("{*}id").text
        if page.find("{*}ns").text in spaces and page.find("{*}redirect") is None and (not half or int(pageid) % 2 == half[0]):
            raw = page.findtext("{*}revision/{*}text") or ""
            if CANDIDATE.search(raw):
                found += [{"id": f"{source}:{pageid}:{k}", "text": p} for k, p in enumerate(_clean(raw).split("\n\n")) if len(p.split()) >= 6 and CANDIDATE.search(p)]
        root.clear()                                                    # a file of millions of pages: keep none of them
    return found


def sample(folder: Path, take: int) -> list[dict]:
    texts, out, seen, taken = {c["id"]: c["text"] for c in _load(folder / "paragraphs.json")}, [], set(), Counter()
    groups, new = changes(folder), _load(folder / "new.json")
    lost = [r for r in groups.pop("gone") if not any(d[1] < r[3] and r[2] < d[2] for d in new[r[0]])]
    print("only the old version says, with nothing in its place:", len(lost), [(r[0], r[1], texts[r[0]][r[2]:r[3]]) for r in lost[:20]])
    found = [r for rows in groups.values() for r in rows]
    print(Counter((r[0].split(":")[0], r[1], r[4]) for r in found).most_common())
    for row in sorted(found, key=lambda r: hashlib.sha256(f"v064:{r[0]}:{r[2]}".encode()).hexdigest()):
        source, page = row[0].split(":")[:2]
        text = texts[row[0]]
        around = text[row[2]:row[3] + 25]
        if taken[source, row[1]] < take and (page, row[1]) not in seen and around not in seen:
            seen |= {(page, row[1]), around}
            taken[source, row[1]] += 1
            out.append({"n": len(out) + 1, "id": row[0], "type": row[1], "action": row[4], "fix": row[5],
                        "text": f"{text[max(0, row[2] - 80):row[2]]}[[{text[row[2]:row[3]]}]]{text[row[3]:row[3] + 60]}".replace("\n", " ")})
    return out


PLANT = {"ainda_assim": (r"\bainda assim\b(?=\s+[a-zà-ú])", "ainda sim"), "ha_time": (r"\bhá(?=\s+(?:algum tempo|séculos|décadas|anos|meses)\b)", "a"),
         "lost_crase": (r"(?:(?<=relação\s)|(?<=graças\s))(?:às|aos)\b", lambda m: {"às": "as", "aos": "os"}[m[0]]), "plural_accent": (r"\b(?:têm|vêm|contêm|mantêm|obtêm)\b", lambda m: m[0].replace("ê", "é" if len(m[0]) > 4 else "e")),
         "number_clash": (r"\b(?:dos|das|nos|nas|pelos|pelas|aos|esses|essas)(?=\s+[a-zà-ú]{4,}s\b)", lambda m: m[0].replace("esses", "esse").removesuffix("s")),
         "passive_agreement": (r"\b(?:destac|observ|not|utiliz|realiz|verific|identific)(?:am|aram)-se(?=\s+(?:os|as)\s)", lambda m: m[0].replace("aram-", "ou-").replace("am-", "a-")),
         "participle_gender": (r"(?:(?<=\bfoi\s)|(?<=\bserá\s))(?:realizad|feit|utilizad|apresentad|criad|definid)a(?=\s+a\s+[a-zà-ú]+(?:ção|são|dade|agem|ência|ância|ura|ise)\b)", lambda m: m[0][:-1] + "o"),
         "double_preposition": (r"(?<=[a-zà-ú]\s)(?:do|da|dos|das|no|na)(?=\s+[a-zà-ú]{4,})", lambda m: ("em " if m[0][0] == "n" else "de ") + m[0])}


def reach(folder: Path, seed: int = 64) -> None:
    """How many slips put on purpose in published text are pointed at: one of each kind per text, up to 150 of each."""
    import random
    from voznativa.diagnose import diagnose
    rng, texts, count = random.Random(seed), [], Counter()
    for file in sorted(HOME.glob("fire-trial*/items.jsonl")):
        texts += [t for line in file.read_text(encoding="utf-8").splitlines() if (t := json.loads(line).get("text") or "")]
    rng.shuffle(texts)
    for text in texts:
        for kind, (pattern, new) in PLANT.items():
            places = list(re.finditer(pattern, text)) if count[kind, "put"] < 150 else []
            if places:
                m = rng.choice(places)
                wrong = new(m) if callable(new) else new
                count[kind, "put"] += 1
                count[kind, "seen"] += any(d["type"] == kind and d["start"] < m.start() + len(wrong) and m.start() < d["end"]
                                           for d in diagnose(text[:m.start()] + wrong + text[m.end():])["diagnostics"])
    print(json.dumps({k: [count[k, "seen"], count[k, "put"]] for k in PLANT}))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=("collect", "measure", "sample", "score", "reach"))
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--split", choices=SPLITS, default="dev")
    ap.add_argument("--src", type=Path, default=HERE.parent.parent)
    ap.add_argument("--name", default="new")
    ap.add_argument("--share", type=int, default=1)
    ap.add_argument("--take", type=int, default=TAKE)
    ap.add_argument("--labels", type=Path)
    a = ap.parse_args(argv)
    a.dir.mkdir(parents=True, exist_ok=True)
    if a.command == "collect":
        with ProcessPoolExecutor(3) as pool:
            rows = [c for found in pool.map(_collect, SPLITS[a.split]) for c in found]
        (a.dir / "paragraphs.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        print(Counter(c["id"].split(":")[0] for c in rows))
    elif a.command == "reach":
        sys.path.insert(0, str(a.src.resolve()))
        reach(a.dir)
    elif a.command == "measure":
        measure(a.dir, a.src, a.name, a.share)
    elif a.command == "sample":
        rows = sample(a.dir, a.take)
        (a.dir / "list.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
        print(len(rows), "to read")
    else:
        wrong, by = set(json.loads(a.labels.read_text(encoding="utf-8"))["wrong"]), Counter()
        for r in _load(a.dir / "list.json"):
            by[r["type"], "read"] += 1
            by[r["type"], "wrong"] += r["n"] in wrong
        for kind in sorted({k for k, _ in by}):
            print(kind, by[kind, "wrong"], "wrong of", by[kind, "read"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
