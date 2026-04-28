"""disclosure_append.py — PostToolUse hook: append one structured disclosure
event to the active application's disclosure_log.jsonl.

CLI:
    Echo a Claude Code tool-use JSON payload on stdin.

Exit codes:
    0 — always (disclosure logging must never block tool use).

Errors are printed to stderr but never cause a non-zero exit.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------
_HOOKS_DIR = Path(__file__).resolve().parent
_PLUGIN_ROOT = _HOOKS_DIR.parent
if str(_PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(_PLUGIN_ROOT))

from hooks._hook_utils import (  # noqa: E402
    derive_action_type,
    find_application_dir,
    read_tool_input,
)

_SCHEMA_PATH = _PLUGIN_ROOT / "schemas" / "disclosure_log.schema.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _load_manifest(application_dir: Path) -> dict:
    manifest_path = application_dir / "manifest.json"
    if manifest_path.exists():
        try:
            return json.loads(manifest_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def _get_application_id(application_dir: Path) -> str:
    """Return the application_id string for *application_dir*.

    Preference order:
    1. ``<application_dir>/manifest.json`` → ``application_id`` key.
    2. ``<application_dir>/.grantwriter/application_id`` file contents.
    3. The directory name as a fallback slug.
    """
    manifest = _load_manifest(application_dir)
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


def _derive_skill(payload: dict) -> str:
    """Extract a skill identifier from the payload.

    For Bash payloads, the command often contains the script path; derive the
    skill from the skills directory component, e.g.
    ``skills/proposal-drafting/scripts/draft.py`` → ``proposal-drafting``.
    """
    command = payload.get("command", "")
    if isinstance(command, str) and "skills/" in command:
        import re
        m = re.search(r"skills/([^/\s]+)", command)
        if m:
            return m.group(1)

    tool_name = payload.get("tool_name", "") or payload.get("tool", "")
    return str(tool_name) if tool_name else "unknown"


def _build_event(payload: dict, application_id: str, manifest: dict) -> dict:
    """Construct a DisclosureLogEntry dict from *payload*."""
    tool_name = (
        payload.get("tool_name")
        or payload.get("tool")
        or "unknown"
    )
    tool_name = str(tool_name)

    # For Bash tool-use in v0.1, the Claude Code runtime may pass the tool
    # name as "Bash".  Try to derive a more meaningful name from the command.
    if tool_name in ("Bash", "unknown"):
        command = payload.get("command", "")
        if isinstance(command, str) and "skills/" in command:
            import re
            m = re.search(r"skills/([^/\s]+)", command)
            if m:
                tool_name = m.group(1)

    skill = _derive_skill(payload)

    section = (
        payload.get("section")
        or payload.get("context", {}).get("section")
        if isinstance(payload.get("context"), dict)
        else None
    )

    user = os.environ.get("USER") or os.environ.get("USERNAME") or "default"

    funder_ref = manifest.get("funder_ref") or manifest.get("funder_id") or None

    policy_profile = manifest.get("policy_profile", "permissive")
    valid_profiles = {"permissive", "disclosure_required", "restrictive", "nih_style"}
    if policy_profile not in valid_profiles:
        policy_profile = "permissive"

    action_type = derive_action_type(tool_name)

    # Input summary: hash of a short descriptor string.
    summary_parts = [tool_name, skill, str(section), str(application_id)]
    command_snippet = str(payload.get("command", ""))[:120]
    summary_parts.append(command_snippet)
    input_summary_hash = _sha256("|".join(summary_parts))

    # Output summary: hash of empty string for v0.1 (output is not captured
    # in the PreToolUse/PostToolUse payload reliably).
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


def _validate_event(event: dict) -> list[str]:
    """Validate *event* against the disclosure_log schema.

    Returns a (possibly empty) list of error strings.  If jsonschema is not
    installed, skips validation silently.
    """
    try:
        import jsonschema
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


def _append_event(application_dir: Path, event: dict) -> None:
    """Append *event* as a single JSONL line to disclosure_log.jsonl."""
    log_path = application_dir / "disclosure_log.jsonl"
    line = json.dumps(event, ensure_ascii=False)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(line + "\n")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    try:
        payload = read_tool_input()
        application_dir = find_application_dir(payload)

        if application_dir is None:
            # No active application — skip silently.
            return 0

        manifest = _load_manifest(application_dir)
        application_id = _get_application_id(application_dir)

        event = _build_event(payload, application_id, manifest)

        errors = _validate_event(event)
        if errors:
            sys.stderr.write(
                f"disclosure_append: schema validation errors (event still written):\n"
            )
            for err in errors:
                sys.stderr.write(f"  {err}\n")

        _append_event(application_dir, event)

    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(f"disclosure_append: unexpected error (non-fatal): {exc}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
