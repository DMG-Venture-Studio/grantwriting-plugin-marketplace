"""disclosure_log.py — append-only audit log for AI tool-use events.

CLI:
  disclosure_log.py append <log.jsonl> <event.json>
      Validates event.json against the DisclosureLogEntry schema.
      Computes event_id (UUID v4) if absent in event.json.
      Appends one JSONL line to <log.jsonl>.
      Exit 0 = success.
      Exit 1 = validation error (schema violation or JSON parse failure).
      Exit 2 = duplicate event_id already present in log.

  disclosure_log.py list <log.jsonl>
      Prints all records in <log.jsonl> as a JSON array to stdout.
      Exit 0 always (empty log prints []).

Append-only invariant: the log file is opened in append mode ("a").
The file is never truncated or rewritten. Before appending, all existing
lines are scanned for a matching event_id to enforce idempotency.
"""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path

try:
    import jsonschema
    from jsonschema import Draft7Validator, FormatChecker
    _HAS_JSONSCHEMA = True
except ImportError:  # pragma: no cover
    _HAS_JSONSCHEMA = False

_SCHEMA_PATH = (
    Path(__file__).resolve().parents[3] / "schemas" / "disclosure_log.schema.json"
)


def _load_schema() -> dict | None:
    if not _HAS_JSONSCHEMA:
        return None
    if not _SCHEMA_PATH.exists():
        return None
    try:
        return json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _validate(record: dict, schema: dict | None) -> list[str]:
    """Return a list of validation error messages (empty = valid)."""
    if schema is None or not _HAS_JSONSCHEMA:
        return []
    validator = Draft7Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(record), key=lambda e: list(e.path))
    return [f"{list(e.path)}: {e.message}" for e in errors]


def _read_all_records(log_path: Path) -> list[dict]:
    """Read all non-empty JSONL lines; skip malformed lines silently."""
    if not log_path.exists():
        return []
    records: list[dict] = []
    for line_no, line in enumerate(log_path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as e:
            print(f"WARNING: skipping malformed line {line_no} in {log_path}: {e}", file=sys.stderr)
    return records


def cmd_append(log_path: Path, event_path: Path) -> int:
    """Append one event record to the log.

    Returns:
      0 — success
      1 — validation/parse error
      2 — duplicate event_id
    """
    # Parse event JSON
    try:
        raw = event_path.read_text(encoding="utf-8")
        record: dict = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot parse event file: {exc}", file=sys.stderr)
        return 1

    if not isinstance(record, dict):
        print("ERROR: event file must be a JSON object", file=sys.stderr)
        return 1

    # Assign event_id if missing
    if "event_id" not in record or not record["event_id"]:
        record["event_id"] = str(uuid.uuid4())

    # Validate against schema
    schema = _load_schema()
    errors = _validate(record, schema)
    if errors:
        for e in errors:
            print(f"VALIDATION ERROR: {e}", file=sys.stderr)
        return 1

    # Check for duplicate event_id (scan existing log)
    event_id = record["event_id"]
    existing = _read_all_records(log_path)
    for existing_record in existing:
        if existing_record.get("event_id") == event_id:
            print(
                f"ERROR: duplicate event_id '{event_id}' already present in {log_path}",
                file=sys.stderr,
            )
            return 2

    # Append-only write
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

    return 0


def cmd_list(log_path: Path) -> int:
    """Print all records as a JSON array to stdout."""
    records = _read_all_records(log_path)
    print(json.dumps(records, indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Append-only audit log for AI tool-use events.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_append = sub.add_parser("append", help="Append one event record to the log.")
    p_append.add_argument("log_jsonl", metavar="LOG.JSONL", type=Path)
    p_append.add_argument("event_json", metavar="EVENT.JSON", type=Path)

    p_list = sub.add_parser("list", help="Print all records as a JSON array.")
    p_list.add_argument("log_jsonl", metavar="LOG.JSONL", type=Path)

    args = parser.parse_args()

    if args.command == "append":
        return cmd_append(args.log_jsonl, args.event_json)
    elif args.command == "list":
        return cmd_list(args.log_jsonl)

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
