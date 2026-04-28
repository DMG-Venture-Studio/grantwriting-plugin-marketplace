"""test_consistency_check.py — Tests for the consistency-check skill.

Tests:
  1. test_contradiction_finder_flags_numeric_disagreement
  2. test_contradiction_finder_passes_when_consistent
  3. test_contradiction_finder_respects_window
  4. test_contradiction_finder_proposed_resolution_references_okb
  5. test_claim_extractor_symlink_works
  6. test_consistency_report_validates_against_schema
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "consistency-check"
SCRIPTS_DIR = SKILL_DIR / "scripts"
SCHEMAS_DIR = PLUGIN_ROOT / "schemas"
DRAFTING_SCRIPTS = PLUGIN_ROOT / "skills" / "proposal-drafting" / "scripts"

# Ensure drafting scripts importable (needed by _consistency_utils re-export)
if str(DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DRAFTING_SCRIPTS))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _make_app(
    tmp_path: Path,
    app_id: str,
    funder_ref: str,
    submitted_at: str,
    draft_content: str,
) -> Path:
    """Create a synthetic application directory with manifest.json + draft.md."""
    app_dir = tmp_path / app_id
    app_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "application_id": app_id,
        "funder_ref": funder_ref,
        "submitted_at": submitted_at,
    }
    (app_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (app_dir / "draft.md").write_text(draft_content, encoding="utf-8")
    return app_dir


def _load_finder():
    """Import contradiction_finder module from the skill scripts dir."""
    spec = importlib.util.spec_from_file_location(
        "contradiction_finder",
        SCRIPTS_DIR / "contradiction_finder.py",
    )
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


# ---------------------------------------------------------------------------
# Test 1: numeric disagreement is flagged
# ---------------------------------------------------------------------------

class TestNumericDisagreement:
    def test_contradiction_finder_flags_numeric_disagreement(
        self, tmp_path: Path
    ) -> None:
        """Two apps with differing family counts in same period emit numeric_disagreement."""
        now = datetime.now(tz=timezone.utc)
        recent = _iso(now - timedelta(days=30))

        apps_dir = tmp_path / "apps"
        apps_dir.mkdir()

        # Use 800 vs 1,800 families — 125% difference, well above the 50% high threshold.
        _make_app(
            apps_dir, "app_alpha", "harborline-family-fund", recent,
            "Harborline served 800 families in 2024 through our housing program.",
        )
        _make_app(
            apps_dir, "app_beta", "city-grants-office", recent,
            "Our organization served 1,800 families in 2024 through direct services.",
        )

        finder = _load_finder()
        report = finder.run(apps_dir, window_months=12)

        assert report["contradictions"], (
            "Expected at least one contradiction but found none.\n"
            f"claims_by_application: {json.dumps(report['claims_by_application'], indent=2)}"
        )
        types = [c["claim_type"] for c in report["contradictions"]]
        assert "numeric_disagreement" in types, (
            f"Expected 'numeric_disagreement' but got: {types}"
        )
        numeric = [c for c in report["contradictions"] if c["claim_type"] == "numeric_disagreement"]
        assert numeric[0]["severity"] == "high", (
            f"Expected severity 'high' for >50% diff (800 vs 1800 = 125%); "
            f"got {numeric[0]['severity']}"
        )


# ---------------------------------------------------------------------------
# Test 2: no contradiction when numbers are consistent
# ---------------------------------------------------------------------------

class TestConsistentNumbers:
    def test_contradiction_finder_passes_when_consistent(
        self, tmp_path: Path
    ) -> None:
        """Same number across applications produces no contradictions and exit-equivalent."""
        now = datetime.now(tz=timezone.utc)
        recent = _iso(now - timedelta(days=60))

        apps_dir = tmp_path / "apps"
        apps_dir.mkdir()

        _make_app(
            apps_dir, "app_x", "funder-x", recent,
            "We served 850 youth during the program year.",
        )
        _make_app(
            apps_dir, "app_y", "funder-y", recent,
            "The program served 850 youth last year.",
        )

        finder = _load_finder()
        report = finder.run(apps_dir, window_months=12)

        assert report["contradictions"] == [], (
            f"Expected no contradictions but found: {report['contradictions']}"
        )


# ---------------------------------------------------------------------------
# Test 3: window exclusion
# ---------------------------------------------------------------------------

class TestWindowExclusion:
    def test_contradiction_finder_respects_window(
        self, tmp_path: Path
    ) -> None:
        """Application submitted outside the window is excluded from comparison."""
        now = datetime.now(tz=timezone.utc)
        inside = _iso(now - timedelta(days=90))    # 3 months ago — inside 12-month window
        outside = _iso(now - timedelta(days=400))  # ~13 months ago — outside window

        apps_dir = tmp_path / "apps"
        apps_dir.mkdir()

        _make_app(
            apps_dir, "app_inside", "funder-a", inside,
            "Harborline served 500 families last program year.",
        )
        _make_app(
            apps_dir, "app_outside", "funder-b", outside,
            "Harborline served 900 families last program year.",
        )

        finder = _load_finder()
        report = finder.run(apps_dir, window_months=12)

        scanned_ids = {a["application_id"] for a in report["applications_scanned"]}
        assert "app_inside" in scanned_ids, "Inside-window app should be scanned."
        assert "app_outside" not in scanned_ids, (
            "Outside-window app should be excluded."
        )
        assert report["contradictions"] == [], (
            "No contradiction expected when only one app is in window."
        )


# ---------------------------------------------------------------------------
# Test 4: proposed_resolution references OKB
# ---------------------------------------------------------------------------

class TestProposedResolutionReferencesOKB:
    def test_contradiction_finder_proposed_resolution_references_okb(
        self, tmp_path: Path
    ) -> None:
        """proposed_resolution string mentions OKB canonical-numbers SOP."""
        now = datetime.now(tz=timezone.utc)
        recent = _iso(now - timedelta(days=45))

        apps_dir = tmp_path / "apps"
        apps_dir.mkdir()

        _make_app(
            apps_dir, "app_p", "funder-p", recent,
            "We reached 300 youth through our after-school program.",
        )
        _make_app(
            apps_dir, "app_q", "funder-q", recent,
            "The initiative reached 600 youth across three sites.",
        )

        finder = _load_finder()
        report = finder.run(apps_dir, window_months=12)

        assert report["contradictions"], "Expected at least one contradiction."
        for c in report["contradictions"]:
            res = c.get("proposed_resolution", "")
            assert "OKB" in res, (
                f"proposed_resolution must mention OKB; got: {res!r}"
            )
            # Also verify it references the specific OKB entities from the SOP
            okb_entities = ["FunderProfile", "OutcomesData", "canonical"]
            assert any(e in res for e in okb_entities), (
                f"proposed_resolution should reference at least one OKB entity "
                f"(FunderProfile, OutcomesData, or canonical); got: {res!r}"
            )


# ---------------------------------------------------------------------------
# Test 5: symlink to claim_extractor works
# ---------------------------------------------------------------------------

class TestClaimExtractorSymlink:
    def test_claim_extractor_symlink_works(self, tmp_path: Path) -> None:
        """The claim_extractor.py symlink (or wrapper) in consistency-check/scripts
        produces the same output as the original in proposal-drafting/scripts."""
        local_path = SCRIPTS_DIR / "claim_extractor.py"
        assert local_path.exists(), (
            f"claim_extractor.py not found at {local_path}. "
            "Expected a symlink to proposal-drafting/scripts/claim_extractor.py."
        )

        # Load via the local path
        spec_local = importlib.util.spec_from_file_location(
            "claim_extractor_local", local_path
        )
        mod_local = importlib.util.module_from_spec(spec_local)  # type: ignore[arg-type]
        spec_local.loader.exec_module(mod_local)  # type: ignore[union-attr]

        # Load directly from proposal-drafting
        original_path = DRAFTING_SCRIPTS / "claim_extractor.py"
        spec_orig = importlib.util.spec_from_file_location(
            "claim_extractor_orig", original_path
        )
        mod_orig = importlib.util.module_from_spec(spec_orig)  # type: ignore[arg-type]
        spec_orig.loader.exec_module(mod_orig)  # type: ignore[union-attr]

        # Both should produce identical claims on the same input
        test_text = (
            "The program served 1,200 families in 2024. "
            "We have been operating since 2018."
        )
        claims_local = mod_local.extract_claims(test_text)
        claims_orig = mod_orig.extract_claims(test_text)

        assert claims_local == claims_orig, (
            "claim_extractor via symlink produced different output than original.\n"
            f"Local: {claims_local}\nOriginal: {claims_orig}"
        )
        assert len(claims_local) >= 1, "Expected at least one claim to be extracted."


# ---------------------------------------------------------------------------
# Test 6: report validates against schema
# ---------------------------------------------------------------------------

class TestConsistencyReportValidatesAgainstSchema:
    def test_consistency_report_validates_against_schema(
        self, tmp_path: Path
    ) -> None:
        """JSON output of contradiction_finder.run() validates against the schema."""
        try:
            import jsonschema
        except ImportError:
            pytest.skip("jsonschema not available")

        schema_path = SCHEMAS_DIR / "consistency_report.schema.json"
        assert schema_path.exists(), f"Schema not found: {schema_path}"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))

        now = datetime.now(tz=timezone.utc)
        recent = _iso(now - timedelta(days=30))

        apps_dir = tmp_path / "apps"
        apps_dir.mkdir()

        _make_app(
            apps_dir, "app_schema_a", "funder-s", recent,
            "Harborline served 750 youth in 2024.",
        )
        _make_app(
            apps_dir, "app_schema_b", "funder-t", recent,
            "We served 1,100 youth last year.",
        )

        finder = _load_finder()
        report = finder.run(apps_dir, window_months=12)

        validator = jsonschema.Draft7Validator(schema)
        errors = list(validator.iter_errors(report))
        assert errors == [], (
            "ConsistencyReport does not validate against schema:\n"
            + "\n".join(f"  {e.json_path}: {e.message}" for e in errors)
        )
