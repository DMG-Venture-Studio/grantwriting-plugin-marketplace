---
description: Run the PII de-identification gate on a CSV before any drafting, review, or compliance skill reads beneficiary data.
argument-hint: <csv-path>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:deidentify

Run the mandatory PII gate on a beneficiary or participant CSV before it enters any drafting, review, or compliance skill. Scans for prohibited data categories (HIPAA PHI, Federal Tax Information, FAFSA); exits code 2 if any are found. If clear, applies de-identification transforms and emits a safe paired CSV plus an audit log.

## Steps

1. Invoke `pii-deidentification` — run the mandatory PII gate on the input CSV.
   - Invoke `prohibited_data_detector.py --input <csv-path>` to scan for HIPAA PHI, FTI, and FAFSA data; if any prohibited category is detected, print a refusal citing the applicable regulation and exit with code 2.
2. If clear, invoke `deidentify.py --input <csv-path> --config deidentify.config.yaml`; validate output with `deidentify_validate.py`.
3. Write `<csv-path-stem>-deidentified.csv` and `<csv-path-stem>-deidentification_log.json` alongside the source file.

## Output

- `<csv-path-stem>-deidentified.csv` — de-identified data safe for downstream skills.
- `<csv-path-stem>-deidentification_log.json` — per-column transform record and prohibited-scan result.

## Notes

- Exit code 2 (prohibited data found) is a hard refusal; no downstream skill may read the original file. Route to a human-only workflow and do not retry automatically.
- Run this command before passing any beneficiary CSV to `/grantwriter:draft`, `/grantwriter:review`, or `/grantwriter:report`.
- See `skills/pii-deidentification/SKILL.md` for prohibited-data categories, transform types, and config schema.
