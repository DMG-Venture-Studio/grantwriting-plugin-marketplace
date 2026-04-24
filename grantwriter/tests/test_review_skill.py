"""test_review_skill.py — TDD tests for scripts/review_skill.py.

Five checks, one test per check, plus one well-formed PASS case.
"""
from pathlib import Path
import pytest
from scripts.review_skill import review_skill

FRONTMATTER_OK = """---
name: sample-skill
description: This skill should be used when "foo" or "bar" triggers appear.
version: 0.1.0
---
"""


def _write_skill(skill_dir: Path, frontmatter: str, body: str) -> None:
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(frontmatter + "\n" + body)


def test_missing_description_fails(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skill"
    frontmatter = '---\nname: sample\nversion: 0.1.0\n---\n'
    _write_skill(skill_dir, frontmatter, "# Sample\n\nExtract data.\n")
    status, codes = review_skill(skill_dir)
    assert status == "FAIL"
    assert "missing_description" in codes


def test_body_too_long_fails(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skill"
    body = " ".join(["extract"] * 3100)
    _write_skill(skill_dir, FRONTMATTER_OK, body)
    status, codes = review_skill(skill_dir)
    assert status == "FAIL"
    assert "body_too_long" in codes


def test_second_person_fails(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skill"
    body = "# Sample\n\nYou should first parse the file. Then you run the checks.\n"
    _write_skill(skill_dir, FRONTMATTER_OK, body)
    status, codes = review_skill(skill_dir)
    assert status == "FAIL"
    assert "second_person_detected" in codes


def test_missing_resource_fails(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skill"
    body = "# Sample\n\nExtract data using `references/foo.md`.\n"
    _write_skill(skill_dir, FRONTMATTER_OK, body)
    status, codes = review_skill(skill_dir)
    assert status == "FAIL"
    assert "missing_resource" in codes


def test_well_formed_skill_passes(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skill"
    (skill_dir / "references").mkdir(parents=True)
    (skill_dir / "references" / "foo.md").write_text("# foo\n")
    body = (
        "# Sample\n\n"
        "Extract the data. Apply the schema. Emit the report.\n\n"
        "Use the guide at `references/foo.md` for reference.\n"
    )
    _write_skill(skill_dir, FRONTMATTER_OK, body)
    status, codes = review_skill(skill_dir)
    assert status == "PASS", f"expected PASS but got FAIL with codes {codes}"
    assert codes == []


def test_non_string_description_fails(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skill"
    frontmatter = '---\nname: sample\ndescription: 0\nversion: 0.1.0\n---\n'
    _write_skill(skill_dir, frontmatter, "# Sample\n\nExtract data.\n")
    status, codes = review_skill(skill_dir)
    assert status == "FAIL"
    assert "missing_description" in codes


def test_non_utf8_file_returns_malformed(tmp_path: Path) -> None:
    skill_dir = tmp_path / "skill"
    skill_dir.mkdir(parents=True)
    # Write non-UTF-8 bytes (Latin-1 encoded é)
    (skill_dir / "SKILL.md").write_bytes(b"\xe9 non-utf8 bytes at start\n")
    status, codes = review_skill(skill_dir)
    assert status == "FAIL"
    assert "malformed_frontmatter" in codes
