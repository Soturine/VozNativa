#!/usr/bin/env python3
"""Conference of v0.106 (docs/releases/v0.106/PLAN.md): comments over quoted words in public Word files. Microsoft Word itself is the judge of the place.

    python scripts/experiments/v106_word_comments.py OUT.json FOLDER...        Windows with Word; without it the place is NOT_RUN

Prints counts only. Word opens each copy read-only, without repair. A file with something outside it other than a web link is not opened in Word.
"""
from __future__ import annotations

import json
import random
import re
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from v012_word_check import PS_HEAD, PS_TAIL, powershell  # noqa: E402
from voznativa import docx  # noqa: E402

SEED, EACH, SIZES = 106, 25, (1, 3, 6)
INSPECT = PS_HEAD + r"""
  $list = Get-Content -Raw -Encoding UTF8 $env:VN_LIST | ConvertFrom-Json
  foreach ($f in $list) {
    $rows = @()
    try {
      $d = $w.Documents.Open($f, $false, $true, $false, $m, $m, $m, $m, $m, $m, $m, $false, $false)
      foreach ($c in $d.Comments) { $rows += ,@($c.Range.Text, $c.Scope.Text, $c.Author) }
      $d.Close([ref]0)
      $out[[IO.Path]::GetFileName($f)] = $rows
    } catch { $out[[IO.Path]::GetFileName($f)] = "$_" }
  }
""" + PS_TAIL


def bare(text: str) -> str:
    return "".join(c for c in text if c.isalnum())


def outside(path: Path) -> bool:
    with zipfile.ZipFile(path) as z:
        return any(re.search(r'TargetMode="External"', r) and "/hyperlink" not in r for n in z.namelist() if n.endswith(".rels")
                   for r in re.findall(r"<Relationship [^>]*>", z.read(n).decode("utf-8", "replace")))


def main() -> int:
    rnd, total, wrong, notes = random.Random(SEED), Counter(), [], {}
    with tempfile.TemporaryDirectory() as folder:
        for source in [p for d in sys.argv[2:] for p in sorted(Path(d).expanduser().glob("*.docx"))]:
            elements = [e for e in docx.extract(source)["elements"] if len(e["text"].split()) >= 6]
            asked, mine = {}, {}
            for e in rnd.sample(elements, min(EACH, len(elements))):
                words, size = [m.span() for m in re.finditer(r"\S+", e["text"])], rnd.choice(SIZES)
                at = rnd.randrange(len(words) - size + 1)
                quote = e["text"][words[at][0]:words[at + size - 1][1]]
                total["asked"] += 1
                if sum(e["text"].startswith(quote, i) for i in range(len(e["text"]))) != 1:
                    total["repeated"] += 1
                    continue
                label = f"Dúvida {len(mine) + 1} & <fim>"
                asked[e["id"]], mine[label] = [[quote, label]], (e["id"], quote)
            total["files"] += 1
            if not asked:
                continue
            copy = Path(folder) / source.name
            try:
                report = docx.apply(source, {}, copy, comments=asked)
            except Exception as error:  # noqa: BLE001 - counted, and read afterwards
                total["errors"] += 1
                wrong.append(["error", source.name, type(error).__name__, str(error)[:200]])
                continue
            total["comments"] += report["comments"]
            before, after = ([e["text"] for e in docx.extract(p)["elements"]] for p in (source, copy))
            total["text_changed"] += before != after
            total["not_opened_in_word"] += outside(source)
            if not outside(source):
                notes[source.name] = mine
        said, names, listed = {}, list(notes), Path(folder) / "list.json"
        for i in range(0, len(names), 8):                       # a few files each time Word is started
            listed.write_text(json.dumps([str(Path(folder) / n) for n in names[i:i + 8]]), encoding="utf-8")
            said |= powershell(INSPECT, {"VN_LIST": str(listed)}, timeout=400)
    for name, mine in notes.items():
        rows = said.get(name)
        if not isinstance(rows, list):
            total["word_did_not_open"] += 1
            wrong.append(["word", name, str(rows)[:200], str(said.get("word_error"))[:200]])
            continue
        total["opened_in_word"] += 1
        scopes = {r[0].strip(): r[1] or "" for r in rows if isinstance(r, list)}
        for label, (pid, quote) in mine.items():
            if label not in scopes:
                total["lost"] += 1
                wrong.append(["lost", name, pid, quote])
            elif bare(scopes[label]) == bare(quote):
                total["exact"] += 1
            elif bare(quote) in bare(scopes[label]):
                total["wider"] += 1
                wrong.append(["wider", name, pid, quote, scopes[label][:200]])
            else:
                total["wrong_place"] += 1
                wrong.append(["place", name, pid, quote, scopes[label][:200]])
    Path(sys.argv[1]).write_text(json.dumps({"total": dict(total), "wrong": wrong}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in total.items() if v}), Counter(w[0] for w in wrong))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
