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
import difflib
import re
import sys
from pathlib import Path

# Match explicit [CLAIM: ...] annotations
_EXPLICIT_CLAIM = re.compile(r"\[CLAIM:\s*([^\]]+)\]", re.IGNORECASE)

# Match bare numeric claims: number (with optional comma grouping) + unit word
_NUMERIC_UNIT = re.compile(
    r"\b(\d{1,3}(?:,\d{3})*|\d+)"
    r"\s+"
    r"(families|youth|people|participants|residents|individuals|clients|"
    r"children|adults|seniors|households|students|staff|volunteers|members|"
    r"patients|programs|sites|years|months|weeks|days|hours|percent|%)",
    re.IGNORECASE,
)


def _extract_claims(text: str) -> list[str]:
    """Extract both explicit [CLAIM: ...] and bare numeric claims from text."""
    claims: list[str] = []

    # Explicit annotations
    for m in _EXPLICIT_CLAIM.finditer(text):
        claims.append(m.group(1).strip())

    # Bare numeric claims
    for m in _NUMERIC_UNIT.finditer(text):
        claims.append(m.group(0).strip())

    # Deduplicate while preserving order
    seen: set[str] = set()
    result = []
    for c in claims:
        key = c.lower()
        if key not in seen:
            seen.add(key)
            result.append(c)
    return result


def _claim_present(claim: str, text: str) -> bool:
    """Check whether claim text appears in the after-text (case-insensitive)."""
    return claim.lower() in text.lower()


def build_diff(before_text: str, after_text: str, strict_claims: bool) -> tuple[str, list[str], int]:
    """Build Markdown diff with claim annotations.

    Returns:
        diff_md  — Markdown string of annotated diff
        dropped  — list of dropped claim strings
        exit_code — 0 or 1
    """
    before_lines = before_text.splitlines(keepends=True)
    after_lines = after_text.splitlines(keepends=True)

    raw_diff = list(difflib.unified_diff(
        before_lines,
        after_lines,
        fromfile="BEFORE",
        tofile="AFTER",
    ))

    claims = _extract_claims(before_text)
    dropped = [c for c in claims if not _claim_present(c, after_text)]

    # Build Markdown output
    lines_out: list[str] = ["# Tone Shift Diff\n\n"]

    if dropped:
        lines_out.append("## Dropped Claims\n\n")
        for claim in dropped:
            lines_out.append(f"- WARNING: claim dropped: {claim}\n")
        lines_out.append("\n")

    lines_out.append("## Line-by-Line Changes\n\n")
    lines_out.append("```diff\n")

    if raw_diff:
        for line in raw_diff:
            lines_out.append(line)
    else:
        lines_out.append("(no changes)\n")

    lines_out.append("```\n")

    if dropped:
        lines_out.append("\n## Claim Preservation Report\n\n")
        lines_out.append(f"**{len(dropped)} claim(s) dropped** from BEFORE that do not appear in AFTER:\n\n")
        for claim in dropped:
            lines_out.append(f"- `{claim}` — WARNING: claim dropped\n")
        if strict_claims:
            lines_out.append(
                "\n> STRICT MODE: build fails because claims were dropped. "
                "Restore the missing claims before replacing the draft.\n"
            )

    diff_md = "".join(lines_out)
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
