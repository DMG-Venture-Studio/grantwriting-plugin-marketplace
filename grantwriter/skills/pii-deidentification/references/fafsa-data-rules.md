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

---

## Consequences of FAFSA Data Misuse

### Title IV Sanctions

Institutions and organizations that misuse FAFSA data risk loss of Title IV eligibility — meaning loss of access to federal student aid programs altogether. Under 20 U.S.C. §1094, the Department of Education may initiate a Program Review or audit whenever it has reason to believe that an institution or partner organization has violated the terms of its Program Participation Agreement (PPA). Findings of unauthorized FAFSA data use can result in:

- **Limitation**: Restrictions on the types of Title IV programs in which the institution or partner organization may participate.
- **Suspension**: Temporary loss of Title IV eligibility pending corrective action.
- **Termination**: Permanent loss of Title IV eligibility.

For a nonprofit college-access organization whose operations depend on scholarship funds, FAFSA data, or referrals from partner institutions, loss of Title IV participation status can be existential.

### Program Participation Agreement Penalties

The Program Participation Agreement (PPA) is the contract between an institution and the Department of Education that governs Title IV participation. Data-sharing agreements between institutions and nonprofit partners are typically structured as sub-agreements under the PPA framework. Violations by a partner organization flow back to the signing institution and can trigger breach-of-agreement claims, financial liability for improperly used funds, and mandatory audit findings.

A nonprofit that receives student data under a school-official exception or data-sharing agreement and then misuses it — for example, by feeding it into an AI grant-writing tool — has breached its agreement with the institution and may face:

- Termination of the data-sharing agreement.
- Demand for return or destruction of all shared data.
- Civil liability if the breach causes the institution to incur Title IV sanctions.
- Reputational consequences that impair future partnership opportunities.

---

## Worked Example: What Grant Writers Are Tempted to Do vs. What Is Actually Permitted

### The Temptation

A development director at a college-access nonprofit wants to demonstrate program impact in a grant application to a private foundation. The program serves 300 students per year. The director knows that the program's partner college shares a data extract with the nonprofit each semester for scholarship eligibility verification. That extract includes SAI values, EFC (Expected Family Contribution) legacy data, Pell Grant eligibility flags, and household income figures — all FAFSA-sourced fields.

The director wants to write: "92% of students we serve are Pell-eligible, with a median household income of $31,000." The data is right there. It would make a compelling case to the funder.

### Why This Is Not Permitted

The data extract from the partner college is FAFSA-derived data shared under a Title IV authorization. Using it to compute statistics for a grant narrative is a use outside the authorized purpose (scholarship eligibility determination). Even if the resulting statistics are fully aggregated and no individual student is identifiable in the grant proposal, the act of accessing and processing the FAFSA-derived records for grant-writing purposes is itself the unauthorized use.

Additionally, if the director runs the extract through an AI tool to help draft the narrative, that constitutes re-disclosure of FAFSA data to an unauthorized third party — a second, independent violation.

### What Is Actually Permitted

The organization's scholarship eligibility counselors compute, within the authorized eligibility workflow, aggregate statistics about the population they serve. Those aggregates are documented in an internal report produced as part of the authorized program administration function. A grant writer then references those pre-computed figures — not the underlying individual records — in the grant narrative.

The grant writer never accesses the FAFSA-derived extract. The statistics appear in the narrative as outputs of the authorized workflow, not as outputs of a new analytical process applied to FAFSA data.

This distinction — between using pre-computed authorized aggregates and re-running analysis on FAFSA records for a new purpose — is the key compliance line.

Alternatively, the organization can use data collected directly from students through its own intake forms. If the nonprofit asks students to self-report income and Pell eligibility status as part of program enrollment, those self-reported responses are the nonprofit's own data, not FAFSA data, and may be used freely for grant-writing purposes.

---

## Frequently Asked Questions

**Q: We run a FAFSA completion workshop where we help students fill out their FAFSA. Does that make us a FAFSA data custodian?**

A: Not automatically. Assisting students in completing their own FAFSA applications does not by itself make your organization a recipient of FAFSA data under Title IV. You become a FAFSA data custodian only if you receive a data extract from a college, state agency, or the Department of Education under a data-sharing agreement. If you never receive the FAFSA data back — only the student interacts with the federal system — you are not a custodian and the restrictions in this reference do not apply to you.

**Q: A funder's LOI asks us to report what percentage of our students are "Pell-eligible." Can we answer that?**

A: Yes, but only if you derive the percentage from a permitted source. If your organization collects self-reported eligibility information directly from students on its own intake form, you can use that. If the percentage can be computed by counselors within your authorized FAFSA-processing workflow as an administrative output (e.g., a count produced by the eligibility system itself), and that count is documented in an internal report before it is ever used for grant writing, you can reference the pre-computed figure. What you cannot do is pull the FAFSA-derived extract and run a new query on it specifically to answer the LOI question.

**Q: Can we get a data-sharing agreement that lets us use FAFSA data for grant writing?**

A: Such agreements exist in theory — the Department of Education's Institute of Education Sciences (IES) and some program offices do authorize research and evaluation uses of federal education data. However, the process requires institutional review, security review, and formal application, takes months, and is designed for research purposes rather than ongoing grant-writing operations. Most nonprofits will find it more practical to structure their grant narratives around their own intake data.

**Q: Our program uses income data to determine sliding-scale fees. Is that income data FAFSA data?**

A: It depends on the source. If the income data comes from a student's self-reported intake form that your organization collects and maintains, it is your organization's own data. If it was verified against or populated from a government benefit system (including state SNAP or Medicaid systems), it may be FTI (see `references/federal-tax-info-rules.md`). If it came from a college financial aid office, it is likely FAFSA-derived. The source of the data, not its content, determines the applicable restrictions.

**Q: We received a grant from an institution that shares student outcome data with us. Is that FAFSA data?**

A: Student outcome data (enrollment status, credential completion, transfer patterns) maintained by the institution is an education record under FERPA, not necessarily FAFSA data. Whether it contains FAFSA-derived fields depends on what specific data elements are included. Review the data-sharing agreement and the data dictionary for the shared fields. Fields like SAI, EFC, Pell eligibility, and household income or assets are FAFSA-derived. Fields like enrollment status, GPA, and credential type are education records under FERPA but not necessarily FAFSA data.
