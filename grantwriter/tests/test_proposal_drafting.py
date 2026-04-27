"""test_proposal_drafting.py — Tests for the proposal-drafting skill scripts.

Tests:
  1. test_self_score_emits_per_criterion_scores
  2. test_self_score_includes_quoted_evidence
  3. test_reading_level_check_flags_above_target
  4. test_reading_level_check_outputs_meets_target_field
  5. test_claim_extractor_pulls_numeric_claims
  6. test_claim_extractor_categorizes_priority
  7. test_deficit_framing_flag_detection
  8. test_self_score_handles_hyphenated_keywords  (C1 regression)
  9. test_reading_level_check_fails_on_empty_draft  (I1 regression)
  10. test_deficit_framing_no_double_count_overlapping_phrases  (I2 regression)
  11. test_claim_extractor_next_line_okb_annotation  (I3 regression)
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "proposal-drafting"
SCRIPTS_DIR = SKILL_DIR / "scripts"

SELF_SCORE = SCRIPTS_DIR / "self_score.py"
READING_LEVEL = SCRIPTS_DIR / "reading_level_check.py"
CLAIM_EXTRACTOR = SCRIPTS_DIR / "claim_extractor.py"

FIXTURES_DIR = PLUGIN_ROOT / "tests" / "fixtures" / "proposal_drafting"
RUBRIC_JSON = FIXTURES_DIR / "rubric.json"
SAMPLE_DRAFT = FIXTURES_DIR / "sample_draft.md"


def _run(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    """Run a script via uv run python, mirroring the pattern in test_funder_policy.py."""
    return subprocess.run(
        ["uv", "run", "python", str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd or PLUGIN_ROOT),
    )


# ---------------------------------------------------------------------------
# Test 1: self_score emits per-criterion scores
# ---------------------------------------------------------------------------

class TestSelfScore:
    def test_self_score_emits_per_criterion_scores(self, tmp_path: Path) -> None:
        """self_score.py produces 4 entries matching the 4-criterion rubric."""
        out = tmp_path / "score.json"
        result = _run(
            SELF_SCORE,
            "--rubric", str(RUBRIC_JSON),
            "--draft", str(SAMPLE_DRAFT),
            "--out", str(out),
        )
        assert result.returncode == 0, (
            f"self_score.py exited {result.returncode}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert out.exists(), "Output JSON was not created."

        data = json.loads(out.read_text())
        scores = data.get("rubric_self_score", [])
        assert len(scores) == 4, f"Expected 4 criterion scores, got {len(scores)}"

        rubric = json.loads(RUBRIC_JSON.read_text())
        for entry, criterion in zip(scores, rubric["criteria"]):
            assert "criterion" in entry, "Entry missing 'criterion'"
            assert "score" in entry, "Entry missing 'score'"
            assert "max" in entry, "Entry missing 'max'"
            assert "rationale" in entry, "Entry missing 'rationale'"
            assert "quoted_evidence" in entry, "Entry missing 'quoted_evidence'"
            assert entry["criterion"] == criterion["name"], (
                f"Criterion name mismatch: {entry['criterion']} != {criterion['name']}"
            )
            assert isinstance(entry["score"], (int, float)), (
                f"score must be numeric, got {type(entry['score'])}"
            )
            assert 0 <= entry["score"] <= entry["max"], (
                f"score {entry['score']} out of range [0, {entry['max']}]"
            )

    # ---------------------------------------------------------------------------
    # Test 2: self_score includes quoted_evidence from draft
    # ---------------------------------------------------------------------------

    def test_self_score_includes_quoted_evidence(self, tmp_path: Path) -> None:
        """Every score entry with a non-empty quoted_evidence appears verbatim in the draft."""
        out = tmp_path / "score2.json"
        result = _run(
            SELF_SCORE,
            "--rubric", str(RUBRIC_JSON),
            "--draft", str(SAMPLE_DRAFT),
            "--out", str(out),
        )
        assert result.returncode == 0, f"self_score.py failed: {result.stderr}"

        draft_text = SAMPLE_DRAFT.read_text()
        data = json.loads(out.read_text())
        scores = data.get("rubric_self_score", [])

        has_any_evidence = False
        for entry in scores:
            qe = entry.get("quoted_evidence", "")
            if qe:
                has_any_evidence = True
                # The quoted evidence must appear verbatim in the draft
                assert qe in draft_text, (
                    f"quoted_evidence not found in draft:\n  evidence: {qe!r}"
                )

        assert has_any_evidence, (
            "Expected at least one entry to have non-empty quoted_evidence."
        )


# ---------------------------------------------------------------------------
# Test 3: reading_level_check flags over target
# ---------------------------------------------------------------------------

class TestReadingLevelCheck:
    # A deliberately complex draft with long sentences and polysyllabic words
    _COMPLEX_DRAFT = (
        "The multidimensional socioeconomic stratification experienced by disadvantaged "
        "populations necessitates comprehensive, interdisciplinary programmatic interventions "
        "that simultaneously address systemic institutional barriers, pervasive environmental "
        "determinants, and individual-level psychosocial deficiencies in order to achieve "
        "sustainable, measurable transformational outcomes. "
        "Furthermore, organizational sustainability frameworks predicated upon diversified "
        "revenue streams and institutionalized cross-sector partnership architectures "
        "demonstrate significantly enhanced longitudinal programmatic resilience when "
        "evaluated against single-revenue-stream organizational models characterized by "
        "insufficient capitalization and inadequate philanthropic infrastructure."
    )

    def test_reading_level_check_flags_above_target(self, tmp_path: Path) -> None:
        """Complex draft exits 1 (over target) with --target-grade 14."""
        draft_file = tmp_path / "complex_draft.md"
        draft_file.write_text(self._COMPLEX_DRAFT)

        result = _run(READING_LEVEL, "--draft", str(draft_file), "--target-grade", "14")
        # Should FAIL (exit 1) because FK grade > 14
        assert result.returncode == 1, (
            f"Expected exit 1 for complex draft at target 14, got {result.returncode}.\n"
            f"stdout: {result.stdout}"
        )
        # Must print the FK grade somewhere in stdout
        assert "FK Grade:" in result.stdout or "flesch_kincaid_grade" in result.stdout, (
            f"Expected FK grade in output: {result.stdout!r}"
        )

    def test_reading_level_check_passes_with_high_target(self, tmp_path: Path) -> None:
        """Complex draft exits 0 with --target-grade 99 (any grade passes)."""
        draft_file = tmp_path / "complex_draft.md"
        draft_file.write_text(self._COMPLEX_DRAFT)

        result = _run(READING_LEVEL, "--draft", str(draft_file), "--target-grade", "99")
        assert result.returncode == 0, (
            f"Expected exit 0 with target-grade 99, got {result.returncode}.\n"
            f"stdout: {result.stdout}"
        )

    # ---------------------------------------------------------------------------
    # Test 4: --json includes meets_target bool
    # ---------------------------------------------------------------------------

    def test_reading_level_check_outputs_meets_target_field(self, tmp_path: Path) -> None:
        """--json output contains 'meets_target' boolean field."""
        draft_file = tmp_path / "simple_draft.md"
        draft_file.write_text(
            "We served 1,200 families in 2024. "
            "Our program works well. "
            "We help youth in our community."
        )

        result = _run(READING_LEVEL, "--draft", str(draft_file), "--target-grade", "14", "--json")
        assert result.returncode in (0, 1), f"Unexpected exit code: {result.returncode}"

        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            pytest.fail(f"Expected valid JSON output, got: {result.stdout!r}")

        assert "meets_target" in data, f"'meets_target' missing from JSON output: {data}"
        assert isinstance(data["meets_target"], bool), (
            f"'meets_target' must be bool, got {type(data['meets_target'])}"
        )
        assert "flesch_kincaid_grade" in data, "'flesch_kincaid_grade' missing"
        assert "target_max" in data, "'target_max' missing"


# ---------------------------------------------------------------------------
# Test 5: claim_extractor pulls numeric claims
# ---------------------------------------------------------------------------

class TestClaimExtractor:
    def test_claim_extractor_pulls_numeric_claims(self, tmp_path: Path) -> None:
        """claim_extractor.py extracts at least 1 numeric claim from sample draft."""
        out = tmp_path / "claims.json"
        result = _run(
            CLAIM_EXTRACTOR,
            "--draft", str(SAMPLE_DRAFT),
            "--out", str(out),
        )
        assert result.returncode == 0, (
            f"claim_extractor.py failed: {result.stderr}"
        )
        assert out.exists(), "Output JSON was not created."

        claims = json.loads(out.read_text())
        assert isinstance(claims, list), "Expected JSON array output."
        assert len(claims) >= 1, "Expected at least 1 claim extracted."

        # Every entry has required fields
        for i, claim in enumerate(claims):
            for field in ("claim", "claim_type", "candidate_source", "priority"):
                assert field in claim, f"claims[{i}] missing field '{field}'"
            assert claim["claim_type"] in (
                "numeric", "factual", "temporal", "attribution"
            ), f"claims[{i}] has invalid claim_type: {claim['claim_type']}"
            assert claim["priority"] in (
                "must_verify", "should_verify", "nice_to_verify"
            ), f"claims[{i}] has invalid priority: {claim['priority']}"

        # Must have at least 1 numeric claim
        numeric_claims = [c for c in claims if c["claim_type"] == "numeric"]
        assert len(numeric_claims) >= 1, (
            f"Expected at least 1 numeric claim; got types: "
            f"{[c['claim_type'] for c in claims]}"
        )

    # ---------------------------------------------------------------------------
    # Test 6: claim_extractor categorizes priority correctly
    # ---------------------------------------------------------------------------

    def test_claim_extractor_categorizes_priority(self, tmp_path: Path) -> None:
        """OKB-cited claims are should_verify; bare numerics are must_verify; vague claims are nice_to_verify."""
        draft = tmp_path / "priority_draft.md"
        draft.write_text(
            # Bare numeric — must_verify
            "We served 1,200 families in 2024.\n"
            # OKB-cited numeric — should_verify
            "We have supported 340 youth in our program. [OKB-CITED: program-id-youth-mentoring]\n"
            # Vague quantitative — nice_to_verify
            "Our organization brings decades of experience in community development.\n"
        )
        out = tmp_path / "priority_claims.json"
        result = _run(
            CLAIM_EXTRACTOR,
            "--draft", str(draft),
            "--out", str(out),
        )
        assert result.returncode == 0, f"claim_extractor.py failed: {result.stderr}"

        claims = json.loads(out.read_text())

        # Find bare numeric claim
        bare = [c for c in claims if "1,200" in c["claim"] and c["candidate_source"] is None]
        assert bare, f"Expected a must_verify claim for '1,200 families'. All claims: {claims}"
        assert bare[0]["priority"] == "must_verify", (
            f"Bare numeric claim should be must_verify, got {bare[0]['priority']}"
        )

        # Find OKB-cited numeric claim
        cited = [c for c in claims if c["candidate_source"] == "program-id-youth-mentoring"]
        assert cited, (
            f"Expected a claim with candidate_source='program-id-youth-mentoring'. "
            f"All claims: {claims}"
        )
        assert cited[0]["priority"] == "should_verify", (
            f"OKB-cited claim should be should_verify, got {cited[0]['priority']}"
        )

        # Find vague claim
        vague = [c for c in claims if c["priority"] == "nice_to_verify"]
        assert vague, (
            f"Expected at least one nice_to_verify claim for 'decades of experience'. "
            f"All claims: {claims}"
        )

    # ---------------------------------------------------------------------------
    # Test 7: deficit framing flag detection via self_score.py
    # ---------------------------------------------------------------------------

    def test_deficit_framing_flag_detection(self, tmp_path: Path) -> None:
        """self_score.py detects 'at-risk youth' and emits deficit_framing_flags."""
        draft = tmp_path / "framing_draft.md"
        # Include "at-risk youth" which is in the substitution table
        draft.write_text(
            "Our program serves at-risk youth in Port Crestwood. "
            "We address the need for mentoring among youth in our community. "
            "Our approach builds on evidence-based activities and methodology."
        )
        out = tmp_path / "framing_score.json"
        result = _run(
            SELF_SCORE,
            "--rubric", str(RUBRIC_JSON),
            "--draft", str(draft),
            "--out", str(out),
        )
        assert result.returncode == 0, (
            f"self_score.py failed: {result.stderr}"
        )

        data = json.loads(out.read_text())
        flags = data.get("deficit_framing_flags", [])
        assert len(flags) >= 1, (
            f"Expected at least 1 deficit_framing_flag for 'at-risk youth'. "
            f"Got: {flags}"
        )

        # The flag must reference the phrase found in the draft
        phrases = [f["phrase"].lower() for f in flags]
        assert any("at-risk" in p for p in phrases), (
            f"Expected 'at-risk' in flagged phrases, got: {phrases}"
        )

        # Must have a non-empty suggested_replacement
        for flag in flags:
            assert flag.get("suggested_replacement"), (
                f"Flag for '{flag['phrase']}' has empty suggested_replacement"
            )
            assert isinstance(flag.get("start_offset"), int), (
                f"Flag missing integer start_offset: {flag}"
            )


# ---------------------------------------------------------------------------
# Regression tests (fixes C1, I1, I2, I3)
# ---------------------------------------------------------------------------

class TestRegressions:
    def test_self_score_handles_hyphenated_keywords(self, tmp_path: Path) -> None:
        """C1: A draft containing 'evidence-based' must produce non-zero score for the Approach criterion."""
        rubric_path = tmp_path / "rubric.json"
        rubric_path.write_text(json.dumps({
            "rubric_id": "test",
            "scale": "100-point",
            "criteria": [{"name": "Approach", "max": 35, "keywords": ["evidence-based", "methodology"]}]
        }))
        draft_path = tmp_path / "draft.md"
        draft_path.write_text("# Approach\n\nWe use evidence-based methodology validated by peer-reviewed research.\n")
        out_path = tmp_path / "out.json"
        result = subprocess.run(
            ["uv", "run", "python", str(SCRIPTS_DIR / "self_score.py"),
             "--rubric", str(rubric_path), "--draft", str(draft_path), "--out", str(out_path)],
            capture_output=True, text=True, cwd=PLUGIN_ROOT,
        )
        assert result.returncode == 0, result.stderr
        score = json.loads(out_path.read_text())["rubric_self_score"][0]
        assert score["score"] > 0, f"hyphenated keyword 'evidence-based' should match; got {score}"

    def test_reading_level_check_fails_on_empty_draft(self, tmp_path: Path) -> None:
        """I1: Empty draft should fail the reading-level gate with exit code 1."""
        draft = tmp_path / "empty.md"
        draft.write_text("")
        result = subprocess.run(
            ["uv", "run", "python", str(SCRIPTS_DIR / "reading_level_check.py"),
             "--draft", str(draft), "--target-grade", "99", "--json"],
            capture_output=True, text=True, cwd=PLUGIN_ROOT,
        )
        assert result.returncode == 1, f"empty draft should fail the gate; got exit {result.returncode}"

    def test_deficit_framing_no_double_count_overlapping_phrases(self, tmp_path: Path) -> None:
        """I2: 'at-risk youth' should produce exactly 1 flag, not 2 (no overlap with 'at-risk')."""
        draft = tmp_path / "overlap_draft.md"
        draft.write_text("Our program serves at-risk youth in the community.")
        out = tmp_path / "overlap_score.json"
        result = subprocess.run(
            ["uv", "run", "python", str(SCRIPTS_DIR / "self_score.py"),
             "--rubric", str(RUBRIC_JSON), "--draft", str(draft), "--out", str(out)],
            capture_output=True, text=True, cwd=PLUGIN_ROOT,
        )
        assert result.returncode == 0, result.stderr
        flags = json.loads(out.read_text())["deficit_framing_flags"]
        at_risk_flags = [f for f in flags if "at-risk" in f["phrase"].lower()]
        assert len(at_risk_flags) == 1, (
            f"Expected exactly 1 flag for 'at-risk youth' (not 2 overlapping flags); got: {at_risk_flags}"
        )

    def test_claim_extractor_next_line_okb_annotation(self, tmp_path: Path) -> None:
        """I3: OKB annotation on the next line should classify the claim as should_verify."""
        draft = tmp_path / "next_line_okb.md"
        draft.write_text(
            "We served 450 youth through our mentoring program.\n"
            "[OKB-CITED: program-data-2024]\n"
        )
        out = tmp_path / "next_line_claims.json"
        result = subprocess.run(
            ["uv", "run", "python", str(SCRIPTS_DIR / "claim_extractor.py"),
             "--draft", str(draft), "--out", str(out)],
            capture_output=True, text=True, cwd=PLUGIN_ROOT,
        )
        assert result.returncode == 0, result.stderr
        claims = json.loads(out.read_text())
        numeric = [c for c in claims if "450" in c["claim"]]
        assert numeric, f"Expected claim containing '450'; got: {claims}"
        assert numeric[0]["priority"] == "should_verify", (
            f"Claim with next-line OKB annotation should be should_verify; got {numeric[0]['priority']}"
        )
