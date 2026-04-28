---
description: Generate a five-column logic model and aligned theory-of-change narrative for a program.
argument-hint: <program-id>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:logic-model

Generate a five-column logic model (Inputs, Activities, Outputs, Short-term Outcomes, Long-term Outcomes) and an aligned theory-of-change narrative. Reads program data from the OKB and marks every causal assumption as `verified` or `unverified`. Use when an RFP requires a logic model or theory-of-change section.

## Steps

1. Read the program record for `<program-id>` from the OKB; confirm the program exists and the required fields (activities, target population, intended outcomes) are populated before proceeding.
2. Invoke `logic-model-toc` to produce the five-column `LogicModel` JSON and the `TheoryOfChange` narrative; annotate every causal assumption with a `verified` or `unverified` flag based on OKB evidence.
3. PAUSE — `logic-model-toc` HITL gate (§5.4): present the full logic model to the program lead for acceptance, with special attention to all `unverified` assumptions. The gate cannot be cleared while any `unverified` assumption remains unresolved.
4. Write `applications/<application-id>/logic-model.md`, `logic-model.json`, and `toc-narrative.md`.

## Output

- `applications/<application-id>/logic-model.json` — structured five-column LogicModel.
- `applications/<application-id>/logic-model.md` — Markdown table for inclusion in proposal.
- `applications/<application-id>/toc-narrative.md` — prose theory-of-change narrative.

## Notes

- `unverified` assumptions block the HITL gate until the program lead resolves them with supporting evidence or explicitly accepts the risk.
- See `skills/logic-model-toc/SKILL.md` for the five-column schema and assumption-flag definitions.
