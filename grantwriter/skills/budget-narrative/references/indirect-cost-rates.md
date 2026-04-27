# Indirect Cost Rates Reference

Source: 2 CFR Part 200, Subpart E, § 200.414 and Appendices III (Higher
Education), IV (Nonprofit Organizations), and V (State and Local Government).
OMB Circular A-122 (superseded but historically relevant for nonprofits);
DHHS Division of Cost Allocation guidance.

This reference supports the `budget-narrative` skill and the
`scripts/indirect_cost_check.py` validator. It covers: the definition of
indirect costs, the four types of indirect cost rate, the de minimis rate
option for organizations without a negotiated rate, documentation requirements,
and common failure modes.

---

## 1. What Are Indirect Costs?

Indirect costs (also called Facilities and Administrative costs, or F&A, at
universities; overhead at most nonprofits) are costs incurred for common or
joint objectives that cannot be readily and specifically identified with a
particular sponsored project or other institutional activity. Examples:

- Organizational leadership (executive director's time not directly assignable
  to a program)
- Accounting, HR, and legal functions
- Rent and utilities for shared office space
- IT infrastructure serving multiple programs
- General liability insurance
- Organizational audit costs

These costs are real and legitimate. Federal grants allow nonprofits to recover
them through an indirect cost rate applied to a defined direct cost base. The
alternative — charging indirect costs only to organizational funds — effectively
means federal grants are subsidized by other donors and funders, a distortion
that penalizes organizations doing federal work.

---

## 2. The Four Types of Indirect Cost Rate

### Type 1: Negotiated Indirect Cost Rate Agreement (NICRA) — Predetermined

A predetermined rate is established for a future period, usually one to two
years, based on the organization's indirect cost proposal. It cannot be adjusted
once established. Available to organizations with a stable cost structure and
a track record of indirect cost filings.

**Advantage:** Fixed; no risk of retroactive adjustment.
**Disadvantage:** If actual indirect costs exceed the predetermined rate, the
organization absorbs the difference.

### Type 2: Negotiated Indirect Cost Rate Agreement (NICRA) — Fixed with Carry-Forward

A fixed rate is established for a future period based on the organization's
proposal, but a carry-forward provision allows overpayments or underpayments to
be adjusted in a subsequent year. Most common type for nonprofits with NICRA.

**Documentation required:** Submit an indirect cost rate proposal to the
cognizant federal agency (typically DHHS for nonprofits receiving health-related
grants; DOE for energy; NSF for research). The proposal must include: prior
year audited financial statements, a schedule of all direct and indirect costs,
the allocation methodology for joint costs, and the proposed rate computation.

### Type 3: Negotiated Indirect Cost Rate Agreement (NICRA) — Provisional

A provisional rate is a temporary rate used pending negotiation of a final or
predetermined rate. It is subject to retroactive adjustment. Used when a new
award is imminent but the rate negotiation is not complete.

**Risk:** If the provisional rate is higher than the final negotiated rate,
the non-Federal entity must return the overpayment. Budget conservatively on a
provisional rate.

### Type 4: De Minimis Rate — § 200.414(f)

Any non-Federal entity that has never received a negotiated indirect cost rate
(except for those non-Federal entities described in Appendix VII — States and
Local Governments) may elect to charge a de minimis rate of 10% of modified
total direct costs (MTDC).

**Key conditions:**
- Available only to organizations that have never held a NICRA.
- Rate is 10% — no other rate may be used under this provision.
- Applied to MTDC (see definition below).
- Must be applied consistently to all Federal awards until the organization
  obtains a negotiated rate.
- No documentation beyond the rate election is required; cannot be challenged
  by the awarding agency.
- The rate may not be used by organizations that previously had a NICRA, even
  if the NICRA has lapsed.

**Practical implication for small nonprofits:** The de minimis rate is the
fastest path to recovering indirect costs for organizations that have not
undergone a rate negotiation. For a grant with $200,000 in direct costs, the
de minimis rate recovers $20,000 in overhead. Many small nonprofits leave this
money on the table by not including indirect costs in their budgets.

---

## 3. Modified Total Direct Costs (MTDC) — § 200.1

The de minimis rate and most NICRA rates are applied to the MTDC base, not to
total direct costs. MTDC means all direct salaries and wages, applicable fringe
benefits, materials and supplies, services, travel, and up to the first $25,000
of each subaward (regardless of the period of performance of the subawards under
the award).

**Excluded from MTDC:**
- Equipment (items costing $5,000 or more)
- Capital expenditures
- Charges for patient care
- Rental costs for off-site facilities
- Tuition remission
- Scholarships and fellowships
- Participant support costs (§ 200.456)
- The portion of each subaward in excess of $25,000

**Example calculation:**
- Total direct costs: $180,000
- Less: equipment ($8,000) and subaward amounts over $25,000 ($10,000 excess)
- MTDC: $162,000
- De minimis indirect at 10%: $16,200

If the budget narrative uses MTDC as the base, it must explicitly state that
participant support costs, equipment, and subaward excess are excluded and show
the MTDC computation.

---

## 4. Cognizant Federal Agency

The cognizant federal agency for indirect cost negotiations is determined by the
type of entity and the largest source of federal funding:

- **Nonprofits (most):** DHHS/Division of Cost Allocation (DCA) — cognizant for
  most human services, public health, and community development nonprofits.
- **Institutions of Higher Education:** DHHS/DCA or DOE, depending on the
  funding mix.
- **Defense contractors:** DOD/DCAA (rarely applicable to nonprofits).
- **NSF-primary:** NSF Office of Budget, Finance, and Award Management.

Cognizant agency assignment is based on which federal agency provides the
largest share of total federal funding. An organization may only have one
cognizant agency at a time for indirect cost purposes.

---

## 5. How to Obtain a NICRA

The standard process for a nonprofit seeking its first negotiated rate:

1. **Prepare the indirect cost rate proposal (ICRP).** The ICRP must include:
   - A description of the organization's accounting system and cost allocation
     practices.
   - A schedule of all costs, separating direct and indirect.
   - The proposed base and rate computation.
   - Audited financial statements for the most recently completed fiscal year.
   - A description of the organization's budget/cost center structure.

2. **Submit to the cognizant federal agency.** For most nonprofits, this is
   DHHS/DCA. The submission should be made before or shortly after the first
   federal award is received.

3. **Negotiation.** The cognizant agency reviews the proposal and may request
   additional documentation or adjustments. The negotiation may take 3–12 months
   for a first-time filer.

4. **Rate agreement.** Once negotiated, the rate is documented in a formal
   agreement and becomes effective for the specified period. The rate agreement
   is a public document that must be provided to awarding agencies on request.

5. **Annual renewal.** Fixed-with-carry-forward rates must be renewed annually
   by filing a new ICRP before the start of each fiscal year.

---

## 6. Common Errors in Budget Submissions

### Error 1: Applying indirect to excluded cost categories

Participant support costs (§ 200.456) are excluded from the MTDC base. If a
budget charges indirect on a participant stipend line, the computation is
incorrect and will be flagged in the cost analysis or audit.

### Error 2: Using a lapsed NICRA

A NICRA has an effective period. If the period has expired and no renewal has
been negotiated, the organization may not use the lapsed rate on a new award.
It must either use the de minimis rate (if eligible) or negotiate a new rate
before submission.

### Error 3: Applying different rates to different awards simultaneously

An organization may not apply its NICRA to one award and the de minimis rate to
another award in the same fiscal year. The rate must be applied consistently
across all Federal awards (§ 200.414(f) restriction on de minimis use; NICRA
terms bind all awards during the effective period).

### Error 4: Rate applied to the wrong base

Some awards specify a direct cost base that differs from MTDC. Read the NOFO
carefully; some specify salaries and wages only, or total direct costs. The
budget narrative must state the base used.

### Error 5: Arithmetic errors in the indirect calculation

The `indirect_cost_check.py` script validates: expected = round(direct_base * rate, 2).
If the declared computed_indirect differs from expected by more than $1.00, the
script exits 1 with an arithmetic_discrepancy finding. This is the "AI is bad
at arithmetic" check — always run this script before submitting. See
`scripts/indirect_cost_check.py` for the CLI.

---

## 7. Budget Narrative Language for Indirect Costs

The budget narrative section for indirect costs should include:

- The rate (as a percentage).
- The source of the rate (NICRA, de minimis, or provisional).
- The direct cost base to which the rate is applied (and how it was computed,
  including any MTDC exclusions).
- The computed indirect cost amount (shown as: base × rate = indirect).
- A reference to the rate agreement on file (for NICRA).

**Federal (NICRA) template:**
> Harborline Community Services applies its federally negotiated indirect cost
> rate of 11% to modified total direct costs (MTDC) of $210,000, yielding
> indirect costs of $23,100. The MTDC base excludes participant support costs
> and equipment. The rate was negotiated with the DHHS Division of Cost
> Allocation effective FY2026 (rate agreement on file).

**Foundation (de minimis) template (where foundation accepts indirect):**
> Harborline Community Services applies the 2 CFR 200.414 de minimis rate of
> 10% to modified total direct costs. The organization has not previously held
> a federally negotiated indirect cost rate agreement.

**Foundation (absorbed overhead) template (where foundation does not fund indirect):**
> Indirect costs are not charged to this award. Harborline Community Services
> absorbs organizational overhead from unrestricted operating funds.
