"""disclosure_append.py — PostToolUse hook: append one structured disclosure
event to the active application's disclosure_log.jsonl.

CLI:
    Echo a Claude Code tool-use JSON payload on stdin.

Exit codes:
    0 — always (disclosure logging must never block tool use).

Errors are printed to stderr but never cause a non-zero exit.
"""
from __future__ import annotations

import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------
_HOOKS_DIR = Path(__file__).resolve().parent
_PLUGIN_ROOT = _HOOKS_DIR.parent
if str(_PLUGIN_ROOT) not in sys.path:
    sys.path.insert(0, str(_PLUGIN_ROOT))

from hooks._hook_utils import (  # noqa: E402
    append_event,
    build_event,
    find_application_dir,
    get_application_id,
    load_manifest,
    read_tool_input,
    validate_event,
)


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

        manifest = load_manifest(application_dir)
        application_id = get_application_id(application_dir)

        event = build_event(payload, application_id, manifest)

        errors = validate_event(event)
        if errors:
            sys.stderr.write(
                "disclosure_append: schema validation errors (event still written):\n"
            )
            for err in errors:
                sys.stderr.write(f"  {err}\n")

        append_event(application_dir, event)

    except Exception as exc:  # noqa: BLE001
        sys.stderr.write(f"disclosure_append: unexpected error (non-fatal): {exc}\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
