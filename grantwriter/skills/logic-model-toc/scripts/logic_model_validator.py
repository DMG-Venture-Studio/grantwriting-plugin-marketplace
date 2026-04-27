"""logic_model_validator.py — Schema + cross-link integrity checker for LogicModel documents.

CLI:  python logic_model_validator.py <file.yaml|file.json|file.md> [--strict]
      <file> must be a YAML, JSON, or Markdown-frontmatter file conforming to
      schemas/logic_model.schema.json.

Exit 0 = all checks pass.
Exit 1 = one or more findings.

Each finding: FAIL: <field-path>: <reason>
Final line:   OK: <N> items
           or FAIL_SUMMARY: <N> findings
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from jsonschema import Draft7Validator

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _logic_utils import (  # noqa: E402
    check_crosslinks,
    count_items,
    load_file,
    load_schema,
    schema_path,
    OUTCOME_SUBS,
    TOP_COLS,
)


def validate(path: Path, strict: bool = False) -> list[str]:
    """Run all checks on the logic model at *path*. Returns list of finding strings."""
    findings: list[str] = []

    def fail(field: str, reason: str) -> None:
        findings.append(f"FAIL: {field}: {reason}")

    # Load schema
    if not schema_path().exists():
        fail("schema", f"logic_model.schema.json not found at {schema_path()}")
        return findings

    schema = load_schema()
    validator = Draft7Validator(schema)

    # Load model
    try:
        model = load_file(path)
    except Exception as exc:
        fail(str(path), f"cannot load file: {exc}")
        return findings

    if not isinstance(model, dict):
        fail(str(path), "top-level value must be a JSON/YAML object")
        return findings

    # --- Check 1: JSON Schema validation ---
    for error in sorted(validator.iter_errors(model), key=lambda e: list(e.path)):
        field_path = ".".join(str(p) for p in error.path) or "<root>"
        fail(field_path, error.message)

    # --- Check 2: required columns present (belt-and-suspenders beyond schema) ---
    for col in TOP_COLS:
        if col not in model:
            fail(col, f"required column '{col}' is missing")

    outcomes = model.get("outcomes")
    if isinstance(outcomes, dict):
        for sub in OUTCOME_SUBS:
            if sub not in outcomes:
                fail(f"outcomes.{sub}", f"outcomes sub-type '{sub}' is missing")
    elif outcomes is not None:
        fail("outcomes", "outcomes must be an object with short_term/medium_term/long_term")

    # --- Check 3: cross-link integrity ---
    check_crosslinks(model, fail)

    # --- Check 4 (strict): no unverified assumptions ---
    if strict:
        outcomes_obj = model.get("outcomes", {}) or {}
        for col in TOP_COLS:
            for i, item in enumerate(model.get(col, [])):
                if not isinstance(item, dict):
                    continue
                for j, assum in enumerate(item.get("assumptions", [])):
                    if isinstance(assum, dict) and assum.get("strength") == "unverified":
                        fail(
                            f"{col}[{i}].assumptions[{j}]",
                            f"assumption '{assum.get('id', '?')}' has strength 'unverified' (--strict mode)",
                        )
        if isinstance(outcomes_obj, dict):
            for sub in OUTCOME_SUBS:
                for i, item in enumerate(outcomes_obj.get(sub, [])):
                    if not isinstance(item, dict):
                        continue
                    for j, assum in enumerate(item.get("assumptions", [])):
                        if isinstance(assum, dict) and assum.get("strength") == "unverified":
                            fail(
                                f"outcomes.{sub}[{i}].assumptions[{j}]",
                                f"assumption '{assum.get('id', '?')}' has strength 'unverified' (--strict mode)",
                            )

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate a LogicModel YAML or JSON file against the schema and check cross-link integrity."
    )
    parser.add_argument("file", type=Path, help="Path to a .yaml, .json, or .md logic model file")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Also fail on any assumption with strength 'unverified'",
    )
    args = parser.parse_args()

    findings = validate(args.file, strict=args.strict)

    item_count = 0
    try:
        model = load_file(args.file)
        if isinstance(model, dict):
            item_count = count_items(model)
    except Exception:
        pass

    for line in findings:
        print(line)

    if findings:
        print(f"FAIL_SUMMARY: {len(findings)} findings")
        return 1

    print(f"OK: {item_count} items")
    return 0


if __name__ == "__main__":
    sys.exit(main())
