# FAFSA Data Rules: Higher Education Act Title IV Restrictions

This reference covers the restrictions on using FAFSA (Free Application for Federal Student Aid) data, including the Department of Education's Electronic Announcement on FAFSA data use issued November 7, 2024, updated September 30, 2025. It is relevant to any nonprofit that operates college access programs, scholarship programs, or financial aid advising services that receive or handle FAFSA data about the students they serve.

---

## What is FAFSA Data?

FAFSA is the federal application for student financial aid under Title IV of the Higher Education Act (HEA), 20 U.S.C. §1070 et seq. Students (or their parents) submit FAFSA data to the Department of Education, which calculates a Student Aid Index (SAI) and shares the application data with:

- Institutions of higher education (colleges and universities) for financial aid determination.
- State higher education agencies for state grant administration.
- Scholarship-granting organizations under specific authorized-disclosure arrangements.

FAFSA data elements include: student and parent income, assets, household size, dependency status, enrollment plans, tax filing information, Social Security numbers (submitted for identity verification), and the calculated SAI.

---

## The Legal Framework: HEA Title IV and ED Policy

### Statutory Authority

The Higher Education Act restricts the use of FAFSA data to administering student financial aid programs. The relevant provision is 20 U.S.C. §1094(a)(20), which requires institutions to use Title IV program funds and associated data only for the purposes authorized by the Act.

The Department of Education's implementing regulations (34 CFR Part 668) require institutions to establish and maintain administrative capabilities to administer Title IV programs, including data protection and authorized-use controls.

### ED Electronic Announcement (Nov. 7, 2024; Updated Sept. 30, 2025)

The Department of Education's Electronic Announcement clarified that FAFSA data shared with state grant agencies and institutions under Title IV authorization:

- **May only be used to determine an applicant's eligibility for aid and to administer the award of aid.** This is a hard boundary.
- **May not be used for research, program evaluation, reporting, or grant-writing purposes** unless the organization has obtained a separate data-sharing agreement with the Department specifically authorizing such use.
- **May not be disclosed to third-party service providers** (including AI tools, data analytics platforms, or grant consultants) without an authorized data-sharing agreement that covers the third party.
- **Retention** of FAFSA data beyond the period necessary for the authorized purpose is itself a violation.

The 2025 update strengthened enforcement guidance and explicitly addressed AI tools, noting that FAFSA data may not be processed by "machine learning or AI systems not covered by an authorized data-sharing agreement."

---

## Why FAFSA Data Cannot Be Used as Grant-Writing Fodder

### Purpose Limitation

The single most important restriction is purpose limitation. FAFSA data is collected under the authority of Title IV for one purpose: determining student aid eligibility and administering aid. Using it to support grant narratives — even in aggregate, even after de-identification — requires a separate authorization that most nonprofits do not have and cannot easily obtain.

### The Aggregate Fallacy

A common misconception: "If we aggregate the data so that no individual is identifiable, we can use it for grant writing." This is incorrect under Title IV. The restriction is not about identifiability; it is about purpose and authorization. Aggregate statistics derived from FAFSA data without a separate authorization are still derived from an unauthorized use of the underlying data.

The only exception: if your organization computes aggregate statistics exclusively for the purpose of administering the aid program (e.g., internal reporting to your state agency), and those statistics are then independently referenced in a grant narrative without the underlying individual records being accessed for that purpose, the aggregate reporting itself was authorized. But this requires careful data governance to ensure the grant-writing process never touches the individual FAFSA records.

### Consent Does Not Cure the Problem

Unlike HIPAA or FERPA, FAFSA data restrictions are not waivable by individual consent. The restrictions run to the institution/agency receiving the data, not to the individual student. A student cannot authorize your organization to pass their FAFSA data to an AI tool.

---

## FERPA Intersection

Students enrolled at covered educational institutions (schools that receive federal funding) have education records protected under FERPA (see `references/prohibited-data-categories.md`). FAFSA-derived financial aid data maintained by an institution is an education record under FERPA. This means:

- FAFSA-derived data held by an institution is protected by both Title IV restrictions AND FERPA.
- Disclosing it to a third party (including a nonprofit college-access partner) requires a FERPA exception or written consent.
- The most common applicable exception for college-access nonprofits is the "school officials with legitimate educational interest" exception — but this requires a formal agreement between the institution and the nonprofit designating the nonprofit as a "school official."

If your organization receives student financial aid data under a school-official agreement, both FERPA and Title IV apply. Neither permits using the data for grant-writing purposes outside the scope of the agreement.

---

## What Nonprofits Administering College-Access Programs Should Do

### Data Governance

1. **Identify whether you hold FAFSA data**: Review all data-sharing agreements with colleges and state agencies. If your organization receives any data from a college financial aid office or state higher education agency, determine whether it includes FAFSA-derived fields.

2. **Segregate FAFSA-derived data**: Maintain it in a separate, access-controlled system. Do not export it to general program databases.

3. **Define the authorized purpose**: Document what you are authorized to do with the data (typically: determine student eligibility for your scholarship, administer the scholarship award). Everything else is out of scope.

### Grant-Writing Process

For grant narratives that describe the college-access population:

- **Use only pre-computed aggregate statistics** produced by staff with authorized data access, from within the authorized purpose (e.g., "Of the 248 students we served, 79% were Pell-eligible based on their application materials submitted directly to us").
- **Do not feed FAFSA-derived records into any AI tool**. This includes de-identified records, aggregate CSV exports, or summary tables derived from FAFSA data.
- **If a funder requires individual-level or sub-group data beyond what you can provide from your own intake data**, consult legal counsel before proceeding. The answer may be that you cannot satisfy the requirement without violating Title IV.

### Obtaining Authorization for Broader Use

If your organization has a legitimate research or evaluation purpose that requires more granular FAFSA-derived data, the path is:

1. Apply to the Department of Education's Institute of Education Sciences (IES) or the appropriate program office for a data-sharing agreement or Restricted-Use License.
2. Complete all required training and security review.
3. Operate under the terms of the agreement, which will specify permitted uses, security requirements, and destruction procedures.

This process takes months and is designed for research institutions, not program grant writers. For ordinary grant writing, pre-computed aggregates from your own intake data are the correct approach.

---

## Practical Checklist

Before including any student financial data in a grant-writing data pipeline:

- [ ] Have you verified that none of the fields originate from a FAFSA application shared with your organization by a college or state agency?
- [ ] Are all income-level statistics derived from your own intake forms (not from FAFSA-sourced data)?
- [ ] Has your data team reviewed the data-sharing agreements and confirmed the proposed use is within scope?
- [ ] Is the data being passed to any third-party system, including AI tools? If yes, is that third party covered by an authorized data-sharing agreement?

If any checkbox cannot be checked: do not proceed. Consult legal counsel.

---

## Relationship to This Skill

The `pii-deidentification` skill does not handle FAFSA-derived data. The `prohibited_data_detector.py` script cannot reliably detect FAFSA data — there are no distinctive pattern signatures in financial aid records that differ from ordinary financial data. Responsibility for keeping FAFSA data out of the pipeline rests with the program staff and data governance team, not with automated detection.

For grant writing: use only data from your organization's own intake forms, which students complete directly with your program and which are not FAFSA data even if they ask similar questions about income and household size.
