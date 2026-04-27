# 2 CFR Part 200 — Cost Principles Reference

Source: Title 2 of the Code of Federal Regulations, Part 200 — Uniform
Administrative Requirements, Cost Principles, and Audit Requirements for Federal
Awards (the "Uniform Guidance"). Effective December 26, 2014; most recently
amended through the 2020 rule (85 FR 49506).

This reference supports the `budget-narrative` skill. It covers: the allowability
tests every cost must pass, the object-class categories used in the Line ID
schema, documentation requirements, and the most common failure modes in
nonprofit federal budget submissions.

---

## 1. Structure of 2 CFR Part 200 Cost Principles

The cost principles occupy Subpart E (§§ 200.400–200.476). They apply to all
Federal awards made to non-Federal entities (states, local governments, Indian
tribes, institutions of higher education, and nonprofit organizations) unless
specifically excluded. Subpart E is organized as follows:

- **§ 200.400–405** — General principles and applicability. All costs must be
  authorized by the applicable cost principles and conform to any limitations
  or exclusions in the Federal award.
- **§ 200.405** — Allocability. A cost is allocable to a Federal award if it is
  assignable to that award in accordance with relative benefits received or
  other equitable method.
- **§ 200.406** — Applicable credits. Credits arising from costs charged to a
  Federal award must be credited to the award.
- **§ 200.407** — Prior written approval. Certain costs require prior approval
  from the cognizant Federal agency (see the list at § 200.407(b)).
- **§ 200.408** — Limitation on allowance of costs. The allowable costs of a
  Federal award are limited to those incurred by the non-Federal entity.
- **§ 200.409** — Special considerations. Deals with costs incurred by
  state/local governments and nonprofit entities.
- **§§ 200.420–200.476** — Selected items of cost (alphabetical list of 55
  specific cost types and their allowability determinations).

---

## 2. The Five Allowability Tests

For a cost to be charged to a federal grant, it must satisfy ALL five tests
simultaneously. Failure on any one test makes the cost unallowable.

### Test 1: Necessary and Reasonable — § 200.405(a)

A cost is reasonable if, in its nature and amount, it does not exceed what a
prudent person would incur under similar circumstances. Factors include:
- Whether the cost is consistent with established written policies of the
  non-Federal entity.
- Whether the cost is consistent with market rates for similar goods or
  services in the community.
- Whether the cost is necessary for proper and efficient performance of the
  Federal award.

**Common budget-narrative failure:** Listing a quantity (e.g., "10 laptops")
without explaining why 10 are needed or why they are essential to program
activities. Reviewers look for the "necessary" argument in the narrative.

### Test 2: Allocable — § 200.405(b)

A cost is allocable to a Federal award if it:
- Is incurred specifically for the Federal award; or
- Benefits both the Federal award and other work of the entity and can be
  distributed in proportions that may be approximated using reasonable methods.

A cost that benefits multiple programs must be allocated using a documented,
consistently applied allocation methodology. If 0.50 FTE of a Program Director
is charged to a grant, the budget narrative must explain that 50% of the
director's time is devoted to the grant-funded program, consistent with effort
reporting records.

### Test 3: Allowed Under Applicable Law and Regulations — § 200.405(c)

A cost must not be prohibited by, or fail to meet the requirements of, the terms
and conditions of the Federal award, or applicable laws or regulations. See
§§ 200.420–200.476 for the 55 selected items of cost.

### Test 4: Consistent Treatment — § 200.405(d)

A cost must be treated consistently with the non-Federal entity's policies and
procedures that apply uniformly to both Federal awards and other activities. If
the organization requires three quotes for purchases over $10,000 when spending
organizational funds, the same threshold applies to Federal award spending.

### Test 5: Adequately Documented — § 200.405(g) and § 200.302

A cost must be adequately documented. Without documentation, even a reasonable
and necessary cost may be disallowed on audit. See Section 5 below for
documentation requirements.

---

## 3. Object-Class Categories

The `category` field in the BudgetNarrative schema uses these 2 CFR 200 object
classes. Use them consistently — many federal forms (SF-424A) require cost
breakouts by object class.

### Personnel — § 200.430

Salaries and wages of employees for time and effort devoted to the Federal award.
Charged based on an employee's total compensation (base salary, accrued vacation
pay, accrued sick leave pay) consistent with applicable law, university policy,
or organizational HR policies. Must be supported by payroll records and effort
reporting. Budget narrative must specify: employee name (or title if not yet
hired), FTE percentage, annual salary, and grant-funded portion.

### Fringe Benefits — § 200.431

Fringe benefits are allowable when the type and amount are authorized by the
non-Federal entity's established policies. Common fringe elements: FICA (Social
Security and Medicare), health insurance, dental, vision, retirement (401(k)
or 403(b) match), workers' compensation, unemployment insurance, and paid leave
accruals. The budget narrative must state the fringe benefit rate (e.g., 28%)
and explain what the rate includes.

### Travel — § 200.474

Travel costs are allowable when they are in accordance with the non-Federal
entity's established travel policy. Air travel is allowable at coach/economy
class unless exceptional circumstances are documented. Mileage reimbursement is
allowable at a rate not exceeding the IRS standard mileage rate. International
travel requires prior approval in the budget or via prior written approval after
award. The budget narrative must specify: who will travel, purpose of travel,
destination (if known), estimated miles or trips, and per diem rates.

### Equipment — § 200.439

Equipment means tangible personal property with a unit acquisition cost of
$5,000 or more (lower threshold may be set by organization or award). Equipment
is a capital expenditure, not an expense, and is governed by the property
management standards at § 200.310–200.316. The budget narrative must justify
why the equipment is necessary and whether it will be available after the grant
period.

### Supplies — § 200.453

Office supplies, program materials, and other consumable items (unit cost below
the equipment threshold). The budget narrative should itemize major supply
categories and explain how they support program activities.

### Contractual (Subawards and Contracts) — § 200.332 and § 200.318

Costs for goods and services provided by third parties under contract. Contracts
with for-profit entities must follow procurement requirements (§ 200.317–200.327).
Subawards to subrecipients require a formal subaward agreement with the required
pass-through provisions (§ 200.332). The budget narrative must describe the
service, explain why it cannot be provided in-house, and (for contracts above
the micro-purchase threshold) confirm a competitive process.

### Other Direct Costs — § 200.453 (broad)

Allowable direct costs that do not fit other categories: participant stipends
(§ 200.456), training fees, subscriptions, printing, postage, and similar items.
Each item in this category needs a brief justification in the narrative.

### Indirect Costs — § 200.414

Indirect costs (also called Facilities and Administrative, or F&A, costs) are
those incurred for common or joint objectives and cannot be directly identified
with a specific cost objective. They are recovered through an indirect cost rate
applied to a direct cost base. See `references/indirect-cost-rates.md` for the
full treatment of NICRA, de minimis, and provisional rates.

---

## 4. Prior Written Approval Requirements — § 200.407

The following cost types require prior written approval from the cognizant
Federal agency or the awarding agency before they can be charged:

- Pre-award costs (more than 90 days before the award period).
- Capital expenditures (equipment or renovation/construction).
- Foreign travel.
- Subcontracts or subawards not included in the approved budget.
- Changes in key personnel.
- Extension of the budget period without additional funds (no-cost extension).
- Rearrangements or alterations of facilities.
- Participant support costs (for non-NIH, non-NSF awards, if not in the budget).

If any of these items are in the budget, the narrative should reference that
prior approval has been requested or is covered by the approved budget.

---

## 5. Documentation Requirements

### Payroll and Effort Records — § 200.430(i)

Salaries charged to Federal awards must be supported by records that accurately
reflect the work performed. For staff whose time is split between the Federal
award and other activities, effort reports (semi-annual certifications or monthly
personnel activity reports) are the standard documentation. The budget narrative
should describe the effort-reporting system in the organizational capacity section.

### Procurement Records — § 200.318

For purchases above the micro-purchase threshold ($10,000 for nonprofits as of
2020), the non-Federal entity must maintain records documenting the solicitation,
contractor selection, and contract terms. Above $250,000, a cost or price
analysis is required. The budget narrative for contractual line items should note
whether a competitive solicitation has been or will be conducted.

### Time-and-Attendance Records

All personnel costs require time-and-attendance records showing actual hours
worked, including for employees working 100% on a Federal award. Reconstructed
records are not acceptable.

### Receipts and Invoices

All direct costs require supporting documentation: receipts for supplies and
other direct costs, invoices for contracts, travel expense reports with receipts
for travel.

---

## 6. Cost Allocation Methodology

When an employee or a cost (e.g., rent, utilities) benefits multiple programs,
the organization must use a consistent allocation methodology. Three common
approaches:

**Direct allocation:** Allocate costs to programs in proportion to their actual
usage. For rent, this might be based on square footage occupied by each program.

**Benefits received:** Allocate in proportion to the benefit each program
receives. For a shared IT system, this might be based on the number of users in
each program.

**Reasonable approximation (for indirect costs):** Bundle all joint costs into
the indirect cost pool and apply the indirect cost rate (see
`references/indirect-cost-rates.md`).

The allocation methodology must be documented in the organization's cost
allocation plan (or indirect cost rate proposal for NICRA filers) and applied
consistently across Federal and non-Federal activities.

---

## 7. The "Budget-Narrative Alignment" Rule

The single most common audit finding in nonprofit federal grants is
cost-to-narrative misalignment: the budget lists a cost that the narrative does
not justify, or the narrative describes program activities funded by costs that
do not appear in the budget.

Rules for budget narrative writers:

1. Every line item in the budget must have a corresponding passage in the
   narrative that: (a) names the item, (b) gives the amount, and (c) explains
   why the item is necessary for the program activities.
2. Every major program activity described in the narrative must be traceable
   to at least one budget line item.
3. Calculations (FTE x salary, mileage x rate) must be shown explicitly.
   Do not give only the final dollar total for personnel or travel.
4. If an item was purchased in a prior budget period and will continue, the
   narrative must state this and confirm the item is still needed.

The `budget_reconciliation.py` script automates check #1 as a heuristic.
Checks #2, #3, and #4 require human review by the finance officer.

---

## 8. Common Failure Modes in Nonprofit Federal Budgets

| Failure mode | 2 CFR reference | Prevention |
|---|---|---|
| Personnel FTE does not add up across grants (over-committed employee) | § 200.430(i) | Track total FTE commitments in OKB; sum must not exceed 1.0 per employee |
| Fringe rate includes benefits not offered (e.g., pension for part-time) | § 200.431 | Use actual fringe rate for each employee class |
| Travel budget missing per-diem or mileage rate justification | § 200.474 | Show: trips x days x per-diem rate, or miles x $0.XX/mile |
| Equipment purchased without confirming grant period coverage | § 200.439 | Note acquisition date; confirm useful life spans the program |
| Indirect rate applied to participant support costs (excluded from base) | § 200.414 | Participant support costs are excluded from MTDC base |
| Subaward indirect charged at pass-through rate instead of subrecipient's rate | § 200.332 | Use subrecipient's negotiated or de minimis rate |
| Contingency built into line items | § 200.433 | Remove contingency; each line should reflect best estimate |
| Alcohol or entertainment buried in "Other Direct" | § 200.423, 200.438 | Review every OD line against unallowable-costs-checklist.md |
