"""indirect_cost_check.py — validate indirect cost arithmetic against a declared rate.

CLI:
    uv run python skills/budget-narrative/scripts/indirect_cost_check.py \\
        --direct-base <amount> --rate <decimal> --computed-indirect <amount> \\
        [--nicra]

Exit 0 if arithmetic is correct (within $1.00 tolerance).
Exit 1 if arithmetic discrepancy exceeds $1.00.

Per 2 CFR 200.414:
  - Organizations with a federally negotiated indirect cost rate (NICRA) must
    use that rate and document it with their cognizant federal agency agreement.
  - Organizations without a NICRA may use the de minimis rate of 10%.
  - Using a rate above 10% without a NICRA requires separate documentation.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _budget_utils import check_indirect_arithmetic, de_minimis_warning  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate indirect cost arithmetic against a declared rate."
    )
    parser.add_argument(
        "--direct-base", type=float, required=True,
        help="Direct cost base used in the indirect calculation.",
    )
    parser.add_argument(
        "--rate", type=float, required=True,
        help="Indirect cost rate as a decimal (e.g. 0.10 for 10%%).",
    )
    parser.add_argument(
        "--computed-indirect", type=float, required=True,
        help="Declared computed indirect cost in the budget.",
    )
    parser.add_argument(
        "--nicra", action="store_true", default=False,
        help="Set if the rate comes from a federally negotiated indirect cost "
             "rate agreement (NICRA).",
    )
    args = parser.parse_args()

    expected, findings = check_indirect_arithmetic(
        direct_base=args.direct_base,
        rate=args.rate,
        computed_indirect=args.computed_indirect,
    )

    print(
        f"Indirect check: base=${args.direct_base:,.2f}, rate={args.rate:.4f}, "
        f"expected=${expected:,.2f}, declared=${args.computed_indirect:,.2f}"
    )

    if not args.nicra:
        print(de_minimis_warning(args.rate))

    if findings:
        for finding in findings:
            print(f"FINDING: {finding}", file=sys.stderr)
        return 1

    print("OK: indirect cost arithmetic verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
