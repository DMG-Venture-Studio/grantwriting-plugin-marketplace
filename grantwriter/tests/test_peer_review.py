"""test_peer_review.py — Tests for the peer-review-simulation skill.

Tests:
  1. test_rubric_score_emits_valid_memo          — output validates against review_memo.schema.json
  2. test_rubric_score_includes_quoted_passages  — every criterion entry has >= 1 verbatim passage
  3. test_rubric_score_persona_difference        — federal overall_score < foundation overall_score
  4. test_rubric_score_emits_prioritized_revisions — sub-60% criteria get must_fix / should_fix entries
  5. test_rubric_score_overall_within_max        — overall_score <= overall_max == sum(per_criterion max)
  6. test_rubric_score_warns_on_zero_coverage    — zero-coverage draft warns + prepends [zero-coverage]
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "peer-review-simulation"
SCRIPT = SKILL_DIR / "scripts" / "rubric_score.py"
SCHEMA_PATH = PLUGIN_ROOT / "schemas" / "review_memo.schema.json"

FIXTURES_DIR = PLUGIN_ROOT / "tests" / "fixtures" / "proposal_drafting"
RUBRIC_JSON = FIXTURES_DIR / "rubric.json"
SAMPLE_DRAFT = FIXTURES_DIR / "sample_draft.md"


def _run(persona: str, out_path: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "uv", "run", "python", str(SCRIPT),
            "--rubric", str(RUBRIC_JSON),
            "--draft", str(SAMPLE_DRAFT),
            "--persona", persona,
            "--out", str(out_path),
            "--funder-ref", "test-funder-harborline",
        ],
        capture_output=True,
        text=True,
        cwd=str(PLUGIN_ROOT),
    )


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Test 1: output validates against review_memo.schema.json
# ---------------------------------------------------------------------------

class TestRubricScoreValidMemo:
    def test_rubric_score_emits_valid_memo(self, tmp_path: Path) -> None:
        """rubric_score.py writes JSON that validates against review_memo.schema.json."""
        out = tmp_path / "memo_valid.json"
        result = _run("skeptical_federal_po", out)
        assert result.returncode == 0, (
            f"rubric_score.py exited {result.returncode}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert out.exists(), "Output JSON was not created."

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        memo = _load(out)

        # Raises jsonschema.ValidationError on failure
        jsonschema.validate(instance=memo, schema=schema)


# ---------------------------------------------------------------------------
# Test 2: every per_criterion_scores[] entry has >= 1 verbatim quoted passage
# ---------------------------------------------------------------------------

class TestRubricScoreQuotedPassages:
    def test_rubric_score_includes_quoted_passages(self, tmp_path: Path) -> None:
        """Every per_criterion_scores entry has at least one quoted passage that
        appears verbatim in the draft text."""
        out = tmp_path / "memo_passages.json"
        result = _run("skeptical_federal_po", out)
        assert result.returncode == 0, f"rubric_score.py failed: {result.stderr}"

        draft_text = SAMPLE_DRAFT.read_text(encoding="utf-8")
        memo = _load(out)
        scores = memo["per_criterion_scores"]
        assert len(scores) >= 1, "Expected at least one criterion score."

        for entry in scores:
            passages = entry.get("quoted_passages", [])
            assert len(passages) >= 1, (
                f"Criterion '{entry['criterion']}' has no quoted_passages."
            )
            for passage in passages:
                assert isinstance(passage, str) and passage.strip(), (
                    f"Criterion '{entry['criterion']}' has an empty quoted passage."
                )
                # Verbatim passage check: exclude the fallback marker
                if not passage.startswith("[No verbatim passage"):
                    assert passage in draft_text, (
                        f"Quoted passage for '{entry['criterion']}' not found verbatim in draft:\n"
                        f"  passage: {passage!r}"
                    )


# ---------------------------------------------------------------------------
# Test 3: federal persona produces materially lower scores than foundation persona
# ---------------------------------------------------------------------------

class TestRubricScorePersonaDifference:
    def test_rubric_score_persona_difference(self, tmp_path: Path) -> None:
        """Running with skeptical_federal_po vs generous_foundation_reviewer on the
        same draft produces a lower overall_score for the federal persona."""
        federal_out = tmp_path / "memo_federal.json"
        foundation_out = tmp_path / "memo_foundation.json"

        r_federal = _run("skeptical_federal_po", federal_out)
        r_foundation = _run("generous_foundation_reviewer", foundation_out)

        assert r_federal.returncode == 0, (
            f"Federal persona run failed: {r_federal.stderr}"
        )
        assert r_foundation.returncode == 0, (
            f"Foundation persona run failed: {r_foundation.stderr}"
        )

        federal_memo = _load(federal_out)
        foundation_memo = _load(foundation_out)

        federal_score = federal_memo["overall_score"]
        foundation_score = foundation_memo["overall_score"]

        assert federal_score > 0, (
            "test fixture must produce non-zero federal score; "
            "otherwise persona-difference invariant is vacuous"
        )
        assert federal_score < foundation_score, (
            f"Expected federal overall_score ({federal_score}) < "
            f"foundation overall_score ({foundation_score}). "
            f"Persona multipliers (0.85 vs 1.10) should produce a measurable difference."
        )


# ---------------------------------------------------------------------------
# Test 4: sub-60% criteria contribute must_fix or should_fix revisions
# ---------------------------------------------------------------------------

class TestRubricScorePrioritizedRevisions:
    def test_rubric_score_emits_prioritized_revisions(self, tmp_path: Path) -> None:
        """Every criterion scoring < 60% of its max has at least one entry in
        prioritized_revisions[] with priority 'must_fix' or 'should_fix'."""
        # Use a minimal draft to guarantee some criteria will miss keywords
        sparse_draft = tmp_path / "sparse_draft.md"
        sparse_draft.write_text(
            "# Proposal\n\n"
            "Harborline Community Services has strong staff and track record.\n"
            "We rely on partnerships and earned revenue for sustainability.\n"
        )

        out = tmp_path / "memo_revisions.json"
        result = subprocess.run(
            [
                "uv", "run", "python", str(SCRIPT),
                "--rubric", str(RUBRIC_JSON),
                "--draft", str(sparse_draft),
                "--persona", "skeptical_federal_po",
                "--out", str(out),
                "--funder-ref", "test-funder",
            ],
            capture_output=True,
            text=True,
            cwd=str(PLUGIN_ROOT),
        )
        assert result.returncode == 0, f"rubric_score.py failed: {result.stderr}"

        memo = _load(out)
        per_criterion = memo["per_criterion_scores"]
        revisions = memo["prioritized_revisions"]
        revision_criteria = {r["criterion"] for r in revisions}

        for entry in per_criterion:
            score = entry["score"]
            max_pts = entry["max"]
            if max_pts == 0:
                continue
            pct = score / max_pts
            if pct < 0.60:
                assert entry["criterion"] in revision_criteria, (
                    f"Criterion '{entry['criterion']}' scores {score}/{max_pts} "
                    f"({pct:.0%} < 60%) but has no entry in prioritized_revisions.\n"
                    f"Revisions: {revisions}"
                )
                # Confirm the revision has valid priority
                crit_revisions = [
                    r for r in revisions if r["criterion"] == entry["criterion"]
                ]
                for rev in crit_revisions:
                    assert rev["priority"] in ("must_fix", "should_fix"), (
                        f"Criterion '{entry['criterion']}' revision has unexpected "
                        f"priority '{rev['priority']}'; expected must_fix or should_fix."
                    )


# ---------------------------------------------------------------------------
# Test 5: overall_score <= overall_max AND overall_max == sum of per-criterion max
# ---------------------------------------------------------------------------

class TestRubricScoreOverallWithinMax:
    def test_rubric_score_overall_within_max(self, tmp_path: Path) -> None:
        """overall_score <= overall_max AND overall_max equals the sum of all
        per_criterion_scores[*].max values."""
        out = tmp_path / "memo_totals.json"
        result = _run("generous_foundation_reviewer", out)
        assert result.returncode == 0, f"rubric_score.py failed: {result.stderr}"

        memo = _load(out)
        overall_score = memo["overall_score"]
        overall_max = memo["overall_max"]
        per_criterion = memo["per_criterion_scores"]

        computed_max = sum(e["max"] for e in per_criterion)
        computed_score = sum(e["score"] for e in per_criterion)

        assert overall_score <= overall_max, (
            f"overall_score ({overall_score}) exceeds overall_max ({overall_max})."
        )
        assert overall_max == computed_max, (
            f"overall_max ({overall_max}) != sum of per_criterion max ({computed_max})."
        )
        assert overall_score == computed_score, (
            f"overall_score ({overall_score}) != sum of per_criterion scores ({computed_score})."
        )


# ---------------------------------------------------------------------------
# Test 6: zero-coverage draft warns and prepends [zero-coverage] to tone_summary
# ---------------------------------------------------------------------------

SCRIPTS_DIR = SKILL_DIR / "scripts"


class TestRubricScoreZeroCoverage:
    def test_rubric_score_warns_on_zero_coverage(self, tmp_path: Path) -> None:
        """Zero-coverage draft must warn and prepend zero-coverage marker to tone_summary."""
        rubric_path = tmp_path / "rubric.json"
        rubric_path.write_text(json.dumps({
            "rubric_id": "test",
            "scale": "100-point",
            "criteria": [{"name": "Need", "max": 25, "keywords": ["zzznotinanydraft"]}]
        }))
        draft_path = tmp_path / "draft.md"
        draft_path.write_text("# Empty draft\n\nNothing about the topic.\n")
        out_path = tmp_path / "memo.json"
        result = subprocess.run(
            ["uv", "run", "python", str(SCRIPTS_DIR / "rubric_score.py"),
             "--rubric", str(rubric_path), "--draft", str(draft_path),
             "--persona", "skeptical_federal_po", "--funder-ref", "test", "--out", str(out_path)],
            capture_output=True, text=True, cwd=str(PLUGIN_ROOT),
        )
        assert result.returncode == 0
        assert "zero keyword coverage" in result.stderr.lower()
        memo = json.loads(out_path.read_text())
        assert memo["tone_summary"].startswith("[zero-coverage]")
