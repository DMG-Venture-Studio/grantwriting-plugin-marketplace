"""test_logic_model.py — Tests for the logic-model-toc skill scripts.

Tests:
  1. test_validator_passes_on_well_formed_model
  2. test_validator_fails_on_model_missing_column
  3. test_validator_fails_on_dangling_cross_link
  4. test_validator_fails_on_outcome_subtype_missing
  5. test_assumption_extractor_flags_unnamed_assumptions
  6. test_assumption_extractor_passes_on_fully_assumed_model
  7. test_assumption_extractor_strength_distribution
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "logic-model-toc"
SCRIPTS_DIR = SKILL_DIR / "scripts"
EXAMPLES_DIR = SKILL_DIR / "examples"

VALIDATOR = SCRIPTS_DIR / "logic_model_validator.py"
EXTRACTOR = SCRIPTS_DIR / "assumption_extractor.py"

# Housing example acts as the canonical well-formed fixture
HOUSING_EXAMPLE = EXAMPLES_DIR / "logic-model-housing.md"


def _run(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    """Run a script via uv run python."""
    return subprocess.run(
        ["uv", "run", "python", str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd or PLUGIN_ROOT),
    )


def _load_frontmatter(path: Path) -> dict:
    """Parse YAML frontmatter from a markdown file (between --- delimiters)."""
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---"), f"File does not start with YAML frontmatter: {path}"
    end = text.find("\n---", 3)
    assert end != -1, f"Cannot find closing --- in {path}"
    return yaml.safe_load(text[3:end])


def _write_model(tmp_path: Path, model: dict, filename: str = "model.yaml") -> Path:
    """Write a dict as YAML to tmp_path and return the path."""
    p = tmp_path / filename
    p.write_text(yaml.dump(model, allow_unicode=True, default_flow_style=False))
    return p


def _minimal_assumption() -> dict:
    return {
        "id": "test-assumption",
        "text": "This assumption is required for the causal link to hold.",
        "evidence_ref": None,
        "strength": "plausible",
    }


def _minimal_item(item_id: str) -> dict:
    return {"id": item_id, "text": f"Item {item_id}.", "assumptions": [_minimal_assumption()]}


def _well_formed_model() -> dict:
    """Return a minimal but schema-valid five-column logic model."""
    return {
        "program_ref": "test-program",
        "framework": "kellogg",
        "version": "0.1.0",
        "created_at": "2026-04-24T00:00:00Z",
        "inputs": [_minimal_item("staff-capacity")],
        "activities": [_minimal_item("weekly-sessions")],
        "outputs": [
            {
                "id": "sessions-delivered",
                "text": "Weekly sessions delivered to participants.",
                "assumptions": [_minimal_assumption()],
                "produced_by_activities": ["weekly-sessions"],
            }
        ],
        "outcomes": {
            "short_term": [_minimal_item("knowledge-gain")],
            "medium_term": [_minimal_item("behavior-change")],
            "long_term": [_minimal_item("condition-change")],
        },
        "impact": [_minimal_item("community-improvement")],
        "theory_of_change_narrative": (
            "The program provides weekly sessions that produce skill development "
            "which leads to improved participant outcomes."
        ),
        "external_factors": ["Local economic conditions"],
    }


# ---------------------------------------------------------------------------
# Test 1: Validator passes on a well-formed model
# ---------------------------------------------------------------------------

class TestValidatorPassesWellFormed:
    def test_validator_passes_on_well_formed_model(self, tmp_path: Path) -> None:
        """Given a logic model with all 5 columns populated, validator exits 0."""
        model_path = _write_model(tmp_path, _well_formed_model())
        result = _run(VALIDATOR, str(model_path))
        assert result.returncode == 0, (
            f"validator exited {result.returncode} on a well-formed model.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "OK:" in result.stdout, (
            f"Expected 'OK:' in stdout, got: {result.stdout!r}"
        )


# ---------------------------------------------------------------------------
# Test 2: Validator fails when a required column is missing
# ---------------------------------------------------------------------------

class TestValidatorFailsMissingColumn:
    def test_validator_fails_on_model_missing_column(self, tmp_path: Path) -> None:
        """Dropping 'outputs' from a logic model causes validator to exit 1 with finding mentioning 'outputs'."""
        model = _well_formed_model()
        del model["outputs"]  # remove required column
        model_path = _write_model(tmp_path, model)

        result = _run(VALIDATOR, str(model_path))
        assert result.returncode == 1, (
            f"Expected exit 1 when 'outputs' is missing, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "outputs" in combined.lower(), (
            f"Expected 'outputs' mentioned in output. Got:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 3: Validator fails on dangling cross-link
# ---------------------------------------------------------------------------

class TestValidatorFailsDanglingCrossLink:
    def test_validator_fails_on_dangling_cross_link(self, tmp_path: Path) -> None:
        """outputs[].produced_by_activities references a non-existent activity id; validator exits 1."""
        model = _well_formed_model()
        # Point to an activity that does not exist
        model["outputs"][0]["produced_by_activities"] = ["nonexistent-activity-id"]
        model_path = _write_model(tmp_path, model)

        result = _run(VALIDATOR, str(model_path))
        assert result.returncode == 1, (
            f"Expected exit 1 on dangling cross-link, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "nonexistent-activity-id" in combined or "not found" in combined.lower(), (
            f"Expected finding about dangling activity id. Got:\n{combined}"
        )

    def test_validator_fails_on_dangling_driven_by_outputs(self, tmp_path: Path) -> None:
        """An outcome with driven_by_outputs pointing at a nonexistent output id must FAIL validation."""
        # Build a minimal logic model with a dangling driven_by_outputs reference
        model = {
            "program_ref": "test-program",
            "framework": "kellogg",
            "version": "0.1.0",
            "created_at": "2026-04-15T00:00:00Z",
            "inputs": [{"id": "i1", "text": "input", "assumptions": []}],
            "activities": [{"id": "a1", "text": "activity", "assumptions": []}],
            "outputs": [{"id": "o1", "text": "output", "assumptions": [], "produced_by_activities": ["a1"]}],
            "outcomes": {
                "short_term": [{
                    "id": "s1", "text": "short term outcome", "assumptions": [],
                    "driven_by_outputs": ["nonexistent-output-id"]
                }],
                "medium_term": [{"id": "m1", "text": "medium", "assumptions": []}],
                "long_term": [{"id": "l1", "text": "long", "assumptions": []}],
            },
            "impact": [{"id": "imp1", "text": "impact", "assumptions": []}],
            "theory_of_change_narrative": "Inputs lead to activities lead to outputs lead to outcomes lead to impact.",
            "external_factors": [],
        }
        model_path = tmp_path / "bad.json"
        model_path.write_text(json.dumps(model))
        result = subprocess.run(
            ["uv", "run", "python", str(SCRIPTS_DIR / "logic_model_validator.py"), str(model_path)],
            capture_output=True, text=True, cwd=PLUGIN_ROOT,
        )
        assert result.returncode == 1, result.stdout
        assert "nonexistent-output-id" in result.stdout or "driven_by_outputs" in result.stdout


# ---------------------------------------------------------------------------
# Test 4: Validator fails when an outcome subtype is missing
# ---------------------------------------------------------------------------

class TestValidatorFailsOutcomeSubtypeMissing:
    def test_validator_fails_on_outcome_subtype_missing(self, tmp_path: Path) -> None:
        """outcomes with only 'short_term' (missing medium_term and long_term) causes validator to exit 1."""
        model = _well_formed_model()
        model["outcomes"] = {
            "short_term": [_minimal_item("knowledge-gain")],
            # medium_term and long_term deliberately omitted
        }
        model_path = _write_model(tmp_path, model)

        result = _run(VALIDATOR, str(model_path))
        assert result.returncode == 1, (
            f"Expected exit 1 when outcome subtypes are missing, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "medium_term" in combined or "long_term" in combined, (
            f"Expected mention of missing outcome subtype. Got:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 5: assumption_extractor flags items with empty assumptions
# ---------------------------------------------------------------------------

class TestAssumptionExtractorFlagsUnnamed:
    def test_assumption_extractor_flags_unnamed_assumptions(self, tmp_path: Path) -> None:
        """An outcome item with assumptions=[] causes extractor to exit 1."""
        model = _well_formed_model()
        # Replace one outcome item with an empty assumptions array
        model["outcomes"]["short_term"] = [
            {
                "id": "empty-assumption-item",
                "text": "This outcome has no named assumptions.",
                "assumptions": [],  # empty — must be flagged
            }
        ]
        model_path = _write_model(tmp_path, model)

        result = _run(EXTRACTOR, str(model_path))
        assert result.returncode == 1, (
            f"Expected exit 1 when an item has empty assumptions, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "UNNAMED_ASSUMPTION" in result.stdout or "empty-assumption-item" in result.stdout, (
            f"Expected UNNAMED_ASSUMPTION flag in stdout. Got:\n{result.stdout}"
        )


# ---------------------------------------------------------------------------
# Test 6: assumption_extractor passes when every item has at least one assumption
# ---------------------------------------------------------------------------

class TestAssumptionExtractorPassesFullyAssumed:
    def test_assumption_extractor_passes_on_fully_assumed_model(self, tmp_path: Path) -> None:
        """A model where every column item has at least one assumption causes extractor to exit 0."""
        model_path = _write_model(tmp_path, _well_formed_model())
        result = _run(EXTRACTOR, str(model_path))
        assert result.returncode == 0, (
            f"Expected exit 0 when all items have assumptions, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "Items with no assumptions: 0" in result.stdout, (
            f"Expected 'Items with no assumptions: 0' in stdout. Got:\n{result.stdout}"
        )


# ---------------------------------------------------------------------------
# Test 7: assumption_extractor --json shows strength distribution
# ---------------------------------------------------------------------------

class TestAssumptionExtractorStrengthDistribution:
    def test_assumption_extractor_strength_distribution(self, tmp_path: Path) -> None:
        """--json output includes strength_distribution with counts for all three values."""
        # Build a model with known distribution: 2 well-supported, 1 plausible, 1 unverified
        def _assump(assum_id: str, strength: str) -> dict:
            return {
                "id": assum_id,
                "text": f"Assumption {assum_id}.",
                "evidence_ref": None,
                "strength": strength,
            }

        model = _well_formed_model()
        # Override assumptions to get known distribution
        model["inputs"][0]["assumptions"] = [_assump("ws-1", "well-supported")]
        model["activities"][0]["assumptions"] = [_assump("ws-2", "well-supported")]
        model["outputs"][0]["assumptions"] = [_assump("pl-1", "plausible")]
        model["outcomes"]["short_term"][0]["assumptions"] = [_assump("uv-1", "unverified")]
        # Leave medium_term, long_term, impact with default plausible assumptions

        model_path = _write_model(tmp_path, model)
        result = _run(EXTRACTOR, str(model_path), "--json")
        assert result.returncode in (0, 1), f"Unexpected exit code: {result.returncode}"

        try:
            report = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Expected valid JSON from --json output. Got:\n{result.stdout!r}")

        dist = report.get("strength_distribution", {})
        assert "well-supported" in dist, f"Missing 'well-supported' key in distribution: {dist}"
        assert "plausible" in dist, f"Missing 'plausible' key in distribution: {dist}"
        assert "unverified" in dist, f"Missing 'unverified' key in distribution: {dist}"

        # Verify counts are integers
        for key, val in dist.items():
            assert isinstance(val, int), f"distribution[{key!r}] must be int, got {type(val)}: {val}"

        # Verify we see at least the minimum counts we planted
        assert dist["well-supported"] >= 2, (
            f"Expected at least 2 well-supported assumptions, got {dist['well-supported']}"
        )
        assert dist["unverified"] >= 1, (
            f"Expected at least 1 unverified assumption, got {dist['unverified']}"
        )

        # Total assumptions should be reported
        assert "total_assumptions" in report, f"Missing 'total_assumptions' in report: {report}"
        assert isinstance(report["total_assumptions"], int), (
            f"'total_assumptions' must be int, got {type(report['total_assumptions'])}"
        )
