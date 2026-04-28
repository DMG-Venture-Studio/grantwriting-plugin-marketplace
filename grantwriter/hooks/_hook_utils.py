"""_hook_utils.py — shared helpers for grantwriter PreToolUse/PostToolUse hooks.

All functions are pure-Python stdlib; no third-party imports required.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Regex that flags file paths containing beneficiary-adjacent terms.
_BENEFICIARY_RE = re.compile(
    r"(beneficiary|client|patient|case|intake)",
    re.IGNORECASE,
)

# Names of the sibling deidentification log files produced by deidentify.py.
_DEID_LOG_NAMES = ("deidentification_log.json",)

# Max age in hours for a deidentification log to be considered "recent".
_DEFAULT_MAX_AGE_HOURS = 24


# ---------------------------------------------------------------------------
# Input reading
# ---------------------------------------------------------------------------

def read_tool_input() -> dict:
    """Read JSON from stdin and return as a dict.

    Returns an empty dict on EOF, empty input, or JSON parse errors so that
    hooks degrade gracefully when called outside the Claude Code runtime.
    """
    try:
        raw = sys.stdin.read()
    except Exception:
        return {}
    if not raw.strip():
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


# ---------------------------------------------------------------------------
# PII-gate helpers
# ---------------------------------------------------------------------------

def is_beneficiary_path(path: str) -> bool:
    """Return True if *path* contains a beneficiary-adjacent term."""
    return bool(_BENEFICIARY_RE.search(path))


def paired_deid_log_recent(
    file_path: Path,
    max_age_hours: int = _DEFAULT_MAX_AGE_HOURS,
) -> tuple[bool, str]:
    """Check whether a recent deidentification log exists for *file_path*.

    Looks for:
    1. ``<parent>/deidentification_log.json`` (directory-level log produced by
       ``deidentify.py``).
    2. ``<stem>.deidentification_log.json`` in the same directory (per-file
       variant).

    Returns:
        (True, "")       — a valid, in-window log was found.
        (False, reason)  — no log found or log is stale.
    """
    parent = file_path.parent
    stem = file_path.stem
    cutoff = time.time() - max_age_hours * 3600

    candidates = [
        parent / "deidentification_log.json",
        parent / f"{stem}.deidentification_log.json",
        # Legacy name produced by deidentify.py --log default
        parent / f"{stem}.deidentified_log.json",
    ]

    for candidate in candidates:
        if candidate.exists():
            mtime = candidate.stat().st_mtime
            if mtime >= cutoff:
                return True, ""
            else:
                age_h = (time.time() - mtime) / 3600
                return (
                    False,
                    f"{candidate.name} exists but is {age_h:.1f}h old (limit {max_age_hours}h)",
                )

    return False, f"no deidentification_log.json found in {parent}"


def extract_paths_from_payload(payload: dict) -> list[str]:
    """Return every string in *payload* that looks like a file path.

    Inspects the common keys that Claude Code tool-use payloads use:
    ``path``, ``file_path``, ``paths``, ``cwd``, and the ``command`` string
    (for Bash payloads, which is what grantwriter v0.1 uses).
    """
    paths: list[str] = []

    for key in ("path", "file_path", "cwd"):
        val = payload.get(key)
        if isinstance(val, str) and val:
            paths.append(val)

    for val in payload.get("paths", []):
        if isinstance(val, str) and val:
            paths.append(val)

    # For Bash tool-use the payload has a "command" key; scan it for path-like
    # tokens that match the beneficiary pattern directly.
    command = payload.get("command", "")
    if isinstance(command, str) and command:
        # Split on whitespace and quotes to extract individual tokens.
        tokens = re.split(r'[\s\'"]+', command)
        for token in tokens:
            if token and ("/" in token or os.sep in token or "." in token):
                paths.append(token)

    return paths


# ---------------------------------------------------------------------------
# Disclosure-append helpers
# ---------------------------------------------------------------------------

def find_application_dir(payload: dict) -> Optional[Path]:
    """Derive the active application directory.

    Resolution order:
    1. ``$GRANTWRITER_APPLICATION_DIR`` environment variable.
    2. ``<cwd>/.grantwriter/application_id`` sentinel file (the directory
       containing the sentinel is treated as the application root).
    3. None — no active application.
    """
    env_dir = os.environ.get("GRANTWRITER_APPLICATION_DIR", "").strip()
    if env_dir:
        p = Path(env_dir)
        if p.is_dir():
            return p

    cwd_str = payload.get("cwd", "") or os.getcwd()
    cwd = Path(cwd_str)
    sentinel = cwd / ".grantwriter" / "application_id"
    if sentinel.exists():
        return cwd

    return None


def derive_action_type(tool_name: str) -> str:
    """Map a tool_name string to a disclosure schema action_type enum value.

    Enum values: summary | extract | draft | tone_adapt | review |
                 validate | report | other
    """
    tn = tool_name.lower()
    if "draft" in tn:
        return "draft"
    if "review" in tn:
        return "review"
    if "tone" in tn or "adapt" in tn:
        return "tone_adapt"
    if "report" in tn:
        return "report"
    if "extract" in tn or "rfp" in tn or "analysis" in tn:
        return "extract"
    if "validate" in tn or "compliance" in tn or "consistency" in tn:
        return "validate"
    if "summary" in tn or "summarize" in tn:
        return "summary"
    return "other"
