#!/usr/bin/env python3
"""Claude Code Stop hook for the I-17 A/B: an edited delivery is compared with the original before the session ends.

Installed only in the throwaway project of one experimental session (``.claude/settings.json`` of that project),
never in a user's or global configuration. When the agent tries to stop with ``final.txt`` different from
``texto.txt``, the hook runs the installed Skill's ``compare`` on the pair. If the gate does not answer
``no_deterministic_issues``, the stop is refused once and the issues are handed to the agent, which may fix the
text, restore the original, or keep it and say why in its answer. A second stop is never refused
(``stop_hook_active``), so the hook cannot trap a session.

Each decision is appended to ``.claude/hook-log.jsonl`` in the project, so the run records what the hook did.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

CLI = Path(".claude/skills/voznativa/scripts/voznativa_cli.py")
LOG = Path(".claude/hook-log.jsonl")


def decide(event: dict, project: Path) -> dict | None:
    original, final = project / "texto.txt", project / "final.txt"
    if event.get("stop_hook_active"):
        return None
    if not final.exists() or final.read_bytes() == original.read_bytes():
        return None
    done = subprocess.run([sys.executable, str(project / CLI), "compare", str(original), str(final)],
                          cwd=project, capture_output=True, timeout=300)
    try:
        report = json.loads(done.stdout.decode("utf-8", "replace"))
    except ValueError:
        return None  # a broken compare never blocks the user
    status = report.get("status")
    _log(project, {"status": status, "summary": report.get("summary")})
    if status == "no_deterministic_issues":
        return None
    lines = [f"- {i.get('severity')}: {i.get('message')}"
             + (f" (\"{i['location']['source_sentence']}\")" if (i.get("location") or {}).get("source_sentence") else "")
             for i in (report.get("issues") or [])[:6]]
    reason = (f"O compare do VozNativa entre texto.txt e final.txt respondeu `{status}`:\n" + "\n".join(lines)
              + "\nAntes de encerrar: corrija final.txt, ou devolva o original, ou mantenha e explique na resposta "
                "por que a mudança foi pedida.")
    return {"decision": "block", "reason": reason}


def _log(project: Path, record: dict) -> None:
    with (project / LOG).open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> int:
    try:
        event = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        event = {}
    project = Path(event.get("cwd") or ".").resolve()
    out = decide(event, project)
    if out:
        _log(project, {"decision": "block"})
        sys.stdout.write(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
