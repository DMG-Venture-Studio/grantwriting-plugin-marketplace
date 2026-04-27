---
name: budget-narrative
description: This skill should be used when the user says "budget narrative", "budget justification", "write up the budget", or "reconcile budget to narrative". Produces a prose justification linking each budget line item to a program activity, flagging unallowable costs (2 CFR 200), verifying indirect-cost arithmetic, and cross-referencing the program narrative.
version: 0.1.0
---

# budget-narrative

## Overview

This skill produces two outputs: a `BudgetNarrative` resource and a
`ReconciliationReport`. The BudgetNarrative is prose text that justifies every
budget line item by connecting it to a specific program activity described in the
proposal narrative. The ReconciliationReport is a structured JSON document that
flags lines not referenced in the narrative, arithmetic discrepancies in the
spreadsheet totals, and any line items that match the unallowable-cost keyword
list derived from 2 CFR Part 200.

**Produces:**
- `BudgetNarrative` — prose budget justification document, output as a Markdown
  file with YAML frontmatter conforming to `schemas/budget_narrative.schema.json`.
- `ReconciliationReport` — the JSON output of `scripts/budget_reconciliation.py`,
  containing per-line referencing status, unallowable flags, and arithmetic
  findings.

**Consumed by:**
- `compliance-reporting` — the budget narrative section of a federal compliance
  report (HRSA NCCPR, SAMHSA block-grant progress report) references the approved
  budget narrative as the basis for expenditure explanations.
- `proposal-drafting` — the budget narrative section of a proposal is a
  SectionDraft type that this skill populates.

**Depends on:**
- `xlsx` (upstream skill) — for all xlsx file I/O. See Delegation section below.
- `rfp-analysis` — the RequirementsMap supplies the cost_principle enum value
  (`2cfr200_federal`, `foundation_standard`, or `custom`) and any cost-principle
  hints from the NOFO or RFP.
- `organizational-knowledge-base` — the OKB organization record supplies the
  indirect cost rate and NICRA status; the program record supplies the activities
  that each budget line must be justified against.

---

## When to Invoke

Invoke this skill when the user says any of the following:

- "budget narrative"
- "budget justification"
- "write up the budget"
- "reconcile budget to narrative"
- "justify the budget"
- "budget-narrative section"
- "check indirect costs"
- "flag unallowable costs"
- "does this budget reconcile"
- "write the budget section for [program name]"

---

## Delegation to Upstream Skills

**Delegate all xlsx file I/O to the upstream `xlsx` skill.** This skill does not
reinvent xlsx reading, writing, or formula conventions. The upstream `xlsx` skill
bakes in non-obvious correctness patterns that this skill inherits by reference:

- **Use formulas, not hardcoded values.** Amount cells in the budget spreadsheet
  use `=D*E` (Quantity × Unit Cost); the TOTAL row uses `=SUM(...)`. Never write
  hardcoded dollar totals into cells that should be formula-driven.
- **Verify totals re-compute correctly.** After any edit to a budget workbook,
  open the file in a spreadsheet application and confirm all formula cells
  recalculate to the expected values before saving and attaching to a proposal.

### The Two-Pass openpyxl Pattern

The `scripts/budget_reconciliation.py` script uses a two-pass pattern that
mirrors the upstream xlsx skill's formula-vs-value handling:

**Pass 1** — `openpyxl.load_workbook(data_only=False)`: reads formula strings.
Used to identify the TOTAL row (which contains a SUM formula in column F) and to
read the Quantity (D) and Unit Cost (E) columns as numeric literals. Amounts are
computed as D × E, which is correct regardless of whether the file has been
recalculated by a spreadsheet engine.

**Pass 2** — `openpyxl.load_workbook(data_only=True)`: reads cached computed
values. Used to retrieve the TOTAL row's last-saved Amount value. If this value
differs from the computed sum of D × E across all line rows by more than $1.00,
the script flags an `arithmetic_discrepancy` finding. This catches the scenario
where a spreadsheet total cell was hardcoded to an incorrect value or the
formulas were overwritten — exactly the kind of error that a federal auditor
will find during a cost analysis.

Document this two-pass pattern in any narrative that describes the reconciliation
process so the finance officer understands what the script is checking.

---

## Cost Principle Enum

The `cost_principle` field in the BudgetNarrative schema accepts three values.
Select the correct value from the RequirementsMap before drafting:

- **`2cfr200_federal`** — Apply the full Uniform Guidance cost principles (Title
  2 CFR Part 200, Subpart E). Every line item must satisfy the five allowability
  tests (necessary, reasonable, allocable, consistently treated, adequately
  documented). Run unallowable-cost detection against the full keyword list. Show
  indirect cost rate source (NICRA or de minimis). See
  `references/2cfr200-cost-principles.md` for the complete reference.

- **`foundation_standard`** — Apply foundation budget conventions: simpler form,
  often no separate indirect breakout, FTE math is expected but effort reporting
  is not required, narrative tone is program-impact-forward rather than
  compliance-forward. See `references/foundation-budget-conventions.md`.

- **`custom`** — For state grants, pass-through awards with modified cost
  principles, or funder-specified requirements that do not fit either standard
  template. Document the specific requirements in the narrative frontmatter and
  in the reconciliation output.

---

## Reconciliation Output

The reconciliation script produces a BudgetNarrative JSON document with a
`reconciliation_status` field (`clean`, `discrepancies`, or `pending`) and a
`reconciliation_findings` array. A clean reconciliation requires:

1. **Every line item referenced in the narrative.** The script checks each line
   item's description and formatted dollar amount against the narrative text. If
   neither appears, the line is flagged as `unreferenced_line`. A finding does
   not automatically mean the narrative is wrong — the line may be described
   using different phrasing. The finance officer resolves each flag.

2. **Totals match.** The computed sum of all line amounts (Quantity × Unit Cost)
   must match the TOTAL row's cached cell value within $1.00 tolerance. A
   discrepancy flags `arithmetic_discrepancy` with the expected value, the actual
   value, and the difference.

3. **No unallowable costs.** Each line description is checked against the keyword
   list in `references/unallowable-costs-checklist.md`. A keyword match flags
   `unallowable` with the CFR citation. The flag is a prompt for human review,
   not a conclusive ruling — context matters (e.g., "Entertainment and Education"
   should be reviewed, but it may not be unallowable in context).

Run `scripts/budget_reconciliation.py` before any proposal submission and before
presenting the budget narrative for HITL acceptance.

---

## Unallowable Cost Detection

Unallowable cost detection uses keyword matching against budget line item
descriptions. The keyword list is maintained in
`references/unallowable-costs-checklist.md` as a Markdown table with columns:
`keyword | cfr_citation | why_unallowable`. The script parses this table at
runtime so the list can be extended without modifying code.

Current detected keywords: alcohol (200.423), lobbying (200.450), entertainment
(200.438), fines (200.441), penalties (200.441), donations (200.434), bad debt
(200.426). See `references/unallowable-costs-checklist.md` for the full list,
extended descriptions, and common misconceptions (e.g., meals at training
sessions are not automatically unallowable; lobbying and legitimate public
advocacy are distinct).

For the `foundation_standard` cost principle, unallowable-cost detection still
runs — foundations do not fund alcohol or lobbying either — but the findings are
labeled advisory rather than disqualifying.

---

## "AI Is Bad at Arithmetic" Rule

**Never let AI compute dollar totals, percentages, or indirect cost calculations
without verification.** This rule is stated explicitly in playbook §2.4 and
applies without exception to budget narratives. The budget narrative skill
implements it through two enforced checkpoints:

1. **Show the math in every line item justification.** Personnel lines must show:
   `FTE × annual salary = amount`. Travel lines must show:
   `miles × rate = mileage + parking = amount`. Fringe lines must show:
   `rate × base = amount`. Never provide only the final dollar total.

2. **Run `scripts/indirect_cost_check.py` before HITL acceptance.** This script
   takes `--direct-base`, `--rate`, and `--computed-indirect` as arguments and
   verifies: `expected = round(direct_base * rate, 2)`. If `|expected - computed|
   > 1.00`, it exits 1 with an `arithmetic_discrepancy` finding showing the
   expected value, the declared value, and the difference.

Always run both checks before presenting the budget narrative to the finance
officer at the HITL gate. Document the script output (exit code and findings) in
the proposal working file.

---

## Narrative Tone by Cost Principle

### Federal (2cfr200_federal)

Federal budget narratives are compliance documents. They must satisfy a cost
analyst and survive a Single Audit. Write in plain, direct language. Every
sentence should answer one of: What is this cost? Why is it necessary for the
funded activities? How was the amount calculated? What documentation will exist?
Cite 2 CFR 200 sections for any cost category that could be questioned. Use the
object-class category names (personnel, fringe benefits, travel, supplies,
contractual, other direct costs, indirect costs) as section headers.

### Foundation (foundation_standard)

Foundation budget narratives lead with mission and program connection. Name
people or roles by what they do for participants, not by cost category.
Connect each line to a specific program outcome or activity from the logic model.
Use the funder's vocabulary. Keep it short: 1–3 sentences per line is the norm.
Do not cite CFR sections unless the funder is a community foundation that requires
it. See `references/foundation-budget-conventions.md` for tone guidance and the
Northstar Foundation specific notes.

---

## Hand-off

On completion of this skill:

- Pass the `BudgetNarrative` resource to `proposal-drafting` if the budget
  narrative is a section of a proposal that is still in draft. The `proposal-
  drafting` skill will incorporate it as a `SectionDraft` of type
  `budget_narrative`.
- Pass the `BudgetNarrative` resource to `compliance-reporting` if the budget
  narrative is needed for a federal grant report (HRSA NCCPR, SAMHSA block-grant,
  SF-425). The compliance-reporting skill uses the approved budget as the baseline
  for variance explanations.

---

## Bundled Resources

**References (load on demand):**
- `references/2cfr200-cost-principles.md` — full 2 CFR 200 cost principles
  reference, including the five allowability tests, object-class definitions,
  prior written approval requirements, and documentation standards.
- `references/indirect-cost-rates.md` — NICRA types (predetermined, fixed with
  carry-forward, provisional), de minimis 10% rate, MTDC definition and excluded
  cost categories, how to obtain a NICRA, and common arithmetic errors.
- `references/foundation-budget-conventions.md` — foundation budget patterns,
  how program officers read budgets, indirect cost treatment, narrative tone and
  length conventions, and Northstar Foundation specific notes.
- `references/unallowable-costs-checklist.md` — parsed by
  `scripts/budget_reconciliation.py`; Markdown table of keywords, CFR citations,
  and descriptions. Extend this table to add new unallowable cost keywords.

**Examples (load on demand):**
- `examples/federal-budget.xlsx` — Harborline Youth Mentoring Initiative federal
  HRSA-style budget, $210,000 direct costs + 11% NICRA indirect = $233,100.
  All Amount cells use `=D*E` formulas; TOTAL row uses `=SUM(...)`.
- `examples/federal-budget-narrative.md` — paired narrative for the federal
  budget; HRSA compliance-forward tone; all 12 line items justified with FTE
  math and CFR citations.
- `examples/foundation-budget.xlsx` — Harborline YMI foundation budget,
  $75,000 total, single sheet, simpler structure.
- `examples/foundation-budget-narrative.md` — paired narrative for the
  foundation budget; Northstar Foundation program-impact-forward tone; shorter
  per-line justifications.

**Scripts (executed, rarely read):**
- `scripts/budget_reconciliation.py` — CLI reconciliation script.
  Usage: `budget_reconciliation.py <xlsx-path> <narrative-md-path> [--out <json>]`.
  Exit 0 = clean; exit 1 = discrepancies found.
- `scripts/indirect_cost_check.py` — CLI indirect cost arithmetic validator.
  Usage: `indirect_cost_check.py --direct-base <n> --rate <decimal> --computed-indirect <n> [--nicra]`.
  Exit 0 = arithmetic correct; exit 1 = discrepancy.
- `scripts/_build_examples.py` — deterministic xlsx builder; run once to
  regenerate example files. Not called during normal skill execution.

---

## HITL Gate

The finance officer signs off on the reconciliation report before the budget
narrative is accepted. The HITL gate has two parts:

1. **Reconciliation sign-off.** The finance officer reviews the JSON output of
   `scripts/budget_reconciliation.py`. Every `unreferenced_line` finding must be
   resolved (either by adding text to the narrative or by confirming the line is
   covered by equivalent phrasing). Every `unallowable` finding must be resolved
   (either by removing the cost, reclassifying it, or confirming it is not
   actually unallowable in context). Every `arithmetic_discrepancy` finding must
   be corrected in the spreadsheet before the narrative is finalized.

2. **Indirect cost sign-off.** The finance officer confirms that the indirect
   cost rate and base are correct, that the rate source (NICRA vs. de minimis) is
   documented, and that the computed indirect cost in the narrative matches the
   xlsx Indirect sheet (for federal budgets).

Do not advance the budget narrative to `proposal-drafting` or
`compliance-reporting` without explicit finance officer acceptance.
