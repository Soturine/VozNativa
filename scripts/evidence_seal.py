#!/usr/bin/env python3
"""Seal an evidence folder with a hash manifest, and later say what is still there (v0.14, A3).

Raw evidence (judgments, logs, reports with local paths) lives outside the checkout. In the integral round two
of those folders were removed during a disk cleanup, and nothing recorded which files had existed. A sealed
folder can be checked at any time: every file listed is ``ok``, ``changed`` or ``missing`` (LOSS), and files
added after the seal are listed apart. The manifest holds names, sizes and sha256 of the files, never their
content; it stays inside the evidence folder and, like the folder, is never committed when it names private
material (``docs/releases/v0.14/EVIDENCE_POLICY.md``).

    python scripts/evidence_seal.py seal <folder> [--note TEXT]
    python scripts/evidence_seal.py check <folder> [--json]

Exit codes: 0 sealed / everything present and unchanged; 1 something missing or changed; 64 usage error.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

MANIFEST = "EVIDENCE_MANIFEST.json"


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _files(folder: Path) -> dict[str, Path]:
    return {p.relative_to(folder).as_posix(): p for p in sorted(folder.rglob("*"))
            if p.is_file() and not p.is_symlink() and p.name != MANIFEST}


def seal(folder: Path, note: str = "") -> dict:
    files = {name: {"bytes": p.stat().st_size, "sha256": _sha256(p)} for name, p in _files(folder).items()}
    manifest = {"kind": "voznativa.evidence_manifest", "schema_version": 1,
                "sealed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "note": note,
                "files": files, "total_bytes": sum(f["bytes"] for f in files.values())}
    (folder / MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def check(folder: Path) -> dict:
    manifest_path = folder / MANIFEST
    if not folder.is_dir():
        return {"status": "LOSS", "reason": f"{folder} does not exist"}
    if not manifest_path.exists():
        return {"status": "UNSEALED", "reason": f"no {MANIFEST} in {folder}"}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    present = _files(folder)
    missing, changed = [], []
    for name, meta in manifest["files"].items():
        path = present.get(name)
        if path is None:
            missing.append(name)
        elif path.stat().st_size != meta["bytes"] or _sha256(path) != meta["sha256"]:
            changed.append(name)
    added = sorted(set(present) - set(manifest["files"]))
    status = "LOSS" if missing else "CHANGED" if changed else "OK"
    return {"status": status, "sealed_at": manifest["sealed_at"], "files": len(manifest["files"]),
            "missing": missing, "changed": changed, "added_after_seal": added}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("seal")
    s.add_argument("folder", type=Path)
    s.add_argument("--note", default="")
    c = sub.add_parser("check")
    c.add_argument("folder", type=Path)
    c.add_argument("--json", action="store_true")
    try:
        args = ap.parse_args(argv)
    except SystemExit as exit_:
        return 64 if exit_.code else 0
    if args.cmd == "seal":
        if not args.folder.is_dir():
            print(f"{args.folder} is not a folder", file=sys.stderr)
            return 64
        manifest = seal(args.folder, args.note)
        print(f"sealed {len(manifest['files'])} files, {manifest['total_bytes']} bytes")
        return 0
    result = check(args.folder)
    print(json.dumps(result, ensure_ascii=False, indent=None if args.json else 1))
    return 0 if result["status"] == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
