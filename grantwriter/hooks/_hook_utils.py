"""_hook_utils.py — shared helpers for grantwriter PreToolUse/PostToolUse hooks.

All functions are pure-Python stdlib; no third-party imports required.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

_PLUGIN_ROOT = Path(__file__).resolve().parents[1]
_SCHEMA_PATH = _PLUGIN_ROOT / "schemas" / "disclosure_log.schema.json"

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

    stale_reason = ""
    for candidate in candidates:
        if candidate.exists():
            mtime = candidate.stat().st_mtime
            if mtime >= cutoff:
                return True, ""
            age_h = (time.time() - mtime) / 3600
            stale_reason = (
                f"{candidate.name} exists but is {age_h:.1f}h old (>{max_age_hours}h)"
            )

    if stale_reason:
        return False, stale_reason
    return False, f"no deidentification_log.json found in {parent}"


def _resolve_tool_input(payload: dict) -> dict:
    """Unwrap the ``tool_input`` wrapper that the Claude Code runtime sends.

    The runtime delivers:
    ``{"tool_name": "Bash", "tool_input": {"command": "...", "cwd": "..."}, ...}``

    Legacy/test payloads may omit ``tool_input`` and put keys at the top level.
    This helper merges both: ``tool_input`` keys take precedence, falling back
    to top-level keys for backward compatibility.
    """
    tool_input = payload.get("tool_input") or {}
    if isinstance(tool_input, dict):
        return {**payload, **tool_input}
    return payload


def extract_paths_from_payload(payload: dict) -> list[str]:
    """Return every string in *payload* that looks like a file path.

    Inspects the common keys that Claude Code tool-use payloads use:
    ``path``, ``file_path``, ``paths``, ``cwd``, and the ``command`` string
    (for Bash payloads, which is what grantwriter v0.1 uses).
    """
    p = _resolve_tool_input(payload)
    paths: list[str] = []

    for key in ("path", "file_path", "cwd"):
        val = p.get(key)
        if isinstance(val, str) and val:
            paths.append(val)

    for val in p.get("paths", []):
        if isinstance(val, str) and val:
            paths.append(val)

    # For Bash tool-use the payload has a "command" key; scan it for path-like
    # tokens that match the beneficiary pattern directly.
    command = p.get("command", "")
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

    p = _resolve_tool_input(payload)
    cwd_str = p.get("cwd", "") or os.getcwd()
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


# ---------------------------------------------------------------------------
# Disclosure-event helpers (moved from disclosure_append.py for line-count)
# ---------------------------------------------------------------------------

def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_manifest(application_dir: Path) -> dict:
    """Load manifest.json from *application_dir*, returning {} on failure."""
    manifest_path = application_dir / "manifest.json"
    if manifest_path.exists():
        try:
            return json.loads(manifest_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def get_application_id(application_dir: Path) -> str:
    """Return the application_id for *application_dir*.

    Preference order:
    1. ``manifest.json`` → ``application_id`` key.
    2. ``.grantwriter/application_id`` file contents.
    3. Directory name as fallback slug.
    """
    manifest = load_manifest(application_dir)
    if manifest.get("application_id"):
        return str(manifest["application_id"])
    sentinel = application_dir / ".grantwriter" / "application_id"
    if sentinel.exists():
        try:
            content = sentinel.read_text(encoding="utf-8").strip()
            if content:
                return content
        except OSError:
            pass
    return application_dir.name


def derive_skill(payload: dict) -> str:
    """Extract a skill identifier from the payload command.

    ``skills/proposal-drafting/scripts/draft.py`` → ``proposal-drafting``.
    Falls back to tool_name, then "unknown".
    """
    p = _resolve_tool_input(payload)
    command = p.get("command", "")
    if isinstance(command, str) and "skills/" in command:
        m = re.search(r"skills/([^/\s]+)", command)
        if m:
            return m.group(1)
    tool_name = p.get("tool_name", "") or p.get("tool", "")
    return str(tool_name) if tool_name else "unknown"


def build_event(payload: dict, application_id: str, manifest: dict) -> dict:
    """Construct a DisclosureLogEntry dict from *payload*."""
    p = _resolve_tool_input(payload)

    tool_name = str(p.get("tool_name") or p.get("tool") or "unknown")

    # For Bash tool-use, try to derive a skill name from the command.
    if tool_name in ("Bash", "unknown"):
        command = p.get("command", "")
        if isinstance(command, str) and "skills/" in command:
            m = re.search(r"skills/([^/\s]+)", command)
            if m:
                tool_name = m.group(1)

    skill = derive_skill(payload)

    context = p.get("context")
    section = p.get("section") or (
        context.get("section") if isinstance(context, dict) else None
    )

    user = os.environ.get("USER") or os.environ.get("USERNAME") or "default"
    funder_ref = manifest.get("funder_ref") or manifest.get("funder_id") or None

    policy_profile = manifest.get("policy_profile", "permissive")
    if policy_profile not in {"permissive", "disclosure_required", "restrictive", "nih_style"}:
        policy_profile = "permissive"

    action_type = derive_action_type(tool_name)

    command_snippet = str(p.get("command", ""))[:120]
    input_summary_hash = _sha256(
        "|".join([tool_name, skill, str(section), str(application_id), command_snippet])
    )
    output_summary_hash = _sha256("")

    return {
        "event_id": str(uuid.uuid4()),
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tool_name": tool_name,
        "skill": skill,
        "section": section,
        "user": user,
        "funder_ref": funder_ref,
        "application_id": application_id,
        "input_summary_hash": input_summary_hash,
        "output_summary_hash": output_summary_hash,
        "policy_profile": policy_profile,
        "action_type": action_type,
    }


def validate_event(event: dict) -> list[str]:
    """Validate *event* against the disclosure_log schema.

    Returns a (possibly empty) list of error strings.
    Silently skips if jsonschema is not installed or schema file is absent.
    """
    try:
        from jsonschema import Draft7Validator, FormatChecker
    except ImportError:
        return []
    if not _SCHEMA_PATH.exists():
        return []
    try:
        schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    validator = Draft7Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(event), key=lambda e: list(e.path))
    return [f"{list(e.path)}: {e.message}" for e in errors]


def append_event(application_dir: Path, event: dict) -> None:
    """Append *event* as a single JSONL line to disclosure_log.jsonl."""
    log_path = application_dir / "disclosure_log.jsonl"
    line = json.dumps(event, ensure_ascii=False)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")
