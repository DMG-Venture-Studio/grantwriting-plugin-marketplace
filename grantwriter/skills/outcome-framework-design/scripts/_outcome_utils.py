"""_outcome_utils.py — Shared utilities for outcome-framework-design scripts.

Provides:
  - CAPACITY_TIERS: ordered list of capacity tier names (index = numeric level)
  - FEASIBILITY_MATRIX: instrument -> minimum capacity tier required for 'feasible'
  - compute_feasibility_rating: given org capacity + instrument, return rating string
  - load_indicators: load indicators from JSON, YAML, or .md with YAML frontmatter
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Capacity tier ordering (index 0 = lowest)
# ---------------------------------------------------------------------------

CAPACITY_TIERS: list[str] = ["small", "mid", "large"]


def _tier_index(tier: str) -> int:
    """Return integer index of a capacity tier, raising ValueError if unknown."""
    try:
        return CAPACITY_TIERS.index(tier)
    except ValueError:
        raise ValueError(
            f"Unknown capacity tier {tier!r}. Must be one of: {CAPACITY_TIERS}"
        )


# ---------------------------------------------------------------------------
# Feasibility matrix
# instrument -> minimum capacity tier required to rate as 'feasible'
# ---------------------------------------------------------------------------
# Rules:
#   If org capacity index >= instrument requirement index -> feasible
#   If org capacity index == requirement index - 1       -> stretch
#   If org capacity index <= requirement index - 2       -> over_reach
#
# Instruments not explicitly listed default to 'small' (any org can collect).
# ---------------------------------------------------------------------------

FEASIBILITY_MATRIX: dict[str, str] = {
    # ---- collectible at small capacity ----
    "attendance_log":                "small",
    "program_participation_data":    "small",
    "sign_in_sheet":                 "small",
    "case_note":                     "small",
    "administrative_data":           "small",
    "intake_form":                   "small",
    "service_log":                   "small",
    "staff_observation":             "small",
    "referral_tracking":             "small",
    # ---- collectible at mid capacity ----
    "pre_post_survey":               "mid",
    "validated_screener":            "mid",
    "follow_up_survey":              "mid",
    "phone_interview":               "mid",
    "focus_group":                   "mid",
    "administrative_data_match":     "mid",
    "standardized_assessment":       "mid",
    # ---- collectible at large capacity only ----
    "external_data_match":           "large",
    "randomized_controlled_trial":   "large",
    "quasi_experimental_design":     "large",
    "longitudinal_5yr_followup":     "large",
    "propensity_score_matching":     "large",
    "population_level_data":         "large",
    "biomarker_collection":          "large",
}

# Default for instruments not in the matrix
_DEFAULT_MIN_TIER = "small"


def compute_feasibility_rating(org_capacity: str, instrument: str) -> str:
    """Return 'feasible', 'stretch', or 'over_reach' for the given instrument.

    Args:
        org_capacity: One of 'small', 'mid', 'large'.
        instrument: Instrument key (checked against FEASIBILITY_MATRIX; unknown
                    instruments default to 'small' requirement).

    Returns:
        'feasible'   if org capacity index >= required index
        'stretch'    if org capacity index == required index - 1
        'over_reach' if org capacity index <= required index - 2
    """
    min_tier = FEASIBILITY_MATRIX.get(instrument, _DEFAULT_MIN_TIER)
    org_idx = _tier_index(org_capacity)
    req_idx = _tier_index(min_tier)
    gap = req_idx - org_idx
    if gap <= 0:
        return "feasible"
    elif gap == 1:
        return "stretch"
    else:
        return "over_reach"


# ---------------------------------------------------------------------------
# Indicator loader
# ---------------------------------------------------------------------------

def load_indicators(path: Path) -> list[dict[str, Any]]:
    """Load indicators from a JSON, YAML, or Markdown (YAML frontmatter) file.

    Accepted shapes:
      - JSON array of indicator objects.
      - JSON object with an "indicators" key holding an array.
      - YAML array of indicator objects.
      - YAML object with an "indicators" key holding an array.
      - Markdown file with YAML frontmatter containing "indicators" key.

    Each indicator object must have at least an "instrument" key; other fields
    are passed through unchanged.

    Raises:
        ValueError: If the file cannot be parsed or no indicators list is found.
        FileNotFoundError: If the path does not exist.
    """
    if not path.exists():
        raise FileNotFoundError(f"Indicator file not found: {path}")

    text = path.read_text(encoding="utf-8")
    suffix = path.suffix.lower()

    # --- Markdown with YAML frontmatter ---
    if suffix in (".md", ".markdown"):
        return _load_from_markdown(text, path)

    # --- JSON ---
    if suffix == ".json":
        return _load_from_json(text, path)

    # --- YAML ---
    return _load_from_yaml(text, path)


def _load_from_markdown(text: str, path: Path) -> list[dict[str, Any]]:
    """Extract YAML frontmatter from a Markdown file and load indicators."""
    _ensure_yaml()
    import yaml  # noqa: PLC0415  (deferred)

    if not text.startswith("---"):
        raise ValueError(f"{path}: Markdown file has no YAML frontmatter (expected ---)")
    end = text.find("\n---", 3)
    if end == -1:
        raise ValueError(f"{path}: Markdown file frontmatter not closed (missing closing ---)")
    yaml_block = text[3:end]
    try:
        data = yaml.safe_load(yaml_block)
    except Exception as exc:
        raise ValueError(f"{path}: YAML frontmatter parse error: {exc}") from exc
    return _extract_indicators(data, path)


def _load_from_json(text: str, path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: JSON parse error: {exc}") from exc
    return _extract_indicators(data, path)


def _load_from_yaml(text: str, path: Path) -> list[dict[str, Any]]:
    _ensure_yaml()
    import yaml  # noqa: PLC0415

    try:
        data = yaml.safe_load(text)
    except Exception as exc:
        raise ValueError(f"{path}: YAML parse error: {exc}") from exc
    return _extract_indicators(data, path)


def _extract_indicators(data: Any, path: Path) -> list[dict[str, Any]]:
    """Pull the indicators list out of parsed data (list or dict)."""
    if isinstance(data, list):
        indicators = data
    elif isinstance(data, dict):
        indicators = data.get("indicators")
        if indicators is None:
            raise ValueError(
                f"{path}: No 'indicators' key found in parsed data. "
                f"Keys present: {list(data.keys())}"
            )
    else:
        raise ValueError(
            f"{path}: Expected a list or dict at the top level, got {type(data).__name__}"
        )

    if not isinstance(indicators, list):
        raise ValueError(
            f"{path}: 'indicators' value must be a list, got {type(indicators).__name__}"
        )

    return indicators  # type: ignore[return-value]


def _ensure_yaml() -> None:
    """Raise ImportError with a helpful message if PyYAML is not installed."""
    try:
        import yaml  # noqa: F401, PLC0415
    except ImportError:
        raise ImportError(
            "PyYAML is required for YAML/Markdown indicator files. "
            "Install with: uv add pyyaml"
        )


# ---------------------------------------------------------------------------
# Human-readable output formatter
# ---------------------------------------------------------------------------

def human_output(capacity: str, results: list[dict]) -> str:
    """Format feasibility check results as human-readable text.

    Args:
        capacity: Org capacity level string used in the check.
        results: List of per-indicator rating dicts as returned by run_check.

    Returns:
        A multi-line string suitable for printing to stdout.
    """
    lines: list[str] = []
    lines.append(f"Capacity level: {capacity}")
    lines.append(f"Indicators evaluated: {len(results)}")
    lines.append("")

    rating_order = {"over_reach": 0, "stretch": 1, "feasible": 2}
    sorted_results = sorted(results, key=lambda r: rating_order.get(r["feasibility_rating"], 9))

    for r in sorted_results:
        flag = "OVER-REACH" if r["feasibility_rating"] == "over_reach" else r["feasibility_rating"].upper()
        lines.append(
            f"  [{flag:10s}] {r['id']} | instrument: {r['instrument']} "
            f"| min_tier: {r['min_tier_required']}"
        )
        if r["name"] and r["name"] != r["instrument"]:
            lines.append(f"              {r['name']}")

    lines.append("")
    over_reach = [r for r in results if r["feasibility_rating"] == "over_reach"]
    if over_reach:
        lines.append(
            f"FAIL: {len(over_reach)} over_reach indicator(s) detected. "
            "Review instrument choices or adjust capacity estimate before HITL accept."
        )
        lines.append("")
        lines.append("Over-reach indicators:")
        for r in over_reach:
            lines.append(
                f"  {r['id']}: instrument={r['instrument']} requires "
                f"capacity>={r['min_tier_required']}, org has {capacity}"
            )
    else:
        lines.append("PASS: All indicators rated feasible or stretch.")

    return "\n".join(lines)
