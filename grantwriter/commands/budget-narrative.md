---
description: Reconcile a budget xlsx workbook against its narrative, flagging unallowable costs and arithmetic discrepancies.
argument-hint: <xlsx-path>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:budget-narrative

Reconcile a budget Excel workbook against its narrative, flag unallowable costs, and verify indirect-cost arithmetic. The narrative file is inferred from a sibling `.md` or `.txt`; supply `--narrative <path>` if elsewhere. Produces a `BudgetNarrative` and a `ReconciliationReport` before routing to the finance officer HITL gate.

## Steps

1. Invoke `budget-narrative` — reconcile the budget workbook against its narrative.
   - Invoke `budget_reconciliation.py --workbook <xlsx-path>` to parse line items, check arithmetic, and match each against the narrative; flag unmatched or over-budget items as `FAIL`.
   - Invoke `indirect_cost_check.py` to verify rate, base, and amount against the negotiated rate agreement in the OKB.
2. PAUSE — `budget-narrative` HITL gate (§5.5): present the `ReconciliationReport` to the finance officer. Unresolved `FAIL` items block finalization; finance officer must resolve or document exceptions.
3. Write `applications/<application-id>/budget-narrative.md` and `reconciliation-report.md`.

## Output

- `applications/<application-id>/budget-narrative.md` — prose line-item justification.
- `applications/<application-id>/reconciliation-report.md` — per-line match status with PASS/FAIL flags and arithmetic discrepancies.

## Notes

- Unresolved `FAIL` items after finance review are a hard stop; the application package cannot be declared complete.
- Unallowable cost flags cite the relevant regulatory basis (2 CFR 200 Subpart E or funder-specific restrictions).
- See `skills/budget-narrative/SKILL.md` for allowable-cost rules and indirect-cost check logic.
