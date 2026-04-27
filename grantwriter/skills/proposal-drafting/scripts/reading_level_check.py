"""reading_level_check.py — Flesch-Kincaid grade-level checker for proposal drafts.

CLI: uv run python reading_level_check.py --draft <md> [--target-grade N] [--json]

Computes the Flesch-Kincaid Grade Level using a stdlib-only syllable heuristic
(vowel-group counting). No external dependencies required.

Exit codes:
  0 — FK grade level <= target_grade (meets target)
  1 — FK grade level >  target_grade (over target)

Default target grades (Plain Writing Act compliance proxies):
  Federal funders:    FK <= 14
  Foundation funders: FK <= 16

The --target-grade flag overrides the default.

Text output (default):
  FK Grade: <grade>  [PASS|FAIL] (target: <N>)

JSON output (--json):
  {"flesch_kincaid_grade": <float>, "target_max": <int>, "meets_target": <bool>}
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _drafting_utils import flesch_kincaid_grade  # noqa: E402

_DEFAULT_TARGET_FEDERAL = 14
_DEFAULT_TARGET_FOUNDATION = 16


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute Flesch-Kincaid grade level for a proposal draft."
    )
    parser.add_argument("--draft", required=True, type=Path,
                        help="Path to draft Markdown file.")
    parser.add_argument("--target-grade", type=int, default=None,
                        help="Maximum acceptable FK grade level. "
                             f"Defaults to {_DEFAULT_TARGET_FEDERAL} (federal) "
                             f"or {_DEFAULT_TARGET_FOUNDATION} (foundation).")
    parser.add_argument("--json", action="store_true", dest="json_output",
                        help="Emit JSON output instead of text.")
    args = parser.parse_args()

    try:
        text = args.draft.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: Cannot read draft: {e}", file=sys.stderr)
        return 1

    grade = flesch_kincaid_grade(text)
    target = args.target_grade if args.target_grade is not None else _DEFAULT_TARGET_FEDERAL

    if grade is None:
        word_count = len(re.findall(r"[a-zA-Z]+(?:'[a-zA-Z]+)*", text))
        print(
            "WARNING: draft has fewer than 5 prose words; cannot compute reading level",
            file=sys.stderr,
        )
        if args.json_output:
            result = {
                "flesch_kincaid_grade": None,
                "target_max": target,
                "meets_target": False,
                "word_count": word_count,
            }
            print(json.dumps(result))
        else:
            print("FK Grade: N/A  [FAIL] (draft has fewer than 5 prose words)")
        return 1

    meets = grade <= target

    if args.json_output:
        result = {
            "flesch_kincaid_grade": grade,
            "target_max": target,
            "meets_target": meets,
        }
        print(json.dumps(result))
    else:
        status = "PASS" if meets else "FAIL"
        print(f"FK Grade: {grade:.2f}  [{status}] (target: <= {target})")

    return 0 if meets else 1


if __name__ == "__main__":
    sys.exit(main())
