---
description: Generate a federal or foundation compliance report for a specified period using a named template.
argument-hint: <template-id> <period>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:report

Generate a compliance report for a grant award or foundation agreement. Dispatches to `compliance-reporting-agent` for the full pipeline: PII gate, outcomes narrative, variance explanation, and Section 508 lint. Supported templates: `HRSA_NCCPR`, `SAMHSA_block_grant`, `SF-425_federal_financial`, `custom_foundation`. Period format: `YYYY-Q1`–`YYYY-Q4` or `YYYY`.

## Steps

1. Validate `<template-id>` against the supported template list and confirm `<period>` is well-formed; halt with an error message if either argument is invalid.
2. Dispatch to `compliance-reporting-agent`, which runs: PII gate (`pii-deidentification`) on all source data files, outcomes narrative generation, `skills/compliance-reporting/scripts/variance_explainer.py` for budget/outcome variances, and `skills/compliance-reporting/scripts/section_508_lint.py` on the assembled report document.
3. Present the assembled draft report and Section 508 lint results; surface any variance flags or PII-gate failures for human review.
4. Write the finalized report to `reports/<award-id>/<template-id>-<period>.md` and any required machine-readable companion files.

## Output

- `reports/<award-id>/<template-id>-<period>.md` — narrative compliance report.
- `reports/<award-id>/<template-id>-<period>-508-lint.json` — Section 508 accessibility findings.

## Notes

- If the PII gate fails on any source data file, the entire report run halts; route the offending file through `/grantwriter:deidentify` before retrying.
- Custom foundation templates require a `templates/<template-id>.yaml` definition file to be present before invocation.
- See `skills/compliance-reporting/SKILL.md` and `agents/compliance-reporting-agent.md` for the full pipeline specification.
