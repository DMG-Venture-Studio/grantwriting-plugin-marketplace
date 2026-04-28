"""test_outcome_framework.py — Tests for the outcome-framework-design skill.

Tests:
  1. test_validator_passes_well_formed_plan
  2. test_indicator_feasibility_check_flags_overreach_for_small_capacity
  3. test_indicator_feasibility_check_passes_for_large_capacity
  4. test_indicator_feasibility_check_distinguishes_capacity_bands
  5. test_measurement_plan_validates_against_schema
  6. test_measurement_plan_indicators_have_disaggregation_fields
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest
import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "outcome-framework-design"
SCRIPTS_DIR = SKILL_DIR / "scripts"
EXAMPLES_DIR = SKILL_DIR / "examples"
SCHEMA_PATH = PLUGIN_ROOT / "schemas" / "measurement_plan.schema.json"

FEASIBILITY_SCRIPT = SCRIPTS_DIR / "indicator_feasibility_check.py"
HOUSING_PLAN = EXAMPLES_DIR / "measurement-plan-housing.md"
WORKFORCE_PLAN = EXAMPLES_DIR / "measurement-plan-workforce.md"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run(script: Path, *args: str) -> subprocess.CompletedProcess:
    """Run a script via uv run python and capture output."""
    return subprocess.run(
        ["uv", "run", "python", str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(PLUGIN_ROOT),
    )


def _parse_frontmatter(md_path: Path) -> dict:
    """Extract and parse the YAML frontmatter from a Markdown file."""
    text = md_path.read_text(encoding="utf-8")
    assert text.startswith("---"), f"No YAML frontmatter found in {md_path}"
    end = text.find("\n---", 3)
    assert end != -1, f"YAML frontmatter not closed in {md_path}"
    yaml_block = text[3:end]
    return yaml.safe_load(yaml_block)


def _write_indicators_json(tmp_path: Path, indicators: list[dict]) -> Path:
    """Write an indicators JSON file in the tmp directory."""
    path = tmp_path / "indicators.json"
    path.write_text(json.dumps(indicators), encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Test 1: Schema validation passes for a well-formed plan
# ---------------------------------------------------------------------------

class TestValidatorPassesWellFormedPlan:
    def test_validator_passes_well_formed_plan(self) -> None:
        """A hand-crafted MeasurementPlan with all required fields validates exit 0.

        Constructs a minimal but complete plan object and validates it against
        schemas/measurement_plan.schema.json using jsonschema directly (same
        library used by the validator scripts).
        """
        assert SCHEMA_PATH.exists(), f"Schema not found: {SCHEMA_PATH}"

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

        plan = {
            "program_ref": "housing-navigation",
            "library_ref": "HUD_performance",
            "version": "0.1.0",
            "created_at": "2026-04-01T00:00:00Z",
            "capacity_level": "mid",
            "indicators": [
                {
                    "id": "exits-to-permanent-housing",
                    "name": "Exits to Permanent Housing",
                    "definition": "Percentage of participants exiting to permanent housing.",
                    "instrument": "program_participation_data",
                    "cadence": "quarterly",
                    "disaggregation_fields": ["race_ethnicity", "age_band", "gender", "zip3"],
                    "feasibility_rating": "feasible",
                    "library_ref_id": "HUD-CoC-PM-Exits-Permanent",
                    "tied_to_logic_model_outcome": "short-term-exits-to-permanent",
                }
            ],
            "data_collection_plan": {
                "responsible_role": "Data and Evaluation Coordinator",
                "start_date": "2026-07-01",
                "quality_assurance_steps": [
                    "Monthly data quality review by coordinator.",
                ],
            },
            "analysis_plan": {
                "analysis_cadence": "quarterly",
                "summary_format": "narrative_report",
                "disaggregation_priorities": ["race_ethnicity", "age_band"],
            },
        }

        # jsonschema.validate raises ValidationError on failure
        try:
            jsonschema.validate(instance=plan, schema=schema)
        except jsonschema.ValidationError as exc:
            pytest.fail(f"Well-formed plan failed schema validation: {exc.message}")


# ---------------------------------------------------------------------------
# Test 2: Feasibility check flags over_reach for small capacity
# ---------------------------------------------------------------------------

class TestFeasibilityFlagsOverreachForSmall:
    def test_indicator_feasibility_check_flags_overreach_for_small_capacity(
        self, tmp_path: Path
    ) -> None:
        """Given --capacity small and indicators including randomized_controlled_trial
        or longitudinal_5yr_followup, the script flags them as over_reach and exits 1.
        """
        indicators = [
            {
                "id": "rct-outcome",
                "name": "RCT Primary Outcome",
                "instrument": "randomized_controlled_trial",
            },
            {
                "id": "longitudinal-followup",
                "name": "5-Year Longitudinal Follow-up",
                "instrument": "longitudinal_5yr_followup",
            },
            {
                "id": "attendance",
                "name": "Program Attendance",
                "instrument": "attendance_log",
            },
        ]
        indicators_file = _write_indicators_json(tmp_path, indicators)

        result = _run(
            FEASIBILITY_SCRIPT,
            "--capacity", "small",
            "--indicators", str(indicators_file),
        )

        assert result.returncode == 1, (
            f"Expected exit 1 for over_reach indicators at small capacity, "
            f"got {result.returncode}.\nstdout: {result.stdout}\nstderr: {result.stderr}"
        )

        combined = result.stdout + result.stderr
        assert "over_reach" in combined.lower() or "OVER-REACH" in combined, (
            f"Expected 'over_reach' in output for small capacity with RCT/longitudinal.\n"
            f"Got:\n{combined}"
        )
        # Both over-reach indicators should be flagged
        assert "randomized_controlled_trial" in combined or "rct-outcome" in combined, (
            f"Expected RCT indicator mentioned in output. Got:\n{combined}"
        )
        assert "longitudinal_5yr_followup" in combined or "longitudinal-followup" in combined, (
            f"Expected longitudinal indicator mentioned in output. Got:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 3: Feasibility check passes for large capacity
# ---------------------------------------------------------------------------

class TestFeasibilityPassesForLarge:
    def test_indicator_feasibility_check_passes_for_large_capacity(
        self, tmp_path: Path
    ) -> None:
        """Given --capacity large and indicators including randomized_controlled_trial
        and longitudinal_5yr_followup, all are rated feasible or stretch and script exits 0.
        """
        indicators = [
            {
                "id": "rct-outcome",
                "name": "RCT Primary Outcome",
                "instrument": "randomized_controlled_trial",
            },
            {
                "id": "longitudinal-followup",
                "name": "5-Year Longitudinal Follow-up",
                "instrument": "longitudinal_5yr_followup",
            },
        ]
        indicators_file = _write_indicators_json(tmp_path, indicators)

        result = _run(
            FEASIBILITY_SCRIPT,
            "--capacity", "large",
            "--indicators", str(indicators_file),
            "--json",
        )

        assert result.returncode == 0, (
            f"Expected exit 0 for large capacity with RCT/longitudinal indicators, "
            f"got {result.returncode}.\nstdout: {result.stdout}\nstderr: {result.stderr}"
        )

        # Parse JSON output and verify ratings
        output = json.loads(result.stdout)
        assert output["verdict"] == "PASS", (
            f"Expected verdict PASS, got {output['verdict']!r}."
        )
        assert output["over_reach_count"] == 0, (
            f"Expected 0 over_reach, got {output['over_reach_count']}."
        )
        for r in output["results"]:
            assert r["feasibility_rating"] in ("feasible", "stretch"), (
                f"Expected feasible or stretch for large capacity; "
                f"got {r['feasibility_rating']!r} for {r['id']!r}"
            )


# ---------------------------------------------------------------------------
# Test 4: Feasibility check distinguishes capacity bands
# ---------------------------------------------------------------------------

class TestFeasibilityDistinguishesCapacityBands:
    """pre_post_survey requires mid; verify small=stretch, mid=feasible, large=feasible."""

    def _check_capacity(self, tmp_path: Path, capacity: str) -> dict:
        indicators = [
            {
                "id": "pre-post-survey",
                "name": "Pre/Post Survey Score Change",
                "instrument": "pre_post_survey",
            }
        ]
        indicators_file = tmp_path / f"indicators_{capacity}.json"
        indicators_file.write_text(json.dumps(indicators), encoding="utf-8")

        result = _run(
            FEASIBILITY_SCRIPT,
            "--capacity", capacity,
            "--indicators", str(indicators_file),
            "--json",
        )
        return json.loads(result.stdout), result.returncode

    def test_indicator_feasibility_check_distinguishes_capacity_bands(
        self, tmp_path: Path
    ) -> None:
        """pre_post_survey: small -> stretch (exit 0), mid -> feasible, large -> feasible."""
        # Small: pre_post_survey requires mid; org is one band below -> stretch, exit 0
        small_output, small_rc = self._check_capacity(tmp_path, "small")
        assert small_rc == 0, (
            f"Expected exit 0 for stretch (not over_reach) at small capacity; "
            f"got {small_rc}.\nOutput: {small_output}"
        )
        small_ratings = {r["id"]: r["feasibility_rating"] for r in small_output["results"]}
        assert small_ratings["pre-post-survey"] == "stretch", (
            f"Expected 'stretch' for pre_post_survey at small capacity; "
            f"got {small_ratings['pre-post-survey']!r}"
        )

        # Mid: pre_post_survey requires mid; org is at required tier -> feasible, exit 0
        mid_output, mid_rc = self._check_capacity(tmp_path, "mid")
        assert mid_rc == 0, (
            f"Expected exit 0 for feasible at mid capacity; got {mid_rc}.\n"
            f"Output: {mid_output}"
        )
        mid_ratings = {r["id"]: r["feasibility_rating"] for r in mid_output["results"]}
        assert mid_ratings["pre-post-survey"] == "feasible", (
            f"Expected 'feasible' for pre_post_survey at mid capacity; "
            f"got {mid_ratings['pre-post-survey']!r}"
        )

        # Large: pre_post_survey requires mid; org exceeds requirement -> feasible, exit 0
        large_output, large_rc = self._check_capacity(tmp_path, "large")
        assert large_rc == 0, (
            f"Expected exit 0 for feasible at large capacity; got {large_rc}.\n"
            f"Output: {large_output}"
        )
        large_ratings = {r["id"]: r["feasibility_rating"] for r in large_output["results"]}
        assert large_ratings["pre-post-survey"] == "feasible", (
            f"Expected 'feasible' for pre_post_survey at large capacity; "
            f"got {large_ratings['pre-post-survey']!r}"
        )


# ---------------------------------------------------------------------------
# Test 5: Example measurement plans validate against schema
# ---------------------------------------------------------------------------

class TestMeasurementPlanValidatesAgainstSchema:
    @pytest.mark.parametrize("plan_path", [HOUSING_PLAN, WORKFORCE_PLAN])
    def test_measurement_plan_validates_against_schema(
        self, plan_path: Path
    ) -> None:
        """Load YAML frontmatter from an example plan and validate against schema."""
        assert SCHEMA_PATH.exists(), f"Schema not found: {SCHEMA_PATH}"
        assert plan_path.exists(), f"Example plan not found: {plan_path}"

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        plan_data = _parse_frontmatter(plan_path)

        try:
            jsonschema.validate(instance=plan_data, schema=schema)
        except jsonschema.ValidationError as exc:
            pytest.fail(
                f"Example plan {plan_path.name} failed schema validation: {exc.message}\n"
                f"Failing path: {list(exc.absolute_path)}"
            )


# ---------------------------------------------------------------------------
# Test 6: All indicators in example plans have disaggregation fields
# ---------------------------------------------------------------------------

class TestMeasurementPlanIndicatorsHaveDisaggregationFields:
    """Every indicator must have at least one disaggregation field.

    Per equity-baseline norms in the references, all indicators must be
    disaggregated by race/ethnicity, age_band, gender, and geography (zip3)
    at minimum.
    """

    REQUIRED_DISAGG_FIELDS = {"race_ethnicity", "age_band", "gender", "zip3"}

    @pytest.mark.parametrize("plan_path", [HOUSING_PLAN, WORKFORCE_PLAN])
    def test_measurement_plan_indicators_have_disaggregation_fields(
        self, plan_path: Path
    ) -> None:
        """Every indicator in each example plan has the four required disaggregation fields."""
        assert plan_path.exists(), f"Example plan not found: {plan_path}"

        plan_data = _parse_frontmatter(plan_path)
        indicators = plan_data.get("indicators", [])
        assert indicators, f"No indicators found in {plan_path.name}"

        failures: list[str] = []
        for ind in indicators:
            ind_id = ind.get("id", "<unknown>")
            fields = set(ind.get("disaggregation_fields", []))
            missing = self.REQUIRED_DISAGG_FIELDS - fields
            if missing:
                failures.append(
                    f"Indicator {ind_id!r} is missing required disaggregation "
                    f"fields: {sorted(missing)}"
                )

        assert not failures, (
            f"Disaggregation field failures in {plan_path.name}:\n"
            + "\n".join(f"  - {f}" for f in failures)
        )
