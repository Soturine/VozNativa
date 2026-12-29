"""The editorial modes and the kinds of task. Apart, because the command line needs these names to start and not the checks behind them (v0.81)."""
from __future__ import annotations

MODES = {
    "PRESERVE": {"task": "audit", "rewrite": False, "authorized": []},
    "REVIEW": {"task": "audit", "rewrite": False, "authorized": []},
    "PROOFREAD": {"task": "rewrite", "rewrite": False, "authorized": ["formal_error"]},
    "POLISH": {"task": "rewrite", "rewrite": True, "authorized": ["formal_error", "style", "formula"]},
    "ADAPT": {"task": "rewrite", "rewrite": True,
              "authorized": ["formal_error", "style", "formula", "destination"]},
    "CREATE": {"task": "create", "rewrite": True, "authorized": ["new_text_from_sources"]},
}
TASKS = ("rewrite", "audit", "create", "profile", "compare")
