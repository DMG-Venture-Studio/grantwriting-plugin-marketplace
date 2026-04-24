"""deidentify_validate.py — validate a de-identified CSV against its log.

CLI: deidentify_validate.py <out.csv> <log.json>

Exit codes:
  0 — OK: valid deidentification
  1 — FAIL: <reason>

Checks performed:
  1. log.json validates against deidentification_log.schema.json
  2. k-anonymity >= log.k_anonymity_target on out.csv using log.quasi_identifiers
  3. columns in log.direct_identifiers_removed are NOT present in out.csv
  4. log.row_count_output matches the actual row count of out.csv
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema

# Locate the schemas directory relative to this script:
#   scripts/ -> pii-deidentification/ -> skills/ -> grantwriter/ -> schemas/
_SCRIPTS_DIR = Path(__file__).resolve().parent
_SCHEMA_PATH = _SCRIPTS_DIR.parents[2] / "schemas" / "deidentification_log.schema.json"


def _fail(reason: str) -> int:
    print(f"FAIL: {reason}")
    return 1


def validate(out_csv: Path, log_json: Path) -> int:
    # Ensure _pii_utils is importable
    scripts_dir_str = str(_SCRIPTS_DIR)
    if scripts_dir_str not in sys.path:
        sys.path.insert(0, scripts_dir_str)

    from _pii_utils import compute_k_anonymity, read_csv

    # --- Load log ---
    try:
        log = json.loads(log_json.read_text(encoding="utf-8"))
    except Exception as exc:
        return _fail(f"cannot parse log: {exc}")

    # --- Check 1: validate log against schema ---
    try:
        schema = json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
        validator = jsonschema.Draft7Validator(schema)
        errors = list(validator.iter_errors(log))
        if errors:
            first = errors[0]
            return _fail(f"log schema violation: {first.message}")
    except Exception as exc:
        return _fail(f"schema validation error: {exc}")

    # --- Load CSV ---
    try:
        fieldnames, rows = read_csv(out_csv)
    except Exception as exc:
        return _fail(f"cannot read CSV: {exc}")

    # --- Check 2: k-anonymity ---
    quasi_ids: list[str] = log.get("quasi_identifiers", [])
    k_target: int = int(log.get("k_anonymity_target", 10))
    k_actual = compute_k_anonymity(rows, quasi_ids) if rows else 0

    if rows and k_actual < k_target:
        return _fail(
            f"k-anonymity violated: target={k_target}, "
            f"achieved={k_actual} on quasi-identifiers {quasi_ids}"
        )

    # --- Check 3: direct identifiers must be absent ---
    direct_removed: list[str] = log.get("direct_identifiers_removed", [])
    present_direct = [c for c in direct_removed if c in fieldnames]
    if present_direct:
        return _fail(
            f"direct identifiers still present in output: {present_direct}"
        )

    # --- Check 4: row count matches ---
    logged_count: int = int(log.get("row_count_output", -1))
    actual_count = len(rows)
    if logged_count != actual_count:
        return _fail(
            f"row count mismatch: log says {logged_count}, CSV has {actual_count}"
        )

    # --- Check 5: config SHA matches what's in the log ---
    config_path_logged = log.get("config_path")
    expected_sha = log.get("config_sha256")
    if config_path_logged and expected_sha:
        cfg_path = Path(config_path_logged)
        if not cfg_path.is_absolute():
            # Resolve relative to the output CSV's parent, then walk back
            cfg_path = (Path(out_csv).parent / cfg_path).resolve()
        if not cfg_path.exists():
            print(f"FAIL: config_path '{config_path_logged}' from log does not exist on disk", file=sys.stdout)
            return 1
        # Re-compute SHA
        import hashlib
        actual_sha = hashlib.sha256(cfg_path.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            print(f"FAIL: config SHA mismatch — log says {expected_sha[:12]}..., actual {actual_sha[:12]}...", file=sys.stdout)
            return 1

    print("OK: valid deidentification")
    return 0


def main() -> int:
    if len(sys.argv) != 3:
        print(
            "usage: deidentify_validate.py <out.csv> <log.json>",
            file=sys.stderr,
        )
        return 1

    out_csv = Path(sys.argv[1]).resolve()
    log_json = Path(sys.argv[2]).resolve()

    if not out_csv.exists():
        print(f"ERROR: file not found: {out_csv}", file=sys.stderr)
        return 1
    if not log_json.exists():
        print(f"ERROR: file not found: {log_json}", file=sys.stderr)
        return 1

    return validate(out_csv, log_json)


if __name__ == "__main__":
    sys.exit(main())
