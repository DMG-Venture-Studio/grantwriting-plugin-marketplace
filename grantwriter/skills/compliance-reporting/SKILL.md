---
name: compliance-reporting
description: This skill should be used when the user says "SF-425", "NCCPR", "HRSA progress report", "SAMHSA block grant report", "foundation final report", "quarterly grant report", or "compliance narrative". Generates required narrative for federal and foundation reports from program data, Notice of Award, logic model, and prior period's report.
version: 0.1.0
---

# compliance-reporting

## Overview

The `compliance-reporting` skill generates grant compliance reports — federal progress reports, federal financial report supporting narratives, and foundation final reports — from structured program data. It produces a `ComplianceReport` object (defined in `schemas/compliance_report.schema.json`) containing plan-versus-actual tables, variance-explanation narratives, required narrative sections, attachment references, and compliance flag attestations.

The skill applies two non-negotiable disciplines across all template types: the never-invent-numbers rule and the variance-explanation discipline. These are described in detail below and enforced by the bundled scripts.

## When to Invoke

Invoke this skill when a user references any of the following:

- "SF-425" or "federal financial report"
- "NCCPR" or "HRSA progress report" or "noncompeting continuation"
- "SAMHSA block grant report" or "MHBG report" or "SAPT report"
- "foundation final report" or "grant closeout report"
- "quarterly grant report" or "semi-annual report"
- "compliance narrative" or "progress report narrative"
- "variance explanation" or "plan vs. actual"

The skill requires the following inputs at minimum: the Notice of Award (or funder agreement) specifying approved targets, program-period outcome data (de-identified), the prior period's report for context, and the reporting template type.

## Delegation to Upstream Skills

Delegate docx file I/O to the upstream `docx` skill. All `.docx` file creation and manipulation — including building the report document from the generated sections — runs through the `docx` skill's tools. The `_build_examples.py` script in this skill uses python-docx directly for example generation only; production report building delegates to `docx`.

Delegate xlsx (embedded tables) to the upstream `xlsx` skill. Budget tables embedded in reports, plan-versus-actual tables formatted as spreadsheets, and any Excel-based attachments route through the `xlsx` skill.

## Template Enum

The `template_id` field in the `ComplianceReport` schema accepts four values:

**`HRSA_NCCPR`**: Noncompeting Continuation Progress Report for HRSA awards. Requires performance measure data mapped to the approved EHB fields, a challenges-and-remediation narrative for each measure below target, a budget-to-actuals comparison aligned with the separately-submitted SF-425, and evidence of compliance with Notice of Award terms. See `references/hrsa-nccpr.md` for full field requirements, page limits, and common failure modes.

**`SAMHSA_block_grant`**: Annual report for SAMHSA block grant sub-recipients. Structures reporting around National Outcome Measures (NOMs) with "Achieved" / "Not Achieved" determinations per indicator, remediation narratives for Not Achieved indicators, an expenditure report by category, and compliance certifications including the non-supplanting and statutory expenditure-floor attestations. See `references/samhsa-block-grant.md`.

**`SF-425_federal_financial`**: Supporting narrative and reconciliation context for the SF-425 Federal Financial Report. The SF-425 form itself is submitted through the Payment Management System (PMS) and cannot be auto-filled by this skill. This template generates the reconciliation tables, unobligated-balance explanations, and budget-modification request narratives that inform SF-425 completion. See `references/sf-425-ffr.md`.

**`custom_foundation`**: Flexible template for private foundation final and interim reports. Adapts the `ComplianceReport` structure to the specific funder's format requirements: program narrative, outcomes-and-evidence section, financial summary, and lessons learned. See `references/foundation-final-report-patterns.md`. When a writing brief from `funder-brief-intake` exists at `<okb-root>/funders/<ein>-outreach-brief.json`, consult `writing_slots.pre_submission_checklist` for ancillary deliverables (board resolutions, audit attachments, fiscal-sponsor letters) that the report's submission packet must include alongside the narrative.

## Never-Invent-Numbers Rule

When `actual` data is missing for any indicator in `plan_vs_actual[]`, this skill emits a `TODO:` placeholder in the `variance_explanations[].narrative` field and surfaces that placeholder in the `placeholders[]` array. The skill never fabricates a number, interpolates from prior periods, or estimates a likely value to fill a gap.

The canonical placeholder format, enforced by `variance_explainer.py`:

```
TODO: actual data not yet available for <indicator_id>; cannot compute variance.
```

Downstream consumers (program staff, the finance director, the Authorized Organizational Representative) must replace these placeholders with verified actual data before submission. The `placeholders[]` array in the schema exists specifically to surface all outstanding TODOs in one place, making the sign-off checklist actionable.

Rationale: fabricated outcome numbers in federal compliance reports can constitute a false statement under 18 U.S.C. 1001 and can trigger grant suspension, award termination, and referral for debarment. For foundation reports, discovered fabrications destroy funder relationships for years. The one-time cost of emitting a placeholder is far lower than the cost of a compliance finding.

## Variance-Explanation Discipline

Variance language is allowed but must follow specific conventions. The `variance_explainer.py` script implements these conventions:

**On target (|variance_pct| < 10%)**: "On target. Achieved X against a target of Y."

**Underperformance (variance_pct < -10%)**: "Underperformance. Achieved X against a target of Y (Z% below target). Common factors include staffing transitions, intake delays, and partner referral patterns. Sub-period detail attached." — The narrative names the cause, quantifies the deviation, and references supporting documentation. Do not catastrophise or use language that suggests the program is failing systemically based on a single-period variance.

**Overperformance (variance_pct > +10%)**: "Overperformance. Achieved X against a target of Y (+Z%). Reasons: stronger-than-expected referral pipeline, expanded service hours, or measurement methodology adjustments." — Overperformance is explained, not celebrated. Funders reading over-performance reports without explanation often wonder whether the target was set too low, whether measurement methodology changed, or whether the data is accurate. Transparent explanation prevents these questions.

The `material` flag in each `variance_explanations[]` entry is `true` when the variance warrants funder attention: all underperformance above 10%, all overperformance above 10%, and all cases where `actual` is null.

Human reviewers must enrich the AI-generated variance explanations with specifics: the particular hiring vacancy, the named partner organization that reduced referrals, the specific schedule change that affected attendance. The AI draft provides structure and allowed language; the program director provides the organizational facts.

## Plain Writing Act and Section 508

Federal reports produced under this skill must comply with the Plain Writing Act (5 U.S.C. 301 note) and Section 508 of the Rehabilitation Act (29 U.S.C. 794d).

Run `section_508_lint.py` on every Word document attachment before submission:

```
uv run python skills/compliance-reporting/scripts/section_508_lint.py <docx-path>
```

The script checks: inline image alt text, table header rows, heading level continuity, and Flesch-Kincaid grade level (threshold: 14). All findings must be resolved before `compliance_flags.section_508` is set to `true`.

Run `reading_level_check.py` from the `proposal-drafting` skill for a secondary plain-language review. Target grade level 10–12 for federal reports.

See `references/plain-writing-act.md` for jargon avoidance patterns (nominalization, passive voice, acronym overload). See `references/section-508.md` for alt text, table header, and heading structure requirements.

## Hand-off

**To `pii-deidentification`**: The `pii-deidentification` skill must be run on any beneficiary-level data BEFORE this skill processes it. The `compliance_flags.pii_check_passed` field must be `true` before the `ComplianceReport` is used as input to any document generation step. For programs subject to 42 CFR Part 2 (substance use disorder records), only aggregate data (not de-identified individual records) may enter the AI workflow; see `skills/pii-deidentification/references/prohibited-data-categories.md`.

**To the Organizational Knowledge Base**: After the report is finalized and signed off, write the period's actual outcomes into the OKB's `OutcomesData` entries via the `organizational-knowledge-base` skill. This ensures that the next period's planning and future proposals draw on verified, period-specific data rather than projections.

**From `outcome-framework-design`**: The measurement plan produced by the `outcome-framework-design` skill maps each indicator to a collection method and cadence. The `plan_vs_actual[]` array in this skill's output should use the same `indicator_id` values as the measurement plan to maintain traceability.

## Bundled Resources

Reference documentation:
- `references/hrsa-nccpr.md` — HRSA NCCPR fields, page limits, and common failure modes.
- `references/samhsa-block-grant.md` — SAMHSA block grant report structure and NOM requirements.
- `references/sf-425-ffr.md` — SF-425 Federal Financial Report field-by-field description.
- `references/foundation-final-report-patterns.md` — Foundation final report structure across funder types.
- `references/plain-writing-act.md` — Reading-level expectations and jargon avoidance patterns.
- `references/section-508.md` — Alt text, heading structure, table headers, and contrast requirements.

Example documents and paired metadata:
- `examples/hrsa-nccpr-sample.docx` — Harborline Youth Mentoring Initiative HRSA NCCPR.
- `examples/hrsa-nccpr-sample-meta.yaml` — ComplianceReport schema metadata for the HRSA sample.
- `examples/samhsa-block-grant-sample.docx` — Fictional SAMHSA block grant sub-recipient report.
- `examples/samhsa-block-grant-sample-meta.yaml` — ComplianceReport schema metadata for the SAMHSA sample.
- `examples/foundation-final-report-sample.docx` — Northstar Foundation final report for Harborline YMI.
- `examples/foundation-final-report-sample-meta.yaml` — ComplianceReport schema metadata for the foundation sample.

Scripts:
- `scripts/variance_explainer.py` — CLI: `--plan <plan.json> --actual <actual.json> [--out <out.json>]`. Generates `variance_explanations[]` entries with allowed-but-unused variance language. Emits `TODO:` placeholders for null actuals. Under 200 lines.
- `scripts/section_508_lint.py` — CLI: `<docx-path>`. Checks alt text, table headers, heading structure, and reading level. Exits 0 for pass, 1 for findings. Under 200 lines.
- `scripts/_build_examples.py` — Deterministic builder for the three sample `.docx` files and paired `.yaml` metadata. Uses the same zip-rewrite determinism technique as the `budget-narrative` skill's builder.

## HITL Gate

A program director and finance director joint sign-off is required before any compliance report is submitted to a funder. No report generated by this skill is submission-ready until both sign-offs are recorded in `compliance_flags.signoffs_present`.

The sign-off checklist must confirm:

1. Every number in `plan_vs_actual[]` has been verified against source documentation (attendance sheets, survey results, case management records, general ledger).
2. All `TODO:` placeholders in `placeholders[]` have been resolved with actual data or explicitly acknowledged as pending with the funder.
3. `section_508_lint.py` exits 0 on the final document.
4. Financial figures align with the separately-submitted SF-425 (for federal reports).
5. The authorized organizational representative has reviewed and approves submission.

For HRSA NCCPRs and SAMHSA block grant reports, the Authorized Organizational Representative (AOR) — not the program director or finance director alone — must certify and submit in the respective federal portal. The AOR certification constitutes the binding attestation of accuracy.
