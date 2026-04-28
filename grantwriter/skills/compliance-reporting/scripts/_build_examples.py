"""_build_examples.py — Deterministic builder for compliance-reporting example docx files.

Run once to regenerate fixtures; commit the resulting files.

Usage:
    uv run python skills/compliance-reporting/scripts/_build_examples.py

Produces (relative to plugin root):
    skills/compliance-reporting/examples/hrsa-nccpr-sample.docx
    skills/compliance-reporting/examples/samhsa-block-grant-sample.docx
    skills/compliance-reporting/examples/foundation-final-report-sample.docx

And paired metadata YAML files:
    skills/compliance-reporting/examples/hrsa-nccpr-sample-meta.yaml
    skills/compliance-reporting/examples/samhsa-block-grant-sample-meta.yaml
    skills/compliance-reporting/examples/foundation-final-report-sample-meta.yaml

Determinism guarantee:
    After python-docx saves the file, _make_deterministic() rewrites the zip
    with fixed entry timestamps (1980-01-01 00:00:00) and patches
    docProps/core.xml to replace the live-written dcterms:modified timestamp
    with the pinned value 2026-04-01T00:00:00Z. Running twice yields
    byte-identical SHA256 hashes.

Section 508 compliance:
    Each docx is built to pass section_508_lint.py:
    - All tables have a bold header row.
    - No inline images are inserted (image placeholder is a text paragraph).
    - Heading levels are sequential (H1 -> H2, no skips).
"""
from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

import yaml
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, RGBColor

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PLUGIN_ROOT = Path(__file__).resolve().parents[3]
EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"

# Fixed values for determinism
_FIXED_ISO = "2026-04-01T00:00:00Z"
_CREATOR = "grantwriter"
_ZIP_FIXED_DATE_TIME = (1980, 1, 1, 0, 0, 0)

_MODIFIED_PATTERN = re.compile(
    rb'<dcterms:modified[^>]*>[^<]+</dcterms:modified>'
)
_CREATED_PATTERN = re.compile(
    rb'<dcterms:created[^>]*>[^<]+</dcterms:created>'
)
_MODIFIED_REPLACEMENT = (
    b'<dcterms:modified xmlns:dcterms="http://purl.org/dc/terms/"'
    b' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
    b' xsi:type="dcterms:W3CDTF">2026-04-01T00:00:00Z</dcterms:modified>'
)
_CREATED_REPLACEMENT = (
    b'<dcterms:created xmlns:dcterms="http://purl.org/dc/terms/"'
    b' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"'
    b' xsi:type="dcterms:W3CDTF">2026-04-01T00:00:00Z</dcterms:created>'
)


# ---------------------------------------------------------------------------
# Determinism post-processor
# ---------------------------------------------------------------------------

def _make_deterministic(path: Path) -> None:
    """Rewrite a docx zip in-place with fixed timestamps and patched core.xml."""
    raw = path.read_bytes()
    buf = io.BytesIO()

    with zipfile.ZipFile(io.BytesIO(raw), "r") as zin, \
         zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in sorted(zin.infolist(), key=lambda x: x.filename):
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = _MODIFIED_PATTERN.sub(_MODIFIED_REPLACEMENT, data)
                data = _CREATED_PATTERN.sub(_CREATED_REPLACEMENT, data)
            item.date_time = _ZIP_FIXED_DATE_TIME
            zout.writestr(item, data)

    path.write_bytes(buf.getvalue())


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _add_bold_header_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    """Add a table with a bold header row (Section 508 compliant)."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"

    # Header row — bold text so section_508_lint passes
    hdr_row = table.rows[0]
    for i, header in enumerate(headers):
        cell = hdr_row.cells[i]
        para = cell.paragraphs[0]
        run = para.add_run(header)
        run.bold = True

    # Mark header row with tblHeader XML property for explicit Section 508 signal
    tr = hdr_row._tr
    trPr = tr.find(qn('w:trPr'))
    if trPr is None:
        trPr = OxmlElement('w:trPr')
        tr.insert(0, trPr)
    tblHeader = OxmlElement('w:tblHeader')
    trPr.append(tblHeader)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        data_row = table.rows[r_idx + 1]
        for c_idx, value in enumerate(row_data):
            data_row.cells[c_idx].text = value

    doc.add_paragraph()  # spacing after table


def _add_image_placeholder(doc: Document, caption: str) -> None:
    """Add a text-only figure placeholder (no actual image bytes)."""
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run(f"[{caption}]")
    run.italic = True


# ---------------------------------------------------------------------------
# Sample 1: HRSA NCCPR — Harborline Youth Mentoring Initiative
# ---------------------------------------------------------------------------

def build_hrsa_nccpr(output_path: Path) -> None:
    """Build hrsa-nccpr-sample.docx — Harborline Youth Mentoring HRSA NCCPR."""
    doc = Document()

    # Core properties for determinism
    core = doc.core_properties
    core.author = _CREATOR
    core.last_modified_by = _CREATOR
    core.title = "Harborline Community Services — HRSA NCCPR Progress Report"

    # --- Heading 1 ---
    doc.add_heading(
        "Harborline Community Services — HRSA NCCPR Progress Report",
        level=1
    )
    doc.add_paragraph(
        "Grant Number: HRSA-24-YMI-0042  |  Reporting Period: January 1 – June 30, 2026  "
        "|  Report Version: 1.0.0"
    )

    # --- Section 1 ---
    doc.add_heading("1. Grantee and Program Overview", level=2)
    doc.add_paragraph(
        "Harborline Community Services (EIN 12-3456789) is a 501(c)(3) nonprofit "
        "organization providing youth development, mentoring, and family support services "
        "in the greater Harborline metropolitan area. This Noncompeting Continuation Progress "
        "Report covers Year 2 of the HRSA Youth Mentoring Initiative (YMI) grant, budget period "
        "January 1 through December 31, 2026."
    )
    doc.add_paragraph(
        "Program contact: Maria Chen, Program Director, mchen@harborlineservices.org, "
        "(555) 234-5678. Authorized organizational representative: James Okonkwo, "
        "Executive Director."
    )

    # --- Section 2 ---
    doc.add_heading("2. Progress Toward Performance Goals", level=2)
    doc.add_paragraph(
        "The following table summarizes performance against Year 2 targets for the "
        "reporting period. All figures are de-identified program-level aggregates."
    )

    _add_bold_header_table(
        doc,
        headers=["Indicator", "Annual Target", "Period Actual", "Variance", "Status"],
        rows=[
            ["Youth enrolled in mentoring", "100", "72", "-28", "Underperformance"],
            ["Mentor-mentee matches sustained 6+ months", "80", "61", "-19", "Underperformance"],
            ["Youth completing academic plan", "75", "68", "-7", "Near target"],
            ["Family engagement sessions held", "24", "26", "+2", "On target"],
        ]
    )

    # --- Section 3 ---
    doc.add_heading("3. Variance Explanation and Remediation Plan", level=2)
    doc.add_paragraph(
        "Youth enrollment (Indicator 1): Underperformance. Achieved 72 participants against "
        "a target of 100 (28% below target). Contributing factors include a six-week hiring "
        "delay for the Lead Mentor Coordinator position (filled March 14, 2026), and a "
        "reduction in school-based referrals during the winter break period. Harborline has "
        "signed a new referral agreement with Westside Middle School (effective April 1, 2026) "
        "and anticipates enrollment recovery in Q3."
    )
    doc.add_paragraph(
        "Mentor match retention (Indicator 2): Underperformance. Achieved 61 sustained matches "
        "against a target of 80. Mentors who were matched during the hiring gap period received "
        "delayed training; three matches dissolved before the six-month mark. Remediation: "
        "accelerated onboarding cohort launched April 2026; biweekly check-in protocol reinstated."
    )

    # --- Section 4 ---
    doc.add_heading("4. Financial Status", level=2)
    doc.add_paragraph(
        "Total award (Year 2): $233,100. Expenditures through June 30, 2026: $108,450 "
        "(46.5% of annual budget). Expenditure rate is slightly below the expected 50% "
        "midpoint due to the hiring delay in Q1. No budget modifications are requested at "
        "this time. SF-425 Federal Financial Report for the period is filed separately."
    )

    _add_bold_header_table(
        doc,
        headers=["Budget Category", "Annual Budget", "Period Expenditure", "% Expended"],
        rows=[
            ["Personnel", "$170,000", "$72,400", "42.6%"],
            ["Fringe Benefits", "$29,420", "$13,040", "44.3%"],
            ["Travel", "$3,500", "$1,620", "46.3%"],
            ["Supplies", "$2,500", "$1,390", "55.6%"],
            ["Contractual", "$2,500", "$1,250", "50.0%"],
            ["Other Direct Costs", "$2,080", "$1,050", "50.5%"],
            ["Indirect (11% NICRA)", "$23,100", "$17,700", "76.6%"],
            ["TOTAL", "$233,100", "$108,450", "46.5%"],
        ]
    )

    # --- Section 5 ---
    doc.add_heading("5. Compliance with Notice of Award Terms", level=2)
    doc.add_paragraph(
        "Harborline confirms compliance with all applicable Notice of Award terms and "
        "conditions, including: (a) maintenance of required programmatic records; (b) "
        "submission of required financial reports; (c) human subjects protections — no "
        "research activities are conducted under this award; (d) civil rights assurances "
        "(Section 504, Title VI, Age Discrimination Act); and (e) non-supplanting requirement."
    )

    # --- Section 6 ---
    doc.add_heading("6. Attachments", level=2)
    doc.add_paragraph(
        "The following attachments accompany this report:"
    )
    for item in [
        "Attachment A: De-identified participant roster (aggregate counts only)",
        "Attachment B: Updated logic model reflecting Year 2 program adjustments",
        "Attachment C: Westside Middle School referral agreement (executed April 1, 2026)",
        "Attachment D: SF-425 Federal Financial Report (filed via PMS)",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    _add_image_placeholder(doc, "Figure 1: Harborline YMI program flowchart — Year 2 logic model")

    doc.add_paragraph(
        "Authorized by: James Okonkwo, Executive Director, Harborline Community Services. "
        "Co-reviewed by: Luz Ramirez, Finance Director. Date: 2026-07-15."
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    _make_deterministic(output_path)
    print(f"Wrote: {output_path}")


# ---------------------------------------------------------------------------
# Sample 2: SAMHSA block grant — fictional behavioral health adjacent program
# ---------------------------------------------------------------------------

def build_samhsa_block_grant(output_path: Path) -> None:
    """Build samhsa-block-grant-sample.docx — fictional SAMHSA-style report."""
    doc = Document()

    core = doc.core_properties
    core.author = _CREATOR
    core.last_modified_by = _CREATOR
    core.title = "Harborline Community Services — SAMHSA Block Grant Annual Report (Fictional)"

    doc.add_heading(
        "Harborline Community Services — Community Resilience Program\n"
        "SAMHSA Block Grant Annual Report (Illustrative — Fictional Program)",
        level=1
    )
    doc.add_paragraph(
        "IMPORTANT: This document is a fictional illustration created for plugin "
        "development and training purposes. It does not represent an actual SAMHSA "
        "submission. All program names, figures, and outcomes are fabricated examples."
    )

    doc.add_heading("1. Program and Grantee Identification", level=2)
    doc.add_paragraph(
        "Organization: Harborline Community Services (fictional EIN for illustration). "
        "Program: Community Resilience and Wellness Initiative (CRWI). "
        "Reporting Period: Federal Fiscal Year 2025 (October 1, 2024 – September 30, 2025). "
        "Block grant type: Mental Health Block Grant (MHBG) — illustrative."
    )

    doc.add_heading("2. Performance Target Summary", level=2)
    doc.add_paragraph(
        "SAMHSA block grant reporting requires each state and sub-recipient to indicate "
        "whether each annual performance target was Achieved or Not Achieved, with "
        "remediation narrative for any Not Achieved target."
    )

    _add_bold_header_table(
        doc,
        headers=["Target ID", "Target Description", "Target Value", "Actual", "Status"],
        rows=[
            ["CRWI-01", "Adults served with wellness navigation", "200", "214", "Achieved"],
            ["CRWI-02", "Crisis line calls responded to within 15 min", "95%", "91%", "Not Achieved"],
            ["CRWI-03", "Participants completing 4+ wellness sessions", "150", "138", "Not Achieved"],
            ["CRWI-04", "Community education events held", "12", "15", "Achieved"],
        ]
    )

    doc.add_heading("3. Remediation Narrative for Not Achieved Targets", level=2)
    doc.add_paragraph(
        "CRWI-02 (Crisis response time): Not Achieved. Achieved 91% within-15-minute "
        "response against a target of 95% (4 percentage points below target). "
        "Contributing factors: two staff vacancies in the overnight shift during Q1 FY2025 "
        "and higher-than-projected call volume in November 2024 (143% of forecast). "
        "Remediation actions implemented: (a) contracted with an answering service to cover "
        "overnight gaps effective December 2024; (b) revised call routing protocol to reduce "
        "hold time. Q4 FY2025 response rate improved to 94.2%; full target recovery projected "
        "for FY2026."
    )
    doc.add_paragraph(
        "CRWI-03 (Session completion): Not Achieved. Achieved 138 participants completing "
        "four or more wellness sessions against a target of 150 (8% below target). "
        "Analysis of enrollment cohort data (aggregate, de-identified) indicates higher "
        "attrition after session 2 for participants enrolled in October–November. "
        "Remediation: motivational check-in calls added after session 2 beginning January "
        "2025; early data shows retention improvement of approximately 12 percentage points."
    )

    doc.add_heading("4. Expenditure Report", level=2)
    doc.add_paragraph(
        "Total MHBG sub-award for FY2025: $185,000 (illustrative). "
        "Total expenditures: $179,620. Unobligated balance: $5,380. "
        "The unobligated balance reflects delayed procurement of group therapy workbooks "
        "in Q4; materials were received and paid in October 2025 under carryover authorization."
    )

    _add_bold_header_table(
        doc,
        headers=["Category", "Budget", "Expenditure", "Variance"],
        rows=[
            ["Personnel (2.5 FTE)", "$128,000", "$127,400", "-$600"],
            ["Fringe (22%)", "$28,160", "$28,028", "-$132"],
            ["Supplies and materials", "$8,500", "$7,160", "-$1,340"],
            ["Contractual (answering service)", "$14,000", "$13,560", "-$440"],
            ["Other direct (training, travel)", "$6,340", "$3,472", "-$2,868"],
            ["TOTAL", "$185,000", "$179,620", "-$5,380"],
        ]
    )

    doc.add_heading("5. Compliance Certifications", level=2)
    doc.add_paragraph(
        "The authorized representative certifies: (a) funds were expended in accordance "
        "with the approved program plan; (b) no funds were used for prohibited purposes "
        "including inpatient hospitalization or supplanting of non-federal funds; "
        "(c) required single audit has been completed and findings (if any) are reported "
        "separately; (d) all data are aggregate and de-identified per SAMHSA data privacy "
        "requirements."
    )

    _add_image_placeholder(doc, "Figure 1: CRWI program services flowchart — FY2025")

    doc.add_paragraph(
        "Authorized by: James Okonkwo, Executive Director (fictional). "
        "Finance reviewed by: Luz Ramirez, Finance Director (fictional). "
        "Date: 2025-12-01 (illustrative)."
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    _make_deterministic(output_path)
    print(f"Wrote: {output_path}")


# ---------------------------------------------------------------------------
# Sample 3: Foundation final report — Northstar Foundation
# ---------------------------------------------------------------------------

def build_foundation_final_report(output_path: Path) -> None:
    """Build foundation-final-report-sample.docx — Northstar Foundation final report."""
    doc = Document()

    core = doc.core_properties
    core.author = _CREATOR
    core.last_modified_by = _CREATOR
    core.title = "Northstar Foundation — Harborline YMI Final Grant Report"

    doc.add_heading(
        "Northstar Foundation — Final Grant Report\n"
        "Harborline Youth Mentoring Initiative",
        level=1
    )
    doc.add_paragraph(
        "Grant Reference: NSF-2024-YMI-007  |  "
        "Grant Period: January 1 – December 31, 2025  |  "
        "Amount: $75,000  |  Submitted: February 15, 2026"
    )

    doc.add_heading("1. Executive Summary", level=2)
    doc.add_paragraph(
        "This final report summarizes Harborline Community Services' use of a $75,000 "
        "Northstar Foundation grant awarded in support of the Youth Mentoring Initiative (YMI) "
        "during calendar year 2025. The grant supported 40 mentor-mentee matches serving youth "
        "ages 10–17 in the Harborline school district. Harborline achieved or exceeded three "
        "of four performance targets and has documented lessons learned to inform the program's "
        "third year."
    )

    doc.add_heading("2. Program Accomplishments", level=2)
    doc.add_paragraph(
        "Over the grant period, the YMI program:"
    )
    for bullet in [
        "Enrolled 43 youth participants (target: 40; 7.5% above target).",
        "Established and sustained 38 mentor-mentee matches for six or more months "
        "(target: 35; 8.6% above target).",
        "Delivered six youth leadership workshops with 91% attendance rate among enrolled youth.",
        "Facilitated 22 family engagement sessions (target: 24; 8.3% below target — see Section 4).",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    doc.add_heading("3. Outcomes and Evidence", level=2)
    doc.add_paragraph(
        "Pre-post survey data (collected at enrollment and program exit, n=38 completers) "
        "indicate positive trends across tracked outcome domains. All data below are "
        "aggregate program-level counts; no individual-level data are included in this report."
    )

    _add_bold_header_table(
        doc,
        headers=["Outcome Domain", "Baseline (% responding positively)", "Exit (% responding positively)", "Change"],
        rows=[
            ["Connection to a caring adult", "54%", "87%", "+33 pts"],
            ["Academic engagement self-rating", "61%", "79%", "+18 pts"],
            ["Sense of belonging at school", "48%", "72%", "+24 pts"],
            ["Goal-setting confidence", "52%", "81%", "+29 pts"],
        ]
    )

    doc.add_paragraph(
        "These results are based on a pre-validated survey adapted from the Search Institute "
        "Developmental Assets framework. Harborline acknowledges that a matched comparison group "
        "was not feasible at this scale; results should be interpreted as indicative, not causal."
    )

    doc.add_heading("4. Variance Explanation", level=2)
    doc.add_paragraph(
        "Family engagement sessions (Indicator 4): 22 of 24 targeted sessions were held "
        "(8.3% below target). Two sessions scheduled for August 2025 were cancelled due to "
        "low RSVP response during the back-to-school transition period. Harborline rescheduled "
        "one session in October 2025 (outside the original grant period); that session is "
        "reported here for context. No additional remediation is required; this indicator will "
        "carry a revised target of 20 in the Year 3 program plan."
    )

    doc.add_heading("5. Financial Summary", level=2)
    doc.add_paragraph(
        "Total Northstar Foundation grant: $75,000. Total expenditures: $74,382. "
        "Unobligated balance: $618 (returned to Northstar Foundation per grant terms). "
        "All expenditures were consistent with the approved budget; no modifications were "
        "required during the grant period."
    )

    _add_bold_header_table(
        doc,
        headers=["Budget Line", "Approved Budget", "Actual Expenditure", "Variance"],
        rows=[
            ["Mentor Coordinator (0.75 FTE)", "$33,750", "$33,750", "$0"],
            ["Workshop Facilitator (0.50 FTE)", "$17,500", "$17,500", "$0"],
            ["Fringe Benefits (24%)", "$12,300", "$12,182", "-$118"],
            ["Workshop Supplies and Curricula", "$3,000", "$2,810", "-$190"],
            ["Youth Development Trainer", "$7,000", "$6,690", "-$310"],
            ["Program Administration", "$1,450", "$1,450", "$0"],
            ["TOTAL", "$75,000", "$74,382", "-$618"],
        ]
    )

    doc.add_heading("6. Lessons Learned", level=2)
    doc.add_paragraph(
        "Three operational lessons will shape the Year 3 program design: "
        "(1) Mentor recruitment is most effective when launched eight weeks before the "
        "program cohort start date, rather than four weeks; a longer lead time improved "
        "match quality and reduced early dissolution rates in the second half of 2025. "
        "(2) Family engagement events scheduled in August consistently underperform; the "
        "Year 3 calendar has been adjusted to avoid that window. "
        "(3) The six-session workshop arc showed the highest retention impact; this structure "
        "will be retained and expanded to a seven-session arc in Year 3 to include a capstone "
        "presentation component."
    )

    _add_image_placeholder(doc, "Figure 1: Harborline YMI Year 2 program logic model")

    doc.add_paragraph(
        "Submitted by: James Okonkwo, Executive Director, Harborline Community Services. "
        "Finance verified by: Luz Ramirez, Finance Director. "
        "Date: February 15, 2026."
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    _make_deterministic(output_path)
    print(f"Wrote: {output_path}")


# ---------------------------------------------------------------------------
# Paired YAML metadata generators
# ---------------------------------------------------------------------------

def _write_meta_yaml(path: Path, data: dict) -> None:
    path.write_text(yaml.dump(data, default_flow_style=False, allow_unicode=True,
                               sort_keys=True), encoding="utf-8")
    print(f"Wrote: {path}")


def build_hrsa_meta(meta_path: Path) -> None:
    data = {
        "template_id": "HRSA_NCCPR",
        "application_id": "HRSA-24-YMI-0042",
        "period_start": "2026-01-01",
        "period_end": "2026-06-30",
        "version": "1.0.0",
        "created_at": "2026-07-15T00:00:00Z",
        "plan_vs_actual": [
            {
                "indicator_id": "YMI-01",
                "indicator_name": "Youth enrolled in mentoring",
                "target": 100,
                "actual": 72,
                "variance": -28,
                "variance_pct": -0.28,
                "unit": "participants",
            },
            {
                "indicator_id": "YMI-02",
                "indicator_name": "Mentor-mentee matches sustained 6+ months",
                "target": 80,
                "actual": 61,
                "variance": -19,
                "variance_pct": -0.2375,
                "unit": "matches",
            },
        ],
        "variance_explanations": [
            {
                "indicator_id": "YMI-01",
                "narrative": (
                    "Underperformance. Achieved 72 participants against a target of 100 "
                    "(28% below target). Contributing factors include a six-week hiring delay "
                    "for the Lead Mentor Coordinator position and reduced school referrals."
                ),
                "material": True,
            },
            {
                "indicator_id": "YMI-02",
                "narrative": (
                    "Underperformance. Achieved 61 sustained matches against a target of 80. "
                    "Mentors matched during the hiring gap received delayed training."
                ),
                "material": True,
            },
        ],
        "narrative_sections": {
            "overview": "Harborline Community Services HRSA NCCPR Year 2 mid-year report.",
            "compliance": "All Notice of Award terms confirmed as met.",
        },
        "attachments": [
            "examples/hrsa-nccpr-sample.docx",
        ],
        "placeholders": [],
        "compliance_flags": {
            "plain_writing_act": True,
            "section_508": True,
            "pii_check_passed": True,
            "signoffs_present": ["program_director", "finance_director"],
        },
    }
    _write_meta_yaml(meta_path, data)


def build_samhsa_meta(meta_path: Path) -> None:
    data = {
        "template_id": "SAMHSA_block_grant",
        "application_id": "SAMHSA-MHBG-FY2025-CRWI",
        "period_start": "2024-10-01",
        "period_end": "2025-09-30",
        "version": "1.0.0",
        "created_at": "2025-12-01T00:00:00Z",
        "plan_vs_actual": [
            {
                "indicator_id": "CRWI-01",
                "indicator_name": "Adults served with wellness navigation",
                "target": 200,
                "actual": 214,
                "variance": 14,
                "variance_pct": 0.07,
                "unit": "participants",
            },
            {
                "indicator_id": "CRWI-02",
                "indicator_name": "Crisis line calls responded to within 15 minutes",
                "target": 0.95,
                "actual": 0.91,
                "variance": -0.04,
                "variance_pct": -0.042105,
                "unit": "percent",
            },
        ],
        "variance_explanations": [
            {
                "indicator_id": "CRWI-01",
                "narrative": "On target. Achieved 214 participants against a target of 200 (7% above).",
                "material": False,
            },
            {
                "indicator_id": "CRWI-02",
                "narrative": (
                    "Underperformance. Achieved 91% response rate against 95% target. "
                    "Staff vacancies and elevated call volume in Q1 were primary causes."
                ),
                "material": True,
            },
        ],
        "narrative_sections": {
            "program_summary": "Fictional SAMHSA MHBG illustration for plugin training.",
            "certification": "Authorized representative certifies compliance with all block grant requirements.",
        },
        "attachments": [
            "examples/samhsa-block-grant-sample.docx",
        ],
        "placeholders": [],
        "compliance_flags": {
            "plain_writing_act": True,
            "section_508": True,
            "pii_check_passed": True,
            "signoffs_present": ["program_director", "finance_director"],
        },
    }
    _write_meta_yaml(meta_path, data)


def build_foundation_meta(meta_path: Path) -> None:
    data = {
        "template_id": "custom_foundation",
        "application_id": "NSF-2024-YMI-007",
        "period_start": "2025-01-01",
        "period_end": "2025-12-31",
        "version": "1.0.0",
        "created_at": "2026-02-15T00:00:00Z",
        "plan_vs_actual": [
            {
                "indicator_id": "YMI-F01",
                "indicator_name": "Youth participants enrolled",
                "target": 40,
                "actual": 43,
                "variance": 3,
                "variance_pct": 0.075,
                "unit": "participants",
            },
            {
                "indicator_id": "YMI-F02",
                "indicator_name": "Family engagement sessions held",
                "target": 24,
                "actual": 22,
                "variance": -2,
                "variance_pct": -0.083333,
                "unit": "sessions",
            },
        ],
        "variance_explanations": [
            {
                "indicator_id": "YMI-F01",
                "narrative": "Overperformance. Achieved 43 participants against target of 40 (+7.5%). "
                             "Stronger referral pipeline from partner schools.",
                "material": True,
            },
            {
                "indicator_id": "YMI-F02",
                "narrative": "Near target. Two August sessions cancelled due to low RSVP response.",
                "material": False,
            },
        ],
        "narrative_sections": {
            "executive_summary": "Northstar Foundation final report for Harborline YMI calendar year 2025.",
            "lessons_learned": "Mentor recruitment, family engagement scheduling, and workshop arc refined.",
        },
        "attachments": [
            "examples/foundation-final-report-sample.docx",
        ],
        "placeholders": [],
        "compliance_flags": {
            "plain_writing_act": True,
            "section_508": True,
            "pii_check_passed": True,
            "signoffs_present": ["program_director", "finance_director"],
        },
    }
    _write_meta_yaml(meta_path, data)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    build_hrsa_nccpr(EXAMPLES_DIR / "hrsa-nccpr-sample.docx")
    build_hrsa_meta(EXAMPLES_DIR / "hrsa-nccpr-sample-meta.yaml")

    build_samhsa_block_grant(EXAMPLES_DIR / "samhsa-block-grant-sample.docx")
    build_samhsa_meta(EXAMPLES_DIR / "samhsa-block-grant-sample-meta.yaml")

    build_foundation_final_report(EXAMPLES_DIR / "foundation-final-report-sample.docx")
    build_foundation_meta(EXAMPLES_DIR / "foundation-final-report-sample-meta.yaml")

    print("Done. Run twice and compare SHA256 to verify determinism.")


if __name__ == "__main__":
    main()
