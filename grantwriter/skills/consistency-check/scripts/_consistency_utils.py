"""_consistency_utils.py — Shared helpers for consistency-check scripts.

No line-count limit applies to this module.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Re-export FK grade from drafting utils (avoids duplicate implementation)
# ---------------------------------------------------------------------------

import sys

_DRAFTING_SCRIPTS = Path(__file__).resolve().parents[3] / "proposal-drafting" / "scripts"
if str(_DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_DRAFTING_SCRIPTS))

from _drafting_utils import flesch_kincaid_grade as compute_fk_grade  # noqa: F401

# ---------------------------------------------------------------------------
# Numeric extraction from claim objects
# ---------------------------------------------------------------------------

_UNIT_ALTERNATION = (
    r"families|family|youth|young people|students|clients|participants|"
    r"residents|individuals|people|patients|households|organizations|"
    r"volunteers|mentors|mentees|children|adults|seniors|members|"
    r"staff|employees|programs|sites|schools|hours|sessions|days|weeks|"
    r"months|years|dollars|percent|grants|awards|proposals|matches"
)

_NUMERIC_PAIR_RE = re.compile(
    r"\b(\d{1,3}(?:,\d{3})*|\d+)\s*(" + _UNIT_ALTERNATION + r")",
    re.IGNORECASE,
)

_TEMPORAL_TOPIC_WORDS = re.compile(
    r"\b(?:in|since|as of|by|from|through|until|starting|beginning)\s+(\d{4})\b",
    re.IGNORECASE,
)


def parse_number(value: str) -> float:
    """Parse a number string, stripping commas."""
    return float(value.replace(",", "").strip())


def extract_numeric_claims(
    claims: list[dict],
) -> list[tuple[str, float, str]]:
    """Return list of (unit_word, numeric_value, source_passage) from claim objects."""
    results: list[tuple[str, float, str]] = []
    for c in claims:
        if c.get("claim_type") not in ("numeric",):
            continue
        passage = c.get("claim", "")
        for m in _NUMERIC_PAIR_RE.finditer(passage):
            raw_num = m.group(1)
            unit = m.group(2).lower()
            try:
                num = parse_number(raw_num)
            except ValueError:
                continue
            results.append((unit, num, passage))
    return results


def extract_temporal_claims(
    claims: list[dict],
) -> list[tuple[str, int, str]]:
    """Return list of (topic_key, year, source_passage) for temporal claims.

    topic_key is a simple slug derived from the claim passage to help
    cross-app matching. Year must be 4-digit.
    """
    results: list[tuple[str, int, str]] = []
    for c in claims:
        if c.get("claim_type") not in ("temporal",):
            continue
        passage = c.get("claim", "")
        for m in _TEMPORAL_TOPIC_WORDS.finditer(passage):
            year = int(m.group(1))
            # Build a topic key: first alphabetic word before the year marker
            prefix = passage[: m.start()].strip()
            words = re.findall(r"[a-zA-Z]{4,}", prefix)
            topic = words[-1].lower() if words else "year"
            results.append((topic, year, passage))
    return results


def numeric_severity(pct_diff: float) -> str:
    """Map percent difference to severity string."""
    if pct_diff > 0.50:
        return "high"
    if pct_diff >= 0.10:
        return "medium"
    return "low"


def load_manifest(app_dir: Path) -> dict:
    """Load manifest.json from an application directory.

    Returns empty dict if file is absent or malformed.
    """
    manifest_path = app_dir / "manifest.json"
    if not manifest_path.exists():
        return {}
    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}
