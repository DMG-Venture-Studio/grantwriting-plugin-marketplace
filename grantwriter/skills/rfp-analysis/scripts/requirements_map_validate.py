"""requirements_map_validate.py — Validate a RequirementsMap JSON against the schema.

CLI:
    python requirements_map_validate.py <json-path>

Loads the JSON file, validates it against schemas/requirements_map.schema.json
using Draft7Validator, prints per-error findings, and exits 0 (valid) or 1 (invalid).

Output format:
    OK: valid requirements map
  or
    FAIL: <dot-path>: <message>
    FAIL: <dot-path>: <message>
    FAIL_SUMMARY: <N> errors

Exit codes: 0 = valid, 1 = invalid or error.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft7Validator


def _find_schema() -> Path:
    """Locate requirements_map.schema.json relative to this script."""
    # scripts/ → rfp-analysis/ → skills/ → grantwriter/ → schemas/
    candidates = [
        Path(__file__).resolve().parents[3] / "schemas" / "requirements_map.schema.json",
        Path(__file__).resolve().parents[4] / "schemas" / "requirements_map.schema.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(
        "requirements_map.schema.json not found. "
        f"Searched: {[str(c) for c in candidates]}"
    )


def _path_str(error) -> str:
    parts = list(error.absolute_path)
    if not parts:
        return "$"
    return "." + ".".join(str(p) for p in parts)


def validate(json_path: Path) -> tuple[bool, list[str]]:
    """Validate json_path against the RequirementsMap schema.

    Returns (is_valid, list_of_error_messages).
    """
    schema_path = _find_schema()
    with schema_path.open(encoding="utf-8") as fh:
        schema = json.load(fh)

    try:
        with json_path.open(encoding="utf-8") as fh:
            instance = json.load(fh)
    except json.JSONDecodeError as exc:
        return False, [f"JSON parse error: {exc}"]
    except OSError as exc:
        return False, [f"File read error: {exc}"]

    validator = Draft7Validator(schema)
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path))

    messages = [f"{_path_str(e)}: {e.message}" for e in errors]
    return len(messages) == 0, messages


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <json-path>", file=sys.stderr)
        return 1

    json_path = Path(sys.argv[1])
    if not json_path.exists():
        print(f"ERROR: file not found: {json_path}", file=sys.stderr)
        return 1

    is_valid, messages = validate(json_path)
    if is_valid:
        print("OK: valid requirements map")
        return 0

    for msg in messages:
        print(f"FAIL: {msg}")
    print(f"FAIL_SUMMARY: {len(messages)} errors")
    return 1


if __name__ == "__main__":
    sys.exit(main())
