"""_tone_utils.py — Shared helpers for funder-tone-adaptation scripts.

Provides: claim extraction regexes, extractor function, claims_dropped checker,
and diff rendering / annotation helpers.
"""
from __future__ import annotations

import difflib
import re


# ---------------------------------------------------------------------------
# Claim extraction regexes
# ---------------------------------------------------------------------------

# Match explicit [CLAIM: ...] annotations — captures the inner text
_EXPLICIT_CLAIM = re.compile(r"\[CLAIM:\s*([^\]]+)\]", re.IGNORECASE)

# Match bare numeric claims: integer or decimal number + unit word
# Covers: "1,200 families", "74 percent", "2.1 percent", "18 FTE", "4 part-time"
_NUMERIC_UNIT = re.compile(
    r"\b(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)"
    r"\s+"
    r"(families|youth|people|participants|residents|individuals|clients|"
    r"children|adults|seniors|households|students|staff|volunteers|members|"
    r"patients|programs|sites|years|months|weeks|days|hours|"
    r"FTE|fellows|interns|counties|"
    r"part-time|full-time|"
    r"percent|%|dollars)\b",
    re.IGNORECASE,
)

# Match dollar amounts: $125,000  /  $1.5 million  /  $250 thousand
_DOLLAR_AMOUNT = re.compile(
    r"\$\d{1,3}(?:,\d{3})*(?:\.\d+)?(?:\s+(?:million|thousand|billion))?",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Extractor
# ---------------------------------------------------------------------------

def extract_claims(text: str) -> list[str]:
    """Extract explicit [CLAIM: ...], bare numeric, and dollar-amount claims from text."""
    explicit = [m.group(1).strip() for m in _EXPLICIT_CLAIM.finditer(text)]
    numeric = [m.group(0).strip() for m in _NUMERIC_UNIT.finditer(text)]
    dollars = [m.group(0).strip() for m in _DOLLAR_AMOUNT.finditer(text)]

    # Suppress numeric/dollar matches that are substrings of an explicit claim
    # (prevents double-counting when [CLAIM: 1,200 families] also fires numeric rule)
    all_auto = numeric + dollars
    filtered = [n for n in all_auto if not any(n in e for e in explicit)]

    combined = explicit + filtered

    # Deduplicate while preserving order
    seen: set[str] = set()
    result: list[str] = []
    for c in combined:
        key = c.lower()
        if key not in seen:
            seen.add(key)
            result.append(c)
    return result


# ---------------------------------------------------------------------------
# Claims checker
# ---------------------------------------------------------------------------

def claims_dropped(claims: list[str], after_text: str) -> list[str]:
    """Return the subset of claims not present in after_text (case-insensitive)."""
    after_lower = after_text.lower()
    return [c for c in claims if c.lower() not in after_lower]


# ---------------------------------------------------------------------------
# Diff rendering / annotation helpers
# ---------------------------------------------------------------------------

def render_diff_md(before_text: str, after_text: str, dropped: list[str], strict_claims: bool) -> str:
    """Render an annotated Markdown diff string."""
    before_lines = before_text.splitlines(keepends=True)
    after_lines = after_text.splitlines(keepends=True)

    raw_diff = list(difflib.unified_diff(
        before_lines,
        after_lines,
        fromfile="BEFORE",
        tofile="AFTER",
    ))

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
        if not lines_out[-1].endswith("\n"):
            lines_out.append("\n")
    else:
        lines_out.append("(no changes)\n")

    lines_out.append("```\n")

    if dropped:
        lines_out.append("\n## Claim Preservation Report\n\n")
        lines_out.append(
            f"**{len(dropped)} claim(s) dropped** from BEFORE that do not appear in AFTER:\n\n"
        )
        for claim in dropped:
            lines_out.append(f"- `{claim}` — WARNING: claim dropped\n")
        if strict_claims:
            lines_out.append(
                "\n> STRICT MODE: build fails because claims were dropped. "
                "Restore the missing claims before replacing the draft.\n"
            )

    return "".join(lines_out)
