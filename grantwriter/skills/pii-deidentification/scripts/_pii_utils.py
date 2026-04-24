"""_pii_utils.py — shared helpers for de-identification scripts.

Not a CLI tool. Imported by deidentify.py and deidentify_validate.py.
"""
from __future__ import annotations

import csv
import datetime
import hashlib
from pathlib import Path
from typing import Any

import yaml


# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------

def config_sha256(config_path: Path) -> str:
    """Return hex SHA-256 of the config file at *config_path*."""
    data = config_path.read_bytes()
    return hashlib.sha256(data).hexdigest()


# ---------------------------------------------------------------------------
# Date shifting
# ---------------------------------------------------------------------------

def subject_offset(subject_id: str, config_sha: str, offset_min: int, offset_max: int) -> int:
    """Deterministic per-subject date offset in [offset_min, offset_max] days.

    Uses SHA-256 of (subject_id + config_sha) modulo the range width,
    then adds offset_min to land in the inclusive range.
    """
    key = (subject_id + config_sha).encode("utf-8")
    digest = hashlib.sha256(key).digest()
    # Use first 8 bytes as a big-endian int for the modulo
    n = int.from_bytes(digest[:8], "big")
    span = offset_max - offset_min + 1  # inclusive range
    return n % span + offset_min


def shift_date_string(date_str: str, delta_days: int) -> str:
    """Shift an ISO-8601 date string by *delta_days*. Returns original if unparseable."""
    if not date_str or not date_str.strip():
        return date_str
    try:
        d = datetime.date.fromisoformat(date_str.strip())
        shifted = d + datetime.timedelta(days=delta_days)
        return shifted.isoformat()
    except ValueError:
        return date_str


# ---------------------------------------------------------------------------
# Geo generalization
# ---------------------------------------------------------------------------

def generalize_zip(zip_val: str, policy: str) -> str:
    """Apply geo generalization to a ZIP code value.

    zip3: keep first 3 digits, replace remaining with '##'.
    county/state: not supported in v0.1.
    """
    if policy != "zip3":
        raise ValueError(f"unsupported geo_policy '{policy}' in v0.1")
    cleaned = zip_val.strip()
    if len(cleaned) >= 3:
        prefix = cleaned[:3]
        suffix = "#" * (len(cleaned) - 3)
        return prefix + suffix
    return cleaned


# ---------------------------------------------------------------------------
# CSV I/O
# ---------------------------------------------------------------------------

def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV and return (fieldnames, rows) where rows are plain dicts."""
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return fieldnames, rows


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    """Write rows to *path* using *fieldnames* as the header."""
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


# ---------------------------------------------------------------------------
# k-anonymity helpers
# ---------------------------------------------------------------------------

def compute_k_anonymity(rows: list[dict[str, str]], quasi_ids: list[str]) -> int:
    """Return the minimum equivalence-class size across all quasi-id tuples.

    Returns 0 if *rows* is empty, len(rows) if *quasi_ids* is empty.
    """
    if not rows:
        return 0
    if not quasi_ids:
        return len(rows)

    from collections import Counter
    counts: Counter[tuple[str, ...]] = Counter()
    for row in rows:
        key = tuple(row.get(q, "") for q in quasi_ids)
        counts[key] += 1
    return min(counts.values())


def enforce_k_anonymity(
    rows: list[dict[str, str]], quasi_ids: list[str], k_target: int
) -> list[dict[str, str]]:
    """Drop rows whose equivalence class is smaller than *k_target*.

    Returns the surviving rows.
    """
    from collections import Counter
    counts: Counter[tuple[str, ...]] = Counter()
    for row in rows:
        key = tuple(row.get(q, "") for q in quasi_ids)
        counts[key] += 1

    surviving = [
        row for row in rows
        if counts[tuple(row.get(q, "") for q in quasi_ids)] >= k_target
    ]
    return surviving


# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------

def load_config(config_path: Path) -> dict:
    """Load and return a YAML config file as a dict."""
    with config_path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


# ---------------------------------------------------------------------------
# Date-shift batch helper
# ---------------------------------------------------------------------------

def apply_date_shifts(
    rows: list[dict[str, str]],
    date_cols: list[str],
    subject_col: str,
    config_sha: str,
    offset_min: int,
    offset_max: int,
) -> dict[str, int]:
    """Shift date columns in-place for each row; return mapping of sid→offset."""
    offsets: dict[str, int] = {}
    for row in rows:
        sid = row.get(subject_col, "")
        if sid not in offsets:
            offsets[sid] = subject_offset(sid, config_sha, offset_min, offset_max)
        delta = offsets[sid]
        for col in date_cols:
            if col in row:
                row[col] = shift_date_string(row[col], delta)
    return offsets


# ---------------------------------------------------------------------------
# Geo-generalization batch helper
# ---------------------------------------------------------------------------

def apply_geo_generalization(
    rows: list[dict[str, str]],
    geo_cols: list[str],
    policy: str,
) -> None:
    """Generalize geo columns in-place for all rows."""
    for row in rows:
        for col in geo_cols:
            if col in row:
                row[col] = generalize_zip(row[col], policy)


# ---------------------------------------------------------------------------
# Log builder
# ---------------------------------------------------------------------------

def build_log(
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
    """Return the de-identification log dict."""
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
