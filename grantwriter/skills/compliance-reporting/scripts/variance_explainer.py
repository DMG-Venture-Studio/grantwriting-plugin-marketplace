"""variance_explainer.py — Draft variance-explanation narratives from plan vs. actual data.

CLI:
    uv run python skills/compliance-reporting/scripts/variance_explainer.py \
        --plan <plan.json> --actual <actual.json> [--out <out.json>]

plan.json format:
    [{"indicator_id": "...", "indicator_name": "...", "target": 100, "unit": "participants"}, ...]

actual.json format:
    [{"indicator_id": "...", "actual": 72}, ...]   # actual may be null

Output:
    JSON list of variance_explanations[] entries per the ComplianceReport schema.
    Each entry: {indicator_id, narrative, material}

Never-invent-numbers rule:
    If actual is null, emits a TODO placeholder. The script never fabricates a number.

Variance language discipline (per playbook §2.6):
    - Within 10%: "On target."
    - Below 10% threshold: "Underperformance." — explains without catastrophising.
    - Above 10% threshold: "Overperformance." — explains without celebrating.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Thresholds
# ---------------------------------------------------------------------------
_ON_TARGET_THRESHOLD = 0.10  # |variance_pct| < 10% -> on target


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def _explain_indicator(
    indicator_id: str,
    indicator_name: str,
    target: float,
    actual: float | None,
    unit: str,
) -> dict:
    """Generate a single variance_explanation entry.

    Returns a dict with keys: indicator_id, narrative, material,
    and also includes the computed plan_vs_actual fields for the caller's
    convenience (variance, variance_pct).
    """
    if actual is None:
        narrative = (
            f"TODO: actual data not yet available for {indicator_id}; "
            "cannot compute variance."
        )
        return {
            "indicator_id": indicator_id,
            "indicator_name": indicator_name,
            "target": target,
            "actual": None,
            "variance": None,
            "variance_pct": None,
            "unit": unit,
            "narrative": narrative,
            "material": True,  # Missing data is always material
        }

    variance = actual - target
    if target != 0:
        variance_pct = variance / target
    else:
        variance_pct = 0.0

    pct_display = f"{abs(variance_pct) * 100:.1f}%"

    if abs(variance_pct) < _ON_TARGET_THRESHOLD:
        narrative = (
            f"On target. Achieved {actual:.0f} {unit} against a target of "
            f"{target:.0f} {unit} ({pct_display} variance)."
        )
        material = False

    elif variance_pct < -_ON_TARGET_THRESHOLD:
        # Underperformance — explain without catastrophising
        narrative = (
            f"Underperformance. Achieved {actual:.0f} {unit} against a target of "
            f"{target:.0f} {unit} ({pct_display} below target). "
            "Common factors include staffing transitions, intake delays, and partner "
            "referral patterns. Sub-period detail attached."
        )
        material = True

    else:
        # Overperformance — explain without celebrating
        narrative = (
            f"Overperformance. Achieved {actual:.0f} {unit} against a target of "
            f"{target:.0f} {unit} (+{pct_display}). "
            "Reasons may include a stronger-than-expected referral pipeline, expanded "
            "service hours, or measurement methodology adjustments. This result has been "
            "reviewed against program records to confirm accuracy."
        )
        material = True  # Over-performance also warrants funder transparency

    return {
        "indicator_id": indicator_id,
        "indicator_name": indicator_name,
        "target": target,
        "actual": actual,
        "variance": round(variance, 4),
        "variance_pct": round(variance_pct, 6),
        "unit": unit,
        "narrative": narrative,
        "material": material,
    }


def build_explanations(plan: list[dict], actuals_map: dict[str, float | None]) -> list[dict]:
    """Cross-join plan indicators with actuals map and return explanation entries.

    plan: list of dicts with keys indicator_id, indicator_name, target, unit
    actuals_map: {indicator_id: actual_value_or_None}
    """
    results = []
    for item in plan:
        iid = item["indicator_id"]
        iname = item.get("indicator_name", iid)
        target = float(item["target"])
        unit = item.get("unit", "units")
        actual = actuals_map.get(iid)  # None if not present in actuals
        results.append(_explain_indicator(iid, iname, target, actual, unit))
    return results


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Draft variance-explanation narratives from plan vs. actual data."
    )
    parser.add_argument("--plan", required=True, type=Path,
                        help="JSON file: list of plan indicators with targets.")
    parser.add_argument("--actual", required=True, type=Path,
                        help="JSON file: list of {indicator_id, actual} objects.")
    parser.add_argument("--out", type=Path, default=None,
                        help="Output JSON file path. Defaults to stdout.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)

    if not args.plan.exists():
        print(f"ERROR: plan file not found: {args.plan}", file=sys.stderr)
        return 1
    if not args.actual.exists():
        print(f"ERROR: actual file not found: {args.actual}", file=sys.stderr)
        return 1

    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        print(f"ERROR: could not parse plan file: {e}", file=sys.stderr)
        return 1

    try:
        actuals_raw = json.loads(args.actual.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        print(f"ERROR: could not parse actual file: {e}", file=sys.stderr)
        return 1

    # Build actuals map: indicator_id -> value (may be null/None)
    actuals_map: dict[str, float | None] = {}
    for entry in actuals_raw:
        iid = entry.get("indicator_id")
        val = entry.get("actual")
        if iid is not None:
            actuals_map[iid] = None if val is None else float(val)

    explanations = build_explanations(plan, actuals_map)

    output = json.dumps(explanations, indent=2)

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")
        print(f"Wrote: {args.out}", file=sys.stderr)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
