---
description: Extract a RequirementsMap from an NOFO/RFP PDF without creating application scaffolding.
argument-hint: <pdf-path>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:extract

Extract a structured `RequirementsMap` from a federal NOFO or foundation RFP PDF. Produces only the JSON and Markdown outputs — no application directory is created. Use this command for go/no-go analysis, eligibility screening, or requirement audits before committing to a full application.

## Steps

1. Invoke `skills/rfp-analysis/scripts/rfp_extractor.py` on `<pdf-path>` to produce `requirements-map.json` and `requirements-map.md`; validate the output with `scripts/requirements_map_validate.py`.
2. PAUSE — `rfp-analysis` HITL gate (§5.1): present eligibility verdict, all `risk_flags`, section list, and evaluation criteria for explicit user confirmation before writing any output file.
3. Write `requirements-map.json` and `requirements-map.md` alongside the source PDF (or to the current working directory if the source is remote).

## Output

- `requirements-map.json` — machine-readable RequirementsMap validated against `schemas/requirements_map.schema.json`.
- `requirements-map.md` — human-readable Markdown summary with page citations.

## Notes

- Does not create `applications/` scaffolding; run `/grantwriter:new` to initialize a full opportunity.
- The eligibility HITL gate is the same gate as in `/grantwriter:new` — any unresolved `risk_flag` blocks acceptance.
- See `skills/rfp-analysis/SKILL.md` for extraction details and canonical risk-flag strings.
