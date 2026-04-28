"""indicator_feasibility_check.py — Feasibility check for proposed indicators.

Evaluates each indicator's instrument against the organization's declared
capacity level and flags over-reach before HITL acceptance.

Usage:
    uv run python skills/outcome-framework-design/scripts/indicator_feasibility_check.py \\
        --capacity <small|mid|large> \\
        --indicators <file> \\
        [--json] \\
        [--out <path>]

Arguments:
    --capacity      Organizational capacity level: small, mid, or large.
    --indicators    Path to indicators file. Accepts:
                      - JSON array of indicator objects
                      - JSON object with "indicators" key
                      - YAML array or object with "indicators" key
                      - Markdown file with YAML frontmatter containing "indicators"
    --json          Emit structured JSON output instead of human-readable text.
    --out           Write output to this file path instead of stdout.

Exit codes:
    0   No over_reach indicators found (feasible or stretch ratings only).
    1   One or more indicators rated over_reach, OR a usage/parse error.

Each indicator object must have at least:
    instrument  (str)  — key looked up in the feasibility matrix
    id          (str)  — used in output; falls back to index if absent
    name        (str)  — used in human-readable output; falls back to instrument

Output (--json):
    {
      "capacity": "mid",
      "indicator_count": 4,
      "over_reach_count": 1,
      "results": [
        {
          "id": "pre-post-academic",
          "name": "Pre/post academic standing survey",
          "instrument": "pre_post_survey",
          "feasibility_rating": "feasible",
          "min_tier_required": "mid"
        },
        ...
      ],
      "verdict": "PASS" | "FAIL"
    }
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Idempotent sys.path insert so the script runs from any working directory
_SKILL_SCRIPTS = Path(__file__).resolve().parent
if str(_SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SKILL_SCRIPTS))

from _outcome_utils import (  # noqa: E402
    FEASIBILITY_MATRIX,
    CAPACITY_TIERS,
    compute_feasibility_rating,
    load_indicators,
)


def _min_tier_for(instrument: str) -> str:
    return FEASIBILITY_MATRIX.get(instrument, "small")


def run_check(
    capacity: str,
    indicators_path: Path,
) -> tuple[list[dict], bool]:
    """Run feasibility check and return (results, has_over_reach).

    Args:
        capacity: Org capacity level string.
        indicators_path: Path to indicators file.

    Returns:
        A tuple (results, has_over_reach) where results is a list of per-indicator
        rating dicts and has_over_reach is True if any indicator is over_reach.
    """
    if capacity not in CAPACITY_TIERS:
        raise ValueError(
            f"Invalid capacity {capacity!r}. Must be one of: {CAPACITY_TIERS}"
        )

    raw_indicators = load_indicators(indicators_path)
    results: list[dict] = []
    has_over_reach = False

    for idx, ind in enumerate(raw_indicators):
        instrument = ind.get("instrument", "")
        ind_id = ind.get("id", f"indicator-{idx}")
        ind_name = ind.get("name", instrument or f"indicator-{idx}")

        if not instrument:
            rating = "feasible"
            min_tier = "small"
        else:
            rating = compute_feasibility_rating(capacity, instrument)
            min_tier = _min_tier_for(instrument)

        if rating == "over_reach":
            has_over_reach = True

        results.append(
            {
                "id": ind_id,
                "name": ind_name,
                "instrument": instrument,
                "feasibility_rating": rating,
                "min_tier_required": min_tier,
            }
        )

    return results, has_over_reach


def _human_output(capacity: str, results: list[dict]) -> str:
    """Format results as human-readable text."""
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


def _json_output(capacity: str, results: list[dict]) -> str:
    """Format results as JSON."""
    over_reach = [r for r in results if r["feasibility_rating"] == "over_reach"]
    payload = {
        "capacity": capacity,
        "indicator_count": len(results),
        "over_reach_count": len(over_reach),
        "results": results,
        "verdict": "FAIL" if over_reach else "PASS",
    }
    return json.dumps(payload, indent=2)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check indicator feasibility against org capacity level.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--capacity",
        required=True,
        choices=CAPACITY_TIERS,
        help="Organizational capacity level.",
    )
    parser.add_argument(
        "--indicators",
        required=True,
        type=Path,
        help="Path to indicators file (JSON, YAML, or Markdown with YAML frontmatter).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Emit structured JSON output.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Write output to this file path instead of stdout.",
    )

    args = parser.parse_args(argv)

    try:
        results, has_over_reach = run_check(args.capacity, args.indicators)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.json_output:
        output = _json_output(args.capacity, results)
    else:
        output = _human_output(args.capacity, results)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")
    else:
        print(output)

    return 1 if has_over_reach else 0


if __name__ == "__main__":
    sys.exit(main())
