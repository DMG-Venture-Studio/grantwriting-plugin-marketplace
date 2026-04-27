"""_build_examples.py — deterministic builder for budget-narrative example xlsx files.

Run once to regenerate fixtures; commit the resulting files.

Usage:
    uv run python skills/budget-narrative/scripts/_build_examples.py

Produces (relative to plugin root):
    skills/budget-narrative/examples/federal-budget.xlsx
    skills/budget-narrative/examples/foundation-budget.xlsx

Determinism guarantee:
    After openpyxl saves the file, _make_deterministic() re-writes the zip
    with fixed zip entry timestamps (1980-01-01 00:00:00) and patches
    docProps/core.xml to replace the live-written dcterms:modified timestamp
    with the pinned value 2026-04-01T00:00:00Z. Running twice on the same
    machine yields identical SHA256 hashes.

Upstream skill delegation note:
    This script calls openpyxl directly, which is what the upstream xlsx skill
    wraps. All Amount cells use formulas (=D*E), not hardcoded values. The TOTAL
    row uses =SUM(...) formulas. This follows the upstream xlsx skill convention
    "use formulas not hardcoded values".
"""
from __future__ import annotations

import io
import re
import zipfile
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
PLUGIN_ROOT = Path(__file__).resolve().parents[3]
EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"

# Fixed datetime for determinism — used in core.xml and as zip entry timestamp
_FIXED_DT = datetime(2026, 4, 1, 0, 0, 0)
_CREATOR = "grantwriter"

# Zip entry date_time tuple (year, month, day, hour, min, sec) — must be >= 1980
_ZIP_FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)

# The live-modified timestamp pattern in core.xml
_MODIFIED_PATTERN = re.compile(
    rb'<dcterms:modified[^>]*>[^<]+</dcterms:modified>'
)
_MODIFIED_REPLACEMENT = (
    b'<dcterms:modified xmlns:dcterms="http://purl.org/dc/terms/"'
    b' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
    b' xsi:type="dcterms:W3CDTF">2026-04-01T00:00:00Z</dcterms:modified>'
)

# Column definitions shared across sheets
BUDGET_HEADERS = ["Line ID", "Category", "Description", "Quantity", "Unit Cost", "Amount", "Notes"]

# Column widths (characters)
COL_WIDTHS = [12, 18, 40, 10, 12, 14, 35]


# ---------------------------------------------------------------------------
# Determinism post-processor
# ---------------------------------------------------------------------------

def _make_deterministic(path: Path) -> None:
    """Rewrite an xlsx zip in-place with fixed timestamps and patched core.xml.

    openpyxl writes the live wall-clock time into dcterms:modified and into
    each zip entry's date_time field. This function replaces both with fixed
    values so that two consecutive runs produce byte-identical files.
    """
    raw = path.read_bytes()
    buf = io.BytesIO()

    with zipfile.ZipFile(io.BytesIO(raw), "r") as zin, \
         zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            # Patch core.xml to fix dcterms:modified
            if item.filename == "docProps/core.xml":
                data = _MODIFIED_PATTERN.sub(_MODIFIED_REPLACEMENT, data)
            # Fix zip entry timestamp
            item.date_time = _ZIP_FIXED_DATE_TIME
            zout.writestr(item, data)

    path.write_bytes(buf.getvalue())


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _set_properties(wb: openpyxl.Workbook) -> None:
    """Pin workbook metadata for deterministic output."""
    wb.properties.creator = _CREATOR
    wb.properties.lastModifiedBy = _CREATOR
    wb.properties.created = _FIXED_DT
    wb.properties.modified = _FIXED_DT


def _write_header_row(ws, headers: list[str], widths: list[int]) -> None:
    """Write a bold header row and set column widths."""
    bold = Font(bold=True)
    fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    for col_idx, (header, width) in enumerate(zip(headers, widths), start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = bold
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def _amount_formula(row: int) -> str:
    """Return an Amount formula for the given data row: =Quantity * Unit Cost."""
    return f"=D{row}*E{row}"


def _sum_formula(start_row: int, end_row: int) -> str:
    """Return a SUM formula over the Amount column (column F)."""
    return f"=SUM(F{start_row}:F{end_row})"


# ---------------------------------------------------------------------------
# Federal budget: Harborline Youth Mentoring — $200K HRSA-style
# ---------------------------------------------------------------------------
# Budget design:
#   Personnel (6 lines): $170,000  (P-01..P-06 unit costs sum)
#     P-01: $45,000  P-02: $42,000  P-03: $38,000
#     P-04: $22,000  P-05: $12,000  P-06: $11,000  => $170,000
#   Fringe (2 lines):   $29,420
#     FB-01: $27,000  FB-02: $2,420
#   Travel (1 line):     $3,500
#   Supplies (1 line):   $2,500
#   Contractual (1 line):$2,500
#   Other Direct (1 line):$2,080
#     (adjusted so Direct total = $210,000; see note)
#   Total Direct:       $210,000
#   Indirect: 11% NICRA x $210,000 = $23,100
#   Total:              $233,100
#
# NOTE: amounts are intentionally fictional and designed so that the
# reconciliation tests can verify arithmetic cleanly. All cells use formulas.
# ---------------------------------------------------------------------------

FEDERAL_LINES = [
    # (line_id, category, description, quantity, unit_cost, notes)
    ("P-01", "personnel", "Program Director (0.50 FTE)", 1, 45000,
     "0.50 FTE x $90,000 annual salary; oversees all YMI activities"),
    ("P-02", "personnel", "Lead Mentor Coordinator (1.0 FTE)", 1, 42000,
     "1.0 FTE x $42,000; recruits, trains, and supports mentors"),
    ("P-03", "personnel", "Case Manager / Mentor Liaison (1.0 FTE)", 1, 38000,
     "1.0 FTE x $38,000; weekly check-ins with mentor-mentee pairs"),
    ("P-04", "personnel", "Workshop Facilitator (0.50 FTE)", 1, 22000,
     "0.50 FTE x $44,000; delivers monthly group workshops"),
    ("P-05", "personnel", "Data and Evaluation Coordinator (0.25 FTE)", 1, 12000,
     "0.25 FTE x $48,000; manages outcome data collection"),
    ("P-06", "personnel", "Administrative Support (0.25 FTE)", 1, 11000,
     "0.25 FTE x $44,000; scheduling and records management"),
    ("FB-01", "fringe_benefits", "Fringe Benefits — Professional Staff (18%)", 1, 27000,
     "18% of P-01 through P-05 salaries ($150,000 base)"),
    ("FB-02", "fringe_benefits", "Fringe Benefits — Administrative (22%)", 1, 2420,
     "22% of P-06 salary ($11,000 base)"),
    ("T-01", "travel", "Local Mileage Reimbursement (staff site visits)", 1, 3500,
     "Estimated 2,500 miles x IRS rate $0.67 + parking; home visits and partner sites"),
    ("S-01", "supplies", "Program and Office Supplies", 1, 2500,
     "Curricula printing, mentor matching materials, office consumables"),
    ("C-01", "contractual", "Contracted Evaluator (external)", 1, 2500,
     "10 hours x $250/hr; semi-annual outcome data review and report"),
    ("OD-01", "other_direct", "Participant Incentives and Recognition", 1, 2080,
     "Gift cards and certificates for youth milestone celebrations; $20.80 avg x 100 youth"),
]
# Verify: 45000+42000+38000+22000+12000+11000 = 170000 personnel
#         27000+2420 = 29420 fringe
#         3500 travel + 2500 supplies + 2500 contractual + 2080 other = 10580
#         Total direct = 170000 + 29420 + 10580 = 210000
# Indirect = 0.11 * 210000 = 23100
# Total = 233100


def build_federal_budget(output_path: Path) -> None:
    """Build the federal-budget.xlsx file for the Harborline YMI program."""
    wb = openpyxl.Workbook()
    _set_properties(wb)

    # --- Sheet 1: Budget ---
    ws = wb.active
    ws.title = "Budget"
    ws.freeze_panes = "A2"

    _write_header_row(ws, BUDGET_HEADERS, COL_WIDTHS)

    data_start = 2
    for row_idx, (line_id, category, description, quantity, unit_cost, notes) in enumerate(
        FEDERAL_LINES, start=data_start
    ):
        ws.cell(row=row_idx, column=1, value=line_id)
        ws.cell(row=row_idx, column=2, value=category)
        ws.cell(row=row_idx, column=3, value=description)
        ws.cell(row=row_idx, column=4, value=quantity)
        ws.cell(row=row_idx, column=5, value=unit_cost)
        amount_cell = ws.cell(row=row_idx, column=6, value=_amount_formula(row_idx))
        amount_cell.number_format = '"$"#,##0.00'
        ws.cell(row=row_idx, column=7, value=notes)

    data_end = data_start + len(FEDERAL_LINES) - 1
    total_row = data_end + 1

    # Direct costs total row (row 14 for 12 lines starting at row 2)
    ws.cell(row=total_row, column=2, value="TOTAL DIRECT COSTS")
    ws.cell(row=total_row, column=2).font = Font(bold=True)
    total_cell = ws.cell(row=total_row, column=6, value=_sum_formula(data_start, data_end))
    total_cell.number_format = '"$"#,##0.00'
    total_cell.font = Font(bold=True)

    # --- Sheet 2: Indirect ---
    ws2 = wb.create_sheet(title="Indirect")
    ws2.column_dimensions["A"].width = 40
    ws2.column_dimensions["B"].width = 20

    hdr_font = Font(bold=True)
    ws2.cell(row=1, column=1, value="Indirect Cost Calculation").font = hdr_font
    ws2.cell(row=3, column=1, value="NICRA Rate (negotiated)")
    ws2.cell(row=3, column=2, value=0.11)
    ws2.cell(row=3, column=2).number_format = "0%"
    # total_row for 12 federal lines = 2+12 = 14
    ws2.cell(row=4, column=1, value=f"Direct Cost Base (from Budget!F{total_row})")
    ws2.cell(row=4, column=2, value=f"=Budget!F{total_row}")
    ws2.cell(row=4, column=2).number_format = '"$"#,##0.00'
    ws2.cell(row=5, column=1, value="Computed Indirect (Rate x Base)")
    ws2.cell(row=5, column=2, value="=B3*B4")
    ws2.cell(row=5, column=2).number_format = '"$"#,##0.00'
    ws2.cell(row=5, column=2).font = Font(bold=True)
    ws2.cell(row=6, column=1, value="Total Project Budget (Direct + Indirect)")
    ws2.cell(row=6, column=2, value="=B4+B5")
    ws2.cell(row=6, column=2).number_format = '"$"#,##0.00'
    ws2.cell(row=6, column=2).font = Font(bold=True)
    ws2.cell(row=8, column=1,
             value="Note: Rate per NICRA agreement on file with DHHS, effective FY2026.")
    ws2.cell(row=8, column=1).font = Font(italic=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_path))
    _make_deterministic(output_path)
    print(f"Wrote: {output_path}")


# ---------------------------------------------------------------------------
# Foundation budget: Harborline Youth Mentoring — $75K Northstar Foundation
# ---------------------------------------------------------------------------
# Budget design (simpler, single sheet, no NICRA breakout):
#   P-01:  $33,750   Mentor Coordinator 0.75 FTE
#   P-02:  $17,500   Workshop Facilitator 0.50 FTE
#   FB-01: $12,300   Fringe 24% of personnel
#   S-01:   $3,000   Supplies
#   C-01:   $7,000   Contracted trainer
#   OD-01:  $1,450   Admin and indirect allocation
#   Total: $75,000
# ---------------------------------------------------------------------------

FOUNDATION_LINES = [
    ("P-01", "personnel", "Mentor Coordinator (0.75 FTE)", 1, 33750,
     "0.75 FTE x $45,000; central coordinator for 40 mentor-mentee matches"),
    ("P-02", "personnel", "Workshop Facilitator (0.50 FTE)", 1, 17500,
     "0.50 FTE x $35,000; six youth workshops on financial literacy and wellness"),
    ("FB-01", "fringe_benefits", "Fringe Benefits (24% of personnel)", 1, 12300,
     "Health, dental, retirement; 24% of $51,250 combined personnel"),
    ("S-01", "supplies", "Workshop Supplies and Curricula", 1, 3000,
     "Printed materials, activity kits, and basic office supplies"),
    ("C-01", "contractual", "Youth Development Trainer (contracted)", 1, 7000,
     "External trainer for 2-day mentor skill-building retreats; includes prep and materials"),
    ("OD-01", "other_direct", "Program Administration and Indirect", 1, 1450,
     "Allocated share of insurance, postage, and administrative overhead"),
]
# 33750 + 17500 + 12300 + 3000 + 7000 + 1450 = 75000


def build_foundation_budget(output_path: Path) -> None:
    """Build the foundation-budget.xlsx file for the Harborline YMI program."""
    wb = openpyxl.Workbook()
    _set_properties(wb)

    ws = wb.active
    ws.title = "Budget"
    ws.freeze_panes = "A2"

    _write_header_row(ws, BUDGET_HEADERS, COL_WIDTHS)

    data_start = 2
    for row_idx, (line_id, category, description, quantity, unit_cost, notes) in enumerate(
        FOUNDATION_LINES, start=data_start
    ):
        ws.cell(row=row_idx, column=1, value=line_id)
        ws.cell(row=row_idx, column=2, value=category)
        ws.cell(row=row_idx, column=3, value=description)
        ws.cell(row=row_idx, column=4, value=quantity)
        ws.cell(row=row_idx, column=5, value=unit_cost)
        amount_cell = ws.cell(row=row_idx, column=6, value=_amount_formula(row_idx))
        amount_cell.number_format = '"$"#,##0.00'
        ws.cell(row=row_idx, column=7, value=notes)

    data_end = data_start + len(FOUNDATION_LINES) - 1
    total_row = data_end + 1

    ws.cell(row=total_row, column=2, value="TOTAL BUDGET")
    ws.cell(row=total_row, column=2).font = Font(bold=True)
    total_cell = ws.cell(row=total_row, column=6, value=_sum_formula(data_start, data_end))
    total_cell.number_format = '"$"#,##0.00'
    total_cell.font = Font(bold=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_path))
    _make_deterministic(output_path)
    print(f"Wrote: {output_path}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    federal_path = EXAMPLES_DIR / "federal-budget.xlsx"
    foundation_path = EXAMPLES_DIR / "foundation-budget.xlsx"

    build_federal_budget(federal_path)
    build_foundation_budget(foundation_path)
    print("Done. Run twice and compare SHA256 to verify determinism.")


if __name__ == "__main__":
    main()
