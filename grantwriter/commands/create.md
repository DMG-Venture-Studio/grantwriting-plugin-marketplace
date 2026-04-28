---
description: 8-phase end-to-end grant workflow — discovery through submission-ready package. Dispatches to grant-drafting-agent.
argument-hint: <rfp-uri-or-path>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:create

Run the complete 8-phase grant-drafting workflow from a raw RFP or NOFO through a submission-ready package. Dispatches to `grant-drafting-agent`, which sequences every skill and enforces all HITL gates. Use for end-to-end runs; for partial work use the targeted single-capability commands instead.

## Phases

**Phase 1 — Discovery.** Confirm the RFP URI or path resolves, establish the application-id, and create `applications/<application-id>/`.

**Phase 2 — OKB Bootstrap.** Invoke `organizational-knowledge-base`; pull org profile, programs, funder profile, and prior outcomes. PAUSE (§5.2): any OKB write requires user accept; surface data gaps before advancing.

**Phase 3 — RFP Import.** Invoke `rfp-analysis`; validate `RequirementsMap`. PAUSE (§5.1): present eligibility verdict and `risk_flags`; do not advance if eligibility is declined or flags unresolved. Start `funder-policy-compliance` session; if policy is `nih-style` + action `draft`, REFUSE — cite NOT-OD-25-132.

**Phase 4 — Design.** Run `logic-model-toc` for five-column `LogicModel` and `TheoryOfChange`. PAUSE (§5.4): program lead accepts all `unverified` assumptions.

**Phase 5 — Draft.** Invoke `proposal-drafting` per section; run `self_score.py`, `claim_extractor.py`, `reading_level_check.py`. PAUSE (§5.3): `must_verify` queue empty and `deficit_framing_flags` resolved before accept. On accept, invoke `funder-tone-adaptation`; PAUSE (§5.6): ED accepts `tone_shift_diff`; abort if `--strict-claims` flags a dropped claim.

**Phase 6 — Reconcile and Review.** Run `budget-narrative`; PAUSE (§5.5): finance officer sign-off; unresolved `FAIL` items block. Run `peer-review-simulation` (both personas); convergent `must_fix` items return to Phase 5. Run `consistency-check`; PAUSE (§5.11): development director resolves contradictions; write back to OKB.

**Phase 7 — Disclose.** Run `disclosure_log.py list` then `disclosure_paragraph.py`. PAUSE (§5.13): ED and authorizing official co-sign before package is complete.

**Phase 8 — Submit-Ready Package.** Assemble all artifacts; render `.docx` and `.pdf`; hand off.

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
