"""deidentify.py — de-identify a beneficiary CSV.

CLI: deidentify.py <in.csv> <out.csv> [--config PATH] [--log PATH]

Default --config: sibling deidentify.config.yaml
Default --log:    <out.csv>.deidentification_log.json

Exit codes:
  0 — success; OK: <output_rows>/<input_rows> rows; k_achieved=<k>
  1 — configuration, I/O, or unsupported-feature error.
  2 — prohibited data detected in input; abort.
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

import yaml

# Resolve siblings at import time so the module is importable from any cwd.
_SCRIPTS_DIR = Path(__file__).resolve().parent


def _load_config(config_path: Path) -> dict:
    with config_path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _run_detector(in_csv: Path) -> int:
    """Run prohibited_data_detector.py on *in_csv*.

    Returns its exit code (0=clean, 2=found, 1=error).
    Forwards detector stdout/stderr to our own stdout/stderr.
    """
    detector = _SCRIPTS_DIR / "prohibited_data_detector.py"
    result = subprocess.run(
        [sys.executable, str(detector), str(in_csv)],
        capture_output=False,
    )
    return result.returncode


def _build_log(
    generated_at: str,
    in_path: Path,
    out_path: Path,
    row_count_input: int,
    row_count_output: int,
    k_target: int,
    k_achieved: int,
    quasi_ids: list[str],
    direct_ids: list[str],
    date_cfg: dict,
    geo_cfg: dict,
    scan_result: str,
    patterns_checked: list[str],
    config_path: Path,
    sha: str,
) -> dict:
    return {
        "generated_at": generated_at,
        "input_file": str(in_path),
        "output_file": str(out_path),
        "row_count_input": row_count_input,
        "row_count_output": row_count_output,
        "k_anonymity_target": k_target,
        "k_anonymity_achieved": k_achieved,
        "quasi_identifiers": quasi_ids,
        "direct_identifiers_removed": direct_ids,
        "date_shifts": date_cfg,
        "geo_generalization": geo_cfg,
        "prohibited_data_scan": {
            "ran": True,
            "result": scan_result,
            "patterns_checked": patterns_checked,
        },
        "config_path": str(config_path),
        "config_sha256": sha,
    }


def deidentify(
    in_csv: Path,
    out_csv: Path,
    config_path: Path,
    log_path: Path,
) -> int:
    """Core de-identification logic. Returns 0, 1, or 2."""
    # --- Load config ---
    try:
        cfg = _load_config(config_path)
    except Exception as exc:
        print(f"ERROR: failed to load config: {exc}", file=sys.stderr)
        return 1

    geo_policy = cfg.get("geo_policy", "zip3")
    if geo_policy not in ("zip3",):
        print(f"FAIL: unsupported geo_policy '{geo_policy}' in v0.1")
        return 1

    from _pii_utils import (
        config_sha256,
        enforce_k_anonymity,
        compute_k_anonymity,
        generalize_zip,
        read_csv,
        shift_date_string,
        subject_offset,
        write_csv,
    )

    sha = config_sha256(config_path)

    # --- Step 1: run prohibited-data detector ---
    detector_exit = _run_detector(in_csv)
    if detector_exit == 2:
        print("FAIL: prohibited data detected — aborting de-identification.")
        return 2
    if detector_exit == 1:
        print("ERROR: detector encountered an error.", file=sys.stderr)
        return 1

    # --- Step 2: read input ---
    try:
        fieldnames, rows = read_csv(in_csv)
    except Exception as exc:
        print(f"ERROR: cannot read input: {exc}", file=sys.stderr)
        return 1

    row_count_input = len(rows)

    # --- Step 3: drop direct identifiers ---
    direct_ids: list[str] = cfg.get("direct_identifiers", [])
    output_fields = [f for f in fieldnames if f not in direct_ids]
    for row in rows:
        for col in direct_ids:
            row.pop(col, None)

    # --- Step 4: date shifting ---
    subject_col: str = cfg.get("subject_id_column", "subject_id")
    date_cols: list[str] = [c for c in cfg.get("date_columns", []) if c in output_fields]
    offset_range: list[int] = cfg.get("date_offset_range_days", [1, 30])
    offset_min, offset_max = int(offset_range[0]), int(offset_range[1])

    subject_offsets: dict[str, int] = {}
    for row in rows:
        sid = row.get(subject_col, "")
        if sid not in subject_offsets:
            subject_offsets[sid] = subject_offset(sid, sha, offset_min, offset_max)
        delta = subject_offsets[sid]
        for col in date_cols:
            if col in row:
                row[col] = shift_date_string(row[col], delta)

    # --- Step 5: geo generalization ---
    geo_cols: list[str] = [c for c in cfg.get("geo_columns", []) if c in output_fields]
    for row in rows:
        for col in geo_cols:
            if col in row:
                row[col] = generalize_zip(row[col], geo_policy)

    # --- Step 6: enforce k-anonymity ---
    quasi_ids: list[str] = [q for q in cfg.get("quasi_identifiers", []) if q in output_fields]
    k_target: int = int(cfg.get("k_anonymity_target", 10))
    surviving = enforce_k_anonymity(rows, quasi_ids, k_target)
    k_achieved = compute_k_anonymity(surviving, quasi_ids) if surviving else 0

    # --- Step 7: write output ---
    try:
        write_csv(out_csv, output_fields, surviving)
    except Exception as exc:
        print(f"ERROR: cannot write output: {exc}", file=sys.stderr)
        return 1

    # --- Step 8: write log ---
    generated_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
    date_shifts_cfg = {
        "enabled": bool(date_cols),
        "columns": date_cols,
        "method": "per_subject_offset",
        "offset_days_range": [offset_min, offset_max],
    }
    geo_cfg = {
        "enabled": bool(geo_cols),
        "columns": geo_cols,
        "policy": geo_policy,
    }

    from prohibited_data_detector import _PATTERN_NAMES
    log = _build_log(
        generated_at=generated_at,
        in_path=in_csv,
        out_path=out_csv,
        row_count_input=row_count_input,
        row_count_output=len(surviving),
        k_target=k_target,
        k_achieved=k_achieved,
        quasi_ids=quasi_ids,
        direct_ids=direct_ids,
        date_cfg=date_shifts_cfg,
        geo_cfg=geo_cfg,
        scan_result="clean",
        patterns_checked=_PATTERN_NAMES,
        config_path=config_path,
        sha=sha,
    )
    try:
        log_path.write_text(json.dumps(log, indent=2), encoding="utf-8")
    except Exception as exc:
        print(f"ERROR: cannot write log: {exc}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(surviving)}/{row_count_input} rows; "
        f"k_achieved={k_achieved}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="De-identify a beneficiary CSV.")
    parser.add_argument("in_csv", metavar="IN.CSV")
    parser.add_argument("out_csv", metavar="OUT.CSV")
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Path to config YAML. Default: sibling deidentify.config.yaml",
    )
    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="Path for the deidentification log JSON. Default: <out.csv>.deidentification_log.json",
    )
    args = parser.parse_args()

    in_csv = Path(args.in_csv).resolve()
    out_csv = Path(args.out_csv).resolve()
    config_path = (
        Path(args.config).resolve()
        if args.config is not None
        else _SCRIPTS_DIR / "deidentify.config.yaml"
    )
    log_path = (
        Path(args.log).resolve()
        if args.log is not None
        else Path(str(out_csv) + ".deidentification_log.json")
    )

    # Ensure scripts dir is on sys.path so _pii_utils and detector are importable
    scripts_dir_str = str(_SCRIPTS_DIR)
    if scripts_dir_str not in sys.path:
        sys.path.insert(0, scripts_dir_str)

    return deidentify(in_csv, out_csv, config_path, log_path)


if __name__ == "__main__":
    sys.exit(main())
