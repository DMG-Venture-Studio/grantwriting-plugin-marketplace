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


def check_indirect(
    direct_base: float,
    rate: float,
    computed_indirect: float,
    nicra: bool,
) -> tuple[int, list[str], list[str]]:
    """Validate indirect cost arithmetic.

    Returns (exit_code, findings, warnings).
    exit_code: 0 = OK, 1 = arithmetic discrepancy.
    findings: list of error strings (non-empty means exit 1).
    warnings: list of advisory strings (do not affect exit code).
    """
    findings: list[str] = []
    warnings: list[str] = []

    expected = round(direct_base * rate, 2)
    diff = abs(expected - computed_indirect)

    if diff > 1.0:
        findings.append(
            f"arithmetic_discrepancy: expected indirect cost "
            f"${expected:,.2f} (${direct_base:,.2f} x {rate:.4f}) but "
            f"declared ${computed_indirect:,.2f}; discrepancy is ${diff:,.2f}"
        )

    if not nicra:
        de_minimis_rate = 0.10
        if rate <= de_minimis_rate:
            warnings.append(
                f"NOTE: rate {rate:.2%} is at or below the 2 CFR 200.414 de minimis "
                f"rate of 10%. Organizations without a NICRA may apply the de minimis "
                f"rate without further documentation. Consider adding --nicra if a "
                f"federally negotiated rate agreement is on file."
            )
        else:
            warnings.append(
                f"NOTE: rate {rate:.2%} exceeds the 2 CFR 200.414 de minimis rate "
                f"of 10% but --nicra was not set. Rates above 10% require a federally "
                f"negotiated indirect cost rate agreement (NICRA) or a pass-through "
                f"entity-approved rate. Provide NICRA documentation with this budget."
            )

    exit_code = 1 if findings else 0
    return exit_code, findings, warnings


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

    exit_code, findings, warnings = check_indirect(
        direct_base=args.direct_base,
        rate=args.rate,
        computed_indirect=args.computed_indirect,
        nicra=args.nicra,
    )

    expected = round(args.direct_base * args.rate, 2)
    print(
        f"Indirect check: base=${args.direct_base:,.2f}, rate={args.rate:.4f}, "
        f"expected=${expected:,.2f}, declared=${args.computed_indirect:,.2f}"
    )

    for warning in warnings:
        print(warning)

    if findings:
        for finding in findings:
            print(f"FINDING: {finding}", file=sys.stderr)
        return 1

    print("OK: indirect cost arithmetic verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
