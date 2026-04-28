---
description: Cross-reference numeric and factual claims across in-flight and recently-submitted proposals within a rolling time window.
argument-hint: '[--window 12m]'
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:consistency

Cross-reference numeric and factual claims across in-flight proposals and recent submissions within the specified rolling window (default: 12 months). Detects contradictions — conflicting participant counts, outcome percentages, or budget figures for the same program — and routes findings to the development director. Confirmed canonical corrections write back to the OKB.

## Steps

1. Invoke `claim_extractor.py` across all proposals in scope to build a normalized claims index; apply `--window <value>` (default `12m`).
2. Invoke `contradiction_finder.py` on the claims index to identify conflicting claims for the same entity; produce a `ConsistencyReport` with severity flags.
3. PAUSE — `consistency-check` HITL gate (§5.11): present the `ConsistencyReport` to the development director. Each contradiction must be resolved with a canonical value; resolutions write back to the OKB.
4. Write `applications/<application-id>/consistency-report.md`; update OKB with canonical corrections.

## Output

- `applications/<application-id>/consistency-report.md` — flagged contradictions with resolution status.
- OKB updated with confirmed canonical figures for resolved items.

## Notes

- The default window is 12 months; use `--window 24m` for multi-year campaigns.
- Unresolved contradictions at the gate block submission package assembly.
- See `skills/consistency-check/SKILL.md` for severity classifications and OKB write-back behavior.
