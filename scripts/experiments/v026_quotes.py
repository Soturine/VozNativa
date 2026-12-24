#!/usr/bin/env python3
"""v0.26: does ``compare`` report a change inside a quotation? One change at a time, short and long quotations apart.

In each text, the first quotation of each size (up to 300 characters, and longer) that has a word to change. Changes:

* ``deleted``: a word taken out; ``replaced``: the same word written as "coisa"; ``number``: a digit changed;
* ``accent``: the first accented word without its accent; ``comma``: the first comma taken out;
* ``unquoted``: the quotation marks taken out.

``seen`` counts the changes reported as an issue of the quotation, ``any`` those reported in any way (major or critical).

Controls, where nothing inside a quotation changed, so no issue may be about one:

* ``same`` (the text itself), ``glyph`` (curly marks written as straight ones), ``joined`` (line breaks inside a
  paragraph written as spaces), and ``outside`` (a word taken out of the prose), whose issues are kept to be compared
  between two versions of the code.

The definition of quotation is this script's own, the same for every version. Output goes outside the checkout.

    python scripts/experiments/v026_quotes.py --out <file> --corpora fire-trial-news ...
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

LIMIT = 300
_WORD = re.compile(r"(?<![\w'’-])[a-zà-ÿ]{5,}(?![\w'’-])")
# for the prose control: a month taken out breaks a date, and the issue is about the date
_NOT_A_MONTH = re.compile(r"(?!(?:janeiro|fevereiro|março|abril|junho|julho|agosto|setembro|outubro|novembro|dezembro)\b)"
                          + _WORD.pattern)
_ACCENTED = re.compile(r"(?<!\w)\w*[áéíóúâêôãõç]\w*(?!\w)")


def quotations(text: str) -> list[tuple[int, int]]:
    """From a mark that opens to the one that closes, inside a paragraph; straight marks in pairs, when even."""
    out, base = [], 0
    for paragraph in re.split(r"(\n[ \t]*\n)", text):
        pattern = r"“[^”]+”|«[^»]+»" + (r"|\"[^\"]+\"" if paragraph.count('"') % 2 == 0 else "")
        out += [(base + m.start(), base + m.end()) for m in re.finditer(pattern, paragraph)]
        base += len(paragraph)
    return out


def _plain(word: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))


def changes(text: str, start: int, end: int) -> dict[str, str]:
    inner, out = text[start + 1:end - 1], {}

    def put(kind, a, b, new):
        out[kind] = text[:start + 1] + inner[:a] + new + inner[b:] + text[end - 1:]
    if m := _WORD.search(inner, 1):
        cut = m.start() - (inner[m.start() - 1] == " ")
        put("deleted", cut, m.end(), "")
        put("replaced", m.start(), m.end(), "coisa" if m.group(0) != "coisa" else "parte")
    if m := re.search(r"\d", inner):
        put("number", m.start(), m.end(), str((int(m.group(0)) + 3) % 9 + 1 if m.group(0) != "9" else 4))
    if m := _ACCENTED.search(inner):
        put("accent", m.start(), m.end(), _plain(m.group(0)))
    if m := re.search(r",(?= )", inner):
        put("comma", m.start(), m.end(), "")
    out["unquoted"] = text[:start] + inner + text[end:]
    return {k: v for k, v in out.items() if v != text}


def controls(text: str, spans: list[tuple[int, int]]) -> dict[str, str]:
    out = {"same": text, "glyph": re.sub("[“”]", '"', text), "joined": re.sub(r"(?<=\S)\n(?=[^\n\s>|#*-])", " ", text)}
    limits = [0] + [x for s in spans for x in s] + [len(text)]
    outside = next((m for i in range(0, len(limits), 2) if (m := _NOT_A_MONTH.search(text, limits[i] + 1, limits[i + 1]))), None)
    if outside:
        out["outside"] = text[:outside.start()].rstrip(" ") + text[outside.end():]
    return out


def _issues(source: str, candidate: str) -> tuple[str, list[tuple]]:
    from voznativa.compare import compare
    report = compare(source, candidate)
    return report["status"], [(i["code"], i["severity"], i.get("type")) for i in report["issues"]]


def measure(path: Path, only_outside: bool = False) -> dict:
    counts, missed, alarms, outside = Counter(), [], [], {}
    for line in path.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        text = item["text"]
        spans = quotations(text)
        if not spans:
            continue
        for size in () if only_outside else ("short", "long"):
            span = next((s for s in spans if (s[1] - s[0] - 2 > LIMIT) == (size == "long")
                         and _WORD.search(text, s[0] + 2, s[1] - 1)), None)
            if not span:
                continue
            for kind, changed in changes(text, *span).items():
                status, issues = _issues(text, changed)
                heavy = [i for i in issues if i[1] in ("major", "critical")]
                seen = any(i[2] == "quote" for i in heavy)
                counts[f"{size}.{kind}.n"] += 1
                counts[f"{size}.{kind}.seen"] += seen
                counts[f"{size}.{kind}.any"] += bool(heavy)
                if not seen:
                    missed.append({"id": item["id"], "size": size, "kind": kind, "status": status, "issues": issues[:6],
                                   "quotation": text[span[0]:span[1]]})
        for kind, changed in controls(text, spans).items():
            if only_outside and kind != "outside":
                continue
            status, issues = _issues(text, changed)
            about = [i for i in issues if i[2] == "quote"]
            counts[f"control.{kind}.n"] += 1
            counts[f"control.{kind}.quote_issue"] += bool(about)
            if about:
                alarms.append({"id": item["id"], "kind": kind, "status": status, "issues": about[:4]})
            if kind == "outside":
                outside[item["id"]] = [status, sorted(map(str, issues))]
    return {"counts": dict(sorted(counts.items())), "missed": missed, "alarms": alarms, "outside": outside}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--corpora", nargs="+", required=True, help="folder names under ~/.voznativa")
    ap.add_argument("--code", help="checkout whose compare is measured, so one instrument serves both (default: this one)")
    ap.add_argument("--only-outside", action="store_true", help="only the control that takes a word out of the prose")
    args = ap.parse_args(argv)
    if args.code:
        code = Path(args.code).resolve()
        if not (code / "voznativa" / "compare.py").is_file():
            raise SystemExit(f"--code is not a VozNativa checkout: {code}")
        sys.path.insert(0, str(code))
    out = Path(args.out).expanduser().resolve()
    if ROOT in out.parents:
        raise SystemExit("--out must be outside the checkout (it holds passages of the corpora)")
    out.parent.mkdir(parents=True, exist_ok=True)
    report = {c: measure(Path("~/.voznativa").expanduser() / c / "items.jsonl", args.only_outside) for c in args.corpora}
    import voznativa
    if args.code and code not in Path(voznativa.__file__).resolve().parents:
        raise SystemExit(f"measured {voznativa.__file__}, not {code}")
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
