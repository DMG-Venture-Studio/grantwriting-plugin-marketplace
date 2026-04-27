# Funder Corpus Sources: Practical Retrieval Guidance

This reference explains where to find the materials needed to build a funder
corpus for voice brief construction, how to retrieve and process each source
type, and how to assess source quality. Use it alongside `references/tone-pattern-analysis.md`
which explains what to extract once the corpus is assembled.

---

## 1. Source Type Overview

The `VoiceBrief.corpus_sources` field accepts six source types. This reference
covers retrieval guidance for each, ordered from highest to lowest signal quality.

| Source Type | Signal Quality | Availability | Notes |
|---|---|---|---|
| `published_priorities` | Very high | Usually public | Includes NOFO/RFP text |
| `program_officer_talk` | Very high | Inconsistent | Conference transcripts, recorded talks |
| `prior_winning_proposal` | High | Rare | When available, highest signal |
| `annual_report` | High | Usually public | Quality varies; older reports decay |
| `990_pf` | Medium | Public via IRS | Grants table shows actual giving |
| `other` | Variable | Variable | Document appropriately |

---

## 2. Published Priorities

### 2.1 What to Collect

Published priorities include any official document in which the funder describes
what it funds, whom it funds, and how it evaluates applications. This category
covers:
- Program-specific RFPs and NOFOs.
- Letter of Inquiry (LOI) guidelines.
- Program area strategy documents and white papers.
- Foundation website "how to apply" and "what we fund" pages.
- Federal NOFO documents (full text, not just the executive summary).

### 2.2 Retrieval Approach

**Foundation funders**: Most major foundations post guidelines publicly on their
websites. Download PDF versions when available; they typically contain more
complete language than HTML pages. Archive the PDF with a retrieval date.

For the Ford Foundation: grants.fordfoundation.org/how-to-apply publishes
current guidelines. The Ford Foundation's annual strategy papers are published
at fordfoundation.org/ideas and contain the richest vocabulary signal.

For the Robert Wood Johnson Foundation: rwjf.org/en/how-we-work/grants/funding-opportunities
publishes open calls. RWJF also publishes program area "explainers" with
high vocabulary signal.

**Federal funders**: Grants.gov is the canonical source for NOFO full text.
Search by CFDA/program number rather than keyword for reliability. Download
the full NOFO including all attachments — application instructions often
contain vocabulary requirements not in the program narrative section.

For HRSA specifically: hrsa.gov/grants/find-funding and the HRSA Electronic
Handbook (EHB) system contain current and historical NOFOs. HRSA NOFOs include
a "Project Description" section with explicit vocabulary expectations that is
the highest-signal document for voice brief construction.

### 2.3 Quality Notes

Published priorities may lag behind actual program officer preferences by 12–24
months. Strategy documents are updated on 3–5 year cycles. Always supplement
published priorities with at least one Tier 1 source (program officer talk or
prior winning proposal) when the funder is a strategic priority for Harborline.

---

## 3. Program Officer Talks

### 3.1 What to Collect

Program officers often speak at conferences, webinars, and informational sessions.
These materials provide the highest-signal vocabulary data because they represent
the actual decision-maker's conceptual framework, not the foundation's official
communications voice. Collect:
- Conference presentation slides and transcripts.
- Recorded webinar transcripts (many foundations post recordings; transcribe
  with a speech-to-text tool).
- Informational session Q&A notes.
- Published interviews with program officers in sector publications (Chronicle
  of Philanthropy, Inside Philanthropy, Stanford Social Innovation Review).

### 3.2 Retrieval Approach

Search YouTube, foundation websites, and sector media for the program officer's
name plus the foundation name plus "webinar" or "conference" or "presentation."
Candid (formerly Foundation Center + GuideStar) maintains a library of recorded
foundation presentations.

For federal funders, HRSA Technical Assistance webinars for specific NOFO
competitions are particularly valuable. These are often posted on HRSA's YouTube
channel or on the grant program's webpage after the recording is available.
SAMHSA similarly posts "pre-application webinar" recordings for block grant
competitions.

### 3.3 Quality Notes

Program officer talks reflect the individual's priorities and may not represent
the foundation's official position. Weight them as context for interpreting
published priorities, not as authoritative statements of what the foundation
will fund. Verify that the program officer who gave a talk you are using is
still at the foundation and still manages the relevant program area.

---

## 4. Prior Winning Proposals

### 4.1 What to Collect

When a prior winning proposal to the target funder is available, it is the
highest-fidelity signal for vocabulary and framing because it represents text
that the funder's reviewers evaluated positively. Collect:
- Previous Harborline proposals to this funder that were funded (from the OKB
  `proposals/` directory).
- Proposals from peer organizations shared under confidentiality agreements
  (with appropriate consent — do not use proposals obtained without authorization).
- Published proposal excerpts in sector literature or foundation case studies.

### 4.2 Limitations

Prior winning proposals carry a survivorship bias: they show what worked in
previous cycles, not necessarily what will work in the current cycle. A proposal
that used "direct service excellence" language successfully in 2021 may underperform
in 2026 if the funder has shifted strategic emphasis toward systems change.

Always use prior winning proposals as one input among several, not as a sole
model. Compare the vocabulary in prior winning proposals against current published
priorities to identify shifts.

### 4.3 Retrieval Approach

Check Harborline's OKB proposals directory first. For proposals from peer
organizations, the Grantsmanship Center maintains a library of funded proposals
in some domains. The Foundation Center library (now Candid) has some funded
proposals available. For federal grants, awarded proposals may be available
via FOIA request from the relevant agency, though this is time-consuming.

---

## 5. Annual Reports

### 5.1 What to Collect

Annual reports provide context for understanding the funder's priorities and
vocabulary but are less directly actionable than NOFO text or program officer
talks. Collect the past two years of annual reports. For federal agencies,
the equivalent is the Congressional Budget Justification (CBJ) document and
the agency's Strategic Plan.

Annual reports are most useful for:
- Understanding the funder's self-description of its theory of change.
- Identifying new strategic priorities that may not yet be reflected in NOFO language.
- Confirming which program areas are currently active versus winding down.

### 5.2 Retrieval Approach

**Foundation funders**: Most post annual reports as PDFs on their websites.
Some post them as Issuu flipbooks. Download the PDF version.

**Federal agencies**: HHS agencies including HRSA and SAMHSA publish annual
performance reports required under the Government Performance and Results
Modernization Act. These are available on each agency's website under "About"
or "Performance." The President's Budget request documents (posted by OMB each
February) include agency narratives with vocabulary signal.

### 5.3 Quality Notes

Annual reports are written by communications staff, not program officers. They
use aspirational language and marketing vocabulary that may not reflect the
evaluative criteria reviewers apply. Weight annual report vocabulary lower than
NOFO text or program officer talks for vocabulary brief construction. Use annual
reports primarily for thematic cluster identification, not for specific vocabulary
preferences.

---

## 6. 990-PF Grants Tables

### 6.1 What to Collect

The IRS Form 990-PF (Return of Private Foundation) includes a grants schedule
that lists every grant made during the tax year: grantee name, amount, purpose
description. The purpose description is typically 1–3 sentences written by
foundation staff and represents the funder's vocabulary for describing funded work.

Aggregate the purpose descriptions from the past 3 years' 990-PF grants tables
for the target funder. This provides a large corpus (often 50–200 grant descriptions)
of funder vocabulary applied to actually funded work.

### 6.2 Retrieval Approach

990-PF forms are public records. Retrieval sources:

- **Candid / ProPublica Nonprofit Explorer**: nonprofits.propublica.org allows
  free access to 990 filings including 990-PF. Search by foundation name and
  download the PDF or structured data.
- **IRS Tax Exempt Organization Search**: apps.irs.gov/app/eos — returns 990
  filings in PDF format.
- **Foundation websites**: Some foundations post their 990-PF directly.
- **Structured data**: Candid distributes machine-readable 990 data via API;
  the NPO Catalogue MCP resource (available in this Claude Code environment)
  provides 990 data for approximately 1.8 million organizations.

For the 990-PF grants table specifically, look for the "Schedule B" or the
"Grants and Contributions Paid" section in Part XV of the 990-PF. The per-grant
purpose descriptions in this section are the target corpus material.

### 6.3 Processing 990-PF Data

After extracting purpose descriptions, clean the text before running through
`funder_corpus_indexer.py`:
- Remove organization names (high-frequency but zero signal).
- Remove dollar amounts (noise for vocabulary analysis).
- Remove boilerplate language ("to support the charitable work of").
- Retain the substantive purpose descriptions ("to fund community organizing
  efforts addressing structural inequality in...").

### 6.4 Quality Notes

990-PF purpose descriptions reflect the funder's vocabulary for describing
already-approved work, not necessarily the vocabulary they want to see in
applications. However, as a large corpus of applied funder vocabulary, they
provide strong signal for the `vocabulary.preferred` list — if the funder
consistently describes funded housing work as "addressing structural
displacement," that phrase belongs in the preferred vocabulary.

---

## 7. Managing the Corpus in the OKB

### 7.1 Storage Convention

Store corpus files in the OKB under `funders/corpus/<funder-id>/`. Name files
with date and source type: `ford-annual-report-2025.pdf`, `ford-nofo-2025-q2.md`,
`ford-po-talk-ssir-2024.md`. Convert PDF sources to plain text or Markdown before
running through `funder_corpus_indexer.py`.

### 7.2 Retrieval Date Discipline

Record the `retrieved_at` date for every corpus source in the VoiceBrief
`corpus_sources` array. This enables:
- Detecting corpus staleness (sources older than 18 months should be reviewed).
- Understanding which version of a funder's strategy the brief reflects.
- Auditing the basis for vocabulary choices if a proposal is reviewed.

### 7.3 Corpus Maintenance

Update the corpus incrementally as new materials become available. When a new
NOFO is released for a target funder, add it to the corpus and regenerate the
`funder_corpus_indexer.py` output before using the voice brief for that cycle.
Do not assume that a voice brief built for last year's NOFO accurately reflects
this year's vocabulary — NOFO language can shift significantly between cycles.

### 7.4 Confidentiality Considerations

Some corpus materials may be confidential:
- Prior winning proposals from peer organizations shared under agreement.
- Program officer meeting notes that were not intended for broad distribution.
- Draft NOFO language circulated for comment before publication.

Do not include confidential materials in a shared corpus directory accessible
to all staff. Store them separately and reference them in the VoiceBrief's
`corpus_sources` array with a `path_or_url` that points to a restricted location
(e.g., `funders/corpus/ford/restricted/`). The voice brief itself is not
confidential; the source materials may be.

---

## 8. Federal Agency Supplementary Sources

### 8.1 Congressional and Regulatory Sources

Federal agency grant priorities are shaped by authorization statutes, annual
appropriations, and agency-issued program notices. High-signal supplementary
sources for HRSA and SAMHSA:

- **Congressional Budget Justification (CBJ)**: Published annually, describes
  each program's budget request and rationale in the agency's own vocabulary.
  Available on agency websites under "Budget."
- **Agency Strategic Plan**: 4-year plans published at the start of each
  administration. Available on agency websites.
- **Program Announcements and Information Notices**: HRSA posts these on
  hrsa.gov/grants/find-funding. They provide early signals about vocabulary
  shifts before NOFO release.
- **Federal Register**: Search for the agency name plus "program priority" or
  "proposed rule" — these documents use the most precise regulatory vocabulary.

### 8.2 HHS Office of Grants Policy

For cross-agency federal vocabulary (cost principles, administrative requirements,
recipient responsibilities), the HHS Grants Policy Statement is the authoritative
source. It is available at hhs.gov/grants/grants-policies-regulations.

---

## 9. Quick-Reference Retrieval Checklist

When building a new funder corpus, work through this checklist:

For a foundation funder:
- [ ] Current program guidelines / how-to-apply page (PDF preferred)
- [ ] Past 2 annual reports (PDF)
- [ ] Past 3 years 990-PF grants table (purpose descriptions extracted)
- [ ] Program officer talk in past 18 months (transcript or notes)
- [ ] Prior winning Harborline proposal to this funder (from OKB)

For a federal funder:
- [ ] Current NOFO full text (from Grants.gov, full PDF)
- [ ] Pre-application TA webinar recording and transcript (if available)
- [ ] Agency Strategic Plan (current cycle)
- [ ] Congressional Budget Justification (current year)
- [ ] Prior funded Harborline application (from OKB proposals directory)

Mark each source collected in the VoiceBrief `corpus_sources` array with its
`type` and `retrieved_at` date before running `funder_corpus_indexer.py`.
