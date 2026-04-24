"""prohibited_data_detector.py — scan a CSV for prohibited PII patterns.

CLI: prohibited_data_detector.py <in.csv>

Exit codes:
  0 — clean; no prohibited patterns detected.
  1 — read error or malformed CSV.
  2 — one or more prohibited patterns found.

Output on found:
  FOUND: <field_name>: row <N>: matched <pattern_name>
  ...
  FAIL: <total> prohibited_patterns found

Output on clean:
  OK: clean
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Pattern registry
# Each entry: (name, compiled_regex, column_filter_regex | None)
# column_filter_regex: if set, only scan cells whose column header matches it.
# ---------------------------------------------------------------------------
_PATTERNS: list[tuple[str, re.Pattern[str], re.Pattern[str] | None]] = [
    (
        "SSN",
        re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        None,
    ),
    (
        "ITIN",
        re.compile(r"\b9\d{2}-\d{2}-\d{4}\b"),
        None,
    ),
    (
        "A_NUMBER",
        re.compile(r"\bA\d{8,9}\b"),
        None,
    ),
    (
        "MEDICAID_ID",
        re.compile(r"\bMCD[A-Z0-9]{8,12}\b"),
        None,
    ),
    (
        "DOB_IN_DOB_COLUMN",
        re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
        re.compile(r"(?i)dob|birth"),
    ),
]

_PATTERN_NAMES = [name for name, _, _ in _PATTERNS]


def scan_csv(path: Path) -> tuple[list[tuple[str, int, str]], list[str]]:
    """Scan *path* for prohibited patterns.

    Returns:
        findings: list of (field_name, row_number, pattern_name) — 1-indexed rows.
        patterns_checked: list of pattern names that were checked.
    """
    findings: list[tuple[str, int, str]] = []

    try:
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            if reader.fieldnames is None:
                return findings, _PATTERN_NAMES
            for row_idx, row in enumerate(reader, start=2):  # row 1 = header
                for field, value in row.items():
                    if value is None:
                        continue
                    cell = value.strip()
                    for pat_name, pat_re, col_filter in _PATTERNS:
                        if col_filter is not None and not col_filter.search(field):
                            continue
                        if pat_re.search(cell):
                            findings.append((field, row_idx, pat_name))
    except (OSError, csv.Error) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    return findings, _PATTERN_NAMES


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: prohibited_data_detector.py <in.csv>", file=sys.stderr)
        return 1

    in_path = Path(sys.argv[1])
    if not in_path.exists():
        print(f"ERROR: file not found: {in_path}", file=sys.stderr)
        return 1

    findings, patterns_checked = scan_csv(in_path)

    if findings:
        for field, row_num, pat_name in findings:
            print(f"FOUND: {field}: row {row_num}: matched {pat_name}")
        print(f"FAIL: {len(findings)} prohibited_patterns found")
        return 2

    print("OK: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
