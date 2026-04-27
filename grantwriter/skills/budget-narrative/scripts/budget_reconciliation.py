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
import re
import sys
from pathlib import Path

import openpyxl

# ---------------------------------------------------------------------------
# Unallowable cost list — loaded from references/unallowable-costs-checklist.md
# ---------------------------------------------------------------------------
_SKILL_DIR = Path(__file__).resolve().parents[1]
_CHECKLIST_PATH = _SKILL_DIR / "references" / "unallowable-costs-checklist.md"

# Fallback inline table if the file is absent (keeps tests self-contained)
_FALLBACK_UNALLOWABLE = [
    ("alcohol", "2 CFR 200.423"),
    ("lobbying", "2 CFR 200.450"),
    ("entertainment", "2 CFR 200.438"),
    ("fines", "2 CFR 200.441"),
    ("penalties", "2 CFR 200.441"),
    ("donations", "2 CFR 200.434"),
    ("bad debt", "2 CFR 200.426"),
]


def _load_unallowable() -> list[tuple[str, str]]:
    """Parse the unallowable-costs-checklist.md table.

    Expects a Markdown table with columns: keyword | cfr_citation | why_unallowable
    Returns list of (keyword_lower, cfr_citation) tuples.
    Falls back to _FALLBACK_UNALLOWABLE if the file is missing or unparseable.
    """
    if not _CHECKLIST_PATH.exists():
        return _FALLBACK_UNALLOWABLE

    entries: list[tuple[str, str]] = []
    text = _CHECKLIST_PATH.read_text(encoding="utf-8")
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 2:
            continue
        keyword = parts[0].lower()
        citation = parts[1]
        # Skip header row and separator rows
        if not keyword or keyword.startswith("-") or keyword == "keyword":
            continue
        if citation and not citation.startswith("-"):
            entries.append((keyword, citation))

    return entries if entries else _FALLBACK_UNALLOWABLE


# ---------------------------------------------------------------------------
# xlsx helpers
# ---------------------------------------------------------------------------

def _safe_float(val) -> float:
    """Convert a cell value to float, returning 0.0 on failure."""
    if val is None:
        return 0.0
    try:
        return float(val)
    except (TypeError, ValueError):
        return 0.0


def _parse_budget_sheet(xlsx_path: Path) -> tuple[list[dict], float | None]:
    """Return (line_items, total_cell_value) from the Budget sheet.

    line_items: list of dicts with line_id, category, description, amount.
      amount is computed as Quantity (col D) * Unit Cost (col E) from pass 1,
      so it is correct even when the formula engine has not run.

    total_cell_value: the last-saved value from the TOTAL row's Amount cell
      (col F), read via data_only=True. If the workbook was saved after
      recalculation, this equals sum(D*E). If the TOTAL cell was hardcoded
      to a wrong value, this will differ, triggering arithmetic_discrepancy.
      Returns None if no TOTAL row is found or the cell has no cached value.

    Two-pass pattern per upstream xlsx skill delegation:
      Pass 1 (data_only=False): identify total row via SUM formula; read D/E.
      Pass 2 (data_only=True):  read TOTAL cell's cached numeric value.
    """
    # Pass 1: formula pass — find total row and read D/E
    wb_f = openpyxl.load_workbook(str(xlsx_path), data_only=False)
    ws_f = wb_f["Budget"]

    total_row_idx: int | None = None
    # Map row_number -> (line_id, category, description, qty, unit_cost)
    row_data: dict[int, tuple] = {}

    for row in ws_f.iter_rows(min_row=2):
        rnum = row[0].row
        f_cell = row[5]  # column F
        # Detect total row: cell F has SUM formula OR cell B has "TOTAL" text
        is_total = False
        if f_cell.value and isinstance(f_cell.value, str) and "SUM" in f_cell.value.upper():
            is_total = True
        b_val = row[1].value
        if isinstance(b_val, str) and "TOTAL" in b_val.upper():
            is_total = True

        if is_total:
            total_row_idx = rnum
            continue

        line_id = row[0].value
        category = row[1].value
        description = row[2].value
        qty = _safe_float(row[3].value)   # column D
        unit_cost = _safe_float(row[4].value)  # column E

        if not line_id and not description:
            continue

        row_data[rnum] = (
            str(line_id or ""),
            str(category or ""),
            str(description or ""),
            qty,
            unit_cost,
        )

    wb_f.close()

    # Pass 2: data_only pass — read TOTAL cell cached value
    total_cell_value: float | None = None
    if total_row_idx is not None:
        wb_v = openpyxl.load_workbook(str(xlsx_path), data_only=True)
        ws_v = wb_v["Budget"]
        total_f_cell = ws_v.cell(row=total_row_idx, column=6)
        raw = total_f_cell.value
        if raw is not None:
            try:
                total_cell_value = float(raw)
            except (TypeError, ValueError):
                pass
        wb_v.close()

    # Build line items using D*E from pass 1
    line_items: list[dict] = []
    for rnum in sorted(row_data):
        line_id, category, description, qty, unit_cost = row_data[rnum]
        amount = round(qty * unit_cost, 2)
        line_items.append({
            "line_id": line_id,
            "category": category,
            "description": description,
            "amount": amount,
        })

    return line_items, total_cell_value


# ---------------------------------------------------------------------------
# Narrative search helpers
# ---------------------------------------------------------------------------

def _currency_variants(amount: float) -> list[str]:
    """Return formatted strings for an amount that might appear in a narrative."""
    whole = int(round(amount))
    return [
        f"${amount:,.2f}",
        f"${whole:,}",
        f"${amount:.2f}",
        f"${whole}",
    ]


def _line_referenced(description: str, amount: float, narrative: str) -> bool:
    """Return True if description text or formatted amount appears in the narrative."""
    # Check description substring (case-insensitive, strip parentheticals for flexibility)
    desc_core = re.sub(r'\(.*?\)', '', description).strip().lower()
    if len(desc_core) > 5 and desc_core in narrative.lower():
        return True
    if description.lower() in narrative.lower():
        return True
    # Check currency amount variants
    for variant in _currency_variants(amount):
        if variant in narrative:
            return True
    return False


# ---------------------------------------------------------------------------
# Main reconciliation logic
# ---------------------------------------------------------------------------

def reconcile(xlsx_path: Path, narrative_path: Path) -> dict:
    """Run full reconciliation and return a BudgetNarrative-shaped dict."""
    line_items_raw, total_cell_value = _parse_budget_sheet(xlsx_path)
    narrative = narrative_path.read_text(encoding="utf-8")
    unallowable_table = _load_unallowable()

    findings: list[str] = []
    line_items_out: list[dict] = []

    computed_sum = round(sum(item["amount"] for item in line_items_raw), 2)

    for item in line_items_raw:
        desc = item["description"]
        amount = item["amount"]
        line_id = item["line_id"]

        referenced = _line_referenced(desc, amount, narrative)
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

    # Arithmetic check: compare sum of D*E across lines vs TOTAL cell cached value
    if total_cell_value is not None:
        diff = abs(total_cell_value - computed_sum)
        if diff > 1.0:
            findings.append(
                f"arithmetic_discrepancy: TOTAL cell value "
                f"${total_cell_value:,.2f} differs from sum of line amounts "
                f"${computed_sum:,.2f} by ${diff:,.2f}"
            )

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
