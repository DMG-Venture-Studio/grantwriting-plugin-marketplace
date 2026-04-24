"""review_skill.py — SKILL.md progressive-disclosure discipline checker.

CLI:  uv run python scripts/review_skill.py <skill-dir> [--plugin-root PATH]
      <skill-dir> may be absolute OR relative to --plugin-root.

Exit 0 = PASS; exit 1 = FAIL or error.

Output:
  PASS: <name>
  FAIL: <name>: <code1>,<code2>,...

Expose review_skill(skill_dir: Path) -> tuple[str, list[str]] for in-process
testing.

Checks (all run unless frontmatter is malformed or file is missing):
  1. skill_file_missing   — SKILL.md does not exist in skill_dir
  2. malformed_frontmatter — no --- delimiters or YAML parse error
  3. missing_description  — frontmatter lacks 'description' key or it is blank
  4. body_too_long        — body word count > 3000
  5. second_person_detected — regex r'\\b(?:You|you)\\s' matches in body
  6. missing_resource     — backtick-quoted references/*.md path not on disk
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

# Pattern: backtick-enclosed path starting with references/ ending in .md
_REF_PATTERN = re.compile(r'`(references/[^`]+\.md)`')

# Second-person pattern: "You " or "you " at a word boundary
_SECOND_PERSON = re.compile(r'\b(?:You|you)\s')

# Maximum body word count (inclusive threshold is 3000; >3000 fails)
_MAX_BODY_WORDS = 3000


def _parse_frontmatter(text: str) -> tuple[dict | None, str, list[str]]:
    """Extract frontmatter dict and body from SKILL.md text.

    Returns (fm_dict, body, error_codes).
    If the file is malformed, fm_dict is None and error_codes contains
    'malformed_frontmatter'. body is everything after the closing ---.
    """
    if not text.startswith("---"):
        return None, text, ["malformed_frontmatter"]

    # Find closing --- delimiter
    end = text.find("\n---", 3)
    if end == -1:
        return None, text, ["malformed_frontmatter"]

    yaml_block = text[3:end]  # content between opening --- and closing ---
    body_start = end + 4       # skip past \n---
    # Skip optional trailing newline after closing ---
    if body_start < len(text) and text[body_start] == "\n":
        body_start += 1
    body = text[body_start:]

    try:
        fm = yaml.safe_load(yaml_block)
        if not isinstance(fm, dict):
            return None, body, ["malformed_frontmatter"]
    except yaml.YAMLError:
        return None, body, ["malformed_frontmatter"]

    return fm, body, []


def review_skill(skill_dir: Path) -> tuple[str, list[str]]:
    """Review a SKILL.md at skill_dir/SKILL.md.

    Returns ("PASS", []) on success, ("FAIL", [codes...]) on failure.
    All applicable checks run (no short-circuit), except:
      - skill_file_missing: returned immediately if SKILL.md absent.
      - malformed_frontmatter: returned immediately (checks 3-6 need FM).
    """
    skill_file = skill_dir / "SKILL.md"

    # Check 0 (guard): file existence
    if not skill_file.exists():
        return "FAIL", ["skill_file_missing"]

    try:
        text = skill_file.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return "FAIL", ["malformed_frontmatter"]

    # Check: frontmatter
    fm, body, fm_errors = _parse_frontmatter(text)
    if fm_errors:
        return "FAIL", fm_errors  # malformed_frontmatter — stop here

    codes: list[str] = []

    # Check 1: missing_description
    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        codes.append("missing_description")

    # Check 2: body_too_long
    if len(body.split()) > _MAX_BODY_WORDS:
        codes.append("body_too_long")

    # Check 3: second_person_detected
    if _SECOND_PERSON.search(body):
        codes.append("second_person_detected")

    # Check 4: missing_resource (references/*.md only)
    found_missing = False
    for m in _REF_PATTERN.finditer(body):
        ref_path = m.group(1)
        if not (skill_dir / ref_path).exists():
            found_missing = True
            break  # emit one code even if multiple refs are broken
    if found_missing:
        codes.append("missing_resource")

    if codes:
        return "FAIL", codes
    return "PASS", []


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Review a SKILL.md for progressive-disclosure discipline."
    )
    parser.add_argument(
        "skill_dir",
        metavar="SKILL-DIR",
        help="Path to the skill directory (absolute or relative to --plugin-root).",
    )
    parser.add_argument(
        "--plugin-root",
        type=Path,
        default=None,
        help="Root of the plugin tree. Defaults to parent of the scripts/ directory.",
    )
    args = parser.parse_args()

    plugin_root = (
        Path(args.plugin_root).resolve()
        if args.plugin_root is not None
        else Path(__file__).resolve().parent.parent
    )

    skill_path = Path(args.skill_dir)
    if not skill_path.is_absolute():
        skill_path = plugin_root / skill_path
    skill_path = skill_path.resolve()

    name = skill_path.name

    status, codes = review_skill(skill_path)
    if status == "PASS":
        print(f"PASS: {name}")
        return 0
    else:
        print(f"FAIL: {name}: {','.join(codes)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
