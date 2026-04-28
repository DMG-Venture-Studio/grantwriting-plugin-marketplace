# Foundation Final Report Patterns

## Overview

Foundation final reports are the narrative and financial accountings a nonprofit submits to a private funder at the conclusion of a grant period. Unlike federal reports — which follow prescribed templates, statutory requirements, and regulatory deadlines — foundation final reports vary enormously in format, length, and emphasis across funders. Understanding the common structural patterns and discipline differences allows the `compliance-reporting` skill to adapt its output to the specific foundation's expectations.

This reference covers patterns across three common foundation types: large national foundations (Ford, MacArthur, Kellogg, Robert Wood Johnson Foundation), community foundations (Northstar Foundation in this plugin's fictional setting), and corporate foundations.

## Common Structural Elements

Despite format variation, most foundation final reports share the following structural elements:

### 1. Cover Information
- Grant reference number
- Grant period dates
- Amount awarded
- Organization name and contact information
- Submission date

Some foundations require a cover letter signed by the Executive Director; others accept a signed certification at the end of the report body. The ED's signature communicates organizational ownership of the report content.

### 2. Program Narrative

The program narrative is the heart of the final report. Common sub-sections:

**Goals and Objectives Summary**: Restate the approved goals (from the proposal) and report on achievement. Most foundations want a direct correspondence between what was proposed and what is reported. Grantees should avoid reframing goals retroactively; if goals were formally modified, note the modification and the approved change.

**Activities Completed**: Narrative description of what activities were conducted, in what sequence, with what resources, and serving what population. Strong final reports are specific ("We held six monthly workshops attended by an average of 14 youth participants and two parent/guardian attendees per session") rather than general ("We conducted workshops throughout the year").

**Outcomes Achieved**: Quantitative and qualitative results against the approved outcome indicators. Most foundations by 2026 expect at least basic outcome data (pre/post survey results, service counts, change statistics) rather than output-only reporting. The data should be de-identified and aggregate; no individual beneficiary identifiers should appear in foundation reports.

**Challenges and Adaptations**: Honest reporting of what did not go as planned, why, and what the organization did in response. Funders across all sectors consistently report that candid acknowledgment of challenges, paired with thoughtful response, builds more trust than uniformly positive reports. Hiding variance from a funder creates reputational risk when the next proposal cycle arrives and the program officer has already observed the discrepancy.

### 3. Outcomes and Evidence

The depth of outcome reporting varies by funder type and grant size:

- **Large national foundations** ($100K+ grants): Typically expect outcome data from a validated instrument, disaggregated by at least one demographic dimension (race/ethnicity, age group, or geography). They may require independent evaluation reports as attachments.
- **Community foundations** ($25K–$75K): Expect outcome data but often accept internal measurement tools (pre/post surveys, case notes summary, attendance with program completion rates).
- **Small family foundations** (<$25K): Often satisfied with anecdotal evidence supplemented by a few quantitative indicators. Program narratives carry more weight than tables.

The `plan_vs_actual[]` array in the `ComplianceReport` schema captures quantitative outcomes. Qualitative findings go in `narrative_sections["outcomes_qualitative"]`.

### 4. Financial Report

Most foundation final reports require a financial accounting showing:

- **Budget-to-actuals comparison**: How much was budgeted per line item vs. how much was spent.
- **Unspent funds**: Any balance remaining and the disposition (returned to funder, carried over if allowed, or absorbed into organizational funds).
- **Budget modifications**: Any significant reallocation between line items, particularly if the total line-item shift exceeded the funder's modification threshold (commonly 10–15% of a line item without prior approval).

Some foundations (particularly community foundations) require an auditor's certification or a finance officer signature on the financial statement. Others accept the ED's signature alone.

### 5. Lessons Learned

Lessons learned sections are a distinctive feature of foundation (vs. federal) final reports. Funders investing in organizational learning often weight this section as heavily as outcomes:

- **Programmatic lessons**: What would you do differently? What worked unexpectedly well?
- **Organizational capacity lessons**: Did this grant reveal gaps in staff capacity, data systems, or partner relationships?
- **Field-level lessons**: What does this program's experience suggest about the broader population, issue area, or intervention approach?

The lessons learned section is where AI drafting faces the highest risk of generic output. Specific, organizationally-grounded lessons ("We learned that mentor recruitment is most effective when launched eight weeks before cohort start, not four weeks, because volunteer screening takes longer than our orientation calendar assumed") are more credible and useful than generic statements ("We learned the importance of community engagement"). AI drafts of this section should always be reviewed and enriched by program staff.

### 6. Future Plans

Many funders ask "what happens next" — how will the program be sustained, scaled, or replicated; what is the pathway to sustainability without continued funder support; what has been learned that will inform the next program iteration. This section is effectively the seed of the next proposal and should be drafted with that dual function in mind.

## Funder-Specific Patterns

### Large National Foundations

Funders such as Ford Foundation, MacArthur Foundation, Robert Wood Johnson Foundation, and the Kellogg Foundation:

- Typically use online submission portals (Fluxx, Submittable, or their own systems) with field-by-field entry rather than a single document upload.
- Often have dedicated program officers who review every final report; these individuals have context from prior interactions and will notice inconsistencies with proposal claims.
- May require a separate evaluation report produced by an independent evaluator for grants above a threshold (often $250K+).
- Expect outcome data disaggregated by race, ethnicity, and gender at minimum; some funders (particularly those with explicit equity frameworks) also require disaggregation by immigration status, disability, or income level.
- Use final reports to seed future grantmaking: a strong final report from a current grantee is a significant factor in renewal decisions.

### Community Foundations

Community foundations (Northstar Foundation in this plugin's fictional universe) typically:

- Serve a defined geographic region and maintain closer ongoing relationships with grantees.
- Submit reports through a grants portal (often Foundant or GrantHub) or via email to a program officer.
- Have simpler financial reporting requirements; a budget-to-actuals table signed by the finance director is usually sufficient.
- Place high weight on community impact narratives and local data.
- Often allow and even encourage phone calls with program officers during report preparation; this is a relationship-management opportunity, not just a compliance task.

The plugin's `examples/foundation-final-report-sample.docx` uses the Northstar Foundation pattern: grant reference number, combined narrative and financial report, signed by the ED and finance director.

### Corporate Foundations

Corporate foundations (Comcast Foundation, Target Foundation, JPMorgan Chase Foundation) typically:

- Have stricter brand and formatting guidelines; some provide a locked report template.
- Have shorter report windows and simpler financial requirements.
- Prioritize brand-aligned metrics (number of employees engaged as volunteers, geographic alignment with company operations, media coverage of the program).
- Often require a social media summary or media kit as an attachment.

## The Never-Invent-Numbers Rule in Foundation Context

The same rule that applies to federal reporting applies to foundation reporting: never fabricate or estimate outcome data. The `compliance-reporting` skill emits `TODO:` placeholders when actual data is not available; program staff must supply the actual figures before submission.

Foundation funders may be more forgiving than federal agencies if an organization reports a lower-than-expected number honestly, but they have long memories for organizations that claimed outcomes that could not be documented during a site visit or follow-up audit. A 2024 Candid survey found that several major foundations had begun requesting source documentation for outcome claims as a condition of renewal — a practice previously associated only with federal grants.

## Timing and Relationship Management

Foundation final reports serve a dual function: compliance (demonstrating stewardship of awarded funds) and relationship cultivation (demonstrating the organization's value as a grantee partner). The timing of final report submission signals organizational competence:

- **On-time submission** (within the window specified in the grant agreement, typically 30–60 days after grant period end) signals organizational discipline. Most foundation program officers track submission timeliness as an informal data point in renewal decisions.
- **Early submission** (before the deadline) creates an opportunity for a pre-renewal conversation with the program officer, who now has the final report as context.
- **Late submission** without advance notice is a relationship damage risk, especially with smaller community foundations where the program officer has personal familiarity with each grantee.

If the organization needs additional time to finalize outcome data, reach out to the program officer proactively, explain what data is pending and the expected availability date, and request an extension. Most foundations grant 30–60 day extensions readily when asked in advance; they do not appreciate unexplained late submissions.

## Connecting Final Reports to Next Proposals

The lessons learned section of a final report is structurally the introduction to the next proposal. Program officers at foundations that fund multi-year or renewal grants read final reports alongside the next letter of inquiry or full proposal. Grantees who demonstrate clear-eyed assessment of what worked and what did not — and who articulate a credible plan for improvement — are more compelling renewal candidates than grantees who report uniformly positive outcomes and no operational challenges.

This connection means that the `compliance-reporting` skill and the `proposal-drafting` skill should be invoked in sequence when preparing for a renewal cycle: finalize the final report first, draw the lessons learned into a summary for the OKB, then use those documented learnings as organizational context when drafting the renewal proposal.

## Integration with This Plugin

When invoking the `compliance-reporting` skill for a foundation final report:

1. Set `template_id` to `custom_foundation`.
2. Load the approved proposal's goals and outcome indicators from the `organizational-knowledge-base` skill to confirm alignment.
3. Run `pii-deidentification` on any beneficiary-level data before including outcome statistics.
4. Use `plan_vs_actual[]` for quantitative outcomes; use `narrative_sections[]` for qualitative outcomes, lessons learned, and future plans.
5. For budget reporting, pull actuals from the OKB's financial data and compare to the approved budget on file.
6. HITL gate: program director and finance director must review and sign off before submission.

## Reference Links

- Candid (GuideStar) grantee reporting resources: https://candid.org
- Foundant GLM (common community foundation portal): https://www.foundant.com
- Fluxx (large foundation grants management): https://www.fluxx.io
- Center for Effective Philanthropy grantee feedback survey: https://cep.org/assessments/grantee-perception-report
