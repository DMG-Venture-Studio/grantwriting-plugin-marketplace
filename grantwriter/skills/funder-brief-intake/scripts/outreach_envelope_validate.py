"""outreach_envelope_validate.py — Validate a foundation-outreach envelope.

CLI:
    python outreach_envelope_validate.py <json-path>

Loads the JSON file, validates it against schemas/outreach_envelope.schema.json
using Draft7Validator with FormatChecker enabled (the CLAUDE.md gotcha: Draft 7
format keywords are advisory by default), prints per-error findings with dotted
paths, and exits 0 (valid) or 1 (invalid).

Output format:
    OK: valid outreach envelope (<N> candidates)
  or
    FAIL: <dot-path>: <message>
    FAIL: <dot-path>: <message>
    FAIL_SUMMARY: <N> errors

Exit codes: 0 = valid, 1 = invalid or error.

This script is also imported by writing_brief_emit.py for in-process validation
(see the validate() function below) to avoid a subprocess round-trip.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft7Validator, FormatChecker


def _find_schema() -> Path:
    """Locate outreach_envelope.schema.json relative to this script.

    Layout: scripts/ → funder-brief-intake/ → skills/ → grantwriter/ → schemas/
    """
    here = Path(__file__).resolve()
    candidates = [
        here.parents[3] / "schemas" / "outreach_envelope.schema.json",
        here.parents[4] / "schemas" / "outreach_envelope.schema.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(
        "outreach_envelope.schema.json not found. "
        f"Searched: {[str(c) for c in candidates]}"
    )


def _path_str(error) -> str:
    parts = list(error.absolute_path)
    if not parts:
        return "$"
    return "." + ".".join(str(p) for p in parts)


def validate(json_path: Path) -> tuple[bool, list[str], dict | None]:
    """Validate json_path against the FoundationOutreachEnvelope schema.

    Returns (is_valid, list_of_error_messages, parsed_instance_or_none).
    The parsed instance is returned so callers (writing_brief_emit.py) can
    reuse it without re-reading the file.
    """
    schema_path = _find_schema()
    with schema_path.open(encoding="utf-8") as fh:
        schema = json.load(fh)

    try:
        with json_path.open(encoding="utf-8") as fh:
            instance = json.load(fh)
    except json.JSONDecodeError as exc:
        return False, [f"JSON parse error: {exc}"], None
    except OSError as exc:
        return False, [f"File read error: {exc}"], None

    validator = Draft7Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path))
    messages = [f"{_path_str(e)}: {e.message}" for e in errors]
    return len(messages) == 0, messages, instance


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <json-path>", file=sys.stderr)
        return 1

    json_path = Path(sys.argv[1])
    if not json_path.exists():
        print(f"ERROR: file not found: {json_path}", file=sys.stderr)
        return 1

    is_valid, messages, instance = validate(json_path)
    if is_valid:
        n = len((instance or {}).get("candidates", []))
        print(f"OK: valid outreach envelope ({n} candidates)")
        return 0

    for msg in messages:
        print(f"FAIL: {msg}")
    print(f"FAIL_SUMMARY: {len(messages)} errors")
    return 1


if __name__ == "__main__":
    sys.exit(main())
