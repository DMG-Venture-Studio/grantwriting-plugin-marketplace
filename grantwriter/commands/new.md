---
description: Initialize a new grant opportunity from an RFP URI or path. Wraps rfp-analysis to extract the RequirementsMap, then writes scaffolding under applications/<application-id>/.
argument-hint: <rfp-uri-or-path>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:new

Initialize a new grant opportunity from an RFP URI or local PDF path. Runs `rfp-analysis` to produce a validated `RequirementsMap`, loads the funder profile from the OKB, then writes the application directory scaffold. Use at the start of every new grant pursuit before drafting begins.

## Steps

1. Invoke `rfp-analysis` (`scripts/rfp_extractor.py`) on the supplied path or URI to produce `requirements-map.json` and `requirements-map.md`; validate the output against `schemas/requirements_map.schema.json`.
2. Read the funder profile from the OKB to initialize the policy session context; note any missing funder-profile data as a gap.
3. PAUSE — `rfp-analysis` HITL gate (§5.1): present eligibility verdict, all `risk_flags`, section list, and evaluation criteria for explicit user confirmation. Do not advance if the user declines eligibility or if `risk_flags` are unresolved.
4. Write `applications/<application-id>/requirements-map.json`, `applications/<application-id>/requirements-map.md`, and `applications/<application-id>/manifest.json` (containing funder, deadline, application-id, and creation timestamp).

## Output

- `applications/<application-id>/requirements-map.json`
- `applications/<application-id>/requirements-map.md`
- `applications/<application-id>/manifest.json`

## Notes

- Application-id is derived from `<funder-slug>-<deadline-YYYY-MM-DD>` by default; override in `manifest.json` if needed.
- Any `risk_flag` in the RequirementsMap is a hard HITL block — no downstream command may read the map until the gate is cleared.
- See `skills/rfp-analysis/SKILL.md` for extraction details, canonical risk-flag strings, and eligibility-verdict semantics.
