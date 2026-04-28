---
description: 8-phase end-to-end grant workflow — discovery through submission-ready package. Dispatches to grant-drafting-agent.
argument-hint: <rfp-uri-or-path>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:create

Run the complete 8-phase grant-drafting workflow from a raw RFP or NOFO through a submission-ready package. Dispatches to `grant-drafting-agent`, which sequences every skill and enforces all HITL gates. Use for end-to-end runs; for partial work use the targeted single-capability commands instead.

## Steps

1. **Discovery** — confirm the opportunity and the user. Confirm the RFP URI or path resolves, establish the application-id, and create `applications/<application-id>/`.
2. **OKB bootstrap** — pull org/programs via `organizational-knowledge-base`. Pull org profile, programs, funder profile, and prior outcomes. PAUSE (§5.2): any OKB write requires user accept; surface data gaps before advancing.
3. **RFP import** — invoke `rfp-analysis`. Validate `RequirementsMap`. PAUSE (§5.1): present eligibility verdict and `risk_flags`; do not advance if eligibility is declined or flags unresolved. Start `funder-policy-compliance` session; if policy is `nih-style` + action `draft`, REFUSE — cite NOT-OD-25-132.
4. **Design** — dispatch to `grant-drafting-agent` through logic-model + outcome-framework stages. Run `logic-model-toc` for five-column `LogicModel` and `TheoryOfChange`. PAUSE (§5.4): program lead accepts all `unverified` assumptions.
5. **Draft** — `proposal-drafting` per section with HITL accept/revise gates (§5.3). Run `self_score.py`, `claim_extractor.py`, `reading_level_check.py`. PAUSE (§5.3): `must_verify` queue empty and `deficit_framing_flags` resolved before accept. On accept, invoke `funder-tone-adaptation`; PAUSE (§5.6): ED accepts `tone_shift_diff`; abort if `--strict-claims` flags a dropped claim.
6. **Reconcile/Review** — `budget-narrative` reconciliation + `peer-review-simulation` two-persona pass + `consistency-check` cross-application. PAUSE (§5.5): finance officer sign-off; unresolved `FAIL` items block. Convergent `must_fix` items return to Step 5. PAUSE (§5.11): development director resolves contradictions; write back to OKB.
7. **Disclose** — `funder-policy-compliance` final pass; emit disclosure paragraph; PAUSE for ED/authorizing-official co-signature (§5.13). Run `disclosure_log.py list` then `disclosure_paragraph.py`. PAUSE (§5.13): ED and authorizing official co-sign before package is complete.
8. **Submit-ready package** — render via upstream `docx` and `pdf` skills; hand off to the developer/ED. Assemble all artifacts; render `.docx` and `.pdf`; hand off.

## Refusal Cases

- `nih-style` policy + `draft` action — immediate refusal, cite NOT-OD-25-132.
- Eligibility declined at Phase 3 — stop.
- PII gate fails on any data file — refuse; route to human-only workflow.
- Unresolved budget `FAIL` items after finance review — stop at Phase 6.
- Open `must_verify` claims at Phase 5 gate — stop that section.

## Output

`applications/<application-id>/`: requirements-map, manifest, disclosure log, adapted section drafts, logic model, toc narrative, budget narrative, reconciliation report, review memos ×2, consistency report, disclosure paragraph, rendered `.docx` + `.pdf`.

## Notes

- For partial workflows use targeted commands: `/grantwriter:new`, `/grantwriter:draft`, `/grantwriter:review`, etc.
- See `agents/grant-drafting-agent.md` for the full orchestration sequence and HITL gate table.
