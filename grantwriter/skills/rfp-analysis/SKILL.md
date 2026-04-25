---
name: rfp-analysis
description: This skill should be used when the user says "extract RFP requirements", "parse a NOFO", "build a requirements map", "go/no-go on this RFP", "pull evaluation criteria", or mentions a specific RFP or federal NOFO PDF (filenames matching NOFO|RFP|NOA|HHS|HRSA|SAMHSA|NSF|NIH|DOE). Produces a structured requirements map (eligibility, sections, word limits, evaluation rubric, compliance flags, attachments, reverse-chronological timeline, risk flags) with a page-citation per item.
version: 0.1.0
---

# rfp-analysis

## Overview

This skill converts a 20–90 page grant RFP or federal NOFO PDF into a structured
`RequirementsMap` — a machine-readable JSON document that every downstream drafting skill
depends on. The `RequirementsMap` encodes: eligibility verdict, required narrative sections
with word and page limits, evaluation rubric with point weights or scale descriptors,
compliance flags, required attachments, reverse-chronological timeline, and risk flags
for any extraction gaps.

Every skill that produces narrative content — `proposal-drafting`, `budget-narrative`,
`logic-model-toc`, `evaluation-framework` — reads the `RequirementsMap` to calibrate word
allocation, understand scoring emphasis, and confirm the applicant's eligibility before
drafting begins. The `RequirementsMap` is the shared contract between analysis and drafting.

This skill is explicitly not a generic "summarize this PDF" task. The schema is the
contract: every field must be populated or flagged. `page_refs` are non-negotiable — every
`sections[]` and `evaluation_criteria[]` entry must cite the source page so the grant
writer can verify the extraction against the original document. `risk_flags` are
first-class outputs: they are not warnings to be dismissed but gates that stop downstream
processing until a human confirms the extraction is complete.

The full schema definition is at `references/requirements-map-schema.md` and
`schemas/requirements_map.schema.json`.

---

## When to Invoke

Invoke this skill when:

- The user says "extract RFP requirements," "parse a NOFO," or "build a requirements map."
- The user says "go/no-go on this RFP" or "are we eligible for this grant."
- The user says "pull evaluation criteria" or "what are the scoring weights."
- The user uploads or mentions a PDF whose filename matches `NOFO|RFP|NOA|HHS|HRSA|SAMHSA|NSF|NIH|DOE`.
- The user asks for a "requirements checklist," "section word limits," or "deadline list."
- The conversation moves from funder research to the drafting planning phase.

Do not invoke this skill for grant discovery or funder prospecting tasks — those are
upstream of this skill's scope.

---

## Delegation to Upstream Skills

Delegate PDF text extraction to the upstream `pdf` skill
(https://github.com/anthropics/skills/tree/main/skills/pdf).

In v0.1, `scripts/rfp_extractor.py` wraps `pypdf` directly, which is the same library
the upstream `pdf` skill uses internally. The extraction pipeline is:
`pypdf.PdfReader` → per-page text strings → heuristic regex extraction → `RequirementsMap` JSON.

In v0.2+, large text blocks will be passed to Claude for richer extraction of complex
section structures, nested criteria, and ambiguous eligibility language. The schema is
the stable contract between v0.1 and v0.2+; the extraction strategy is an implementation detail.

---

## Federal vs. Foundation Extraction

### Federal NOFOs

Federal NOFOs (HRSA, SAMHSA, NIH, NSF, NEH, DOE, HUD) follow a consistent structure derived
from grants.gov package templates. Reliable signals:

- SAM.gov registration requirement is stated explicitly.
- UEI appears on the SF-424.
- Evaluation criteria are numeric (100-point scale) with weights stated in parentheses.
- Compliance flags cluster together in a "Federal Requirements" or "Award Administration"
  section citing 2 CFR Part 200, the Byrd Amendment, and Section 508.
- Timeline events align with Grants.gov submission windows.

After extracting compliance flags, run `scripts/sam_gov_checker.py` to verify the
organization's SAM.gov registration status before confirming eligibility.

See `references/federal-compliance-reference.md` for agency-specific conventions.
See `references/evaluation-rubric-patterns.md` for HRSA, SAMHSA, NIH, NSF, NEH, and DOE
rubric shapes and extraction patterns.

### Foundation RFPs

Foundation RFPs use more varied structures. Key differences from federal NOFOs:

- Eligibility constraints appear in narrative prose (budget ceiling, geographic restriction,
  exclusions) rather than a labeled "Section I. Eligibility."
- Evaluation rubrics often use a 1–5 scale per criterion with no aggregate score.
- Section headings use "Part I / Part II" or descriptive names, not Roman numerals.
- No SAM.gov, UEI, 2 CFR 200, or Section 508 requirements.
- Two-stage LOI-to-full-proposal process is common; the extracted deadline may be the LOI
  deadline, not the full proposal deadline.

The practical consequence of these differences is that the heuristic extractor will produce
incomplete maps more often for foundation RFPs than for federal NOFOs. Federal NOFOs
publish word counts and rubric weights explicitly in labeled sections; the extractor's
regex patterns are tuned to those structures. Foundation RFPs frequently omit word counts
entirely, bury evaluation criteria in a cover letter rather than the RFP body, and use
descriptive section names that the heading-detection heuristic will not recognize. When an
expected field is missing — no evaluation criteria found, no deadline stated, no sections
detected — the extractor MUST emit a `risk_flag` rather than guessing or leaving the field
empty. An empty `evaluation_criteria[]` array with no risk flag is a silent failure; it
will cause downstream drafting skills to proceed without scoring guidance and produce
unweighted narratives. Always flag; never silently omit.

Set risk flags explicitly for foundation RFPs where section structure does not match
the Roman-numeral heuristic. The `risk_flags` array is how the extractor communicates
its confidence level to the grant writer.

The 990-PF is the key funder intelligence source for foundation RFPs — see
`references/foundation-rfp-patterns.md` for retrieval and interpretation guidance.

---

## Output Schema

The `RequirementsMap` JSON shape in brief:

```json
{
  "rfp_title": "string",
  "funder": "string",
  "funder_type": "federal | foundation | state | corporate | intermediary",
  "deadline": "ISO 8601 date",
  "eligibility": { "eligible": bool, "criteria": [...], "verdict_rationale": "string", "page_ref": "p. N" },
  "sections": [{ "name": "string", "word_limit": int|null, "page_limit": int|null, "required": bool, "page_ref": "p. N" }],
  "evaluation_criteria": [{ "name": "string", "weight": int|"scale", "page_ref": "p. N" }],
  "compliance_flags": { "sam_gov_required": bool, "uei_required": bool, ... },
  "attachments": ["string"],
  "timeline": [{ "event": "string", "date": "ISO 8601" }],
  "risk_flags": ["string"],
  "extraction_meta": { "extracted_at": "ISO 8601", "extractor_version": "semver", "source_pdf_sha256": "hex64" }
}
```

Full field-by-field documentation: `references/requirements-map-schema.md`.

---

## Self-Check Rules

Before passing the `RequirementsMap` to any downstream skill:

1. **Every `sections[]` entry must have a non-empty `page_ref`.** If `page_ref` is empty
   or missing, add a risk flag and set `page_ref` to the nearest known page before completing.

2. **Every `evaluation_criteria[]` entry must have a non-empty `page_ref`.** Same rule.

3. **`risk_flags` must accurately reflect all extraction gaps.** If the sections list was
   populated but contains only a fallback entry ("Narrative (structure not parsed)"), add
   a risk flag even if none was generated automatically.

4. **`extraction_meta.source_pdf_sha256` must match the PDF on disk.** Verify with
   `sha256sum <pdf-path>` or the equivalent Python `hashlib.sha256()` call.

5. **The JSON must validate against the schema** before hand-off. Run:
   `python skills/rfp-analysis/scripts/requirements_map_validate.py <output.json>`

### Canonical risk-flag strings

The extractor emits these exact strings — match on them verbatim in tests and downstream logic:

- `"eligibility section not found — manual review needed"` — eligibility heading not detected; treat `eligibility.eligible` as UNCONFIRMED regardless of boolean value.
- `"deadline not parsed — manual review needed"` — no parseable date found; `deadline` is set to sentinel `"1900-01-01"`.
- `"evaluation_criteria extraction returned 0 items — manual review needed"` — criteria section missing or pattern matched nothing; do not allocate word count by weight.
- `"sections extraction returned 0 items — manual review needed"` — heading detection failed; sections list contains only the fallback "Narrative (structure not parsed)" entry.

**Policy: any `risk_flag` forces HITL review.** No downstream skill may consume a
`RequirementsMap` containing `risk_flags` without explicit user confirmation. This is a
hard gate, not advisory.

These rules are tested in `tests/test_rfp_analysis.py::TestRfpExtractor::test_extracted_requirements_have_page_refs`.

---

## Eligibility Verdict

The `eligibility` object renders as a clear yes/no with rationale. Produce the verdict
as follows:

- **Eligible: YES** — The organization meets all stated criteria. Human confirmation
  still required; the verdict is a starting point, not a guarantee.
- **Eligible: UNCONFIRMED** — The eligibility section was not detected, or the criteria
  involve conditions (budget size, geographic scope, HPSA designation) that cannot be
  assessed without organization-specific data.
- **Eligible: NO** — A hard exclusion applies (e.g., "for-profit entities are not eligible"
  and the organization is for-profit).

**When the eligibility heading is absent**, the extractor sets `eligible: false`
provisionally and emits the `"eligibility section not found — manual review needed"` risk
flag. The `false` value is a safe default — UNCONFIRMED, not a confirmed rejection. The
HITL gate must be cleared before any downstream skill treats this as a true ineligibility
determination.

Ambiguity flags to set explicitly in `verdict_rationale`:
- The RFP limits applicants by budget size but the organization's budget is not yet loaded
  into the OKB.
- The RFP requires a specific designation (HPSA, MUA/MUP, FQHC) whose status is unknown.
- The RFP uses "preference" language that is not a hard exclusion but reduces competitive
  standing.

Do not set `eligible: true` and leave `verdict_rationale` blank. A blank rationale
is a failed self-check.

### OKB org-profile fields checked during eligibility assessment

When the `organizational-knowledge-base` skill cross-checks eligibility, it compares the
extracted criteria against the following OKB org-profile fields. The `verdict_rationale`
should name which fields were checked and what was found:

- **EIN match** — the EIN in the OKB must match any EIN referenced in the RFP (e.g., on
  the SF-424 cover page). Canonical phrasing: `"EIN XX-XXXXXXX confirmed against SF-424
  cover page."` If no EIN appears in the RFP, note that EIN was not required.
- **501(c)(3) status** — most federal and foundation RFPs require 501(c)(3) status.
  Canonical phrasing: `"Organization holds 501(c)(3) status per OKB profile; IRS
  determination letter on file."` If status is unknown: `"501(c)(3) status not confirmed
  in OKB; attach IRS determination letter."`.
- **Program-area alignment** — the OKB stores the organization's primary program areas.
  Cross-check against the RFP's stated issue area or population. Canonical phrasing:
  `"Program area [X] aligns with RFP focus on [Y]."` or `"Program area mismatch:
  RFP targets [Y]; OKB lists primary area as [Z] — confirm fit before proceeding."`.
- **Geographic restriction match** — compare the OKB service geography against any
  geographic restriction in the RFP. Canonical phrasing: `"Service area [City/State]
  falls within RFP geographic restriction [Region]."`.
- **Budget ceiling** — if the RFP restricts eligibility by budget size, compare against
  the OKB annual budget. Canonical phrasing: `"Annual budget $X (per OKB) is below the
  $Y ceiling stated on p. N."` or `"OKB budget not loaded; budget ceiling unconfirmed."`.

If any OKB field is missing or unconfirmed, set `eligible` to `false` provisionally and
note the gap in `verdict_rationale` so the grant writer knows what to verify before
the HITL gate is cleared.

---

## Hand-Off

After generating and self-checking the `RequirementsMap`:

1. **Hand off to `organizational-knowledge-base`** for org-profile cross-check. The OKB
   skill retrieves the organization's EIN, 501(c)(3) status, service area, budget, and
   existing boilerplate sections to compare against the eligibility criteria. This cross-check
   produces a confirmed or revised eligibility verdict.

2. **Hand off to `funder-policy-compliance`** at the start of any AI-assisted drafting
   session. The compliance skill determines whether the funder prohibits AI disclosure
   or requires it, and sets the disclosure policy for the session.

3. **Hand off to `proposal-drafting`** once eligibility is confirmed and the user has
   accepted the requirements map at the HITL gate. The drafting skill reads `sections[]`
   for word/page allocation and `evaluation_criteria[]` for scoring emphasis.

---

## Bundled Resources

### References
- `references/federal-compliance-reference.md` — SAM.gov, UEI, Section 508, Plain Writing Act, 2 CFR 200, Single Audit Act, Byrd Amendment, agency conventions.
- `references/evaluation-rubric-patterns.md` — HRSA, SAMHSA, NIH, NSF, NEH, DOE rubric shapes and extraction patterns.
- `references/foundation-rfp-patterns.md` — LOI-to-full pipeline, rolling vs. deadline, 990-PF intelligence, program officer culture.
- `references/requirements-map-schema.md` — Prose field-by-field documentation of the RequirementsMap schema.

### Examples
- `examples/sample-hrsa-nofo.pdf` — Fictional 7-page federal NOFO (HRSA-FAKE-26-001).
- `examples/sample-hrsa-requirements-map.json` — Machine-readable extraction output.
- `examples/sample-hrsa-requirements-map.md` — Human-readable Markdown summary.
- `examples/sample-foundation-rfp.pdf` — Fictional 6-page foundation RFP (Northstar Foundation).
- `examples/sample-foundation-requirements-map.json` — Machine-readable extraction output.
- `examples/sample-foundation-requirements-map.md` — Human-readable Markdown summary with manually verified section list.

### Scripts
- `scripts/rfp_extractor.py` — heuristic NOFO/RFP extractor.
- `scripts/sam_gov_checker.py` — UEI/exclusion lookup.
- `scripts/requirements_map_validate.py` — JSON Schema validator.
- `scripts/_rfp_utils.py` — shared helpers (regex constants, per-field extractors).
- `scripts/_build_examples.py` — build-time helper that regenerates the sample PDFs from text content. Run once when the example fixtures are updated.

---

## HITL Gate

The eligibility verdict and any flagged ambiguities in `risk_flags` require explicit
user confirmation before any downstream skill may consume this `RequirementsMap`.

Present the following to the user for confirmation:

1. **Eligibility verdict** with `verdict_rationale` and any ambiguity conditions.
2. **All `risk_flags`** — each item is an extraction gap that may affect downstream quality.
3. **Section list** — confirm sections and word limits match the source document.
4. **Evaluation criteria** — confirm weights and names match the source document.

Do not pass the map downstream until the user explicitly confirms or corrects these items.
Record the confirmation in the session log. This gate exists because downstream drafting
skills will allocate word count and structure arguments based on this map; errors here
propagate into every drafted section.
