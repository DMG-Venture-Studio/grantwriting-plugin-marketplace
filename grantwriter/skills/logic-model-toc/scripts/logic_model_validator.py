"""logic_model_validator.py — Schema + cross-link integrity checker for LogicModel documents.

CLI:  python logic_model_validator.py <file.yaml|file.json> [--strict]
      <file> must be a YAML or JSON file conforming to schemas/logic_model.schema.json.

Exit 0 = all checks pass.
Exit 1 = one or more findings.

Each finding: FAIL: <field-path>: <reason>
Final line:   OK: <N> items
           or FAIL_SUMMARY: <N> findings
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft7Validator, ValidationError

# Locate schema relative to this file: ../../../../schemas/logic_model.schema.json
_SCRIPT_DIR = Path(__file__).resolve().parent
_SCHEMA_PATH = _SCRIPT_DIR.parents[2] / "schemas" / "logic_model.schema.json"


def _extract_content(text: str) -> str:
    """If the text starts with YAML frontmatter (---...---), extract the frontmatter block.
    Otherwise return the full text. This allows .md files with YAML frontmatter to be
    passed directly to the validator."""
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    if end == -1:
        return text  # malformed frontmatter — let YAML parser handle the error
    return text[3:end]


def _load_file(path: Path) -> dict:
    """Load a JSON or YAML file; try JSON first, fall back to YAML.
    Supports .md files with YAML frontmatter by stripping the frontmatter block."""
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    content = _extract_content(text)
    return yaml.safe_load(content)


def _collect_ids(model: dict) -> dict[str, set[str]]:
    """Return a mapping of column-name -> set of ids found in that column."""
    result: dict[str, set[str]] = {
        "inputs": set(),
        "activities": set(),
        "outputs": set(),
        "short_term": set(),
        "medium_term": set(),
        "long_term": set(),
        "impact": set(),
    }
    for col in ("inputs", "activities", "outputs", "impact"):
        for item in model.get(col, []):
            if isinstance(item, dict) and "id" in item:
                result[col].add(item["id"])
    outcomes = model.get("outcomes", {})
    if isinstance(outcomes, dict):
        for sub in ("short_term", "medium_term", "long_term"):
            for item in outcomes.get(sub, []):
                if isinstance(item, dict) and "id" in item:
                    result[sub].add(item["id"])
    return result


def validate(path: Path, strict: bool = False) -> list[str]:
    """Run all checks on the logic model at *path*. Returns list of finding strings."""
    findings: list[str] = []

    def fail(field: str, reason: str) -> None:
        findings.append(f"FAIL: {field}: {reason}")

    # Load schema
    if not _SCHEMA_PATH.exists():
        fail("schema", f"logic_model.schema.json not found at {_SCHEMA_PATH}")
        return findings

    schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft7Validator(schema)

    # Load model
    try:
        model = _load_file(path)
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
    for col in ("inputs", "activities", "outputs", "impact"):
        if col not in model:
            fail(col, f"required column '{col}' is missing")

    outcomes = model.get("outcomes")
    if isinstance(outcomes, dict):
        for sub in ("short_term", "medium_term", "long_term"):
            if sub not in outcomes:
                fail(f"outcomes.{sub}", f"outcomes sub-type '{sub}' is missing")
    elif outcomes is not None:
        fail("outcomes", "outcomes must be an object with short_term/medium_term/long_term")

    # --- Check 3: cross-link integrity ---
    ids = _collect_ids(model)
    activity_ids = ids["activities"]
    output_ids = ids["outputs"]

    # outputs[].produced_by_activities must reference valid activity ids
    for i, output in enumerate(model.get("outputs", [])):
        if not isinstance(output, dict):
            continue
        for ref in output.get("produced_by_activities", []):
            if ref not in activity_ids:
                fail(
                    f"outputs[{i}].produced_by_activities",
                    f"activity id '{ref}' not found in activities column",
                )

    # outcomes.*.driven_by_outputs must reference valid output ids
    outcomes_obj = model.get("outcomes", {}) or {}
    if isinstance(outcomes_obj, dict):
        for sub in ("short_term", "medium_term", "long_term"):
            for i, item in enumerate(outcomes_obj.get(sub, [])):
                if not isinstance(item, dict):
                    continue
                for ref in item.get("driven_by_outputs", []):
                    if ref not in output_ids:
                        fail(
                            f"outcomes.{sub}[{i}].driven_by_outputs",
                            f"output id '{ref}' not found in outputs column",
                        )

    # --- Check 4 (strict): no unverified assumptions ---
    if strict:
        for col in ("inputs", "activities", "outputs", "impact"):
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
            for sub in ("short_term", "medium_term", "long_term"):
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
    parser.add_argument("file", type=Path, help="Path to a .yaml or .json logic model file")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Also fail on any assumption with strength 'unverified'",
    )
    args = parser.parse_args()

    findings = validate(args.file, strict=args.strict)

    # Count column items for the summary
    item_count = 0
    try:
        model = _load_file(args.file)
        if isinstance(model, dict):
            for col in ("inputs", "activities", "outputs", "impact"):
                item_count += len(model.get(col, []) or [])
            outcomes = model.get("outcomes") or {}
            if isinstance(outcomes, dict):
                for sub in ("short_term", "medium_term", "long_term"):
                    item_count += len(outcomes.get(sub, []) or [])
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
