"""test_funder_policy.py — tests for funder-policy-compliance skill.

Tests cover:
  1. disclosure_log.py append creates a valid JSONL record
  2. disclosure_log.py append rejects duplicate event_id with exit 2
  3. disclosure_log.py append does not overwrite prior lines
  4. disclosure_log.py list returns all events as JSON array
  5. disclosure_paragraph.py --funder wellcome --action draft returns paragraph
  6. disclosure_paragraph.py --funder nih --action draft exits 2 with refusal
  7. disclosure_paragraph.py --funder private-foundation-default --action draft exits 0
  8. policy_refresh.py --snapshot ... --candidate ... diffs without modifying snapshot
"""

from __future__ import annotations

import json
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "funder-policy-compliance"
SCRIPTS_DIR = SKILL_DIR / "scripts"
SNAPSHOT_PATH = SKILL_DIR / "references" / "policy-snapshot-2026-04.json"
SCHEMA_PATH = (
    Path(__file__).resolve().parents[1] / "schemas" / "disclosure_log.schema.json"
)

DISCLOSURE_LOG_PY = SCRIPTS_DIR / "disclosure_log.py"
DISCLOSURE_PARA_PY = SCRIPTS_DIR / "disclosure_paragraph.py"
POLICY_REFRESH_PY = SCRIPTS_DIR / "policy_refresh.py"


def _run(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd) if cwd else None,
    )


def _make_event(event_id: str | None = None, **overrides) -> dict:
    base = {
        "event_id": event_id or str(uuid.uuid4()),
        "timestamp_utc": "2026-04-15T12:00:00Z",
        "tool_name": "proposal-drafting",
        "skill": "proposal-drafting",
        "section": "needs_statement",
        "user": "default",
        "funder_ref": "nsf",
        "application_id": "app-2026-nsf-001",
        "input_summary_hash": "a" * 64,
        "output_summary_hash": "b" * 64,
        "policy_profile": "disclosure_required",
        "action_type": "draft",
    }
    base.update(overrides)
    return base


# ---------------------------------------------------------------------------
# Test 1: append creates a valid JSONL record
# ---------------------------------------------------------------------------

def test_disclosure_log_append_creates_valid_record(tmp_path: Path) -> None:
    log_file = tmp_path / "disclosure.jsonl"
    event_file = tmp_path / "event.json"
    event = _make_event()
    event_file.write_text(json.dumps(event), encoding="utf-8")

    result = _run(DISCLOSURE_LOG_PY, "append", str(log_file), str(event_file))
    assert result.returncode == 0, f"stderr: {result.stderr}"

    assert log_file.exists()
    lines = [l for l in log_file.read_text().splitlines() if l.strip()]
    assert len(lines) == 1

    record = json.loads(lines[0])
    # Validate all required fields are present
    required = [
        "event_id", "timestamp_utc", "tool_name", "skill", "section",
        "user", "funder_ref", "application_id", "input_summary_hash",
        "output_summary_hash", "policy_profile", "action_type",
    ]
    for field in required:
        assert field in record, f"missing field: {field}"

    assert record["event_id"] == event["event_id"]
    assert record["policy_profile"] == "disclosure_required"
    assert record["action_type"] == "draft"


# ---------------------------------------------------------------------------
# Test 2: append rejects duplicate event_id with exit 2
# ---------------------------------------------------------------------------

def test_disclosure_log_append_is_idempotent_per_event_id(tmp_path: Path) -> None:
    log_file = tmp_path / "disclosure.jsonl"
    event_file = tmp_path / "event.json"
    event = _make_event()
    event_file.write_text(json.dumps(event), encoding="utf-8")

    # First append — should succeed
    r1 = _run(DISCLOSURE_LOG_PY, "append", str(log_file), str(event_file))
    assert r1.returncode == 0, f"First append failed: {r1.stderr}"

    # Second append with same event_id — should be rejected with exit 2
    r2 = _run(DISCLOSURE_LOG_PY, "append", str(log_file), str(event_file))
    assert r2.returncode == 2, (
        f"Expected exit 2 for duplicate, got {r2.returncode}. stderr: {r2.stderr}"
    )
    assert "duplicate" in r2.stderr.lower(), f"Expected 'duplicate' in stderr: {r2.stderr}"


# ---------------------------------------------------------------------------
# Test 3: append does not overwrite prior lines
# ---------------------------------------------------------------------------

def test_disclosure_log_does_not_overwrite_prior_lines(tmp_path: Path) -> None:
    log_file = tmp_path / "disclosure.jsonl"

    for i in range(2):
        event_file = tmp_path / f"event_{i}.json"
        event = _make_event(
            action_type="extract" if i == 0 else "summary",
            section=f"section_{i}",
        )
        event_file.write_text(json.dumps(event), encoding="utf-8")
        r = _run(DISCLOSURE_LOG_PY, "append", str(log_file), str(event_file))
        assert r.returncode == 0, f"Append {i} failed: {r.stderr}"

    lines = [l for l in log_file.read_text().splitlines() if l.strip()]
    assert len(lines) == 2, f"Expected 2 lines, got {len(lines)}"

    r0 = json.loads(lines[0])
    r1 = json.loads(lines[1])
    assert r0["action_type"] == "extract"
    assert r1["action_type"] == "summary"
    assert r0["section"] == "section_0"
    assert r1["section"] == "section_1"


# ---------------------------------------------------------------------------
# Test 4: list returns all events as JSON array
# ---------------------------------------------------------------------------

def test_disclosure_log_list_returns_all_events(tmp_path: Path) -> None:
    log_file = tmp_path / "disclosure.jsonl"
    event_ids = []

    for i in range(3):
        event_file = tmp_path / f"event_{i}.json"
        event = _make_event(application_id=f"app-{i:03d}")
        event_ids.append(event["event_id"])
        event_file.write_text(json.dumps(event), encoding="utf-8")
        r = _run(DISCLOSURE_LOG_PY, "append", str(log_file), str(event_file))
        assert r.returncode == 0

    result = _run(DISCLOSURE_LOG_PY, "list", str(log_file))
    assert result.returncode == 0, f"stderr: {result.stderr}"

    records = json.loads(result.stdout)
    assert isinstance(records, list)
    assert len(records) == 3

    returned_ids = {r["event_id"] for r in records}
    for eid in event_ids:
        assert eid in returned_ids


# ---------------------------------------------------------------------------
# Test 5: disclosure_paragraph Wellcome draft returns paragraph
# ---------------------------------------------------------------------------

def test_disclosure_paragraph_wellcome(tmp_path: Path) -> None:
    result = _run(
        DISCLOSURE_PARA_PY,
        "--funder", "wellcome",
        "--action", "draft",
        "--snapshot", str(SNAPSHOT_PATH),
    )
    assert result.returncode == 0, f"stderr: {result.stderr}"
    output = result.stdout.strip()
    assert len(output) > 50, f"Expected non-empty disclosure paragraph, got: {output!r}"
    # The Wellcome paragraph should mention Wellcome or AI
    lower = output.lower()
    assert "wellcome" in lower or "ai" in lower or "generative" in lower, (
        f"Paragraph does not mention Wellcome or AI: {output!r}"
    )


# ---------------------------------------------------------------------------
# Test 6: disclosure_paragraph NIH draft refuses with exit 2
# ---------------------------------------------------------------------------

def test_disclosure_paragraph_nih_substantive_drafting_refuses(tmp_path: Path) -> None:
    result = _run(
        DISCLOSURE_PARA_PY,
        "--funder", "nih",
        "--action", "draft",
        "--snapshot", str(SNAPSHOT_PATH),
    )
    assert result.returncode == 2, (
        f"Expected exit 2 for NIH draft refusal, got {result.returncode}. "
        f"stderr: {result.stderr}"
    )
    # Must cite the policy notice
    assert "NOT-OD-25-132" in result.stderr or "nih_style" in result.stderr.lower(), (
        f"Refusal message should cite NOT-OD-25-132 or nih_style: {result.stderr}"
    )
    assert "REFUSED" in result.stderr, f"Expected 'REFUSED' in stderr: {result.stderr}"


# ---------------------------------------------------------------------------
# Test 7: disclosure_paragraph permissive funder returns empty / optional
# ---------------------------------------------------------------------------

def test_disclosure_paragraph_permissive_returns_empty_or_optional(
    tmp_path: Path,
) -> None:
    result = _run(
        DISCLOSURE_PARA_PY,
        "--funder", "private-foundation-default",
        "--action", "draft",
        "--snapshot", str(SNAPSHOT_PATH),
    )
    assert result.returncode == 0, (
        f"Expected exit 0 for permissive funder, got {result.returncode}. "
        f"stderr: {result.stderr}"
    )
    # stdout should be empty (or whitespace-only) — disclosure not required
    stdout = result.stdout.strip()
    assert stdout == "" or "disclosure not required" in stdout.lower(), (
        f"Expected empty stdout or 'disclosure not required' message, got: {stdout!r}"
    )
    # stderr should mention "disclosure not required"
    assert "disclosure not required" in result.stderr.lower(), (
        f"Expected 'disclosure not required' in stderr: {result.stderr}"
    )


# ---------------------------------------------------------------------------
# Test 8: policy_refresh offline diff does not modify snapshot
# ---------------------------------------------------------------------------

def test_policy_refresh_offline_diff_only(tmp_path: Path) -> None:
    # Write the real snapshot to a tmp copy so we can assert it is unchanged
    snapshot_content = SNAPSHOT_PATH.read_text(encoding="utf-8")
    tmp_snapshot = tmp_path / "snapshot.json"
    tmp_snapshot.write_text(snapshot_content, encoding="utf-8")

    # Create a modified candidate: change the first funder's notes field
    candidate_data = json.loads(snapshot_content)
    if isinstance(candidate_data, list) and len(candidate_data) > 0:
        candidate_data[0]["notes"] = "MODIFIED NOTE for testing"
    tmp_candidate = tmp_path / "candidate.json"
    tmp_candidate.write_text(json.dumps(candidate_data, indent=2), encoding="utf-8")

    result = _run(
        POLICY_REFRESH_PY,
        "--snapshot", str(tmp_snapshot),
        "--candidate", str(tmp_candidate),
    )
    assert result.returncode == 0, f"stderr: {result.stderr}"

    # Snapshot must be unmodified
    assert tmp_snapshot.read_text(encoding="utf-8") == snapshot_content, (
        "policy_refresh.py must never modify the snapshot file"
    )

    # Diff output should mention the change
    output = result.stdout
    assert "MODIFIED NOTE" in output or "notes" in output, (
        f"Expected diff output to mention changed field. stdout: {output!r}"
    )


# ---------------------------------------------------------------------------
# Test 9: example JSONL records all validate against schema
# ---------------------------------------------------------------------------

def test_example_disclosure_log_records_validate_against_schema() -> None:
    """All sample records in examples/nih-disclosure-log.jsonl must conform to the schema."""
    import json
    from jsonschema import Draft7Validator
    schema = json.loads((PLUGIN_ROOT / "schemas/disclosure_log.schema.json").read_text())
    validator = Draft7Validator(schema)
    log = (PLUGIN_ROOT / "skills/funder-policy-compliance/examples/nih-disclosure-log.jsonl").read_text()
    errors_total = []
    for i, line in enumerate(log.strip().splitlines(), 1):
        record = json.loads(line)
        errors = list(validator.iter_errors(record))
        for e in errors:
            errors_total.append(f"line {i}: {e.message}")
    assert not errors_total, "schema validation failures: " + "; ".join(errors_total)


# ---------------------------------------------------------------------------
# Test 10: append rejects non-UUID event_id (I-1)
# ---------------------------------------------------------------------------

def test_append_rejects_non_uuid_event_id(tmp_path: Path) -> None:
    """An event with a non-UUID event_id must fail schema validation."""
    log_path = tmp_path / "log.jsonl"
    event_path = tmp_path / "event.json"
    event = {
        "event_id": "NOT-A-UUID",
        "timestamp_utc": "2026-04-15T10:00:00Z",
        "tool_name": "rfp-analysis",
        "skill": "rfp-analysis",
        "section": None,
        "user": "default",
        "funder_ref": None,
        "application_id": "test-app",
        "input_summary_hash": "a" * 64,
        "output_summary_hash": "b" * 64,
        "policy_profile": "permissive",
        "action_type": "extract",
    }
    event_path.write_text(json.dumps(event))
    result = subprocess.run(
        [
            "uv", "run", "python",
            str(PLUGIN_ROOT / "skills/funder-policy-compliance/scripts/disclosure_log.py"),
            "append", str(log_path), str(event_path),
        ],
        capture_output=True, text=True, cwd=PLUGIN_ROOT,
    )
    assert result.returncode == 1, f"expected exit 1, got {result.returncode}. stderr: {result.stderr}"
    assert not log_path.exists() or log_path.read_text() == "", "log file must not be written on validation failure"
