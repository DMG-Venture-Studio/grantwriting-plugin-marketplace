# Requirements Map Schema Reference

This document is the prose mirror of `schemas/requirements_map.schema.json`. It describes
every top-level field in the `RequirementsMap` object — its purpose, expected values, and
an example — so grant writers and developers can interpret and produce valid maps without
consulting the raw JSON Schema.

The authoritative schema is at `schemas/requirements_map.schema.json`.
All generated JSON must validate against `Draft7Validator` from the `jsonschema` library.

---

## Top-Level Structure

A `RequirementsMap` is a single JSON object. All fields listed below are required unless
noted otherwise. `additionalProperties` is `false` at the root and at every nested object,
meaning no extra fields are allowed.

---

## `rfp_title`

**Type:** string

The full title of the RFP, NOFO, or funding announcement as it appears on the cover page.
Preserve capitalization and punctuation exactly.

**Example:**
```json
"rfp_title": "[FICTIONAL] HRSA-FAKE-26-001 Community Health Workforce Demonstration"
```

---

## `funder`

**Type:** string

The name of the funding organization. For federal agencies, use the agency acronym
(e.g., `"HRSA"`, `"SAMHSA"`, `"NIH"`). For foundations, use the full name as it appears
in the RFP (e.g., `"Ford Foundation"`, `"California Endowment"`).

**Example:**
```json
"funder": "HRSA"
```

---

## `funder_type`

**Type:** string (enum)

Category of the funder. Must be one of:
- `"federal"` — U.S. federal agency (HRSA, NIH, NSF, SAMHSA, DOE, HUD, etc.)
- `"foundation"` — Private foundation or community foundation
- `"state"` — State government agency or state-administered program
- `"corporate"` — Corporate philanthropy or corporate foundation
- `"intermediary"` — Re-granting organization or fiscal sponsor acting as the formal funder

**Example:**
```json
"funder_type": "federal"
```

---

## `deadline`

**Type:** string (ISO 8601 date or date-time)

The application submission deadline. Use `YYYY-MM-DD` for date-only deadlines or
`YYYY-MM-DDTHH:MM:SSZ` for time-specific deadlines.

If the deadline cannot be parsed from the document, set to `"1900-01-01"` and add a
risk flag: `"deadline not parsed — manual review needed"`.

**Examples:**
```json
"deadline": "2026-06-15"
"deadline": "2026-06-15T23:59:00-05:00"
```

---

## `eligibility`

**Type:** object

The eligibility assessment for the applying organization. Contains:

### `eligibility.eligible`
**Type:** boolean — Whether the organization appears to meet eligibility requirements
based on information extracted from the RFP. This is a heuristic determination; always
requires human confirmation.

### `eligibility.criteria`
**Type:** array of strings — The eligibility requirements extracted from the RFP, one
requirement per array element.

### `eligibility.verdict_rationale`
**Type:** string — A plain-language explanation of the eligibility determination,
including any ambiguities or conditions requiring confirmation.

### `eligibility.page_ref`
**Type:** string — The page citation where eligibility requirements appear in the source
PDF. Format: `"p. N"` or `"pp. N–M"`.

**Example:**
```json
"eligibility": {
  "eligible": true,
  "criteria": [
    "Public or private nonprofit organizations",
    "Must serve at least one HPSA or MUA/MUP designated area"
  ],
  "verdict_rationale": "Eligibility criteria extracted; manual review required to confirm applicant qualifies.",
  "page_ref": "p. 3"
}
```

---

## `sections`

**Type:** array of objects

Each element represents a required or optional narrative section in the application.

### `sections[].name`
**Type:** string — Section name as it appears in the RFP.

### `sections[].word_limit`
**Type:** integer or null — Maximum word count for this section. `null` if not specified.

### `sections[].page_limit`
**Type:** integer or null — Maximum page count for this section. `null` if not specified.

### `sections[].required`
**Type:** boolean — Whether this section is mandatory.

### `sections[].page_ref`
**Type:** string — Page citation where this section's requirements are described.
**This field must always be non-empty.** If page is uncertain, use `"p. 1"` and set a
risk flag.

**Example:**
```json
"sections": [
  {
    "name": "Statement of Need",
    "word_limit": 4500,
    "page_limit": null,
    "required": true,
    "page_ref": "p. 4"
  }
]
```

---

## `evaluation_criteria`

**Type:** array of objects

Each element represents one scoring criterion from the review rubric.

### `evaluation_criteria[].name`
**Type:** string — Criterion name as stated in the RFP.

### `evaluation_criteria[].weight`
**Type:** integer (0–100) OR string — Point value for 100-point rubrics (e.g., `25`),
or a scale descriptor for other rubrics (e.g., `"1-5 scale"`, `"1-9 NIH scale"`).

### `evaluation_criteria[].page_ref`
**Type:** string — Page citation where this criterion is defined.
**This field must always be non-empty.** Same rule as `sections[].page_ref`.

**Example:**
```json
"evaluation_criteria": [
  {
    "name": "Criterion 2: Approach",
    "weight": 35,
    "page_ref": "p. 5"
  },
  {
    "name": "Theory of Change Quality",
    "weight": "1-5 scale",
    "page_ref": "p. 7"
  }
]
```

---

## `compliance_flags`

**Type:** object — Seven boolean flags indicating compliance requirements detected in the RFP.

| Flag | Trigger |
|---|---|
| `sam_gov_required` | "SAM.gov" or "System for Award Management" appears in the text |
| `uei_required` | "UEI" or "Unique Entity Identifier" appears in the text |
| `plain_writing_act` | "Plain Writing Act" or "5 U.S.C. 301" appears in the text |
| `section_508` | "Section 508" or "Rehabilitation Act" appears in the text |
| `cfr_200` | "2 CFR Part 200" or "Uniform Guidance" appears in the text |
| `single_audit` | "Single Audit Act" or the $750,000 audit threshold appears in the text |
| `lobbying_restrictions` | "lobbying," "Byrd Amendment," or "31 U.S.C. 1352" appears in the text |

All seven flags are required. Flags default to `false`; set to `true` when the
corresponding keyword or citation is detected.

**Example:**
```json
"compliance_flags": {
  "sam_gov_required": true,
  "uei_required": true,
  "plain_writing_act": true,
  "section_508": true,
  "cfr_200": true,
  "single_audit": true,
  "lobbying_restrictions": true
}
```

---

## `attachments`

**Type:** array of strings

List of required attachment names or labels as extracted from the RFP. Each string is
the full label as it appears in the document (e.g., `"Attachment A: Project Abstract (1 page)"`).

**Example:**
```json
"attachments": [
  "Attachment A: Project Abstract (1 page)",
  "Attachment B: Logic Model",
  "Attachment C: Organizational Chart"
]
```

---

## `timeline`

**Type:** array of objects

A list of key milestones and deadlines. The extractor populates this in reverse
chronological order (most recent event first).

### `timeline[].event`
**Type:** string — Name or description of the milestone.

### `timeline[].date`
**Type:** string (ISO 8601 date or date-time) — Date of the event.

### `timeline[].notes`
**Type:** string (optional) — Clarifying notes about this event.

**Example:**
```json
"timeline": [
  {
    "event": "Application Deadline",
    "date": "2026-06-15",
    "notes": "11:59 PM ET"
  },
  {
    "event": "Technical Assistance Webinar",
    "date": "2026-03-20"
  }
]
```

---

## `risk_flags`

**Type:** array of strings

Extraction gaps, ambiguities, or concerns that require human review before downstream
skills consume this map. The extractor sets risk flags automatically for:

- `"evaluation_criteria extraction returned 0 items — manual review needed"`
- `"sections extraction returned 0 items — manual review needed"`
- `"deadline not parsed — manual review needed"`

Grant writers may add additional flags during the HITL review step. An empty array
`[]` means no extraction gaps were detected; it does not mean the map is complete
or correct.

**Example:**
```json
"risk_flags": [
  "sections extraction returned 0 items — manual review needed",
  "Eligibility section not detected; verify organization budget ceiling"
]
```

---

## `extraction_meta`

**Type:** object — Metadata about the extraction process.

### `extraction_meta.extracted_at`
**Type:** string (ISO 8601 date-time) — When the extraction was performed.
Format: `YYYY-MM-DDTHH:MM:SSZ`.

### `extraction_meta.extractor_version`
**Type:** string (semver) — Version of the extractor script (e.g., `"0.1.0"`).

### `extraction_meta.source_pdf_sha256`
**Type:** string — SHA-256 hex digest of the source PDF, exactly 64 lowercase hexadecimal
characters. Used to verify that the map corresponds to the correct version of the source
document.

**Example:**
```json
"extraction_meta": {
  "extracted_at": "2026-04-01T12:00:00Z",
  "extractor_version": "0.1.0",
  "source_pdf_sha256": "a3f2c1..."
}
```

---

## Validation

Validate any `RequirementsMap` JSON using the `requirements_map_validate.py` script:

```
python skills/rfp-analysis/scripts/requirements_map_validate.py <json-path>
```

Exit 0 = valid. Exit 1 = invalid (errors printed to stdout).

The schema uses `Draft7Validator` from the `jsonschema` library. The `$id` ends in
`requirements_map.schema.json` per plugin schema naming convention.
