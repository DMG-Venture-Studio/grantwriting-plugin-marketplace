"""tone_shift_diff.py — Render a readable Markdown diff with preserve-claims discipline.

CLI:
    uv run python tone_shift_diff.py --before <a.md> --after <b.md> [--out <diff.md>] [--strict-claims]

Algorithm:
    1. Read both files.
    2. Use difflib.unified_diff for line-by-line diff.
    3. Extract claims from --before: regex for [CLAIM: ...] and bare numeric claims.
    4. For each claim in --before, check if it appears in --after.
       If missing, annotate diff output with: WARNING: claim dropped: <claim>
    5. If --strict-claims AND any claims dropped: exit 1.
       Otherwise emit warnings but exit 0.
    6. Output diff as Markdown to stdout (or --out path).

Exit codes:
    0 — success (all claims preserved, or warnings only without --strict-claims)
    1 — claims dropped and --strict-claims set; or file read error
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _tone_utils import claims_dropped, extract_claims, render_diff_md  # noqa: E402


def build_diff(before_text: str, after_text: str, strict_claims: bool) -> tuple[str, list[str], int]:
    """Build Markdown diff with claim annotations.

    Returns:
        diff_md  — Markdown string of annotated diff
        dropped  — list of dropped claim strings
        exit_code — 0 or 1
    """
    claims = extract_claims(before_text)
    dropped = claims_dropped(claims, after_text)
    diff_md = render_diff_md(before_text, after_text, dropped, strict_claims)
    exit_code = 1 if (dropped and strict_claims) else 0
    return diff_md, dropped, exit_code


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render a Markdown diff with preserve-claims discipline."
    )
    parser.add_argument("--before", required=True, type=Path,
                        help="Original draft Markdown file.")
    parser.add_argument("--after", required=True, type=Path,
                        help="Tone-adapted draft Markdown file.")
    parser.add_argument("--out", type=Path, default=None,
                        help="Output Markdown diff file. Prints to stdout if omitted.")
    parser.add_argument("--strict-claims", action="store_true",
                        help="Exit 1 if any claims are dropped from BEFORE in AFTER.")
    args = parser.parse_args()

    try:
        before_text = args.before.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: cannot read --before: {e}", file=sys.stderr)
        return 1

    try:
        after_text = args.after.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: cannot read --after: {e}", file=sys.stderr)
        return 1

    diff_md, dropped, exit_code = build_diff(before_text, after_text, args.strict_claims)

    if args.out:
        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(diff_md, encoding="utf-8")
        except OSError as e:
            print(f"ERROR: cannot write --out: {e}", file=sys.stderr)
            return 1
        if dropped:
            for claim in dropped:
                print(f"WARNING: claim dropped: {claim}", file=sys.stderr)
    else:
        print(diff_md, end="")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
