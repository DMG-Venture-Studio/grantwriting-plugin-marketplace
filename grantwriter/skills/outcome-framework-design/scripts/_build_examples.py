"""_build_examples.py — Deterministic builder for outcome-framework-design example xlsx files.

Run once to regenerate fixtures; commit the resulting file.

Usage:
    uv run python skills/outcome-framework-design/scripts/_build_examples.py

Produces (relative to plugin root):
    skills/outcome-framework-design/examples/pre-post-survey-template.xlsx

Determinism guarantee:
    After openpyxl saves the file, _make_deterministic() re-writes the zip
    with fixed zip entry timestamps (1980-01-01 00:00:00) and patches
    docProps/core.xml to replace the live-written dcterms:modified timestamp
    with the pinned value 2026-04-01T00:00:00Z. Running twice on the same
    machine yields identical SHA256 hashes.

Upstream skill delegation note:
    This script calls openpyxl directly, which is what the upstream xlsx skill
    wraps. The Codebook sheet uses descriptive text rather than formulas because
    there is no arithmetic to perform. This follows the upstream xlsx skill
    convention "use formulas not hardcoded values" where calculation is involved.

Sheet layout:
    Pre-Survey  — columns: participant_id, date, q1_likert, q2_likert, q3_open,
                            demographics_age, demographics_race
    Post-Survey — identical columns to Pre-Survey
    Codebook    — question text, scale, scoring rules for q1, q2, q3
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

_FIXED_DT = datetime(2026, 4, 1, 0, 0, 0)
_CREATOR = "grantwriter"
_ZIP_FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)

_MODIFIED_PATTERN = re.compile(
    rb'<dcterms:modified[^>]*>[^<]+</dcterms:modified>'
)
_MODIFIED_REPLACEMENT = (
    b'<dcterms:modified xmlns:dcterms="http://purl.org/dc/terms/"'
    b' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
    b' xsi:type="dcterms:W3CDTF">2026-04-01T00:00:00Z</dcterms:modified>'
)

# Survey sheet column definitions
SURVEY_HEADERS = [
    "participant_id",
    "date",
    "q1_likert",
    "q2_likert",
    "q3_open",
    "demographics_age",
    "demographics_race",
]
SURVEY_COL_WIDTHS = [18, 14, 12, 12, 40, 20, 28]

# Codebook column definitions
CODEBOOK_HEADERS = ["question_id", "question_text", "scale", "scoring_rules", "notes"]
CODEBOOK_COL_WIDTHS = [14, 55, 28, 45, 35]

# Survey example rows — fictional Harborline participant data
PRE_SURVEY_ROWS = [
    ("HL-2024-001", "2024-09-09", "", "", "", "", ""),
    ("HL-2024-002", "2024-09-09", "", "", "", "", ""),
    ("HL-2024-003", "2024-09-10", "", "", "", "", ""),
]
POST_SURVEY_ROWS = [
    ("HL-2024-001", "2025-06-02", "", "", "", "", ""),
    ("HL-2024-002", "2025-06-02", "", "", "", "", ""),
    ("HL-2024-003", "2025-06-03", "", "", "", "", ""),
]

CODEBOOK_ROWS = [
    (
        "q1_likert",
        "I feel confident that I can find stable housing within the next 30 days.",
        "1=Strongly Disagree, 2=Disagree, 3=Neutral, 4=Agree, 5=Strongly Agree",
        "Higher scores indicate higher housing self-efficacy. "
        "Positive change = post minus pre >= 1 point.",
        "Adapted from Housing Self-Efficacy Scale (Ware et al. 2012).",
    ),
    (
        "q2_likert",
        "I know where to go in Port Crestwood if I face an eviction notice.",
        "1=Strongly Disagree, 2=Disagree, 3=Neutral, 4=Agree, 5=Strongly Agree",
        "Higher scores indicate greater service knowledge. "
        "Positive change = post minus pre >= 1 point.",
        "Program-developed item; not validated externally.",
    ),
    (
        "q3_open",
        "In your own words, what is the most important thing you learned from this program?",
        "Open text — no numeric scale",
        "Qualitative thematic coding by program staff. "
        "Two-coder reliability check on 20% sample. Themes: "
        "rights_knowledge, resource_navigation, self_advocacy, none.",
        "Responses coded and disaggregated by race_ethnicity and age_band annually.",
    ),
    (
        "demographics_age",
        "Participant age at time of survey (years)",
        "Integer >= 0",
        "Used for age_band disaggregation: "
        "18-24, 25-34, 35-44, 45-54, 55-64, 65+",
        "Do not share individual ages in reporting. Use age_band only.",
    ),
    (
        "demographics_race",
        "Participant race/ethnicity (self-reported)",
        "Free text or controlled vocabulary: "
        "Asian, Black/African American, Hispanic/Latino, "
        "Native American/Alaska Native, Native Hawaiian/Pacific Islander, "
        "White, Multiracial, Prefer not to answer, Other",
        "Disaggregate all indicators by race_ethnicity in analysis. "
        "Aggregate cells < 10 per privacy protocol.",
        "Aligned with OMB Statistical Policy Directive 15 (2024 revision).",
    ),
]


# ---------------------------------------------------------------------------
# Determinism post-processor (same pattern as budget-narrative)
# ---------------------------------------------------------------------------

def _make_deterministic(path: Path) -> None:
    """Rewrite an xlsx zip in-place with fixed timestamps and patched core.xml."""
    raw = path.read_bytes()
    buf = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zin, \
         zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = _MODIFIED_PATTERN.sub(_MODIFIED_REPLACEMENT, data)
            item.date_time = _ZIP_FIXED_DATE_TIME
            zout.writestr(item, data)
    path.write_bytes(buf.getvalue())


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _set_properties(wb: openpyxl.Workbook) -> None:
    wb.properties.creator = _CREATOR
    wb.properties.lastModifiedBy = _CREATOR
    wb.properties.created = _FIXED_DT
    wb.properties.modified = _FIXED_DT


def _write_header_row(
    ws,
    headers: list[str],
    widths: list[int],
    fill_color: str = "D9E1F2",
) -> None:
    bold = Font(bold=True)
    fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
    for col_idx, (header, width) in enumerate(zip(headers, widths), start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = bold
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def _write_note_row(ws, row_idx: int, text: str, n_cols: int) -> None:
    """Write an italicized note row that spans n_cols (visual only, not merged)."""
    cell = ws.cell(row=row_idx, column=1, value=text)
    cell.font = Font(italic=True, color="666666")


# ---------------------------------------------------------------------------
# Build the pre/post survey template
# ---------------------------------------------------------------------------

def build_survey_template(output_path: Path) -> None:
    """Build pre-post-survey-template.xlsx for Harborline housing navigation."""
    wb = openpyxl.Workbook()
    _set_properties(wb)

    # ---- Sheet 1: Pre-Survey ----
    ws_pre = wb.active
    ws_pre.title = "Pre-Survey"
    ws_pre.freeze_panes = "A2"

    _write_header_row(ws_pre, SURVEY_HEADERS, SURVEY_COL_WIDTHS, fill_color="C6EFCE")
    for row_idx, row_data in enumerate(PRE_SURVEY_ROWS, start=2):
        for col_idx, value in enumerate(row_data, start=1):
            ws_pre.cell(row=row_idx, column=col_idx, value=value)

    # Instruction row below data
    note_row = len(PRE_SURVEY_ROWS) + 3
    _write_note_row(
        ws_pre,
        note_row,
        "Note: q1_likert and q2_likert accept integers 1-5. "
        "q3_open is free text. demographics_race uses OMB 2024 categories.",
        len(SURVEY_HEADERS),
    )

    # ---- Sheet 2: Post-Survey ----
    ws_post = wb.create_sheet(title="Post-Survey")
    ws_post.freeze_panes = "A2"

    _write_header_row(ws_post, SURVEY_HEADERS, SURVEY_COL_WIDTHS, fill_color="FFEB9C")
    for row_idx, row_data in enumerate(POST_SURVEY_ROWS, start=2):
        for col_idx, value in enumerate(row_data, start=1):
            ws_post.cell(row=row_idx, column=col_idx, value=value)

    note_row_post = len(POST_SURVEY_ROWS) + 3
    _write_note_row(
        ws_post,
        note_row_post,
        "Note: participant_id must match Pre-Survey exactly for pre/post pairing. "
        "Date is the post-program survey date.",
        len(SURVEY_HEADERS),
    )

    # ---- Sheet 3: Codebook ----
    ws_cb = wb.create_sheet(title="Codebook")
    ws_cb.freeze_panes = "A2"

    _write_header_row(ws_cb, CODEBOOK_HEADERS, CODEBOOK_COL_WIDTHS, fill_color="D9D9D9")
    for row_idx, row_data in enumerate(CODEBOOK_ROWS, start=2):
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws_cb.cell(row=row_idx, column=col_idx, value=value)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws_cb.row_dimensions[row_idx].height = 60

    # Disaggregation reminder at bottom of codebook
    cb_note_row = len(CODEBOOK_ROWS) + 3
    _write_note_row(
        ws_cb,
        cb_note_row,
        "Equity baseline: all indicators must be disaggregated by race_ethnicity, "
        "age_band, and gender at minimum (see references/survey-instrument-patterns.md).",
        len(CODEBOOK_HEADERS),
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_path))
    _make_deterministic(output_path)
    print(f"Wrote: {output_path}")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    survey_path = EXAMPLES_DIR / "pre-post-survey-template.xlsx"
    build_survey_template(survey_path)
    print("Done. Run twice and compare SHA256 to verify determinism.")


if __name__ == "__main__":
    main()
