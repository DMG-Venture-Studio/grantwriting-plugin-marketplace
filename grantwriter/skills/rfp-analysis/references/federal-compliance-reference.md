# Federal Compliance Reference

This reference covers the compliance requirements most commonly encountered in federal
grant applications. Each section explains what the requirement is, where it appears in
statute or regulation, and what the grant writer needs to check before submission.

---

## SAM.gov Registration

The System for Award Management (SAM.gov) is the official U.S. government portal for
entities doing business with the federal government. All applicants for federal grants must
be registered and active in SAM.gov at the time of application and must maintain an active
registration throughout the entire award period.

**What to check:**
- Registration is current (SAM.gov registrations expire annually and must be renewed).
- The organization's legal name and address in SAM.gov match exactly what appears on the
  application and the SF-424.
- The Unique Entity Identifier (UEI) assigned by SAM.gov is included on the application.
- No active exclusion record exists (see exclusion check below).

**Where it appears in NOFOs:** NOFOs will state that applicants not registered in SAM.gov
at the time of application will be deemed non-responsive. Some NOFOs include a grace window
of 5–10 business days but this is not standard.

**Common failure mode:** A staff member renewed the SAM.gov registration but used a personal
email address not associated with the organization's account, causing a break in the active
status. Always verify at sam.gov directly, not from memory.

---

## Unique Entity Identifier (UEI)

The UEI replaced the DUNS number as of April 4, 2022 (per 2 CFR Part 25). The UEI is a
12-character alphanumeric identifier assigned through SAM.gov. All federal award applicants
must have a UEI.

**What to check:**
- The UEI appears on the SF-424 (Box 8c).
- The UEI in SAM.gov matches the UEI used on all application documents.
- If the organization is a sub-recipient (passing funds through to another entity), confirm
  the sub-recipient also has an active UEI and SAM.gov registration if required by the prime
  award.

**Note for new organizations:** Obtaining a SAM.gov registration (and thus a UEI) can take
2–4 weeks for new entities. Budget registration time into any grant calendar.

---

## Plain Writing Act (5 U.S.C. § 301; Plain Writing Act of 2010)

The Plain Writing Act of 2010 requires federal agencies to use plain language in documents
they issue. For applicants, the relevance is that NOFOs themselves must be written in plain
language, and some NOFOs explicitly state that applications must also comply.

**Practical implication for grant writers:**
- Write in active voice where possible.
- Avoid bureaucratic jargon and unexplained acronyms.
- Define all program-specific terms on first use.
- Use short sentences. Aim for a Flesch reading ease score above 60 for narrative sections.

**When the compliance flag is set:** The rfp-analysis extractor sets `plain_writing_act: true`
when the NOFO text explicitly references the Plain Writing Act or cites 5 U.S.C. 301.
Even when the flag is not set, plain language is best practice.

---

## Section 508 of the Rehabilitation Act (29 U.S.C. § 794d)

Section 508 requires federal agencies and their contractors/grantees to ensure that
electronic and information technology is accessible to people with disabilities.

**For grant applicants, this means:**
- All electronic submission documents (PDF, Word, Excel) should be made accessible:
  use real text (not scanned images), add alt text to images and charts, ensure reading
  order is logical, use accessible color contrast.
- Presentations and reports published as deliverables under the grant must meet Section 508.
- If the proposed project includes a website, app, or digital tool, the NOFO may require
  a Section 508 compliance plan as an attachment.

**Key standard:** WCAG 2.1 Level AA is the practical target for web-based deliverables.
The PDF/UA standard applies to PDF documents.

**When the compliance flag is set:** The extractor sets `section_508: true` when the NOFO
references "Section 508" or the "Rehabilitation Act."

---

## 2 CFR Part 200 (Uniform Administrative Requirements, Cost Principles, and Audit Requirements)

2 CFR Part 200 (commonly called "Uniform Guidance" or "Super Circular") establishes the
framework governing how federal grant funds are managed, what costs are allowable, and what
audit standards apply. It was revised most recently in 2024.

**Key elements for grant writers:**
- **Allowable costs (Subpart E):** Costs must be necessary, reasonable, and allocable to
  the federal award. Personnel charged to grants must be based on actual time (not budgeted
  time) and supported by time-and-effort records.
- **Budget modifications (§200.308):** Recipients must notify the awarding agency if
  cumulative transfers among budget categories exceed 10% of the total award (or 25% for
  some pass-through entities). Some NOFOs require prior approval for all budget modifications.
- **Procurement standards (Subpart D):** Grantees must use their own documented procurement
  procedures and ensure competitive processes for contracts above micro-purchase thresholds.
- **Equipment (§200.439):** Equipment acquired with federal funds is subject to disposition
  requirements at award closeout.
- **Indirect cost rates (§200.414):** Organizations may use a negotiated indirect cost rate
  agreement (NICRA) or the 10% de minimis rate if they have never had a NICRA.

**The compliance flag `cfr_200`** is set when the NOFO explicitly cites "2 CFR Part 200" or
"Uniform Guidance." All federal awards are subject to this framework regardless of whether
the NOFO cites it by name.

---

## Single Audit Act (31 U.S.C. §§ 7501–7507)

Organizations that expend $750,000 or more of federal awards in a fiscal year are required
to have a single audit performed in accordance with the Single Audit Act and the requirements
in 2 CFR Part 200, Subpart F.

**For grant writers:**
- Include in the risk assessment whether the proposed award will push the organization above
  the $750,000 threshold in any year of the award period.
- If the organization already undergoes a single audit, confirm the most recent audit had no
  material findings; auditors' findings can affect the award decision.
- The compliance flag `single_audit` is set when the NOFO references the Single Audit Act
  or the $750,000 threshold.

---

## Lobbying Restrictions (Byrd Amendment; 31 U.S.C. § 1352)

The Byrd Amendment (Lobbying Disclosure Act, implemented at 31 U.S.C. § 1352) prohibits
the use of federal appropriated funds to influence or attempt to influence federal officers
or employees in connection with the award of any federal contract, grant, loan, or
cooperative agreement.

**What grant writers must know:**
- Applications for federal awards exceeding $100,000 must include a lobbying certification
  (typically Certification Regarding Lobbying, which is often built into the SF-424 or
  provided as a standalone attachment).
- If the organization has used non-federal funds for lobbying activities, SF-LLL
  (Disclosure of Lobbying Activities) must be completed and submitted.
- The prohibition applies only to *appropriated* federal funds; organizations may lobby
  with their own unrestricted funds, but must keep those activities cleanly separated in
  their accounting.

---

## Grants.gov Workflow

Most federal agencies require submission through Grants.gov. Key workflow points:

1. **Find the opportunity:** Search by CFDA/Assistance Listing number or keyword.
2. **Download the application package:** Grants.gov packages contain form instructions and
   workspace components. Always use the official downloaded package, not a prior year's
   version.
3. **Register/verify access:** The authorized organization representative (AOR) must have
   an active Login.gov account linked to the organization's SAM.gov registration. This
   step takes days if not already done.
4. **Submit and track:** After submission, Grants.gov issues a Tracking Number immediately
   and an Application Number after validation (usually within 24–48 hours). Both must be
   saved. Some agencies also require submission through their own system (e.g., HRSA EHBs,
   NIH ASSIST) in addition to or instead of Grants.gov.
5. **Common errors:** Missing attachments (only certain file types accepted), PDF files
   created from scans (not text-readable), filename characters that Grants.gov rejects
   (spaces, special characters), and file size limits.

---

## Agency-Specific Conventions

### HRSA (Health Resources and Services Administration)
- Uses the Electronic Handbooks (EHBs) portal for post-award reporting.
- Project narrative submitted through Grants.gov; post-award through EHBs.
- Typically requires: SF-424, Project Abstract, Project Narrative, Staffing Plan,
  Organizational Chart, Budget, Budget Justification, Attachments.
- Logic models and evaluation plans expected in most HRSA NOFOs.

### SAMHSA (Substance Abuse and Mental Health Services Administration)
- Strong emphasis on evidence-based practices (EBPs); applicants must identify which
  SAMHSA-recognized EBP or evidence-informed practice is being used.
- Applications reviewed by a peer review panel with domain expertise.
- Budget reviews include scrutiny of indirect cost rates and direct vs. indirect allocations.

### NIH (National Institutes of Health)
- Uses ASSIST or other NIH submission systems in addition to Grants.gov.
- Page limits are strictly enforced; reviewers are instructed to stop reading at the limit.
- Research Strategy is the core narrative (Specific Aims, Significance, Innovation, Approach).
- Requires Facilities and Other Resources, Equipment, and Human Subjects sections.
- F&A (Facilities and Administrative) cost rates negotiated through Division of Cost Allocation.

### NSF (National Science Foundation)
- Uses Research.gov for submission.
- Requires Data Management Plan as a supplementary document.
- 15-page limit on Project Description for most programs.
- Reviewers score on Intellectual Merit and Broader Impacts.

### NEH (National Endowment for the Humanities)
- Smaller agency; program officers are accessible and answer pre-application questions.
- Emphasizes public access and dissemination of humanities scholarship.
- Work plans with clear milestones are expected.

### DOE (Department of Energy)
- Uses PAMS (Portfolio Analysis and Management System) for many programs.
- Strong emphasis on technology readiness levels (TRL) for applied research grants.
- Requires Cost Share for many competitive programs.

### HUD (Department of Housing and Urban Development)
- Uses GrantSolutions.gov for many programs.
- Community needs data (e.g., housing gap analysis, poverty concentration maps) are expected
  as evidence.
- Many HUD programs require a Consolidated Plan alignment section.
