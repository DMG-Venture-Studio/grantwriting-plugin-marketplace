"""test_hooks.py — tests for the grantwriter PreToolUse/PostToolUse hooks.

Run from the grantwriter/ directory:
    uv run pytest tests/test_hooks.py -v
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Path constants
# ---------------------------------------------------------------------------
GRANTWRITER_ROOT = Path(__file__).resolve().parents[1]
HOOKS_DIR = GRANTWRITER_ROOT / "hooks"
PII_GATE = HOOKS_DIR / "pii_gate.py"
DISCLOSURE_APPEND = HOOKS_DIR / "disclosure_append.py"
SCHEMA_PATH = GRANTWRITER_ROOT / "schemas" / "disclosure_log.schema.json"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures" / "hooks"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run_hook(script: Path, payload: dict, env: dict | None = None) -> subprocess.CompletedProcess:
    """Run *script* with *payload* piped to stdin.  Returns CompletedProcess."""
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        [sys.executable, str(script)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=merged_env,
    )


def _load_schema() -> dict | None:
    if not SCHEMA_PATH.exists():
        return None
    try:
        import jsonschema  # noqa: F401
        return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except (ImportError, json.JSONDecodeError, OSError):
        return None


def _validate_event(event: dict, schema: dict) -> list[str]:
    from jsonschema import Draft7Validator, FormatChecker
    validator = Draft7Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(event), key=lambda e: list(e.path))
    return [f"{list(e.path)}: {e.message}" for e in errors]


# ---------------------------------------------------------------------------
# 1. PII gate — blocks when beneficiary path has no paired log
# ---------------------------------------------------------------------------

def test_pii_gate_blocks_on_beneficiary_path_without_log(tmp_path: Path) -> None:
    """Exit 2 + BLOCK message when a beneficiary CSV has no deidentification log."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "beneficiary_intake.csv").write_text("id,name\n1,Alice\n")

    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": (
                f"uv run python skills/proposal-drafting/scripts/draft.py "
                f"{data_dir / 'beneficiary_intake.csv'} --section needs_statement"
            ),
            "cwd": str(tmp_path),
        },
    }

    result = _run_hook(PII_GATE, payload)
    assert result.returncode == 2, f"Expected exit 2, got {result.returncode}\nstdout={result.stdout}\nstderr={result.stderr}"
    assert "BLOCK" in result.stderr, f"Expected BLOCK in stderr: {result.stderr}"
    assert "deidentification_log.json" in result.stderr


# ---------------------------------------------------------------------------
# 2. PII gate — passes when paired log is recent
# ---------------------------------------------------------------------------

def test_pii_gate_passes_when_paired_log_recent(tmp_path: Path) -> None:
    """Exit 0 when the deidentification_log.json in the same dir is fresh."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    csv_path = data_dir / "beneficiary_intake.csv"
    csv_path.write_text("id,name\n1,Alice\n")

    # Create a fresh deidentification_log.json (mtime = now).
    log = data_dir / "deidentification_log.json"
    log.write_text(json.dumps({"deidentified": True, "rows": 1}))

    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": (
                f"uv run python skills/proposal-drafting/scripts/draft.py "
                f"{csv_path} --section needs_statement"
            ),
            "cwd": str(tmp_path),
        },
    }

    result = _run_hook(PII_GATE, payload)
    assert result.returncode == 0, (
        f"Expected exit 0, got {result.returncode}\nstdout={result.stdout}\nstderr={result.stderr}"
    )


# ---------------------------------------------------------------------------
# 3. PII gate — blocks when paired log is stale (>24h)
# ---------------------------------------------------------------------------

def test_pii_gate_blocks_when_paired_log_stale(tmp_path: Path) -> None:
    """Exit 2 when deidentification_log.json exists but mtime is 25 hours ago."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    csv_path = data_dir / "beneficiary_intake.csv"
    csv_path.write_text("id,name\n1,Alice\n")

    log = data_dir / "deidentification_log.json"
    log.write_text(json.dumps({"deidentified": True, "rows": 1}))

    # Set mtime to 25 hours ago.
    stale_time = time.time() - 25 * 3600
    os.utime(log, (stale_time, stale_time))

    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": (
                f"uv run python skills/proposal-drafting/scripts/draft.py "
                f"{csv_path} --section needs_statement"
            ),
            "cwd": str(tmp_path),
        },
    }

    result = _run_hook(PII_GATE, payload)
    assert result.returncode == 2, (
        f"Expected exit 2, got {result.returncode}\nstdout={result.stdout}\nstderr={result.stderr}"
    )
    assert "BLOCK" in result.stderr


# ---------------------------------------------------------------------------
# 4. PII gate — passes for non-beneficiary path
# ---------------------------------------------------------------------------

def test_pii_gate_passes_for_non_beneficiary_path(tmp_path: Path) -> None:
    """Exit 0 when the referenced file is not a beneficiary-pattern path."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "budget.xlsx").write_bytes(b"PK\x03\x04")  # minimal placeholder

    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": (
                f"uv run python skills/proposal-drafting/scripts/draft.py "
                f"{data_dir / 'budget.xlsx'} --section financials"
            ),
            "cwd": str(tmp_path),
        },
    }

    result = _run_hook(PII_GATE, payload)
    assert result.returncode == 0, (
        f"Expected exit 0, got {result.returncode}\nstdout={result.stdout}\nstderr={result.stderr}"
    )


# ---------------------------------------------------------------------------
# 5. PII gate — stale dir log + fresh per-file log → pass (C2 regression)
# ---------------------------------------------------------------------------

def test_pii_gate_passes_when_per_file_log_fresh_despite_stale_dir_log(
    tmp_path: Path,
) -> None:
    """Exit 0 when deidentification_log.json is stale but per-file log is fresh.

    Regression for C2: paired_deid_log_recent must continue checking all
    candidates instead of returning early on the first stale hit.
    """
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    csv_path = data_dir / "beneficiary_intake.csv"
    csv_path.write_text("id,name\n1,Alice\n")

    # Stale directory-level log.
    dir_log = data_dir / "deidentification_log.json"
    dir_log.write_text(json.dumps({"deidentified": True, "rows": 1}))
    stale_time = time.time() - 25 * 3600
    os.utime(dir_log, (stale_time, stale_time))

    # Fresh per-file log (legacy name).
    per_file_log = data_dir / "beneficiary_intake.deidentified_log.json"
    per_file_log.write_text(json.dumps({"deidentified": True, "rows": 1}))

    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": (
                f"uv run python skills/proposal-drafting/scripts/draft.py "
                f"{csv_path} --section needs_statement"
            ),
            "cwd": str(tmp_path),
        },
    }

    result = _run_hook(PII_GATE, payload)
    assert result.returncode == 0, (
        f"Expected exit 0 (fresh per-file log), got {result.returncode}\n"
        f"stderr={result.stderr}"
    )


# ---------------------------------------------------------------------------
# 6. PII gate — real runtime payload format smoke test (C1 regression)
# ---------------------------------------------------------------------------

def test_pii_gate_fires_on_real_runtime_payload_format(tmp_path: Path) -> None:
    """Verify the gate triggers when payload uses the runtime's tool_input wrapper."""
    csv = tmp_path / "data" / "beneficiary_intake.csv"
    csv.parent.mkdir(parents=True)
    csv.write_text("subject_id,name\n1,test\n")
    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": f"uv run python skills/proposal-drafting/scripts/self_score.py --draft {csv}"
        },
    }
    result = subprocess.run(
        [sys.executable, str(PII_GATE)],
        input=json.dumps(payload), capture_output=True, text=True,
    )
    assert result.returncode == 2, (
        f"expected BLOCK on beneficiary path; got exit {result.returncode}, stderr: {result.stderr}"
    )
    assert "deidentif" in result.stderr.lower()


# ---------------------------------------------------------------------------
# 7. Disclosure append — writes a valid event
# ---------------------------------------------------------------------------

def test_disclosure_append_writes_event(tmp_path: Path) -> None:
    """A disclosure event is appended to disclosure_log.jsonl and validates against schema."""
    app_dir = tmp_path / "my-grant-app"
    app_dir.mkdir()

    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": "uv run python skills/proposal-drafting/scripts/draft.py --section needs_statement",
            "cwd": str(tmp_path),
        },
        "context": {"section": "needs_statement"},
    }

    env = {"GRANTWRITER_APPLICATION_DIR": str(app_dir)}
    log_path = app_dir / "disclosure_log.jsonl"

    assert not log_path.exists()

    result = _run_hook(DISCLOSURE_APPEND, payload, env=env)
    assert result.returncode == 0, (
        f"Expected exit 0, got {result.returncode}\nstderr={result.stderr}"
    )

    assert log_path.exists(), "disclosure_log.jsonl was not created"
    lines = [l for l in log_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 1, f"Expected 1 line, got {len(lines)}"

    event = json.loads(lines[0])

    required_fields = [
        "event_id", "timestamp_utc", "tool_name", "skill", "section",
        "user", "funder_ref", "application_id", "input_summary_hash",
        "output_summary_hash", "policy_profile", "action_type",
    ]
    for field in required_fields:
        assert field in event, f"Missing field: {field}"

    schema = _load_schema()
    if schema is not None:
        errors = _validate_event(event, schema)
        assert not errors, f"Schema validation failed: {errors}"


# ---------------------------------------------------------------------------
# 8. Disclosure append — skips silently without active application dir
# ---------------------------------------------------------------------------

def test_disclosure_append_skips_silently_without_application_dir(tmp_path: Path) -> None:
    """Exit 0 without writing any file when no application dir can be resolved."""
    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": "uv run python skills/rfp-analysis/scripts/extract.py rfp.pdf",
            "cwd": str(tmp_path),
        },
    }

    env = {k: v for k, v in os.environ.items() if k != "GRANTWRITER_APPLICATION_DIR"}

    result = _run_hook(DISCLOSURE_APPEND, payload, env=env)
    assert result.returncode == 0

    assert not (tmp_path / "disclosure_log.jsonl").exists()


# ---------------------------------------------------------------------------
# 9. Disclosure append — action_type heuristic
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("tool_name,expected_action", [
    ("proposal-drafting", "draft"),
    ("peer-review-simulation", "review"),
    ("rfp-analysis", "extract"),
    ("funder-tone-adaptation", "tone_adapt"),
    ("compliance-reporting", "report"),
    ("consistency-check", "validate"),
])
def test_disclosure_append_action_type_heuristic(
    tmp_path: Path, tool_name: str, expected_action: str
) -> None:
    """Action type is derived correctly from tool_name."""
    app_dir = tmp_path / "app"
    app_dir.mkdir()

    payload = {
        "tool_name": "Bash",
        "tool_input": {
            "command": f"uv run python skills/{tool_name}/scripts/run.py",
            "cwd": str(tmp_path),
        },
    }

    env = {"GRANTWRITER_APPLICATION_DIR": str(app_dir)}
    result = _run_hook(DISCLOSURE_APPEND, payload, env=env)
    assert result.returncode == 0

    log_path = app_dir / "disclosure_log.jsonl"
    assert log_path.exists()
    lines = [l for l in log_path.read_text().splitlines() if l.strip()]
    assert len(lines) >= 1
    event = json.loads(lines[-1])
    assert event["action_type"] == expected_action, (
        f"tool_name={tool_name!r}: expected action_type={expected_action!r}, "
        f"got {event['action_type']!r}"
    )

    # Also confirm skill is derived from command, not tool_name="Bash"
    assert event["skill"] == tool_name, (
        f"expected skill={tool_name!r}, got {event['skill']!r}"
    )
