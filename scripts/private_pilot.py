#!/usr/bin/env python3
"""v0.54: measure VozNativa on private documents of a consenting author, on this machine only. No model and no network.

    python -X utf8 scripts/private_pilot.py --dir <folder with .pdf/.docx/.txt/.md> --work <empty private folder> --consent
    ... --dry-run           # only what would be read: how many files of each kind
    ... --export <file>     # totals over all the documents, for a public record; refused with fewer than MIN_DOCS

The documents are data: nothing in them is run, no link is followed, nothing is written beside them. The screen gets totals only: no name, no
passage, no path, no hash, and of an error only its type. ``--work`` gets ``report.json``, by random id, and ``ids.json``, which says which file
each id is; both stay private and outside every Git work tree. What a small study like this shows is written in ``LIMITS``.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing
import os
import queue
import secrets
import statistics
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts" / "experiments")]

ENV = "VOZNATIVA_PRIVATE_DIR"
KINDS = (".pdf", ".docx", ".txt", ".md")
MIN_DOCS = 5                    # a total over fewer documents says too much about each of them
SAME_FAMILY = 0.2               # share of the 5-word runs of the smaller text that the other also has
MAX_BYTES = 50_000_000
MAX_PASSAGES = 40               # per document, evenly spread
LIMITS = ["one author and few documents: a pilot, not evidence about other authors", "the documents are not corrected by a person: a finding is not a confirmed error",
          "PDF text follows the order of the file: a broken line may look like a slip", "chosen and run by the project: not an independent holdout"]


class Refused(ValueError):
    """The reason is written here and never repeats what the person typed."""


def _in_work_tree(folder: Path) -> bool:
    return any((p / ".git").exists() for p in (folder, *folder.parents))


def checked(folder: Path, work: Path | None) -> tuple[Path, Path | None]:
    source = folder.resolve()
    if not source.is_dir():
        raise Refused("the folder of the documents was not found")
    target = work.resolve() if work else None
    if _in_work_tree(source) or target and _in_work_tree(target):
        raise Refused("private folders must be outside every Git work tree")
    if target and (target == source or source in target.parents or target in source.parents):
        raise Refused("--work must be a folder apart from the documents")
    if target and target.exists() and any(target.iterdir()):
        raise Refused("--work must be new or empty")
    return source, target


def inventory(source: Path) -> tuple[list[Path], Counter]:
    """The files to read, and why the others are left: a link may lead out of the folder."""
    files, left = [], Counter()
    for path in sorted(source.rglob("*")):
        if path.is_symlink() or source not in path.resolve().parents:
            left["link"] += 1
        elif path.is_file():
            why = "other_kind" if path.suffix.lower() not in KINDS or path.name.startswith("~$") else "too_big" if path.stat().st_size > MAX_BYTES else None
            if why:
                left[why] += 1
            else:
                files.append(path)
    return files, left


def _text(path: Path, spare: Path) -> tuple[list[str], dict]:
    from voznativa import docx, pdf
    if path.suffix.lower() == ".pdf":
        ir = pdf.extract(path)
        return [e["text"] for e in ir["elements"] if e["type"] == "paragraph"], {
            "pages": ir["summary"]["pages"], "pages_without_text": ir["summary"]["pages_without_text"], "lines_protected": ir["summary"]["protected"]}
    if path.suffix.lower() == ".docx":
        ir = docx.extract(path)
        copy = spare / "copy.docx"
        docx.apply(path, {}, copy)
        same = not docx.check(path, copy, [])["problems"]
        return [e["text"] for e in ir["elements"] if e["text"].strip() and e["type"] != "table_cell"], {
            "docx_paragraphs": ir["summary"]["paragraphs"], "docx_editable": ir["summary"]["editable"], "docx_copy_differs": int(not same)}
    return [p for p in path.read_text(encoding="utf-8").split("\n\n") if p.strip()], {}


def read_one(path: str, spare: str) -> dict:
    """Everything measured on one document. Runs in a process of its own, so a file that hangs or breaks the reader stops alone."""
    from v051_moved_words import altered
    from v053_new_names import planted
    from voznativa.compare import compare
    from voznativa.diagnose import diagnose, proofread
    from voznativa.planner import plan
    from voznativa.profile import strip_quotations
    from voznativa.router import route
    paragraphs, facts = _text(Path(path), Path(spare))
    prose = [p for p in paragraphs if len(p.split()) >= 25 and p.rstrip()[-1:] in ".!?”\")"]
    text = "\n\n".join(prose)
    found, academic = Counter(), route(text, genre="academic", register="academic")
    count = Counter(documents=1, paragraphs=len(paragraphs), passages=len(prose), words=len(text.split()), quoted_words=strip_quotations(text)[1], **facts)
    for p in prose[::max(1, len(prose) // MAX_PASSAGES)][:MAX_PASSAGES]:
        d = diagnose(p, academic)
        for x in d["diagnostics"]:
            found[f"{x['type']}:{x['action']}"] += 1
        fixed = proofread(p, d, "PROOFREAD")
        count["passages_read"] += 1
        count["passages_words"] += len(p.split())
        count["automatic_fixes"] += len(fixed["applied"])
        count["passages_with_finding"] += bool(d["diagnostics"])
        count["fixes_that_fail_compare"] += bool(fixed["applied"]) and compare(p, fixed["text"])["status"] == "fail"
        count["preserve_changed"] += proofread(p, d, "PRESERVE")["text"] != p
        count["nothing_to_do"] += plan(p, route(p, genre="academic"))["decision"] == "no_change"      # a declared register would be a request to change
        for kind, wrong in altered(p)[:6] + planted(p, p)[:3]:
            status = compare(p, wrong)["status"]
            found[f"error:{kind}"] += 1
            found[f"seen:{kind}"] += status in ("fail", "review_required")
            found[f"failed:{kind}"] += status == "fail"
    return {"count": dict(count), "found": dict(found), "text": text}


def _worker(path: str, spare: str, out) -> None:
    sys.stdout = sys.stderr = open(os.devnull, "w", encoding="utf-8")                              # a reader may print what it reads
    try:
        out.put(read_one(path, spare))
    except BaseException as error:  # noqa: BLE001 - whatever happened, only its type may leave
        out.put({"error": type(error).__name__})


def read_all(files: list[Path], timeout: float) -> list[dict]:
    rows, context = [], multiprocessing.get_context("spawn")
    for path in files:
        out = context.Queue()
        with tempfile.TemporaryDirectory() as spare:            # removed here even when the process is stopped
            job = context.Process(target=_worker, args=(str(path), spare, out), daemon=True)
            job.start()
            try:
                rows.append(out.get(timeout=timeout))
            except queue.Empty:
                rows.append({"error": "Timeout"})
            job.terminate()
            job.join()
    return rows


def families(texts: list[str]) -> list[int]:
    """Versions of one work count as one: a text is only compared with the texts of other families."""
    runs = []
    for text in texts:
        words = text.lower().split()
        runs.append({tuple(words[i:i + 5]) for i in range(len(words) - 4)})
    family = list(range(len(texts)))
    for i, a in enumerate(runs):
        for j, b in enumerate(runs[:i]):
            if a and b and len(a & b) >= SAME_FAMILY * min(len(a), len(b)):
                family = [family[j] if f == family[i] else f for f in family]
    return family


def voice(texts: list[str]) -> dict:
    """How far each text is from a profile made only of the other families: exploratory, the author against themselves."""
    from voznativa.drift import voice_distance
    from voznativa.profile import build
    family, far = families(texts), []
    for i, text in enumerate(texts):
        others = [{"text": t} for t, f in zip(texts, family) if f != family[i] and t.strip()]
        if len(others) > 1 and text.strip():
            far.append(voice_distance(text, build(others))["mean"])
    return {"families": len(set(family)), "leave_one_family_out": len(far), "mean_distance": round(statistics.mean(far), 2) if far else None}


def totals(rows: list[dict], left: Counter) -> dict:
    count, found, errors = Counter(), Counter(), Counter(r["error"] for r in rows if "error" in r)
    good = [r for r in rows if "error" not in r]
    for r in good:
        count.update(r["count"])
        found.update(r["found"])
    kinds = sorted(k.split(":", 1)[1] for k in found if k.startswith("error:"))
    return {"kind": "voznativa.private_pilot", "files": len(rows), "left_out": dict(left), "not_read": dict(errors), "count": dict(count),
            "findings": {k: n for k, n in sorted(found.items()) if not k.startswith(("error:", "seen:", "failed:"))},
            "planted_errors": {k: {"planted": found[f"error:{k}"], "pointed_out": found[f"seen:{k}"], "failed": found[f"failed:{k}"]} for k in kinds},
            "voice": voice([r["text"] for r in good]), "limits": LIMITS}


def public(total: dict) -> dict:
    """Only sums over all the documents: no error names, no kinds of finding that a single document could explain."""
    if total["count"].get("documents", 0) < MIN_DOCS:
        raise Refused(f"a public total needs at least {MIN_DOCS} documents read")
    keep = ("documents", "passages_read", "automatic_fixes", "fixes_that_fail_compare", "preserve_changed", "docx_copy_differs")
    planted = {k: sum(v[k] for v in total["planted_errors"].values()) for k in ("planted", "pointed_out", "failed")}
    return {"kind": "voznativa.private_pilot.public", "count": {k: total["count"].get(k, 0) for k in keep}, "planted_errors": planted, "limits": LIMITS}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dir", type=Path, default=Path(os.environ[ENV]) if os.environ.get(ENV) else None, help=f"folder of the documents (or {ENV})")
    ap.add_argument("--work", type=Path, help="new or empty private folder for the report")
    ap.add_argument("--consent", action="store_true", help="the author agreed to this use of these documents")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--export", type=Path, help="also write the totals that may be published")
    ap.add_argument("--timeout", type=float, default=300, help="seconds for each document")
    args = ap.parse_args(argv)
    try:
        if args.dir is None:
            raise Refused(f"say where the documents are: --dir or {ENV}")
        source, work = checked(args.dir, args.work)
        files, left = inventory(source)
        if args.dry_run:
            print(json.dumps({"to_read": dict(Counter(p.suffix.lower() for p in files)), "left_out": dict(left)}))
            return 0
        if not args.consent:
            raise Refused("nothing was read: --consent says that the author agreed to this use")
        if work is None:
            raise Refused("say where the private report goes: --work")
        rows = read_all(files, args.timeout)
        total = totals(rows, left)
        work.mkdir(parents=True, exist_ok=True)
        ids = [secrets.token_hex(4) for _ in files]
        (work / "ids.json").write_text(json.dumps(dict(zip(ids, (p.relative_to(source).as_posix() for p in files))), ensure_ascii=False, indent=1), encoding="utf-8")
        by_id = {i: {k: v for k, v in r.items() if k != "text"} for i, r in zip(ids, rows)}
        (work / "report.json").write_text(json.dumps({"total": total, "documents": by_id}, ensure_ascii=False, indent=1), encoding="utf-8")
        if args.export:
            args.export.write_text(json.dumps(public(total), ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({k: total[k] for k in ("files", "not_read", "count", "planted_errors", "voice")}, ensure_ascii=False, indent=1))
        return 0
    except Refused as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
