# SAMHSA Block Grant Reporting Structure

## Overview and Authority

The Substance Abuse and Mental Health Services Administration (SAMHSA) administers two primary block grants to states: the Community Mental Health Services Block Grant (MHBG) and the Substance Abuse Prevention and Treatment Block Grant (SAPT BG). Both are authorized under the Public Health Service Act, Subpart II (42 U.S.C. 300x et seq.). States receive annual appropriations and are required to submit annual reports documenting expenditures and performance outcomes to SAMHSA.

Sub-recipients — nonprofit service providers that receive pass-through funds from state behavioral health agencies under these block grants — are subject to reporting requirements set by their state behavioral health authority (which acts as the primary grantee). The state authority then aggregates sub-recipient data for its own SAMHSA report. This plugin addresses the sub-recipient reporting layer most commonly encountered by nonprofit grant writers.

States are increasingly passing federal performance reporting requirements down to sub-recipients using standardized templates. The structure described below reflects SAMHSA's federal-level requirements, which states typically mirror for sub-recipients.

## Mental Health Block Grant (MHBG) Reporting Structure

### Annual Report Components

**Part I: Plan Update**
States and sub-recipients describe any changes to the program plan approved in the application. For sub-recipients, this means reporting whether program activities matched the funded plan, and if not, what changed and why.

**Part II: Performance Indicators**
SAMHSA prescribes a set of National Outcome Measures (NOMs) for MHBG-funded programs. Sub-recipients receiving MHBG pass-through funds are required to report the following core domains (actual indicators vary by program type):

- Number of individuals served (by age group, diagnosis category, and race/ethnicity where applicable)
- Number of individuals who gained or maintained employment
- Number of individuals who lived in stable housing
- Number of individuals who had no involvement with the criminal justice system
- Number of individuals who reported improved functioning (using validated instruments such as the BASIS-24 or equivalent)
- Number of individuals who had no psychiatric inpatient hospitalizations

For each indicator, sub-recipients report:
- Annual performance target (as specified in the approved sub-recipient agreement)
- Actual performance
- "Achieved" or "Not Achieved" determination
- Remediation narrative for any "Not Achieved" indicator

**Part III: Expenditure Report**
A summary of funds expended by activity category, consistent with the approved budget. States typically require sub-recipients to submit this on their own template, reconciled to the state's draw-down records from SAMHSA.

**Part IV: Compliance Certifications**
Sub-recipients certify compliance with:
- Non-supplanting requirement (block grant funds may not replace state or local funds that would have been expended for the same purpose)
- Prohibition on using funds for inpatient hospital services (MHBG-specific restriction under 42 U.S.C. 300x-2(b)(1))
- Prohibition on using funds for construction or major renovation
- Minimum maintenance-of-effort requirement (where applicable)
- Data privacy requirements for individuals served

## Substance Abuse Prevention and Treatment Block Grant (SAPT BG) Reporting Structure

The SAPT BG reporting structure parallels the MHBG but has distinct performance domains:

**Treatment Services NOMs:**
- Number of individuals who completed substance abuse treatment
- Number who reported abstinence from primary substance at follow-up
- Number who maintained or gained employment
- Number who lived in stable housing
- Number with no criminal justice involvement

**Prevention Services NOMs:**
- Number of individuals reached with prevention programming
- Number of communities with evidence-based prevention programs implemented
- Pre/post change in knowledge or attitudes (for universal programs)

**Statutory Restrictions (SAPT BG specific):**
- At least 20% of SAPT BG funds must be spent on primary prevention programs (42 U.S.C. 300x-31)
- At least 5% must be spent on services for pregnant women and women with dependent children
- No funds may be used for needle or syringe exchange programs in some states (varies by state law and federal carve-out status)

## Variance Reporting Discipline

SAMHSA's reporting framework has a binary pass/fail structure ("Achieved" / "Not Achieved") but requires substantial narrative for any Not Achieved indicator. The required elements of a remediation narrative under SAMHSA block grant reporting are:

1. **Root cause analysis**: What specific factor(s) caused the shortfall? (Staffing vacancy, referral pipeline reduction, program modification, data collection methodology change, external event.)
2. **Timeline of deviation**: When during the fiscal year did performance fall below trajectory?
3. **Corrective actions implemented**: What was done, and when?
4. **Impact assessment**: Did the corrective action result in measurable recovery within the reporting year? If not, what is the projection for the next year?
5. **Target revision request**: If the root cause is structural (not recoverable), sub-recipients may request a revised target for the next year through the state authority.

The `variance_explainer.py` script in this skill generates narrative that addresses elements 1–3. Elements 4–5 require human input from program staff and must be added before submission.

## Data Privacy Requirements

SAMHSA block grant programs serve individuals with mental health conditions and substance use disorders — two of the most sensitive data categories in federal law:

- **42 CFR Part 2** (Confidentiality of Substance Use Disorder Patient Records): Applies to programs that hold themselves out as providing substance use disorder treatment and receive federal assistance. Individually identifiable records under Part 2 carry strict disclosure restrictions that supersede HIPAA in most circumstances. No Part 2-covered data may be processed through any AI tool without a specific authorization mechanism.
- **HIPAA Privacy Rule**: Applies to covered behavioral health providers. De-identification under HIPAA Safe Harbor (45 CFR 164.514(b)) requires removal of 18 specified identifiers.
- **SAMHSA de-identification guidance**: SAMHSA's data privacy guidance for block grant reporting requires that all individual-level data submitted in reports use aggregate counts with cell suppression for counts below 11.

For this plugin: the `pii-deidentification` skill must be run on all beneficiary-level data before it flows into compliance reports. For programs subject to 42 CFR Part 2, only aggregate data (not de-identified individual records) should enter the AI workflow.

## Uniform Reporting System (URS)

SAMHSA maintains the Uniform Reporting System, which is the data collection and aggregation platform for block grant performance data at the state level. Sub-recipients typically do not submit directly to the URS; they submit to their state authority, which aggregates the data and uploads to URS.

The outcome indicators tracked in the URS are documented in the `outcome-framework-design` skill's `references/samhsa-urs.md` reference file.

## Interaction with This Plugin

When invoking the `compliance-reporting` skill for a SAMHSA block grant sub-recipient report:

1. Set `template_id` to `SAMHSA_block_grant`.
2. Map each SAMHSA NOM indicator to an entry in `plan_vs_actual[]`. Use the indicator_id format from the state's sub-recipient agreement (e.g., "MHBG-NOM-01" for the first NOM indicator).
3. For each "Not Achieved" indicator, `material` must be `true` in the `variance_explanations[]` entry.
4. The `compliance_flags.pii_check_passed` field must be `true` before submission. If the program serves individuals subject to 42 CFR Part 2, document this in `narrative_sections["data_privacy_note"]`.
5. The `signoffs_present` array must include both `"program_director"` and `"finance_director"` before the report is submitted to the state authority.
6. Statutory restrictions (non-supplanting, expenditure floors for prevention and women's services) must be addressed in `narrative_sections["compliance_certifications"]`.

## Common Failure Modes

**Failure Mode 1: Not Achieved narrative that restates the problem without a corrective action.**
State block grant monitors routinely return reports that say "We did not meet the target because we had low enrollment" without specifying what was done about it. The corrective action and its measurable result are required.

**Failure Mode 2: Expenditure categories that don't map to state reporting codes.**
State authorities use their own budget category codes, which may not align with federal Uniform Administrative categories. Sub-recipients should confirm category definitions with their state program officer before preparing the expenditure report.

**Failure Mode 3: Aggregate counts that enable re-identification.**
Reporting "2 individuals served in this ZIP code who are [demographic group]" can re-identify program participants even without direct identifiers. Any cell with fewer than 11 individuals should be suppressed (reported as "<11") following SAMHSA guidance.

**Failure Mode 4: Ignoring 42 CFR Part 2 when applicable.**
Programs that receive SAPT BG funds and provide substance use disorder treatment must ensure that no individually-identifiable substance use disorder patient records — even de-identified under HIPAA — flow through AI tools without appropriate authorization. This is a hard stop; the `pii-deidentification` skill's `prohibited_data_detector.py` will flag this category.

## Timing and Deadlines

SAMHSA block grant annual reports are due according to schedules set by each state's behavioral health authority, which in turn must meet SAMHSA's federal reporting deadlines. General patterns:

- **MHBG annual report to state**: typically due 60–90 days after the end of the federal fiscal year (i.e., December–January for an FFY ending September 30).
- **SAPT BG annual report to state**: similar timeline; many states require submission by December 1.
- **State submission to SAMHSA**: states submit aggregate data to the Uniform Reporting System (URS) by January 1 following the fiscal year end.

Sub-recipients should confirm their specific deadlines in writing with their state program officer at the start of each fiscal year. Late sub-recipient reports cause states to miss their SAMHSA deadlines, creating friction in the funding relationship that affects future award amounts.

## Coordination with State Technical Assistance

Most state behavioral health authorities provide technical assistance to sub-recipients during the annual reporting cycle, including: report template walk-throughs, data validation support, and one-on-one calls for sub-recipients with complex remediation narratives. Engage with state TA staff early — particularly if the organization anticipates multiple "Not Achieved" indicators — rather than submitting a report that arrives at the state level requiring extensive revision.

## Reference Links

- SAMHSA Mental Health Block Grant reporting guidance: https://www.samhsa.gov/grants/block-grants/mhbg
- SAMHSA Substance Abuse Prevention and Treatment Block Grant: https://www.samhsa.gov/grants/block-grants/sabg
- SAMHSA FY22-23 MHBG Annual Report (example of state-level format): https://www.samhsa.gov/sites/default/files/grants/fy22-23-mhbg-report.pdf
- 42 CFR Part 2 (Substance Use Disorder Confidentiality): https://www.ecfr.gov/current/title-42/part-2
- SAMHSA Uniform Reporting System (URS): https://www.samhsa.gov/data/report/uniform-reporting-system-urs-output-tables
