# SF-425 Federal Financial Report (FFR)

## Overview and Authority

The SF-425 Federal Financial Report (FFR) is the standard form used by all federal grant recipients to report financial status for federal grant awards. It replaces the former SF-269 and SF-272 forms. Authority derives from the Office of Management and Budget's (OMB) Uniform Administrative Requirements, Cost Principles, and Audit Requirements for Federal Awards (2 CFR Part 200), and specifically from 2 CFR 200.328 (Financial reporting requirements).

The SF-425 is submitted separately from programmatic progress reports (such as HRSA NCCPRs or SAMHSA block grant reports). For most federal awards, the SF-425 is submitted:

- **Semi-annually**: for most DHHS, HRSA, SAMHSA, and other HHS agency awards.
- **Annually**: for some smaller or less complex awards.
- **At award close-out**: final SF-425 due within 120 days of the end of the project period (2 CFR 200.344).

## Field-by-Field Description

The SF-425 has two pages. Page 1 contains identification and financial summary fields; Page 2 (SF-425A) is used for multi-project or pooled reporting and is typically not required for single-project nonprofit grants.

### Page 1 Fields

**1. Federal Agency and Organizational Element to Which Report is Submitted**
Name of the awarding agency (e.g., "Health Resources and Services Administration") and the specific program office.

**2. Federal Grant or Other Identifying Number Assigned by Federal Agency**
The grant number as it appears on the Notice of Award (e.g., "1H80CS12345-01-00"). This is a required field; report will be rejected without it.

**3. Recipient Organization**
Legal organization name and EIN exactly as they appear in SAM.gov. A mismatch between the SF-425 and SAM.gov registration is a common cause of rejection.

**4a. DUNS Number / UEI**
As of April 2022, the federal government transitioned from DUNS numbers to Unique Entity Identifiers (UEIs). Use the 12-character UEI from SAM.gov.

**4b. EIN**
Federal employer identification number.

**5. Recipient Account Number or Identifying Number**
The grantee's internal tracking number for this award. Optional but recommended for internal reconciliation.

**6. Report Type**
Check one: Annual, Semi-Annual, Final. Final reports trigger close-out procedures.

**7. Basis of Accounting**
Check one: Cash or Accrual. Most nonprofits report on a cash basis; those with accrual-basis accounting systems should report on accrual. This field must be consistent across all SF-425s for the same award.

**8. Project/Grant Period**
- **From**: Project period start date (from NoA).
- **Through**: Project period end date (from NoA), not the current budget period end date.

**9. Reporting Period End Date**
The end date of the period covered by this specific report (e.g., June 30, 2026 for a semi-annual report covering January–June).

**10a. Cash Receipts**
Total federal cash received (drawn down from the Payment Management System or direct deposit) during the reporting period.

**10b. Cash Disbursements**
Total federal cash disbursed (expended) for allowable costs during the reporting period.

**10c. Cash on Hand**
Line 10a minus Line 10b. Must be $0 for cost-reimbursement grants that draw down on a reimbursement basis.

**10d. Total Federal Funds Authorized**
The cumulative authorized federal award amount as of the reporting period end date (from the current NoA).

**10e. Federal Share of Expenditures**
Total allowable costs charged to the federal award as of the reporting period end date. This is the cumulative figure, not just the current period.

**10f. Federal Share of Unliquidated Obligations**
Obligations that have been incurred but not yet paid. For cash-basis reporters, this is typically $0. Accrual-basis reporters include unpaid but incurred costs here.

**10g. Total Federal Share**
Line 10e plus Line 10f.

**10h. Unobligated Balance of Federal Funds**
Line 10d minus Line 10g. Large unobligated balances (typically more than 25% of the annual budget at mid-year, or any significant balance at close-out) require narrative explanation.

**10i. Total Recipient Share Required**
If the award requires cost sharing or matching, this field states the total required match. Leave blank if no cost sharing is required.

**10j. Recipient Share of Expenditures**
Cumulative cost-sharing expenditures from non-federal sources. Must equal or exceed Line 10i at close-out for awards with required match.

**10k. Remaining Recipient Share to Be Provided**
Line 10i minus Line 10j. Must be $0 at final report for awards with required match.

**10l. Total Indirect Expense**
Cumulative indirect costs (overhead) charged to the award. If the organization has a federally negotiated indirect cost rate (NICRA), indirect costs here must be consistent with the approved rate and base.

**10m. Remarks**
Free-text field for explanations of unusual items, request for no-cost extension, budget modification requests, or any other notes. This is where unobligated balance explanations go.

**11. Certification**
Signature of the Authorized Organizational Representative (AOR), title, telephone, email, and date. The AOR must be registered in SAM.gov and the individual whose signature appears must have authority to bind the organization.

## Common Errors and Rejection Reasons

**Error 1: Cumulative vs. Period Figures**
Lines 10d–10l are cumulative (project-to-date), not period-specific. A common error is entering only the current period's expenditures in Line 10e rather than the cumulative total. This makes it appear that the grantee has spent less than budgeted and can trigger unobligated balance inquiries.

**Error 2: Basis of Accounting Inconsistency**
Switching between cash and accrual basis across reporting periods creates reconciliation problems and triggers post-award monitoring questions.

**Error 3: Federal Share Exceeds Authorization**
Line 10g must never exceed Line 10d. If it does, the form will be rejected. This error typically reflects a draw-down of funds not yet authorized, or an incorrect authorized amount.

**Error 4: Indirect Rate Mismatch**
If the organization has a NICRA at 11% of modified total direct costs (MTDC), Line 10l must reflect the NICRA rate applied to the correct base. Applying the rate to total direct costs (rather than MTDC) inflates the indirect charge and can trigger audit findings.

**Error 5: Missing UEI or EIN**
The Payment Management System (PMS) cross-references the UEI and EIN on the SF-425 against SAM.gov. Any mismatch (including a name variation like "Inc." vs. "Incorporated") causes rejection.

**Error 6: Final Report Not Filed**
The final SF-425 is due within 120 days of project period end. Missing this deadline can result in the unobligated balance being de-obligated immediately and loss of the ability to request a no-cost extension.

## Relationship to Other Reports

The SF-425 covers only the financial status of the award. Programmatic status is covered by the appropriate progress report for the program type (NCCPR for HRSA, annual report for SAMHSA, project report for NIH, etc.). Both must be consistent:

- Expenditure figures on the SF-425 must match the budget narrative in the programmatic report.
- Unobligated balances on the SF-425 must be explained in the programmatic report if significant.
- Budget modification requests should appear in both the SF-425 Remarks field and the programmatic report's budget section.

The `compliance-reporting` skill generates programmatic narrative reports, not the SF-425 itself. However, the `plan_vs_actual[]` data and expenditure tables in the generated report must reconcile with the SF-425 figures. Finance staff are responsible for reconciliation before submission.

## Integration with This Plugin

The `compliance-reporting` skill uses `template_id: SF-425_federal_financial` for cases where the user is preparing metadata or a cover memo for an SF-425 submission, or for tracking SF-425 submission status in the `ComplianceReport` schema. The skill does not auto-fill the SF-425 form fields (which are submitted via PMS or agency-specific portals), but it generates the narrative context and ensures that expenditure figures in narrative reports align with SF-425 data.

When a user says "I need to file the federal financial report" or "SF-425 is due," the skill should:

1. Prompt for the reporting period end date and the current cumulative expenditure data.
2. Generate a reconciliation table (from `plan_vs_actual[]` expenditure indicators) that the finance director can use to complete Lines 10e–10l.
3. Flag any unobligated balance above 20% for narrative explanation in Line 10m.
4. Note the deadline for submission (30 days after period end for semi-annual; 120 days after project end for final).
5. Remind the user that the AOR must certify and submit; this step cannot be delegated to AI.

## Submission Platform

The SF-425 is submitted via the **Payment Management System (PMS)** at https://pms.psc.gov for most DHHS/HHS awards. Some agencies (DOE, NSF, NEA, NEH) use their own grant management systems. The PMS requires individual login credentials for the AOR and specific draw-down permissions; no AI tool should ever receive or store PMS credentials.

## No-Cost Extension Requests

A no-cost extension (NCE) allows a grantee to extend the project period without additional federal funds, providing more time to complete approved activities. NCEs are relevant to the SF-425 because:

- The final SF-425 deadline (120 days after project period end) shifts when an NCE is approved. The new deadline is 120 days after the extended project period end date.
- An NCE request typically requires documentation of the unobligated balance and a justification for why additional time (rather than funds) is needed.
- Most HHS agencies allow one automatic NCE of up to 12 months for non-research grants; a second NCE requires prior approval from the grants management officer.

When an NCE is in effect, ensure the `period_end` field in the `ComplianceReport` schema reflects the extended project period end date, not the original end date from the initial Notice of Award.

## Indirect Cost Rate Documentation

Line 10l (Total Indirect Expense) on the SF-425 must be consistent with the organization's approved indirect cost rate documentation:

- If the organization has a federally negotiated indirect cost rate agreement (NICRA), the rate and base must match the NICRA on file with the cognizant federal agency (typically DHHS Division of Cost Allocation for HHS awards).
- If the organization uses the 10% de minimis rate under 2 CFR 200.414(f), it must not have a current or expired NICRA and must not have previously received a negotiated rate. Switching between the de minimis rate and a negotiated rate within a project period requires prior approval.
- The `budget-narrative` skill's `indirect_cost_check.py` script validates indirect cost arithmetic; run it before finalizing the SF-425 figures.

## Reference Links

- SF-425 form and instructions: https://grants.gov/forms/post-award-reporting-forms.html
- 2 CFR 200.328 (Financial reporting): https://www.ecfr.gov/current/title-2/part-200/section-200.328
- 2 CFR 200.344 (Closeout): https://www.ecfr.gov/current/title-2/part-200/section-200.344
- Payment Management System: https://pms.psc.gov
- SAM.gov (UEI registration): https://sam.gov
