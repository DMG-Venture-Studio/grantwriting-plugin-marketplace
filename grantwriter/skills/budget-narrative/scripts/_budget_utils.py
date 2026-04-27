"""_budget_utils.py — shared helpers for budget-narrative scripts.

Not a CLI tool. Imported by budget_reconciliation.py and indirect_cost_check.py.
"""
from __future__ import annotations

import re
from pathlib import Path

import openpyxl

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_SKILL_DIR = Path(__file__).resolve().parents[1]
_CHECKLIST_PATH = _SKILL_DIR / "references" / "unallowable-costs-checklist.md"

# ---------------------------------------------------------------------------
# Unallowable cost list
# ---------------------------------------------------------------------------

# Fallback inline table if the file is absent (keeps tests self-contained)
_FALLBACK_UNALLOWABLE = [
    {"keyword": "alcohol", "cfr_citation": "2 CFR 200.423", "why": ""},
    {"keyword": "lobbying", "cfr_citation": "2 CFR 200.450", "why": ""},
    {"keyword": "entertainment", "cfr_citation": "2 CFR 200.438", "why": ""},
    {"keyword": "fines", "cfr_citation": "2 CFR 200.441", "why": ""},
    {"keyword": "penalties", "cfr_citation": "2 CFR 200.441", "why": ""},
    {"keyword": "donations", "cfr_citation": "2 CFR 200.434", "why": ""},
    {"keyword": "bad debt", "cfr_citation": "2 CFR 200.426", "why": ""},
]


def load_unallowable() -> list[dict]:
    """Parse the unallowable-costs-checklist.md table.

    Expects a Markdown table with columns: keyword | cfr_citation | why_unallowable
    Returns list of dicts with keys: keyword (lowercased), cfr_citation, why.
    Falls back to _FALLBACK_UNALLOWABLE if the file is missing or unparseable.

    Column positions are resolved by header name, not by index, so inserting a
    column into the checklist table will not silently produce wrong citations.
    """
    if not _CHECKLIST_PATH.exists():
        return _FALLBACK_UNALLOWABLE

    rows: list[dict] = []
    text = _CHECKLIST_PATH.read_text(encoding="utf-8")
    headers: dict[str, int] | None = None
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        # Skip alignment/separator rows (only contain |, -, :, space)
        if all(c in "|-: " for c in line):
            continue
        parts = [c.strip() for c in line.strip("|").split("|")]
        if headers is None:
            headers = {h.lower(): i for i, h in enumerate(parts)}
            continue
        if "keyword" not in headers or "cfr_citation" not in headers:
            continue
        kw_idx = headers["keyword"]
        cf_idx = headers["cfr_citation"]
        wh_idx = headers.get("why_unallowable", -1)
        if kw_idx >= len(parts) or cf_idx >= len(parts):
            continue
        keyword = parts[kw_idx].lower()
        if not keyword:
            continue
        rows.append({
            "keyword": keyword,
            "cfr_citation": parts[cf_idx],
            "why": parts[wh_idx] if 0 <= wh_idx < len(parts) else "",
        })

    return rows if rows else _FALLBACK_UNALLOWABLE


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


def parse_budget_sheet(xlsx_path: Path) -> tuple[list[dict], float | None]:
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
    if "Budget" not in wb_f.sheetnames:
        raise ValueError(
            f"Workbook must contain a sheet named 'Budget' (found: {wb_f.sheetnames}). "
            "Rename your sheet or use --sheet to specify."
        )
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
# Totals comparison
# ---------------------------------------------------------------------------

def compute_totals_discrepancy(
    line_items: list[dict],
    total_cell_value: float | None,
) -> tuple[float, list[str]]:
    """Return (computed_sum, findings) for arithmetic total check.

    computed_sum: sum of all line item amounts (D*E).
    findings: non-empty if total_cell_value differs from computed_sum by > $1,
      OR if total_cell_value is None (unevaluated formula) — emits an
      arithmetic_warning rather than a hard arithmetic_discrepancy.
    """
    computed_sum = round(sum(item["amount"] for item in line_items), 2)
    findings: list[str] = []
    if total_cell_value is None:
        findings.append(
            f"arithmetic_warning: TOTAL cell contains an unevaluated formula. "
            f"Re-open the workbook in Excel/Sheets and confirm the cached total "
            f"matches the line-item sum (computed: ${computed_sum:,.2f}) before submission."
        )
    else:
        diff = abs(total_cell_value - computed_sum)
        if diff > 1.0:
            findings.append(
                f"arithmetic_discrepancy: TOTAL cell value "
                f"${total_cell_value:,.2f} differs from sum of line amounts "
                f"${computed_sum:,.2f} by ${diff:,.2f}"
            )
    return computed_sum, findings


# ---------------------------------------------------------------------------
# Narrative-reference helpers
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


def line_referenced(description: str, amount: float, narrative: str) -> bool:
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
# Indirect cost helpers
# ---------------------------------------------------------------------------

def check_indirect_arithmetic(
    direct_base: float,
    rate: float,
    computed_indirect: float,
) -> tuple[float, list[str]]:
    """Validate indirect cost arithmetic.

    Returns (expected, findings).
    findings is non-empty if discrepancy > $1.00.
    """
    expected = round(direct_base * rate, 2)
    diff = abs(expected - computed_indirect)
    findings: list[str] = []
    if diff > 1.0:
        findings.append(
            f"arithmetic_discrepancy: expected indirect cost "
            f"${expected:,.2f} (${direct_base:,.2f} x {rate:.4f}) but "
            f"declared ${computed_indirect:,.2f}; discrepancy is ${diff:,.2f}"
        )
    return expected, findings


def de_minimis_warning(rate: float) -> str:
    """Return advisory text for de minimis rate check (no NICRA case)."""
    de_minimis_rate = 0.10
    if rate <= de_minimis_rate:
        return (
            f"NOTE: rate {rate:.2%} is at or below the 2 CFR 200.414 de minimis "
            f"rate of 10%. Organizations without a NICRA may apply the de minimis "
            f"rate without further documentation. Consider adding --nicra if a "
            f"federally negotiated rate agreement is on file."
        )
    return (
        f"NOTE: rate {rate:.2%} exceeds the 2 CFR 200.414 de minimis rate "
        f"of 10% but --nicra was not set. Rates above 10% require a federally "
        f"negotiated indirect cost rate agreement (NICRA) or a pass-through "
        f"entity-approved rate. Provide NICRA documentation with this budget."
    )
