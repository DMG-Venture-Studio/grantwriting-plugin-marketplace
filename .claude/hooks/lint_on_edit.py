#!/usr/bin/env python3
"""lint_on_edit.py — PostToolUse hook running plugin validators on relevant edits.

Triggers on Edit / Write / MultiEdit. Looks at the tool_input.file_path; if it
matches a watched pattern, runs the corresponding validator with cwd set to
grantwriter/ (so uv finds pyproject.toml). Output is surfaced to the assistant
via stderr; the hook always exits 0 so it never blocks the edit.

Watched patterns:
- grantwriter/skills/<name>/SKILL.md        -> uv run python scripts/review_skill.py skills/<name>
- grantwriter/schemas/<name>.schema.json    -> uv run pytest tests/test_schemas.py -q

The hook degrades gracefully on malformed stdin, missing files, or uv-not-on-PATH.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

# CLAUDE_PROJECT_DIR is set by the Claude Code runtime; fall back to cwd for ad-hoc testing.
PROJECT_ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())).resolve()
GRANTWRITER = PROJECT_ROOT / "grantwriter"

SKILL_MD_RE = re.compile(r"/grantwriter/skills/([^/]+)/SKILL\.md$")
SCHEMA_RE = re.compile(r"/grantwriter/schemas/[^/]+\.schema\.json$")


def _resolve_file_path(payload: dict) -> str:
    """Unwrap tool_input.file_path; CLAUDE.md gotcha — top-level keys are not the contract."""
    tool_input = payload.get("tool_input") or {}
    if isinstance(tool_input, dict):
        fp = tool_input.get("file_path")
        if isinstance(fp, str):
            return fp
    # MultiEdit carries edits[].file_path identical across entries; same shape.
    edits = (tool_input or {}).get("edits") if isinstance(tool_input, dict) else None
    if isinstance(edits, list) and edits:
        first = edits[0]
        if isinstance(first, dict) and isinstance(first.get("file_path"), str):
            return first["file_path"]
    return ""


def _run(cmd: list[str], cwd: Path, label: str) -> None:
    """Run cmd, surface stdout/stderr to the assistant via this script's stderr."""
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)
    except (FileNotFoundError, subprocess.TimeoutExpired) as exc:
        print(f"[lint_on_edit] {label}: skipped ({exc})", file=sys.stderr)
        return
    status = "PASS" if proc.returncode == 0 else f"FAIL (exit {proc.returncode})"
    print(f"[lint_on_edit] {label}: {status}", file=sys.stderr)
    if proc.returncode != 0:
        if proc.stdout.strip():
            print(proc.stdout, file=sys.stderr)
        if proc.stderr.strip():
            print(proc.stderr, file=sys.stderr)


def main() -> int:
    try:
        raw = sys.stdin.read()
    except Exception:
        return 0
    if not raw.strip():
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    file_path = _resolve_file_path(payload)
    if not file_path or not GRANTWRITER.is_dir():
        return 0

    m = SKILL_MD_RE.search(file_path)
    if m:
        skill_name = m.group(1)
        _run(
            ["uv", "run", "python", "scripts/review_skill.py", f"skills/{skill_name}"],
            cwd=GRANTWRITER,
            label=f"review_skill skills/{skill_name}",
        )
        return 0

    if SCHEMA_RE.search(file_path):
        _run(
            ["uv", "run", "pytest", "tests/test_schemas.py", "-q"],
            cwd=GRANTWRITER,
            label="test_schemas.py",
        )
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
