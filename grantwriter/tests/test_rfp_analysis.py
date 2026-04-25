"""test_rfp_analysis.py — Tests for the rfp-analysis skill.

Tests:
    1. test_rfp_extractor_emits_valid_schema_on_sample_hrsa
    2. test_extracted_requirements_have_page_refs
    3. test_requirements_map_validate_fails_on_map_missing_deadline
    4. test_requirements_map_validate_passes_on_valid_map
    5. test_sam_gov_checker_offline_mode
    6. test_sam_gov_checker_recorded_fixture
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft7Validator

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "rfp-analysis"
SCRIPTS_DIR = SKILL_DIR / "scripts"
EXAMPLES_DIR = SKILL_DIR / "examples"
SCHEMAS_DIR = PLUGIN_ROOT / "schemas"
FIXTURES_SAM_GOV = PLUGIN_ROOT / "tests" / "fixtures" / "sam_gov"

HRSA_PDF = EXAMPLES_DIR / "sample-hrsa-nofo.pdf"
SCHEMA_PATH = SCHEMAS_DIR / "requirements_map.schema.json"

RFP_EXTRACTOR = SCRIPTS_DIR / "rfp_extractor.py"
VALIDATOR = SCRIPTS_DIR / "requirements_map_validate.py"
SAM_CHECKER = SCRIPTS_DIR / "sam_gov_checker.py"


def _run(script: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    import os
    run_env = os.environ.copy()
    if env:
        run_env.update(env)
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
        env=run_env,
    )


@pytest.fixture(scope="session")
def schema() -> dict:
    with SCHEMA_PATH.open() as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# 1. test_rfp_extractor_emits_valid_schema_on_sample_hrsa
# ---------------------------------------------------------------------------

class TestRfpExtractor:
    def test_rfp_extractor_emits_valid_schema_on_sample_hrsa(self, tmp_path, schema):
        """rfp_extractor.py on sample-hrsa-nofo.pdf produces schema-valid JSON."""
        out_json = tmp_path / "hrsa_map.json"
        result = _run(RFP_EXTRACTOR, str(HRSA_PDF), str(out_json))
        assert result.returncode == 0, (
            f"extractor exited {result.returncode}:\n{result.stderr}"
        )
        assert out_json.exists(), "output JSON was not created"
        with out_json.open() as fh:
            data = json.load(fh)
        validator = Draft7Validator(schema)
        errors = list(validator.iter_errors(data))
        assert errors == [], (
            "RequirementsMap JSON is invalid:\n"
            + "\n".join(f"  {e.absolute_path}: {e.message}" for e in errors)
        )

    # ---------------------------------------------------------------------------
    # 2. test_extracted_requirements_have_page_refs
    # ---------------------------------------------------------------------------

    def test_extracted_requirements_have_page_refs(self, tmp_path):
        """Every section and evaluation_criteria entry must have a non-empty page_ref."""
        out_json = tmp_path / "hrsa_refs.json"
        result = _run(RFP_EXTRACTOR, str(HRSA_PDF), str(out_json))
        assert result.returncode == 0, f"extractor failed: {result.stderr}"
        with out_json.open() as fh:
            data = json.load(fh)

        for i, sec in enumerate(data.get("sections", [])):
            assert sec.get("page_ref", "").strip(), (
                f"sections[{i}] ('{sec.get('name')}') missing page_ref"
            )
        for i, crit in enumerate(data.get("evaluation_criteria", [])):
            assert crit.get("page_ref", "").strip(), (
                f"evaluation_criteria[{i}] ('{crit.get('name')}') missing page_ref"
            )


# ---------------------------------------------------------------------------
# 3. test_requirements_map_validate_fails_on_map_missing_deadline
# ---------------------------------------------------------------------------

class TestRequirementsMapValidate:
    def _make_valid_map(self) -> dict:
        return {
            "rfp_title": "Test RFP",
            "funder": "Test Funder",
            "funder_type": "foundation",
            "deadline": "2026-06-15",
            "eligibility": {
                "eligible": True,
                "criteria": ["Nonprofit status required"],
                "verdict_rationale": "Org meets all criteria",
                "page_ref": "p. 3",
            },
            "sections": [
                {
                    "name": "Project Narrative",
                    "word_limit": 2000,
                    "page_limit": None,
                    "required": True,
                    "page_ref": "p. 5",
                }
            ],
            "evaluation_criteria": [
                {
                    "name": "Impact",
                    "weight": "1-5 scale",
                    "page_ref": "p. 7",
                }
            ],
            "compliance_flags": {
                "sam_gov_required": False,
                "uei_required": False,
                "plain_writing_act": False,
                "section_508": False,
                "cfr_200": False,
                "single_audit": False,
                "lobbying_restrictions": False,
            },
            "attachments": ["Attachment 1: Budget"],
            "timeline": [
                {"event": "Application Deadline", "date": "2026-06-15"}
            ],
            "risk_flags": [],
            "extraction_meta": {
                "extracted_at": "2026-04-01T12:00:00Z",
                "extractor_version": "0.1.0",
                "source_pdf_sha256": "a" * 64,
            },
        }

    def test_requirements_map_validate_fails_on_map_missing_deadline(self, tmp_path):
        """Validator exits 1 when required 'deadline' field is missing."""
        bad_map = self._make_valid_map()
        del bad_map["deadline"]
        bad_path = tmp_path / "bad_map.json"
        bad_path.write_text(json.dumps(bad_map))
        result = _run(VALIDATOR, str(bad_path))
        assert result.returncode == 1, (
            f"Expected exit 1 for missing deadline, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "FAIL" in result.stdout

    def test_requirements_map_validate_passes_on_valid_map(self, tmp_path):
        """Validator exits 0 for a known-good RequirementsMap JSON."""
        good_map = self._make_valid_map()
        good_path = tmp_path / "good_map.json"
        good_path.write_text(json.dumps(good_map))
        result = _run(VALIDATOR, str(good_path))
        assert result.returncode == 0, (
            f"Expected exit 0 for valid map, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "OK" in result.stdout


# ---------------------------------------------------------------------------
# 5. test_sam_gov_checker_offline_mode
# ---------------------------------------------------------------------------

class TestSamGovChecker:
    def test_sam_gov_checker_offline_mode(self):
        """Without SAM_GOV_API_KEY, checker returns stub JSON and exits 0."""
        result = _run(
            SAM_CHECKER,
            "--ein", "12-3456789",
            env={"SAM_GOV_API_KEY": "", "SAM_GOV_FIXTURE_DIR": ""},
        )
        assert result.returncode == 0, (
            f"Expected exit 0 in offline mode, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )
        data = json.loads(result.stdout)
        assert data.get("uei_present") is None
        assert data.get("excluded") is None
        assert "note" in data
        assert "SAM_GOV_API_KEY" in data["note"]

    # ---------------------------------------------------------------------------
    # 6. test_sam_gov_checker_recorded_fixture
    # ---------------------------------------------------------------------------

    def test_sam_gov_checker_recorded_fixture(self):
        """With SAM_GOV_FIXTURE_DIR set, checker reads and returns recorded JSON."""
        result = _run(
            SAM_CHECKER,
            "--ein", "12-3456789",
            env={"SAM_GOV_FIXTURE_DIR": str(FIXTURES_SAM_GOV), "SAM_GOV_API_KEY": ""},
        )
        assert result.returncode == 0, (
            f"Expected exit 0 with fixture, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )
        data = json.loads(result.stdout)
        assert data["uei_present"] is True
        assert data["uei"] == "ABC123XYZ456"
        assert data["excluded"] is False
        assert "FICTIONAL" in data["name"]

    # ---------------------------------------------------------------------------
    # 7. test_sam_gov_checker_rejects_path_traversal_ein  (I3)
    # ---------------------------------------------------------------------------

    def test_sam_gov_checker_rejects_path_traversal_ein(self):
        """sam_gov_checker must reject EIN strings that contain path traversal."""
        result = _run(
            SAM_CHECKER,
            "--ein", "../../etc/passwd",
            env={"SAM_GOV_FIXTURE_DIR": str(FIXTURES_SAM_GOV), "SAM_GOV_API_KEY": ""},
        )
        assert result.returncode != 0, (
            f"Expected non-zero exit for malicious EIN, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )


# ---------------------------------------------------------------------------
# 8. test_rfp_extractor_handles_foundation_sample  (I5)
# ---------------------------------------------------------------------------

class TestFoundationSample:
    def test_rfp_extractor_handles_foundation_sample(self, tmp_path):
        """Foundation sample produces valid schema, expected risk flags, and graceful degradation."""
        foundation_pdf = EXAMPLES_DIR / "sample-foundation-rfp.pdf"
        out = tmp_path / "foundation.json"
        result = subprocess.run(
            [
                "uv", "run", "python",
                str(PLUGIN_ROOT / "skills/rfp-analysis/scripts/rfp_extractor.py"),
                str(foundation_pdf),
                str(out),
            ],
            capture_output=True, text=True, cwd=PLUGIN_ROOT,
        )
        assert result.returncode == 0, result.stderr
        data = json.loads(out.read_text())

        # Schema valid
        schema_path = PLUGIN_ROOT / "schemas/requirements_map.schema.json"
        schema = json.loads(schema_path.read_text())
        errors = list(Draft7Validator(schema).iter_errors(data))
        assert errors == [], (
            "Foundation RequirementsMap JSON is invalid:\n"
            + "\n".join(f"  {e.absolute_path}: {e.message}" for e in errors)
        )

        # Funder type
        assert data["funder_type"] == "foundation"

        # Risk flags include sections gap
        risk_flags = data.get("risk_flags", [])
        assert any("sections" in r.lower() for r in risk_flags), (
            f"expected sections risk flag, got {risk_flags}"
        )

        # Risk flags include eligibility gap
        assert any("eligibility" in r.lower() for r in risk_flags), (
            f"expected eligibility risk flag, got {risk_flags}"
        )

        # Eligibility provisionally false
        assert data["eligibility"]["eligible"] is False, (
            f"expected eligible=false for foundation sample, got {data['eligibility']['eligible']}"
        )
