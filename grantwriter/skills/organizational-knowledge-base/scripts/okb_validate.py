"""okb_validate.py — validate a flat-file Organizational Knowledge Base.

CLI:  python okb_validate.py <path>

Checks:
  1. okb.yaml exists and contains schema_version.
  2. Every .yaml entity file parses as valid YAML.
  3. Every entity validates against schemas/okb_entity.schema.json.
  4. Each entity's id matches its filename stem.
  5. Each program_ref / funder_ref points to an existing entity id.

Prints:
  OK: <N> entities       — on success (exit 0)
  FAIL: <path>: <reason> — per finding
  FAIL_SUMMARY: <N> findings — final line (exit 1)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import json
import jsonschema
import yaml

# Locate schema relative to this script (works from any cwd)
_SCRIPT_DIR = Path(__file__).resolve().parent
_SCHEMA_PATH = _SCRIPT_DIR.parents[2] / "schemas" / "okb_entity.schema.json"

with _SCHEMA_PATH.open() as fh:
    _SCHEMA: dict[str, Any] = json.load(fh)
_VALIDATOR_CLASS = jsonschema.Draft7Validator

sys.path.insert(0, str(_SCRIPT_DIR))
from _okb_utils import load_okb_control, iter_entities  # noqa: E402


def _rel(base: Path, p: Path) -> str:
    try:
        return str(p.relative_to(base))
    except ValueError:
        return str(p)


def validate_okb(okb_path: Path) -> list[str]:
    """Return a list of FAIL lines. Empty list means OK."""
    findings: list[str] = []
    okb_path = okb_path.resolve()

    def fail(path: str, reason: str) -> None:
        findings.append(f"FAIL: {path}: {reason}")

    # 1. okb.yaml
    try:
        control = load_okb_control(okb_path)
    except FileNotFoundError as e:
        fail(str(okb_path / "okb.yaml"), str(e))
        return findings

    if not control.get("schema_version"):
        fail(_rel(okb_path, okb_path / "okb.yaml"), "missing schema_version")

    # Collect all entity ids for referential integrity check
    entity_ids: set[str] = set()
    entities_parsed: list[tuple[Path, dict[str, Any]]] = []

    # 2. Parse all entity files
    for yaml_file in sorted(okb_path.rglob("*.yaml")):
        if yaml_file.name == "okb.yaml":
            continue
        rel = _rel(okb_path, yaml_file)
        try:
            data = yaml.safe_load(yaml_file.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            fail(rel, f"YAML parse error: {e}")
            continue

        if data is None:
            continue

        if not isinstance(data, dict):
            fail(rel, "file does not parse as a YAML mapping")
            continue

        entities_parsed.append((yaml_file, data))
        if eid := data.get("id"):
            entity_ids.add(eid)

    # 3. Validate each entity
    validator: Any = _VALIDATOR_CLASS(_SCHEMA)

    for yaml_file, data in entities_parsed:
        rel = _rel(okb_path, yaml_file)

        # 3a. id matches filename stem
        stem = yaml_file.stem
        eid = data.get("id")
        if eid and eid != stem:
            fail(rel, f"id '{eid}' does not match filename stem '{stem}'")

        # 3b. type field present
        if "type" not in data:
            fail(rel, "missing required field 'type'")

        # 3c. JSON Schema validation
        if validator is not None:  # always True after hard import, but guard for clarity
            errors = list(validator.iter_errors(data))
            for err in errors[:3]:  # cap at 3 per file to avoid noise
                fail(rel, f"schema: {err.message} (path: {'/'.join(str(p) for p in err.path)})")

    # 4. Referential integrity: program_ref and funder_ref (singular)
    for yaml_file, data in entities_parsed:
        rel = _rel(okb_path, yaml_file)
        for ref_field in ("program_ref", "funder_ref"):
            ref_val = data.get(ref_field)
            if ref_val and ref_val not in entity_ids:
                fail(rel, f"{ref_field} '{ref_val}' does not point to a known entity id")

        # Check plural-array references
        for ref_val in (data.get("program_refs") or []):
            if ref_val and ref_val not in entity_ids:
                fail(rel, f"program_refs entry '{ref_val}' does not point to a known entity id")

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a flat-file OKB directory.")
    parser.add_argument("path", type=Path, help="Path to the OKB root directory.")
    args = parser.parse_args()

    findings = validate_okb(args.path)

    if not findings:
        # Count entities
        count = sum(
            1
            for _ in (
                f for f in args.path.rglob("*.yaml") if f.name != "okb.yaml"
            )
        )
        print(f"OK: {count} entities")
        return 0

    for line in findings:
        print(line)
    print(f"FAIL_SUMMARY: {len(findings)} findings")
    return 1


if __name__ == "__main__":
    sys.exit(main())
