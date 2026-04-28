---
description: Draft a proposal section (or all sections) grounded in OKB facts and aligned to the funder rubric.
argument-hint: <section-type | all>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:draft

Draft one named proposal section or all required sections. Each draft is grounded in OKB facts, calibrated to the funder rubric and word limits, and post-processed through three quality checks before the HITL gate. Pass a `section-type` enum value (e.g., `needs_statement`, `program_description`) or `all` to loop over every section in the `RequirementsMap`.

## Steps

1. Read `applications/<application-id>/requirements-map.json` and relevant OKB records; confirm all three pre-conditions in `skills/proposal-drafting/SKILL.md` are met.
2. Invoke `proposal-drafting` per section (Pattern 1 with RequirementsMap; Pattern 2 for pre-RFP drafts).
3. Run `scripts/self_score.py`, `scripts/claim_extractor.py`, and `scripts/reading_level_check.py` per section; populate `rubric_self_score[]`, `claims_needing_verification[]`, and `reading_level`.
4. PAUSE — `proposal-drafting` HITL gate (§5.3): present draft with self-score, deficit-framing flags, and `must_verify` claim queue. Gate cannot clear while any `must_verify` claim or `deficit_framing_flag` is open without explicit override.
5. Write accepted draft to `applications/<application-id>/sections/<section-name>-v<n>.md`; update `manifest.json`.

## Output

- `applications/<application-id>/sections/<section-name>-v<n>.md` per accepted section.
- `applications/<application-id>/sections/<section-name>-v<n>-score.json` (self-score + claims output).

## Notes

- For NIH applications the `funder-policy-compliance` pre-condition check will REFUSE drafting of substantive narrative per NOT-OD-25-132.
- Deficit-framing flags are MUST-FIX before HITL accept unless the user cites a regulatory-necessity exception.
- See `skills/proposal-drafting/SKILL.md` for section-type enum values, anti-deficit-framing rules, and reading-level targets.
