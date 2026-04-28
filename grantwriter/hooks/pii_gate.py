"""pii_gate.py — PreToolUse hook: block drafting tools when beneficiary data
lacks a recent deidentification log.

CLI:
    Echo a Claude Code tool-use JSON payload on stdin.

Exit codes:
    0 — pass (no PII concern, or a valid paired deidentification log exists).
    2 — BLOCK: beneficiary-pattern path found without a recent log; remediation
        message printed to stderr.

The hook is wired for the ``Bash`` tool because grantwriter v0.1 invokes
all skills via ``uv run python skills/.../scripts/...`` bash commands.
"""
from __future__ import annotations

import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Bootstrap: ensure grantwriter package root is importable when the hook is
# invoked from outside the package (e.g. by the Claude Code runtime).
# ---------------------------------------------------------------------------
_HOOKS_DIR = Path(__file__).resolve().parent
_PLUGIN_ROOT = _HOOKS_DIR.parent
if str(_PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(_PLUGIN_ROOT))

from hooks._hook_utils import (  # noqa: E402
    _resolve_tool_input,
    extract_paths_from_payload,
    is_beneficiary_path,
    paired_deid_log_recent,
    read_tool_input,
)

# ---------------------------------------------------------------------------
# Drafting tools that handle beneficiary data — restrict to these only so we
# don't fire on unrelated Bash commands.
# ---------------------------------------------------------------------------
_DRAFTING_TOOLS = {
    "proposal-drafting",
    "funder-tone-adaptation",
    "peer-review-simulation",
    "compliance-reporting",
}

_REMEDIATION_TEMPLATE = """\
BLOCK: file path matches beneficiary pattern but has no paired deidentification_log.json within 24 hours.
File: {path}
Required: {stem}.deidentification_log.json (or deidentification_log.json) in {directory}
Run /grantwriter:deidentify {path} first.
See: skills/pii-deidentification/SKILL.md
"""


def _involves_drafting_tool(payload: dict) -> bool:
    """Return True if the payload command invokes a known drafting skill."""
    from hooks._hook_utils import _resolve_tool_input
    p = _resolve_tool_input(payload)
    command = p.get("command", "")
    if not isinstance(command, str):
        return False
    return any(tool in command for tool in _DRAFTING_TOOLS)


def _check_payload(payload: dict) -> tuple[bool, list[str]]:
    """Inspect *payload* for PII concerns.

    Returns:
        (blocked, messages) where messages is non-empty only when blocked.
    """
    if not _involves_drafting_tool(payload):
        return False, []

    paths = extract_paths_from_payload(payload)
    block_messages: list[str] = []

    for raw_path in paths:
        if not is_beneficiary_path(raw_path):
            continue

        file_path = Path(raw_path)
        ok, reason = paired_deid_log_recent(file_path)
        if not ok:
            stem = file_path.stem
            directory = file_path.parent
            msg = _REMEDIATION_TEMPLATE.format(
                path=raw_path,
                stem=stem,
                directory=directory,
            )
            block_messages.append(msg)

    return bool(block_messages), block_messages


def main() -> int:
    payload = read_tool_input()
    blocked, messages = _check_payload(payload)

    if blocked:
        for msg in messages:
            sys.stderr.write(msg)
            sys.stderr.write("\n")
        return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
