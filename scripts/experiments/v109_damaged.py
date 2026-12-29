#!/usr/bin/env python3
"""Conference of v0.109, part 1 (docs/releases/v0.109/PLAN.md): public files damaged in fifteen ways. Prints counts only.

    python scripts/experiments/v109_damaged.py FOLDER_WITH_docx_AND_pdf OUT.json
"""
from __future__ import annotations

import contextlib
import io
import json
import random
import re
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from voznativa import cli, docx  # noqa: E402

RND, BODY, NOTES = random.Random(109), "word/document.xml", "word/footnotes.xml"


def cut(data: bytes) -> bytes:
    return data[:RND.randrange(len(data) // 10, len(data) - 1)]


def flip(data: bytes) -> bytes:
    out = bytearray(data)
    for _ in range(20):
        out[RND.randrange(len(out))] = RND.randrange(256)
    return bytes(out)


def hole(data: bytes) -> bytes:
    at = RND.randrange(len(data))
    return data[:at] + b"\0" * min(4096, len(data) - at) + data[at + 4096:]


def part(name: str, change):
    """``change`` of one part inside a sound package; None takes the part out."""
    def damage(data: bytes) -> bytes | None:
        out = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(data)) as a, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as b:
            if name not in a.namelist():
                return None
            for n in dict.fromkeys(a.namelist()):
                new = change(a.read(n)) if n == name else a.read(n)
                if new is not None:
                    b.writestr(n, new)
        return out.getvalue()
    return damage


WAYS = {"docx": {"cut": cut, "bytes changed": flip, "a hole of zeros": hole, "body cut": part(BODY, cut), "body with bytes changed": part(BODY, flip), "body missing": part(BODY, lambda b: None),
                 "types missing": part("[Content_Types].xml", lambda b: None), "styles cut": part("word/styles.xml", cut), "notes cut": part(NOTES, cut), "links cut": part("word/_rels/document.xml.rels", cut)},
        "pdf": {"cut": cut, "bytes changed": flip, "a hole of zeros": hole, "head missing": lambda b: b[9:], "tail missing": lambda b: b[:-1100]}}


def run(*args) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = cli.main([str(a) for a in args]) or 0
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


def said(path: Path) -> tuple[list[str], bool]:
    found = docx.extract(path, other_parts=True)
    return [e["text"] for e in [*found["elements"], *found["other_parts"]] if e["text"].strip()], any("damaged" in n or "not decoded" in n or "DTD" in n for n in found["coverage"]["not_read"])


def main() -> int:
    total, cases = Counter(), []
    with tempfile.TemporaryDirectory() as folder:
        for kind, ways in WAYS.items():
            for source in sorted((Path(sys.argv[1]).expanduser() / kind).glob(f"*.{kind}")):
                whole = said(source)[0] if kind == "docx" else None
                for way, damage in ways.items():
                    data = damage(source.read_bytes())
                    if data is None:
                        total[kind, way, "no such part"] += 1
                        continue
                    path, copy, notes = Path(folder) / f"f.{kind}", Path(folder) / f"c.{kind}", Path(folder) / "n.json"
                    path.write_bytes(data)
                    copy.unlink(missing_ok=True)
                    notes.write_text('[{"page": 1, "text": "?"}]' if kind == "pdf" else '{"p0": "?"}', encoding="utf-8")
                    results = []
                    for args in ((kind, "extract", path, "--list"), ("diagnose", path), ("compare", source, path), (kind, "annotate" if kind == "pdf" else "comment", path, notes, "--out", copy)):
                        try:
                            code, out, err = run(*args)
                            wrong = code and (not (err + out).strip() or re.search(r"Traceback|object has no|NoneType", err))
                            if args[0] != "compare" or code == 64:
                                results.append(code)
                        except Exception as error:  # noqa: BLE001 - what is looked for
                            wrong, err = True, f"{type(error).__name__}: {error}"
                        total[kind, "commands"] += 1
                        if wrong:
                            total[kind, "TECHNICAL ERROR"] += 1
                            cases.append([kind, way, source.name, args[0], err[-300:]])
                    outcome = "refused"
                    if kind == "docx" and results[0] == 0:
                        now, told = said(path)
                        outcome = "same text" if now == whole else "part not read, and said" if told else "other text in silence"
                        if outcome.startswith("other"):
                            cases.append([kind, way, source.name, outcome, len(now), len(whole)])
                    elif results[0] == 0:
                        outcome = "read"
                    total[kind, way, outcome] += 1
    shown = {" | ".join(k): v for k, v in sorted(total.items())}
    Path(sys.argv[2]).write_text(json.dumps({"total": shown, "cases": cases}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(shown, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
