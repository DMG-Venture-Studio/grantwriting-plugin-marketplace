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

import openpyxl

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

def _read_indirect_sheet(xlsx_path: Path, direct_total: float) -> tuple[float, dict]:
    """Read the Indirect sheet (if present) and return (indirect_amount, indirect_calc).

    The Indirect sheet written by _build_examples.py has this layout:
      Row 1: title header
      Row 3, col B: NICRA rate (literal decimal, e.g. 0.11)
      Row 4, col B: Direct Cost Base (formula =Budget!F<n>)
      Row 5, col B: Computed Indirect (formula =B3*B4)
      Row 6, col B: Total Project Budget (formula =B4+B5)

    Because rows 4-6 contain formulas, openpyxl data_only=True returns None for
    them. We therefore read the rate literal from row 3 (data_only=False) and
    compute indirect ourselves from direct_total * rate.
    """
    indirect_calc = {
        "direct_base": float(direct_total),
        "rate": 0.0,
        "computed_indirect": 0.0,
        "nicra_rate": False,
    }
    wb = openpyxl.load_workbook(str(xlsx_path), data_only=False)
    if "Indirect" not in wb.sheetnames:
        wb.close()
        return 0.0, indirect_calc

    isheet = wb["Indirect"]
    try:
        # Row 3, col B (column 2): NICRA rate literal
        rate_val = isheet.cell(row=3, column=2).value
        rate = float(rate_val) if rate_val is not None else 0.0
        # Row 8 contains a note about the NICRA agreement — presence of rate > 0
        # on row 3 with a NICRA note implies nicra_rate=True for this sheet layout.
        nicra = rate > 0.0
        computed = round(float(direct_total) * rate, 2)
        indirect_calc = {
            "direct_base": float(direct_total),
            "rate": rate,
            "computed_indirect": computed,
            "nicra_rate": nicra,
        }
        wb.close()
        return computed, indirect_calc
    except (TypeError, ValueError):
        wb.close()
        return 0.0, indirect_calc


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
        for entry in unallowable_table:
            keyword = entry["keyword"]
            citation = entry["cfr_citation"]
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
    # arithmetic_warning findings keep status "clean" — they are informational.
    # Hard findings (unreferenced_line, unallowable, arithmetic_discrepancy) set
    # status to "discrepancies".
    hard_findings = [f for f in findings if not f.startswith("arithmetic_warning")]
    status = "clean" if not hard_findings else "discrepancies"

    indirect, indirect_calc = _read_indirect_sheet(xlsx_path, computed_sum)

    return {
        "program_ref": "",
        "funder_ref": "",
        "cost_principle": "2cfr200_federal",
        "version": "0.1.0",
        "created_at": "2026-04-01T00:00:00Z",
        "total_direct_costs": float(computed_sum),
        "total_indirect_costs": float(indirect),
        "total_budget": float(computed_sum + indirect),
        "indirect_cost_calc": indirect_calc,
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

    try:
        result = reconcile(args.xlsx_path, args.narrative_path)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    out_json = json.dumps(result, indent=2)
    if args.out:
        args.out.write_text(out_json, encoding="utf-8")
        print(f"Wrote reconciliation output to: {args.out}")

    status = result["reconciliation_status"]
    findings = result["reconciliation_findings"]

    print(f"Status: {status}", file=sys.stderr)
    for f in findings:
        print(f"  FINDING: {f}", file=sys.stderr)
    if not args.out:
        print(out_json)

    return 0 if status == "clean" else 1


if __name__ == "__main__":
    sys.exit(main())
