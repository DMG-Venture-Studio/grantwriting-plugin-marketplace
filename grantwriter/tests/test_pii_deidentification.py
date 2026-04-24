"""test_pii_deidentification.py — tests for the pii-deidentification skill.

Run from the grantwriter/ directory:
    uv run pytest tests/test_pii_deidentification.py -v
"""
from __future__ import annotations

import csv
import datetime
import json
import subprocess
import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Path constants
# ---------------------------------------------------------------------------
SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "pii-deidentification"
SCRIPTS_DIR = SKILL_DIR / "scripts"
DETECTOR = SCRIPTS_DIR / "prohibited_data_detector.py"
DEIDENTIFY = SCRIPTS_DIR / "deidentify.py"
VALIDATE = SCRIPTS_DIR / "deidentify_validate.py"
CONFIG = SCRIPTS_DIR / "deidentify.config.yaml"


# ---------------------------------------------------------------------------
# Helper: build deterministic 30-row synthetic CSV
# ---------------------------------------------------------------------------

def _make_raw_csv(tmp_path: Path) -> Path:
    """Write a 30-row synthetic intake CSV with exactly 3 equivalence classes
    of 10 rows each on {zip, gender, age_bucket}.

    Classes:
      class A: zip=94100, gender=Female, age_bucket=25-34  (rows 1-10)
      class B: zip=94200, gender=Male,   age_bucket=35-44  (rows 11-20)
      class C: zip=94300, gender=Non-binary, age_bucket=45-54  (rows 21-30)

    Direct identifiers: full_name, email
    Date field:         date_of_service
    Geo field:          zip
    """
    fieldnames = [
        "subject_id", "full_name", "email", "phone", "address_line1",
        "date_of_service", "zip", "gender", "age_bucket", "service_type", "outcome",
    ]
    classes = [
        ("94100", "Female", "25-34"),
        ("94200", "Male", "35-44"),
        ("94300", "Non-binary", "45-54"),
    ]
    surnames = ["Test", "Demo", "Sample"]
    first_names = [
        "Aaron", "Blair", "Casey", "Dana", "Erin",
        "Fran", "Glen", "Hayden", "Indira", "Jordan",
    ]
    services = ["food-pantry", "housing-nav", "youth-mentoring"]
    outcomes = ["improved", "stable", "follow-up-needed"]

    rows = []
    for class_idx, (zip_code, gender, age_bucket) in enumerate(classes):
        for row_idx in range(10):
            n = class_idx * 10 + row_idx + 1
            fname = first_names[row_idx]
            surname = surnames[class_idx]
            rows.append({
                "subject_id": f"SUB{n:03d}",
                "full_name": f"{fname} {surname}",
                "email": f"{fname.lower()}.{surname.lower()}{n}@example.invalid",
                "phone": f"555-01{n:02d}",
                "address_line1": f"{(n % 10 + 1) * 100} Example St",
                "date_of_service": f"2024-0{(n % 9) + 1}-{(n % 28) + 1:02d}",
                "zip": zip_code,
                "gender": gender,
                "age_bucket": age_bucket,
                "service_type": services[class_idx % len(services)],
                "outcome": outcomes[row_idx % len(outcomes)],
            })

    out = tmp_path / "raw_intake.csv"
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return out


def _run(script: Path, *args: str) -> subprocess.CompletedProcess:
    """Run a Python script with the skill scripts dir on PYTHONPATH."""
    import os
    env = dict(os.environ)
    # Add scripts dir to PYTHONPATH so _pii_utils imports work
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(SCRIPTS_DIR) + (":" + existing if existing else "")
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        env=env,
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestProhibitedDataDetector:

    def test_rejects_ssn(self, tmp_path: Path) -> None:
        """Detector exits 2 when SSN is present; names the field."""
        csv_path = tmp_path / "dirty.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=["subject_id", "ssn_field"])
            writer.writeheader()
            writer.writerow({"subject_id": "SUB001", "ssn_field": "123-45-6789"})

        result = _run(DETECTOR, str(csv_path))
        assert result.returncode == 2, f"stdout={result.stdout!r} stderr={result.stderr!r}"
        assert "ssn_field" in result.stdout
        assert "SSN" in result.stdout

    def test_passes_on_clean_input(self, tmp_path: Path) -> None:
        """Detector exits 0 on clean synthetic data."""
        raw = _make_raw_csv(tmp_path)
        result = _run(DETECTOR, str(raw))
        assert result.returncode == 0, f"stdout={result.stdout!r} stderr={result.stderr!r}"
        assert "OK: clean" in result.stdout


class TestDeidentify:

    def test_enforces_k_anonymity_min_10(self, tmp_path: Path) -> None:
        """Output satisfies k >= 10 on the 3-class 30-row fixture."""
        raw = _make_raw_csv(tmp_path)
        out = tmp_path / "out.csv"
        log = tmp_path / "log.json"

        result = _run(DEIDENTIFY, str(raw), str(out), "--config", str(CONFIG), "--log", str(log))
        assert result.returncode == 0, f"stdout={result.stdout!r} stderr={result.stderr!r}"
        assert out.exists(), "output CSV was not created"

        # Read output and verify k-anonymity
        with out.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)

        from collections import Counter
        counts: Counter = Counter()
        for row in rows:
            key = (row.get("zip", ""), row.get("gender", ""), row.get("age_bucket", ""))
            counts[key] += 1

        assert len(rows) > 0, "output has no rows"
        assert min(counts.values()) >= 10, (
            f"k-anonymity not achieved: min group size = {min(counts.values())}"
        )

    def test_shifts_dates_per_subject(self, tmp_path: Path) -> None:
        """Each subject's date shifts are consistent; different subjects get different shifts."""
        raw = _make_raw_csv(tmp_path)
        out = tmp_path / "out.csv"
        log = tmp_path / "log.json"

        result = _run(DEIDENTIFY, str(raw), str(out), "--config", str(CONFIG), "--log", str(log))
        assert result.returncode == 0, f"stdout={result.stdout!r} stderr={result.stderr!r}"

        # Read raw and output to compare offsets
        with raw.open(newline="", encoding="utf-8") as fh:
            raw_rows = list(csv.DictReader(fh))
        with out.open(newline="", encoding="utf-8") as fh:
            out_rows = list(csv.DictReader(fh))

        # Build a mapping from subject_id -> raw date and output date
        raw_by_sid: dict[str, str] = {r["subject_id"]: r["date_of_service"] for r in raw_rows}
        out_by_sid: dict[str, str] = {r["subject_id"]: r["date_of_service"] for r in out_rows}

        # Compute per-subject delta
        deltas: dict[str, int] = {}
        for sid in out_by_sid:
            raw_d = datetime.date.fromisoformat(raw_by_sid[sid])
            out_d = datetime.date.fromisoformat(out_by_sid[sid])
            delta = (out_d - raw_d).days
            deltas[sid] = delta

        # All deltas must be in [1, 30]
        for sid, delta in deltas.items():
            assert 1 <= delta <= 30, f"subject {sid}: offset {delta} out of range [1,30]"

        # At least two different subjects have different offsets
        unique_deltas = set(deltas.values())
        assert len(unique_deltas) > 1, (
            "All subjects received the same date offset — "
            "per-subject determinism is not working correctly."
        )

    def test_generalizes_zip_to_zip3(self, tmp_path: Path) -> None:
        """ZIP '94100' in input becomes '941##' in output."""
        raw = _make_raw_csv(tmp_path)
        out = tmp_path / "out.csv"
        log = tmp_path / "log.json"

        result = _run(DEIDENTIFY, str(raw), str(out), "--config", str(CONFIG), "--log", str(log))
        assert result.returncode == 0, f"stdout={result.stdout!r} stderr={result.stderr!r}"

        with out.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))

        zips = {row["zip"] for row in rows}
        # Original zips were 5-char: 94100, 94200, 94300
        # After zip3 generalization: 941##, 942##, 943##
        for z in zips:
            assert len(z) == 5, f"zip value '{z}' not length-5 after generalization"
            assert z.endswith("##"), f"zip value '{z}' does not end in '##'"
            assert z[:3].isdigit(), f"zip prefix '{z[:3]}' is not digits"

        assert "941##" in zips, "expected '941##' (from '94100') not found in output"

    def test_strips_direct_identifiers(self, tmp_path: Path) -> None:
        """Columns 'full_name' and 'email' must not appear in output."""
        raw = _make_raw_csv(tmp_path)
        out = tmp_path / "out.csv"
        log = tmp_path / "log.json"

        result = _run(DEIDENTIFY, str(raw), str(out), "--config", str(CONFIG), "--log", str(log))
        assert result.returncode == 0, f"stdout={result.stdout!r} stderr={result.stderr!r}"

        with out.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            fieldnames = reader.fieldnames or []

        for col in ("full_name", "email", "phone", "address_line1"):
            assert col not in fieldnames, f"direct identifier {col} was not stripped"

    def test_aborts_on_prohibited_data(self, tmp_path: Path) -> None:
        """End-to-end: dirty input (SSN) must make deidentify.py exit 2 with no output."""
        csv_path = tmp_path / "dirty.csv"
        import csv as _csv
        with csv_path.open("w", newline="") as fh:
            w = _csv.writer(fh)
            w.writerow(["subject_id", "full_name", "email", "zip", "notes"])
            w.writerow(["s1", "Aaron Test", "a@example.invalid", "94110", "SSN is 123-45-6789"])
        out = tmp_path / "out.csv"
        log = tmp_path / "log.json"
        result = _run(DEIDENTIFY, str(csv_path), str(out), "--config", str(CONFIG), "--log", str(log))
        assert result.returncode == 2, f"expected exit 2, got {result.returncode}. stdout: {result.stdout}"
        assert not out.exists(), "output CSV should NOT be created on prohibited data"
        assert not log.exists(), "log should NOT be created on prohibited data"


class TestDeidentifyValidate:

    def test_validate_passes_on_valid_output(self, tmp_path: Path) -> None:
        """Full pipeline: deidentify then validate exits 0."""
        raw = _make_raw_csv(tmp_path)
        out = tmp_path / "out.csv"
        log = tmp_path / "log.json"

        deidentify_result = _run(
            DEIDENTIFY, str(raw), str(out), "--config", str(CONFIG), "--log", str(log)
        )
        assert deidentify_result.returncode == 0, (
            f"deidentify failed: {deidentify_result.stdout!r} {deidentify_result.stderr!r}"
        )

        validate_result = _run(VALIDATE, str(out), str(log))
        assert validate_result.returncode == 0, (
            f"validate failed: {validate_result.stdout!r} {validate_result.stderr!r}"
        )
        assert "OK: valid deidentification" in validate_result.stdout

    def test_validate_fails_on_tampered_output(self, tmp_path: Path) -> None:
        """Validator exits 1 when output is tampered to break k-anonymity."""
        raw = _make_raw_csv(tmp_path)
        out = tmp_path / "out.csv"
        log = tmp_path / "log.json"

        deidentify_result = _run(
            DEIDENTIFY, str(raw), str(out), "--config", str(CONFIG), "--log", str(log)
        )
        assert deidentify_result.returncode == 0

        # Tamper: append an orphan row with a unique quasi-id combination
        with out.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            # Unique zip/gender/age_bucket that appears only once
            writer.writerow([
                "SUB999", "2024-06-15", "99999##", "Unknown", "99-109",
                "special-case", "tampered",
            ])

        # Also update row_count_output in the log to match new count
        # so the row-count check doesn't fire before the k-check
        log_data = json.loads(log.read_text(encoding="utf-8"))
        log_data["row_count_output"] += 1
        log.write_text(json.dumps(log_data, indent=2), encoding="utf-8")

        validate_result = _run(VALIDATE, str(out), str(log))
        assert validate_result.returncode == 1, (
            f"expected exit 1 after tampering; got {validate_result.returncode}\n"
            f"stdout={validate_result.stdout!r}"
        )
        assert "FAIL" in validate_result.stdout
