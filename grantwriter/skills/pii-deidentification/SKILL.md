---
name: pii-deidentification
description: This skill should be used when the user says "de-identify", "anonymize", "remove PII", "prepare beneficiary data for AI", or attempts to pass raw beneficiary data into a drafting skill. Mandatory gate — no raw beneficiary data may reach drafting, tone, or review skills without passing through this one. Supports k-anonymity, date shifting, geo generalization, and prohibited-data detection.
version: 0.1.0
---

# pii-deidentification

## Overview

This skill is the mandatory privacy gate for the grantwriter plugin. No raw beneficiary data — CSV files, text excerpts, or any individually identifiable information about people an organization serves — may flow into drafting, tone-adaptation, peer-review, or consistency-check skills without first passing through this gate.

The legal stakes are not hypothetical. Nonprofit grant applications and compliance reports frequently include sensitive beneficiary information: service dates, geographic data, demographic categories, health service types, and outcome records. When this data reaches an AI model unprocessed, the organization risks violating HIPAA, state privacy laws, and contractual obligations to beneficiaries. A single PII breach involving a domestic violence survivor, an undocumented immigrant, or a minor in a substance use treatment program can expose the organization to regulatory penalties and, more importantly, cause direct harm to the people the organization exists to serve.

The hook in Phase 8 of the grantwriter plan enforces this gate automatically: any file path matching `beneficiary|client|patient|case|intake` is blocked from drafting-skill consumption unless a `deidentification_log.json` file exists alongside it and was produced within the last 24 hours. This skill produces that log.

Execute the three scripts in order: `prohibited_data_detector.py` first to abort on prohibited patterns, then `deidentify.py` to run the full pipeline, then `deidentify_validate.py` to independently re-check the output. Do not skip steps.

---

## Prohibited Data Categories

Certain data categories must NEVER enter this pipeline. They route to human-only workflows, not to `deidentify.py`. The automated pipeline is not a substitute for legally compliant handling of:

**HIPAA-covered Protected Health Information (PHI)**: Any individually identifiable health information held by a covered entity or business associate — diagnoses, treatment records, mental health notes, substance use records, HIV status. HIPAA de-identification requires either Safe Harbor (removal of all 18 specified identifier categories, verified by a Privacy Officer) or Expert Determination (signed statistical opinion by a qualified expert). A k-anonymity CSV pipeline satisfies neither. See `references/hipaa-safe-harbor.md` for the full Safe Harbor identifier list and the geographic/date rules.

**Federal Tax Information (FTI)**: Any return or return information received from the IRS or SSA under IRC §6103 authorization — tax transcripts, earnings data from VITA programs, income verification data from government benefit systems. IRC §7213 imposes felony penalties for unauthorized disclosure. No general-purpose AI tool holds IRS authorization to process FTI. See `references/federal-tax-info-rules.md`.

**FAFSA-derived data**: Financial aid application data shared under Title IV of the Higher Education Act. The Department of Education's 2024–2025 guidance limits authorized use to aid eligibility determination and administration. Grant writing is not an authorized use without a separate data-sharing agreement. See `references/fafsa-data-rules.md`.

**FERPA-protected student education records**: Grades, transcripts, enrollment data, and financial aid information maintained by covered educational institutions. Disclosure requires written consent or a FERPA exception; passing such data to an AI tool does not qualify under any standard FERPA exception.

**COPPA-covered children's data**: Personal information about children under 13 from COPPA-covered services. No verifiable parental consent mechanism exists in this pipeline.

**Biometric identifiers**: Fingerprints, facial geometry, voiceprints. BIPA and analogous state laws impose strict consent and contractual requirements before any disclosure.

**Immigration status and A-numbers**: Law-enforcement sensitive data whose exposure could directly harm individuals. The `prohibited_data_detector.py` script scans for A-number patterns (`A` followed by 8–9 digits) and will abort on detection. Human review is required before any dataset from an immigration services program enters this pipeline.

When any of these categories are present: stop. Route to the organization's Privacy Officer, legal counsel, or human-only data workflow. Do not attempt to de-identify and proceed. Consult `references/prohibited-data-categories.md` for decision criteria and the human-workflow routing guide.

---

## When to Invoke

Invoke this skill in any of the following situations:

- A file path matches the pattern `beneficiary|client|patient|case|intake` — the Phase 8 hook will block downstream processing regardless, so run this skill proactively before that block triggers.
- The user says "de-identify," "anonymize," "remove PII," "scrub the data," or "prepare the intake file for AI."
- Any drafting, tone-adaptation, or review skill receives a data file reference rather than a text excerpt — data files from program systems are presumed to contain individual-level records until proven otherwise.
- The user attempts to paste a CSV snippet containing names, email addresses, or identification numbers into a drafting conversation.

The rule is conservative: if there is any uncertainty about whether a dataset contains individual-level records, treat it as raw beneficiary data and run this skill first.

---

## k-Anonymity Default: k=10

The default k-anonymity target is 10. This means every combination of quasi-identifier values (by default: ZIP code, gender, and age bucket) must appear in at least 10 rows of the output. Rows in equivalence classes smaller than 10 are dropped.

The k=10 default is sourced from the grantwriter plugin handoff §5.12 and is consistent with UpMetrics/Ford Foundation practice of filtering visualizations to groups of at least 10, and with the HIPAA Safe Harbor geographic rule requiring ZIP3 areas to contain more than 20,000 people (a population threshold that correlates with groups of at least 10 in a typical beneficiary dataset).

A higher k-target may be appropriate for small populations, rare service types, or datasets where a single quasi-identifier value is rare (e.g., a very specific age bucket with few program participants). Increase `k_anonymity_target` in `scripts/deidentify.config.yaml` for those cases.

---

## Algorithm

The pipeline executes in strict order. Do not reorder these steps.

**Step 1: Prohibited-data scan.** Run `prohibited_data_detector.py` on the raw input. It scans every cell using regex patterns for SSNs (`\b\d{3}-\d{2}-\d{4}\b`), ITINs (`\b9\d{2}-\d{2}-\d{4}\b`), A-numbers (`\bA\d{8,9}\b`), conservative Medicaid ID patterns (`\bMCD[A-Z0-9]{8,12}\b`), and date-of-birth patterns in columns whose headers match `(?i)dob|birth`. Exit code 2 means prohibited data was found — abort. `deidentify.py` calls this detector automatically as its first action and propagates exit code 2 without modifying any files.

**Step 2: Direct-identifier strip.** Drop the columns listed in `direct_identifiers` in the config file. Defaults: `full_name`, `email`, `phone`, `address_line1`. These columns are removed entirely from the output — no truncation, no hashing, no substitution. The log records them in `direct_identifiers_removed`.

**Step 3: Date shifting (per-subject offset).** For each subject in the `subject_id_column`, compute a deterministic integer offset in `[date_offset_range_days[0], date_offset_range_days[1]]` using `SHA-256(subject_id + config_sha256) mod range_width + min`. The same subject always receives the same offset for a given config file (determinism enables consistent reprocessing). Apply the offset to every cell in every `date_columns` column for that subject. Different subjects receive different offsets; within a subject all dates shift by the same amount, preserving within-subject temporal relationships.

**Step 4: Geographic generalization.** For each column listed in `geo_columns` (default: `zip`), apply the policy in `geo_policy`. In v0.1, only `zip3` is supported: replace the last two digits of a five-digit ZIP with `##`, retaining the three-digit prefix. Attempting to use `county` or `state` policy exits with error code 1 and an explicit message; these require lookup tables not bundled in v0.1.

**Step 5: k-anonymity enforcement.** Group rows by the tuple of values in `quasi_identifiers` (default: `zip`, `gender`, `age_bucket`). Drop any row whose equivalence class has fewer than `k_anonymity_target` members. The output contains only rows in equivalence classes of size ≥ k. The approach is suppression (drop rows), not generalization (replace values with `*`). Suppression is simpler, auditable, and prevents downstream confusion about which rows contain generalized values.

**Step 6: Log production.** Write a `deidentification_log.json` validated against `schemas/deidentification_log.schema.json`. The log records every parameter used: input/output paths, row counts, k-target and k-achieved, quasi-identifier list, direct-identifier list, date-shift config, geo config, prohibited-data scan result, config path, and SHA-256 of the config file. The config SHA provides an audit trail: re-running with a different config produces a different log, and the log is the evidence that the correct config was used.

---

## What This Skill Will NOT Handle

This skill is not a HIPAA compliance tool. It is not a substitute for an organizational privacy officer, a HIPAA Safe Harbor review, or an Expert Determination opinion. It does not:

- Certify that output satisfies HIPAA Safe Harbor de-identification.
- Process PHI from a covered entity.
- Handle FTI, FAFSA data, FERPA-protected records, or COPPA-covered children's data.
- Perform lookup-table-based geographic generalization to county or state (v0.1 limitation).
- Detect all forms of quasi-identifier risk — it enforces k-anonymity on the declared quasi-identifiers but does not discover new quasi-identifiers.
- Provide a re-identification risk assessment.

For any of these needs, route to the organization's Privacy Officer, legal counsel, or a qualified de-identification specialist.

### Subject ID retention and re-linkage risk

The output CSV retains the `subject_id` column. This is structurally necessary for the deterministic per-subject date shift — the shift is keyed on `subject_id + config_sha`, and the same value must reappear in the output so downstream longitudinal analyses can track a subject across rows.

If `subject_id` values are predictable (e.g., sequential integers, or the org's internal client numbers that appear in other systems), the output can be re-linked to those other systems. Before distributing de-identified output outside the nonprofit's data boundary, replace `subject_id` with an opaque per-run token — a UUID or HMAC keyed to a secret not stored in the config. This skill does NOT perform that replacement; it is the operator's responsibility.

---

## CLI Usage

Execute the three scripts in order from the `grantwriter/` directory:

**Step 1: Scan for prohibited data (standalone or integrated)**

```
uv run python skills/pii-deidentification/scripts/prohibited_data_detector.py data/intake.csv
```

Exit 0 = clean. Exit 2 = prohibited patterns found (shows field name, row number, pattern name). Exit 1 = read error.

**Step 2: De-identify**

```
uv run python skills/pii-deidentification/scripts/deidentify.py \
  data/intake.csv \
  data/intake.deidentified.csv \
  --log data/intake.deidentified_log.json
```

The `--config` flag defaults to the sibling `scripts/deidentify.config.yaml`. The `--log` flag defaults to `<out.csv>.deidentification_log.json`. Exit 0 = success with `OK: <output_rows>/<input_rows> rows; k_achieved=<k>`. Exit 2 = prohibited data detected (detector output printed before abort). Exit 1 = configuration or I/O error.

**Step 3: Validate**

```
uv run python skills/pii-deidentification/scripts/deidentify_validate.py \
  data/intake.deidentified.csv \
  data/intake.deidentified_log.json
```

Exit 0 = `OK: valid deidentification`. Exit 1 = `FAIL: <reason>`. The validator re-checks k-anonymity, verifies direct identifiers are absent, confirms row count, and validates the log against the JSON schema.

Override the config with `--config /path/to/custom.yaml` on the deidentify step. Each config change produces a different `config_sha256` in the log, providing an audit trail.

---

## Bundled Resources

All paths are relative to `skills/pii-deidentification/`.

**References** (load on demand):
- `references/prohibited-data-categories.md` — enumeration of HIPAA, FTI, FAFSA, FERPA, COPPA, BIPA, and immigration-data categories with routing guidance.
- `references/hipaa-safe-harbor.md` — the 18 HIPAA Safe Harbor identifiers, the ZIP3/date rules, and Safe Harbor vs. Expert Determination guidance.
- `references/federal-tax-info-rules.md` — IRS Publication 1075 summary, disclosure rules, and incident reporting.
- `references/fafsa-data-rules.md` — HEA Title IV restrictions and the ED 2024–2025 guidance on FAFSA data use.
- `references/nten-policy-template.md` — copy-pasteable one-page organizational AI use policy referencing NTEN's framework.

**Examples**:
- `examples/raw-intake.csv` — 30 rows of clearly synthetic beneficiary-style data (names ending in "Test"/"Demo"/"Sample", emails at `@example.invalid`).
- `examples/deidentified.csv` — the output of running `deidentify.py` on `raw-intake.csv` with default config.
- `examples/deidentification_log.json` — the log paired with `deidentified.csv`; validates against `schemas/deidentification_log.schema.json`.

**Scripts**:
- `scripts/deidentify.py` — main de-identification pipeline.
- `scripts/deidentify_validate.py` — independent output validator.
- `scripts/prohibited_data_detector.py` — standalone prohibited-pattern scanner.
- `scripts/_pii_utils.py` — shared helpers (not a CLI tool).
- `scripts/deidentify.config.yaml` — default configuration.

**Schema** (shared):
- `../../schemas/deidentification_log.schema.json` — JSON Schema draft-07 for the log format.

---

## HITL Gate

The hook defined in Phase 8 of the grantwriter plan inspects file paths before any drafting, tone-adaptation, or review skill consumes them. If the path matches `beneficiary|client|patient|case|intake` and no `deidentification_log.json` exists alongside it dated within 24 hours, the hook blocks the operation and surfaces a message directing the user to run this skill first.

This skill does NOT require an additional human-in-the-loop checkpoint beyond that automatic hook enforcement. The gate is the hook, not a manual approval step. The log file is the evidence token that the hook checks.

However: the automated gate does not replace human judgment. A data team lead or Privacy Officer should review the `deidentification_log.json` for any production run before the de-identified data is used in a submitted grant application or compliance report. The log records k-achieved, row counts, and config SHA — enough to audit whether the correct settings were applied.
