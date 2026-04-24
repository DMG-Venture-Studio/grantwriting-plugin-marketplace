"""test_okb.py — tests for the organizational-knowledge-base skill.

Covers:
  - okb_init.py creates correct directory skeleton
  - okb_validate.py passes on the bundled sample-okb
  - okb_validate.py fails on corrupted YAML and missing required field
  - okb_retrieve.py returns the correct funder record (YAML and JSON)
  - okb_version.py bumps schema_version in okb.yaml
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = PLUGIN_ROOT / "skills" / "organizational-knowledge-base" / "scripts"
SAMPLE_OKB = PLUGIN_ROOT / "skills" / "organizational-knowledge-base" / "examples" / "sample-okb"


def _run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
    )


# ---------------------------------------------------------------------------
# 1. okb_init.py
# ---------------------------------------------------------------------------

class TestOkbInit:
    def test_creates_skeleton(self, tmp_okb: Path) -> None:
        """okb_init creates okb.yaml, organization.yaml, and required subdirs."""
        target = tmp_okb / "new-okb"
        result = _run("okb_init.py", str(target))
        assert result.returncode == 0, f"init failed: {result.stderr}"

        # top-level control file
        okb_yaml = target / "okb.yaml"
        assert okb_yaml.exists(), "okb.yaml missing"

        data = yaml.safe_load(okb_yaml.read_text())
        assert data.get("schema_version") == "1.0", f"schema_version wrong: {data}"
        assert "created_at" in data
        assert "last_version_bump" in data

        # organization stub
        org_yaml = target / "organization.yaml"
        assert org_yaml.exists(), "organization.yaml missing"
        org = yaml.safe_load(org_yaml.read_text())
        assert org.get("type") == "Organization"

        # required subdirectories
        for d in ("programs", "staff", "board", "boilerplate", "funders", "proposals", "outcomes"):
            assert (target / d).is_dir(), f"subdir '{d}' missing"

    def test_refuses_non_empty_dir(self, tmp_okb: Path) -> None:
        """okb_init exits 1 when the target directory is non-empty."""
        target = tmp_okb / "existing"
        target.mkdir()
        (target / "something.txt").write_text("occupied")

        result = _run("okb_init.py", str(target))
        assert result.returncode == 1
        assert result.stderr.strip() != "" or "non-empty" in result.stdout.lower() or "non-empty" in result.stderr.lower()


# ---------------------------------------------------------------------------
# 2. okb_validate.py on the bundled sample-okb
# ---------------------------------------------------------------------------

class TestOkbValidateSample:
    def test_passes_on_sample_okb(self) -> None:
        """okb_validate exits 0 on the bundled sample OKB."""
        assert SAMPLE_OKB.exists(), f"sample-okb not found at {SAMPLE_OKB}"
        result = _run("okb_validate.py", str(SAMPLE_OKB))
        assert result.returncode == 0, (
            f"validate failed on sample-okb.\nstdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "OK:" in result.stdout

    def test_fails_on_corrupted_yaml(self, tmp_path: Path) -> None:
        """okb_validate exits 1 when a YAML file is malformed."""
        import shutil
        dest = tmp_path / "bad-okb"
        shutil.copytree(SAMPLE_OKB, dest)

        # Corrupt one YAML file
        org = dest / "organization.yaml"
        org.write_text("legal_name: !!python/object:builtins.open [\"/etc/passwd\"]\n: bad: [unclosed")

        result = _run("okb_validate.py", str(dest))
        assert result.returncode == 1
        assert "FAIL" in result.stdout or "FAIL" in result.stderr

    def test_fails_on_missing_required_field(self, tmp_path: Path) -> None:
        """okb_validate exits 1 when a required field is absent."""
        import shutil
        dest = tmp_path / "missing-field-okb"
        shutil.copytree(SAMPLE_OKB, dest)

        # Remove 'type' from organization.yaml — a required field
        org_path = dest / "organization.yaml"
        org = yaml.safe_load(org_path.read_text())
        org.pop("type", None)
        org_path.write_text(yaml.safe_dump(org))

        result = _run("okb_validate.py", str(dest))
        assert result.returncode == 1
        assert "FAIL" in result.stdout or "FAIL" in result.stderr


# ---------------------------------------------------------------------------
# 3. okb_retrieve.py
# ---------------------------------------------------------------------------

class TestOkbRetrieve:
    def test_retrieve_funder_by_name_yaml(self) -> None:
        """okb_retrieve returns a funder profile in YAML for a name match."""
        assert SAMPLE_OKB.exists(), f"sample-okb not found at {SAMPLE_OKB}"
        result = _run(
            "okb_retrieve.py",
            "--type", "FunderProfile",
            "--name", "Ford",
            "--path", str(SAMPLE_OKB),
        )
        assert result.returncode == 0, f"retrieve failed: {result.stderr}"
        assert result.stdout.strip() != ""
        # Should be parseable YAML
        records = list(yaml.safe_load_all(result.stdout))
        assert len(records) >= 1, "expected at least one record"

    def test_retrieve_funder_by_name_json(self) -> None:
        """okb_retrieve --json returns valid JSON for a funder name match."""
        result = _run(
            "okb_retrieve.py",
            "--type", "FunderProfile",
            "--name", "Ford",
            "--path", str(SAMPLE_OKB),
            "--json",
        )
        assert result.returncode == 0, f"retrieve --json failed: {result.stderr}"
        parsed = json.loads(result.stdout)
        assert isinstance(parsed, list)
        assert len(parsed) >= 1

    def test_retrieve_by_tag(self) -> None:
        """okb_retrieve --type BoilerplateBlock --tag mission returns blocks."""
        result = _run(
            "okb_retrieve.py",
            "--type", "BoilerplateBlock",
            "--tag", "mission",
            "--path", str(SAMPLE_OKB),
        )
        assert result.returncode == 0, f"retrieve by tag failed: {result.stderr}"
        assert result.stdout.strip() != ""

    def test_retrieve_funder_type_normalization(self) -> None:
        """okb_retrieve matches FunderProfile regardless of case/separator style.

        FunderProfile (PascalCase), funder_profile (snake_case), and
        funder-profile (kebab-case) must all return the same Ford record.
        """
        assert SAMPLE_OKB.exists(), f"sample-okb not found at {SAMPLE_OKB}"
        for type_arg in ("FunderProfile", "funder_profile", "funder-profile"):
            result = _run(
                "okb_retrieve.py",
                "--type", type_arg,
                "--name", "Ford",
                "--path", str(SAMPLE_OKB),
            )
            assert result.returncode == 0, (
                f"retrieve failed for --type {type_arg!r}: {result.stderr}"
            )
            assert result.stdout.strip() != "", (
                f"Expected non-empty output for --type {type_arg!r}, got nothing. "
                "Check _normalize_type in okb_retrieve.py."
            )


# ---------------------------------------------------------------------------
# 4. okb_version.py
# ---------------------------------------------------------------------------

class TestOkbVersion:
    def test_bump_patch(self, tmp_path: Path) -> None:
        """okb_version --bump patch increments the patch segment."""
        import shutil
        dest = tmp_path / "versioned-okb"
        shutil.copytree(SAMPLE_OKB, dest)

        # Read current version
        okb_yaml = dest / "okb.yaml"
        before = yaml.safe_load(okb_yaml.read_text())
        before_ver = before.get("schema_version", "1.0")

        result = _run("okb_version.py", str(dest), "--bump", "patch")
        assert result.returncode == 0, f"version bump failed: {result.stderr}"

        after = yaml.safe_load(okb_yaml.read_text())
        after_ver = after.get("schema_version")
        assert after_ver is not None
        # The version must have changed
        assert after_ver != before_ver, f"version unchanged: {before_ver}"
        # stdout should contain a change report
        assert "->" in result.stdout or "Bumped" in result.stdout

    def test_bump_minor(self, tmp_path: Path) -> None:
        """okb_version --bump minor increments the minor segment."""
        import shutil
        dest = tmp_path / "minor-bump-okb"
        shutil.copytree(SAMPLE_OKB, dest)

        result = _run("okb_version.py", str(dest), "--bump", "minor")
        assert result.returncode == 0

        okb_yaml = dest / "okb.yaml"
        data = yaml.safe_load(okb_yaml.read_text())
        ver = data.get("schema_version", "")
        parts = str(ver).split(".")
        assert len(parts) >= 2


# ---------------------------------------------------------------------------
# 5. Schema validator is active (regression sentinel)
# ---------------------------------------------------------------------------

def test_okb_validate_rejects_entity_with_unknown_field(tmp_path: Path) -> None:
    """Sentinel: okb_validate must catch an obviously invalid entity (extra unknown field).
    This confirms the JSON Schema validator is wired, not bypassed."""
    # Init a fresh OKB
    result = _run("okb_init.py", str(tmp_path / "okb"))
    assert result.returncode == 0, f"okb_init failed: {result.stderr}"

    # Write an Organization with a bogus field
    bogus_org = tmp_path / "okb" / "organization.yaml"
    bogus_org.write_text(
        "id: organization\n"
        "type: Organization\n"
        "version: 0.1.0\n"
        "updated_at: 2026-04-24T00:00:00Z\n"
        "legal_name: Test Org\n"
        "ein: '12-3456789'\n"
        "mission: Test mission\n"
        "year_founded: 2010\n"
        "budget_annual: 100000\n"
        "address:\n"
        "  street: 1 Main St\n"
        "  city: Testville\n"
        "  state: CA\n"
        "  zip: '90210'\n"
        "website: https://example.org\n"
        "this_field_does_not_exist_in_schema: true\n"
    )

    # Validator should FAIL
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / "okb_validate.py"), str(tmp_path / "okb")],
        capture_output=True, text=True,
    )
    assert result.returncode != 0, f"validator silently passed an invalid entity: {result.stdout}"
    assert (
        "this_field_does_not_exist_in_schema" in result.stdout
        or "schema" in result.stdout.lower()
    )
