"""budget_reconciliation.py — reconcile an xlsx budget against a narrative markdown.

CLI:
    uv run python skills/budget-narrative/scripts/budget_reconciliation.py \\
        <xlsx-path> <narrative-md-path> [--out <json-path>]

Exit 0 if no findings (status: clean).
Exit 1 if any findings (status: discrepancies).

HEURISTIC v0.1: line-item referencing is checked by simple substring search on
description text and formatted currency amount. Production usage would have
Claude perform richer narrative-to-budget alignment with semantic reasoning.

Two-pass openpyxl pattern (delegate to upstream xlsx skill):
  Pass 1: load_workbook(data_only=False) — read formula strings to identify the
    TOTAL row (which has a SUM formula in column F) and read Quantity/UnitCost
    columns D and E directly as numeric literals.
  Pass 2: load_workbook(data_only=True) — read the TOTAL row's Amount cell (col F)
    as a cached computed value, if available. If the cell contains a hardcoded
    wrong value (not recomputed by a spreadsheet engine), it will differ from the
    sum of D*E across all line rows, triggering an arithmetic_discrepancy finding.

Both passes are needed because:
  - Pass 1 identifies the TOTAL row and supplies D/E numeric values regardless
    of whether the formula engine has run.
  - Pass 2 retrieves the TOTAL cell's last-saved value, which is what an auditor
    sees if they open the file without recalculating. If that saved value differs
    from the correct arithmetic (sum of D*E), it is a discrepancy.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _budget_utils import (  # noqa: E402
    compute_totals_discrepancy,
    line_referenced,
    load_unallowable,
    parse_budget_sheet,
)


# ---------------------------------------------------------------------------
# Main reconciliation logic
# ---------------------------------------------------------------------------

def reconcile(xlsx_path: Path, narrative_path: Path) -> dict:
    """Run full reconciliation and return a BudgetNarrative-shaped dict."""
    line_items_raw, total_cell_value = parse_budget_sheet(xlsx_path)
    narrative = narrative_path.read_text(encoding="utf-8")
    unallowable_table = load_unallowable()

    findings: list[str] = []
    line_items_out: list[dict] = []

    computed_sum, total_findings = compute_totals_discrepancy(line_items_raw, total_cell_value)
    # Total findings appended after per-line loop below

    for item in line_items_raw:
        desc = item["description"]
        amount = item["amount"]
        line_id = item["line_id"]

        referenced = line_referenced(desc, amount, narrative)
        if not referenced:
            findings.append(
                f"unreferenced_line: {line_id!r} ({desc!r}, ${amount:,.2f}) "
                f"not found in narrative"
            )

        unallowable = False
        cfr_citation: str | None = None
        desc_lower = desc.lower()
        for keyword, citation in unallowable_table:
            if keyword in desc_lower:
                unallowable = True
                cfr_citation = citation
                findings.append(
                    f"unallowable: {line_id!r} ({desc!r}) matches keyword "
                    f"{keyword!r} per {citation}"
                )
                break

        line_items_out.append({
            "line_id": line_id,
            "category": item["category"],
            "description": desc,
            "amount": amount,
            "narrative": "",
            "referenced_in_program_narrative": referenced,
            "unallowable_flag": unallowable,
            "cfr_citation": cfr_citation,
        })

    findings.extend(total_findings)
    status = "clean" if not findings else "discrepancies"

    return {
        "program_ref": "",
        "funder_ref": "",
        "cost_principle": "2cfr200_federal",
        "version": "0.1.0",
        "created_at": "2026-04-01T00:00:00Z",
        "total_direct_costs": computed_sum,
        "total_indirect_costs": 0.0,
        "total_budget": computed_sum,
        "indirect_cost_calc": {
            "direct_base": computed_sum,
            "rate": 0.0,
            "computed_indirect": 0.0,
            "nicra_rate": False,
        },
        "line_items": line_items_out,
        "reconciliation_status": status,
        "reconciliation_findings": findings,
    }


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(
        description="Reconcile an xlsx budget against a narrative markdown."
    )
    parser.add_argument("xlsx_path", type=Path, help="Path to the budget .xlsx file.")
    parser.add_argument("narrative_path", type=Path, help="Path to the narrative .md file.")
    parser.add_argument("--out", type=Path, default=None,
                        help="Optional path to write the JSON reconciliation output.")
    args = parser.parse_args()

    result = reconcile(args.xlsx_path, args.narrative_path)

    out_json = json.dumps(result, indent=2)
    if args.out:
        args.out.write_text(out_json, encoding="utf-8")
        print(f"Wrote reconciliation output to: {args.out}")

    status = result["reconciliation_status"]
    findings = result["reconciliation_findings"]

    if findings:
        print(f"Status: {status}", file=sys.stderr)
        for f in findings:
            print(f"  FINDING: {f}", file=sys.stderr)
        if not args.out:
            print(out_json)
        return 1

    print(f"Status: {status}", file=sys.stderr)
    if not args.out:
        print(out_json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
