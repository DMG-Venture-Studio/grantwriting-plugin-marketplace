"""_build_examples.py — Build fictional sample PDFs for the rfp-analysis skill.

Run once from the plugin root to generate the example PDFs that are checked in.
Uses reportlab (dev dependency only). The resulting PDFs are committed as binary
artifacts; this script is not part of any automated test pipeline.

Usage:
    cd grantwriter
    uv run python skills/rfp-analysis/scripts/_build_examples.py

Output:
    skills/rfp-analysis/examples/sample-hrsa-nofo.pdf
    skills/rfp-analysis/examples/sample-foundation-rfp.pdf

All content is clearly marked [FICTIONAL — STRUCTURE ONLY].
"""

from __future__ import annotations

import sys
from pathlib import Path

# C3: set invariant mode BEFORE any other reportlab import so that
# reportlab uses a fixed creation date instead of wall-clock time,
# making generated PDFs deterministic (stable SHA256 across rebuilds).
import reportlab.rl_config
reportlab.rl_config.invariant = True

try:
    from reportlab.lib.pagesizes import LETTER
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        PageBreak,
        HRFlowable,
    )
    from reportlab.lib import colors
except ImportError:
    print("ERROR: reportlab not installed. Run: uv sync --group dev", file=sys.stderr)
    sys.exit(1)

SKILL_DIR = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = SKILL_DIR / "examples"


def _styles():
    ss = getSampleStyleSheet()
    title = ParagraphStyle(
        "FictionalTitle",
        parent=ss["Title"],
        fontSize=16,
        leading=20,
        spaceAfter=12,
        alignment=TA_CENTER,
    )
    warning = ParagraphStyle(
        "Warning",
        parent=ss["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#8B0000"),
        alignment=TA_CENTER,
        spaceAfter=8,
    )
    h1 = ParagraphStyle(
        "H1",
        parent=ss["Heading1"],
        fontSize=13,
        leading=16,
        spaceAfter=6,
        spaceBefore=12,
    )
    h2 = ParagraphStyle(
        "H2",
        parent=ss["Heading2"],
        fontSize=11,
        leading=14,
        spaceAfter=4,
        spaceBefore=8,
    )
    body = ParagraphStyle(
        "Body",
        parent=ss["Normal"],
        fontSize=10,
        leading=14,
        spaceAfter=6,
    )
    bullet = ParagraphStyle(
        "Bullet",
        parent=body,
        leftIndent=24,
        bulletIndent=12,
    )
    return title, warning, h1, h2, body, bullet


def build_hrsa_nofo():
    """Generate sample-hrsa-nofo.pdf — fictional HRSA NOFO structure."""
    out_path = EXAMPLES_DIR / "sample-hrsa-nofo.pdf"
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=LETTER,
        leftMargin=1 * inch,
        rightMargin=1 * inch,
        topMargin=1 * inch,
        bottomMargin=1 * inch,
    )
    title_s, warning_s, h1, h2, body, bullet = _styles()

    story = []

    # --- Cover Page ---
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph("[FICTIONAL — STRUCTURE ONLY]", warning_s))
    story.append(Paragraph("NOT A REAL GOVERNMENT DOCUMENT", warning_s))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#8B0000")))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(
        "[FICTIONAL] HRSA-FAKE-26-001",
        title_s,
    ))
    story.append(Paragraph(
        "Community Health Workforce Demonstration Program",
        title_s,
    ))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(
        "U.S. Department of Health and Human Services (HHS)<br/>"
        "Health Resources and Services Administration (HRSA)<br/>"
        "Bureau of Health Workforce",
        body,
    ))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("Announcement Type: New", body))
    story.append(Paragraph("Funding Opportunity Number: HRSA-FAKE-26-001", body))
    story.append(Paragraph("Catalog of Federal Domestic Assistance (CFDA): 93.999", body))
    story.append(Paragraph("Application Deadline: June 15, 2026, 11:59 PM ET", body))
    story.append(Paragraph("Award Ceiling: $500,000 per year", body))
    story.append(Paragraph("Period of Performance: 3 years", body))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(
        "This document is fictional and created for structural demonstration purposes only. "
        "All agency names, program titles, CFDA numbers, and dollar amounts are invented. "
        "This document does not represent any actual federal funding opportunity.",
        warning_s,
    ))
    story.append(PageBreak())

    # --- Page 2: Executive Summary and Purpose ---
    story.append(Paragraph("[FICTIONAL] HRSA-FAKE-26-001 — Community Health Workforce Demonstration", h1))
    story.append(Paragraph("Executive Summary", h2))
    story.append(Paragraph(
        "HRSA announces the availability of funds under the Community Health Workforce "
        "Demonstration Program (CHWDP). The purpose of this program is to expand access to "
        "community-based health services in medically underserved areas by training and deploying "
        "community health workers (CHWs). This Notice of Funding Opportunity (NOFO) provides "
        "information to prospective applicants about program requirements, eligibility, the "
        "application process, and post-award expectations.",
        body,
    ))
    story.append(Paragraph(
        "Total available funding under this announcement is $10,000,000. HRSA anticipates "
        "making approximately 20 awards. Awards are subject to the availability of funds and "
        "satisfactory progress by the recipient.",
        body,
    ))
    story.append(Paragraph("Program Purpose", h2))
    story.append(Paragraph(
        "The CHWDP supports community-based organizations and health systems in: (1) recruiting "
        "and training individuals from medically underserved communities to serve as CHWs; "
        "(2) integrating CHWs into primary care, behavioral health, and social services teams; "
        "(3) establishing sustainable workforce pipelines through partnerships with community "
        "colleges and workforce development boards; and (4) collecting and reporting standardized "
        "workforce and patient outcome data.",
        body,
    ))
    story.append(PageBreak())

    # --- Page 3: Section I. Eligibility ---
    story.append(Paragraph("Section I. Eligibility Information", h1))
    story.append(Paragraph("1.1 Eligible Applicants", h2))
    story.append(Paragraph(
        "Eligible applicants are limited to the following entity types:",
        body,
    ))
    for crit in [
        "Public or private nonprofit organizations, including faith-based and community-based organizations",
        "State, local, and tribal governments",
        "Federally Qualified Health Centers (FQHCs) and FQHC Look-Alikes",
        "Institutions of higher education",
        "Hospitals and health systems with a demonstrated community benefit mission",
    ]:
        story.append(Paragraph(f"• {crit}", bullet))
    story.append(Paragraph(
        "For-profit entities are not eligible to apply. Applicants must demonstrate that "
        "their proposed service area includes at least one Health Professional Shortage Area "
        "(HPSA) or Medically Underserved Area/Population (MUA/MUP) as designated by HRSA.",
        body,
    ))
    story.append(Paragraph("1.2 SAM.gov Registration", h2))
    story.append(Paragraph(
        "All applicants must be registered in the System for Award Management (SAM.gov) at "
        "the time of application and must maintain an active registration throughout the award "
        "period. Applicants must provide a valid Unique Entity Identifier (UEI) obtained from "
        "SAM.gov. Applications submitted without a valid UEI will be deemed non-responsive.",
        body,
    ))
    story.append(Paragraph("1.3 Cost Sharing / Matching", h2))
    story.append(Paragraph(
        "Cost sharing is not required under this NOFO. Voluntary uncommitted cost sharing "
        "will not be considered in the review process.",
        body,
    ))
    story.append(PageBreak())

    # --- Page 4: Section II. Program Description Requirements ---
    story.append(Paragraph("Section II. Application and Submission Information", h1))
    story.append(Paragraph("2.1 Application Package", h2))
    story.append(Paragraph(
        "Applications must be submitted through Grants.gov. The complete application package "
        "includes the SF-424 Application for Federal Assistance, Project Abstract, Project "
        "Narrative, Budget and Budget Justification, and all required attachments listed in "
        "Section V.",
        body,
    ))
    story.append(Paragraph("2.2 Required Narrative Sections", h2))
    story.append(Paragraph(
        "The Project Narrative must not exceed 50 pages (excluding attachments, budget, and "
        "SF-424). All documents must comply with the Plain Writing Act (5 U.S.C. 301) and must "
        "be accessible in accordance with Section 508 of the Rehabilitation Act. Submit all "
        "documents as PDF files.",
        body,
    ))
    story.append(Paragraph(
        "The Project Narrative must include the following sections:",
        body,
    ))

    sections_data = [
        ("Section II-A: Statement of Need", "4,500 words maximum"),
        ("Section II-B: Program Description and Approach", "no separate page limit"),
        ("Section II-C: Evaluation Plan", "2,000 words maximum"),
        ("Section II-D: Budget Justification", "no separate page limit"),
        ("Section II-E: Organizational Capacity", "1,000 words maximum"),
    ]
    for sec_name, limit in sections_data:
        story.append(Paragraph(f"<b>{sec_name}</b> — {limit}", bullet))

    story.append(Paragraph(
        "Section II-A (Statement of Need) must include quantitative data on unmet health "
        "workforce needs, HPSA designation documentation, and a description of the target "
        "population. Use of local or regional data is strongly encouraged.",
        body,
    ))
    story.append(Paragraph(
        "Section II-C (Evaluation Plan) must describe the logic model, key performance "
        "indicators, data collection methods, and how findings will be disseminated. "
        "Applicants are expected to participate in any HRSA-funded national evaluation.",
        body,
    ))
    story.append(PageBreak())

    # --- Page 5: Section III. Review and Selection ---
    story.append(Paragraph("Section III. Review and Selection Process", h1))
    story.append(Paragraph("3.1 Merit Review Criteria", h2))
    story.append(Paragraph(
        "Applications will be reviewed by an objective review committee using the following "
        "evaluation criteria. The maximum total score is 100 points.",
        body,
    ))
    criteria = [
        ("Criterion 1: Statement of Need", 25,
         "Quality and extent of evidence documenting health workforce need. Strength of HPSA/MUA "
         "data. Clarity of target population definition."),
        ("Criterion 2: Approach", 35,
         "Feasibility, innovation, and cultural responsiveness of the proposed CHW training "
         "model. Quality of partnerships and community engagement strategy. Adequacy of work "
         "plan and timeline."),
        ("Criterion 3: Organizational Capacity", 20,
         "Demonstrated experience with community health workforce programs. Qualifications of "
         "key personnel. Adequacy of facilities and resources."),
        ("Criterion 4: Sustainability", 20,
         "Credibility of the plan to sustain the CHW workforce after federal funding ends. "
         "Evidence of diversified funding pipeline. Strength of community partnerships."),
    ]
    for crit_name, points, description_text in criteria:
        story.append(Paragraph(f"<b>{crit_name} ({points} points)</b>", body))
        story.append(Paragraph(description_text, bullet))
        story.append(Spacer(1, 4))

    story.append(Paragraph("3.2 Funding Preferences", h2))
    story.append(Paragraph(
        "HRSA will give funding preference to applicants serving rural communities as defined "
        "by the Rural Health Care Act, and to applicants that demonstrate meaningful involvement "
        "of persons with lived experience of health disparities in program design.",
        body,
    ))
    story.append(Paragraph("3.3 Regulatory Compliance", h2))
    story.append(Paragraph(
        "All recipients are subject to the requirements of 2 CFR Part 200 (Uniform Administrative "
        "Requirements, Cost Principles, and Audit Requirements for Federal Awards). Recipients "
        "expending $750,000 or more in federal awards in a fiscal year are subject to the Single "
        "Audit Act requirements. Lobbying with federal funds is prohibited per 31 U.S.C. 1352 "
        "(Byrd Amendment). Certification Regarding Lobbying must be submitted with the application.",
        body,
    ))
    story.append(PageBreak())

    # --- Page 6: Section IV. Attachments and Timeline ---
    story.append(Paragraph("Section IV. Award Administration Information", h1))
    story.append(Paragraph("4.1 Award Notices", h2))
    story.append(Paragraph(
        "Successful applicants will receive a Notice of Award (NoA) electronically from HRSA's "
        "Electronic Handbooks (EHBs). The NoA is the authorizing document; work may not begin "
        "prior to the start date on the NoA.",
        body,
    ))
    story.append(Paragraph("4.2 Reporting Requirements", h2))
    story.append(Paragraph(
        "Recipients must submit: (1) Semi-annual progress reports through HRSA EHBs; "
        "(2) Annual Federal Financial Reports (SF-425) within 90 days after each budget period; "
        "(3) Final Progress Report and Final Financial Report within 90 days after the end of "
        "the period of performance.",
        body,
    ))
    story.append(Paragraph("Section V. Required Attachments", h1))
    attachments = [
        "Attachment A: Project Abstract (1 page)",
        "Attachment B: Logic Model",
        "Attachment C: Organizational Chart",
        "Attachment D: Proof of Nonprofit Status (IRS Determination Letter)",
        "Attachment E: Letters of Support from Community Partners",
        "Attachment F: Indirect Cost Rate Agreement or de minimis rate justification",
        "Attachment G: Certification Regarding Lobbying (Form SF-LLL if applicable)",
    ]
    for att in attachments:
        story.append(Paragraph(f"• {att}", bullet))
    story.append(PageBreak())

    # --- Page 7: Section VI. Application Timeline ---
    story.append(Paragraph("Section VI. Application Timeline", h1))
    story.append(Paragraph(
        "The following timeline applies to this funding opportunity. All deadlines are Eastern "
        "Time. HRSA will not accept late applications.",
        body,
    ))
    timeline_items = [
        ("NOFO Published on Grants.gov", "March 1, 2026"),
        ("Technical Assistance Webinar", "March 20, 2026, 2:00 PM ET"),
        ("Letter of Intent (optional but encouraged)", "April 15, 2026"),
        ("Application Deadline", "June 15, 2026, 11:59 PM ET"),
        ("Objective Review Period", "July–August 2026"),
        ("Anticipated Award Notifications", "September 30, 2026"),
        ("Anticipated Project Start Date", "November 1, 2026"),
    ]
    for event, date_str in timeline_items:
        story.append(Paragraph(f"<b>{event}:</b> {date_str}", bullet))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(
        "Questions regarding this NOFO should be submitted to the Grants Management Specialist "
        "identified on the cover page no later than 10 business days before the application "
        "deadline. HRSA will post responses to Grants.gov.",
        body,
    ))
    story.append(Spacer(1, 0.5 * inch))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#8B0000")))
    story.append(Paragraph("[FICTIONAL — STRUCTURE ONLY] END OF DOCUMENT", warning_s))

    doc.build(story)
    print(f"Written: {out_path} ({out_path.stat().st_size:,} bytes)")
    return out_path


def build_foundation_rfp():
    """Generate sample-foundation-rfp.pdf — fictional foundation RFP structure."""
    out_path = EXAMPLES_DIR / "sample-foundation-rfp.pdf"
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=LETTER,
        leftMargin=1 * inch,
        rightMargin=1 * inch,
        topMargin=1 * inch,
        bottomMargin=1 * inch,
    )
    title_s, warning_s, h1, h2, body, bullet = _styles()

    story = []

    # --- Cover Page ---
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph("[FICTIONAL — STRUCTURE ONLY]", warning_s))
    story.append(Paragraph("NOT A REAL FOUNDATION DOCUMENT", warning_s))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#8B0000")))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph(
        "[FICTIONAL] Northstar Foundation",
        title_s,
    ))
    story.append(Paragraph(
        "2026 Health Equity Open Call",
        title_s,
    ))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("Request for Proposals — Full Proposal Stage", body))
    story.append(Paragraph("Letter of Intent Deadline: March 1, 2026", body))
    story.append(Paragraph("Full Proposal Deadline: May 1, 2026", body))
    story.append(Paragraph("Grant Range: $75,000–$250,000 (two-year grants)", body))
    story.append(Paragraph("Geographic Focus: United States only", body))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(
        "This document is fictional and created for structural demonstration purposes only. "
        "Northstar Foundation does not exist. All program descriptions, dollar amounts, and "
        "criteria are invented.",
        warning_s,
    ))
    story.append(PageBreak())

    # --- Page 2: About the Foundation and Program ---
    story.append(Paragraph("[FICTIONAL] Northstar Foundation 2026 Health Equity Open Call", h1))
    story.append(Paragraph("About Northstar Foundation", h2))
    story.append(Paragraph(
        "The Northstar Foundation (fictional) is a private independent foundation committed "
        "to advancing health equity in communities historically excluded from quality health "
        "care. The Foundation makes grants to nonprofit organizations working at the intersection "
        "of health, housing, and economic opportunity. Annual grantmaking is approximately "
        "$12 million across 60 grants.",
        body,
    ))
    story.append(Paragraph("2026 Health Equity Open Call — Overview", h2))
    story.append(Paragraph(
        "The Health Equity Open Call invites proposals from organizations with deep roots in "
        "their communities that are advancing innovative, equity-centered approaches to improving "
        "health outcomes for populations experiencing the greatest disparities. We are particularly "
        "interested in proposals that: (1) center community voice and leadership; (2) address "
        "structural or systemic determinants of health; and (3) include a credible plan for "
        "learning and adaptation.",
        body,
    ))
    story.append(Paragraph(
        "Northstar does not fund direct service programs that lack a systemic change component, "
        "capital or construction projects, research studies without a practice partner, or "
        "organizations with annual budgets over $10 million.",
        body,
    ))
    story.append(PageBreak())

    # --- Page 3: Letter of Intent ---
    story.append(Paragraph("Part I. Letter of Intent (LOI)", h1))
    story.append(Paragraph(
        "The LOI is required for all applicants. Northstar will review all LOIs and invite "
        "a subset to submit full proposals. Receiving an invitation to submit a full proposal "
        "does not guarantee funding.",
        body,
    ))
    story.append(Paragraph("LOI Requirements", h2))
    story.append(Paragraph(
        "LOIs must be submitted via the Northstar online portal and must not exceed 3 pages "
        "(excluding cover page). The LOI must include:",
        body,
    ))
    loi_items = [
        "Organization name, EIN, and 501(c)(3) status",
        "Project title and one-sentence summary",
        "Statement of the health equity problem being addressed (1 paragraph)",
        "Proposed approach and theory of change (1 paragraph)",
        "Target population and geographic scope",
        "Requested amount and two-year project period",
        "Organizational budget size and primary funding sources",
    ]
    for item in loi_items:
        story.append(Paragraph(f"• {item}", bullet))
    story.append(Paragraph(
        "LOIs will be assessed for strategic fit, organizational track record, and clarity of "
        "approach. Organizations invited to submit full proposals will be notified by April 1, "
        "2026.",
        body,
    ))
    story.append(PageBreak())

    # --- Page 4: Full Proposal Requirements ---
    story.append(Paragraph("Part II. Full Proposal Requirements", h1))
    story.append(Paragraph(
        "Invited organizations must submit a full proposal through the Northstar portal. "
        "The narrative must not exceed 15 pages (excluding budget, budget narrative, and "
        "attachments). Use 11-point font, 1-inch margins.",
        body,
    ))

    proposal_sections = [
        ("Executive Summary", "1 page", True,
         "Concise overview of the organization, problem, proposed solution, and requested amount."),
        ("Theory of Change and Approach", "4 pages", True,
         "Describe the theory of change: what conditions will change, why your approach is likely "
         "to work, and how the program model has been tested or adapted from evidence."),
        ("Community Voice and Co-Design", "2 pages", True,
         "Describe how people with lived experience of the health disparities you address have "
         "shaped the program design and will continue to have voice in implementation."),
        ("Organizational Capacity", "2 pages", True,
         "Brief organizational history, staffing plan for this project, track record with similar "
         "work, and governance structure."),
        ("Budget Narrative", "no page limit", True,
         "Line-by-line justification of the two-year budget. Northstar expects to fund no more "
         "than 25% of an organization's annual operating budget from a single grant."),
        ("Evaluation Framework", "2 pages", True,
         "Learning questions, key indicators, data sources, and how findings will be used for "
         "program adaptation. Northstar grantees complete an annual grantee survey."),
        ("Sustainability and Systems Change", "2 pages", True,
         "How the work will be sustained beyond the grant period. What policy, practice, or "
         "systems changes this grant aims to catalyze."),
    ]
    for sec_name, limit, _req, desc in proposal_sections:
        story.append(Paragraph(f"<b>{sec_name}</b> — {limit}", h2))
        story.append(Paragraph(desc, body))

    story.append(PageBreak())

    # --- Page 5: Evaluation Criteria ---
    story.append(Paragraph("Part III. Review Criteria and Process", h1))
    story.append(Paragraph(
        "Northstar program officers review all full proposals using the rubric below. "
        "Each criterion is scored on a 1–5 scale (1 = weak, 3 = adequate, 5 = exceptional). "
        "Scores are advisory; final funding decisions rest with the Program Director. "
        "The Foundation does not rank proposals by score alone.",
        body,
    ))
    eval_criteria = [
        ("Strategic Fit", "1-5 scale",
         "Degree to which the proposal aligns with Northstar's health equity priorities and "
         "geographic focus."),
        ("Theory of Change Quality", "1-5 scale",
         "Clarity, plausibility, and evidence-groundedness of the theory of change."),
        ("Community Rootedness", "1-5 scale",
         "Depth and authenticity of community relationships; evidence of community-led design."),
        ("Organizational Track Record", "1-5 scale",
         "Past performance managing grants of similar scale; staff qualifications; "
         "financial health."),
        ("Learning Orientation", "1-5 scale",
         "Quality of the evaluation framework; commitment to sharing lessons learned publicly."),
    ]
    for crit_name, scale, desc in eval_criteria:
        story.append(Paragraph(f"<b>{crit_name}</b> — {scale}", body))
        story.append(Paragraph(desc, bullet))
        story.append(Spacer(1, 4))

    story.append(Paragraph("Review Process", h2))
    story.append(Paragraph(
        "All full proposals are reviewed by at least two program officers and may be "
        "presented to the Grants Committee for discussion. Northstar may conduct site visits "
        "or phone interviews with finalists. The Board of Directors makes final award decisions "
        "at the June 2026 board meeting.",
        body,
    ))
    story.append(PageBreak())

    # --- Page 6: Attachments and Timeline ---
    story.append(Paragraph("Part IV. Required Attachments", h1))
    foundation_attachments = [
        "Attachment 1: Two-year project budget (Excel or PDF)",
        "Attachment 2: Most recent audited financial statements",
        "Attachment 3: IRS Form 990 (most recent filing)",
        "Attachment 4: IRS 501(c)(3) determination letter",
        "Attachment 5: Organizational chart",
        "Attachment 6: Board of Directors list with affiliations",
        "Attachment 7: Up to three letters of support (optional)",
    ]
    for att in foundation_attachments:
        story.append(Paragraph(f"• {att}", bullet))

    story.append(Paragraph("Part V. Application Timeline", h1))
    timeline = [
        ("LOI Portal Opens", "February 1, 2026"),
        ("Letter of Intent Deadline", "March 1, 2026, 5:00 PM ET"),
        ("Invitation to Submit Full Proposal", "April 1, 2026"),
        ("Full Proposal Deadline", "May 1, 2026, 5:00 PM ET"),
        ("Program Officer Review Period", "May–June 2026"),
        ("Board Funding Decisions", "June 2026"),
        ("Grant Notification Letters", "July 1, 2026"),
        ("Grant Period Start", "August 1, 2026"),
    ]
    for event, date_str in timeline:
        story.append(Paragraph(f"<b>{event}:</b> {date_str}", bullet))

    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("Questions", h2))
    story.append(Paragraph(
        "Questions may be submitted to grants@northstar-fictional.org (fictional address) "
        "no later than April 15, 2026. Northstar hosts an applicant Q&A webinar on "
        "April 8, 2026 at 1:00 PM ET.",
        body,
    ))
    story.append(Spacer(1, 0.5 * inch))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#8B0000")))
    story.append(Paragraph("[FICTIONAL — STRUCTURE ONLY] END OF DOCUMENT", warning_s))

    doc.build(story)
    print(f"Written: {out_path} ({out_path.stat().st_size:,} bytes)")
    return out_path


if __name__ == "__main__":
    EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    build_hrsa_nofo()
    build_foundation_rfp()
    print("Done. Commit the generated PDFs as binary artifacts.")
