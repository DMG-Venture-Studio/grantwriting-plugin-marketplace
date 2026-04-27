# Unallowable Costs Checklist

Source: Title 2 CFR Part 200, Subpart E — Cost Principles. Effective for all
federal awards subject to the Uniform Administrative Requirements, Cost
Principles, and Audit Requirements for Federal Awards (Uniform Guidance),
consolidated at 2 CFR Part 200.

This checklist is parsed by `scripts/budget_reconciliation.py`. The table below
uses exact columns: `keyword | cfr_citation | why_unallowable`. The script
matches the keyword as a case-insensitive substring of each budget line item
description. Entries prefixed with `--` (header separator rows) are ignored.

## Parsed Unallowable Cost Table

| keyword | cfr_citation | why_unallowable |
|---------|--------------|-----------------|
| alcohol | 2 CFR 200.423 | Costs of alcoholic beverages are unallowable. |
| lobbying | 2 CFR 200.450 | Costs associated with lobbying activities are unallowable. |
| entertainment | 2 CFR 200.438 | Costs of entertainment, including amusement, diversion, and social activities, are unallowable. |
| fines | 2 CFR 200.441 | Fines, penalties, damages, and other settlements are unallowable. |
| penalties | 2 CFR 200.441 | Fines, penalties, damages, and other settlements are unallowable. |
| donations | 2 CFR 200.434 | Donations and contributions made by the non-Federal entity are unallowable. |
| bad debt | 2 CFR 200.426 | Bad debts, including actual or estimated losses arising from uncollectable accounts, are unallowable. |

---

## Full Reference: Unallowable Cost Categories

The following categories of cost are unallowable under 2 CFR Part 200 unless
a specific exception applies. Grant writers must review every budget line item
description against this list before submission. The `budget_reconciliation.py`
script automates keyword detection but is not a substitute for qualified review.

### Advertising and Public Relations — 2 CFR 200.421

Allowable advertising costs are limited to: recruitment of personnel needed for
the Federal program, procurement of goods and services for the program, disposal
of surplus materials, and other specific purposes authorized by the awarding
agency. Costs of advertising and public relations designed to promote the
organization or to broaden its influence with the general public are unallowable.
This includes image advertising, press campaigns not directly tied to program
activities, and promotional merchandise.

### Alcoholic Beverages — 2 CFR 200.423

Costs of alcoholic beverages are unallowable. No portion of a federal grant may
fund the purchase of beer, wine, spirits, or any alcoholic beverage regardless
of the occasion, including receptions, staff events, client appreciation
activities, or board meetings.

### Bad Debts — 2 CFR 200.426

Bad debts, including actual or estimated losses arising from uncollectable
accounts receivable and other claims, and related collection costs, are
unallowable.

### Contingency Provisions — 2 CFR 200.433 (partial)

Contributions to a contingency reserve or similar provision for unforeseen costs
are unallowable. Contingency amounts built into line item estimates above actual
expected costs must be removed or justified as part of normal cost estimation
practice.

### Contributions and Donations — 2 CFR 200.434

Costs of contributions and donations, including cash, property, and services
from the non-Federal entity to other entities, are unallowable. If a grant-funded
staff member volunteers time to an unrelated community event, that volunteered
time cannot be charged to the federal grant. Subawards to subrecipients are
distinct from donations and are allowable when properly documented.

### Entertainment — 2 CFR 200.438

Costs of entertainment, including amusement, diversion, and social activities,
and any costs directly associated with such costs (such as tickets to shows or
sporting events, meals, lodging, rentals, transportation, and gratuities) are
unallowable. Note: meals that are an integral and necessary part of a training
session or conference (where the primary purpose is substantive and not
social) may be allowable under the meals provision of 2 CFR 200.432, but must
be justified in the budget narrative.

### Fines, Penalties, Damages, and Settlements — 2 CFR 200.441

Costs resulting from violations of, or failure of the non-Federal entity to
comply with, Federal, state, tribal, local or foreign laws and regulations are
unallowable. This includes fines, penalties, and damages arising from
noncompliance. Settlements of litigation where the non-Federal entity is the
defendant are generally unallowable unless specifically approved by the awarding
agency.

### Fund Raising — 2 CFR 200.442

Costs of organized fund raising, including financial campaigns, endowment drives,
solicitation of gifts and bequests, and similar expenses incurred solely to raise
capital or obtain contributions, are unallowable. Costs of investment counsel
and staff and similar expenses incurred solely to enhance income from investments
are also unallowable.

### Lobbying — 2 CFR 200.450

Costs associated with the following activities are unallowable:

- Attempts to influence the outcomes of any Federal, State, or local election,
  referendum, initiative, or similar procedure, through in-kind or cash
  contributions, endorsements, publicity, or similar activity.
- Establishing, administering, contributing to, or paying the expenses of a
  political party, campaign, political action committee, or other organization
  established for the purpose of influencing the outcomes of elections.
- Any attempt to influence: (i) the introduction of Federal or state legislation,
  or (ii) the enactment or modification of any pending Federal or state
  legislation, including any activity to encourage or exhort members of the
  public to contact their elected representatives to urge support for or
  opposition to proposed legislation.
- Legislative liaison activities, including attendance at legislative sessions
  or committee hearings, gathering information regarding legislation, and
  analyzing the effect of legislation on the non-Federal entity's activities or
  operations.

Legitimate public advocacy activities (e.g., program-related education and
outreach not targeted at specific legislation) are distinct from lobbying and
may be allowable, but must be clearly distinguished in both the narrative and
time-tracking records.

### Organization Costs — 2 CFR 200.455 (partial)

Costs incurred in connection with the organization or reorganization of the
non-Federal entity (e.g., incorporation fees, legal fees for initial formation)
are generally unallowable against a federal grant unless specifically approved.

---

## Common Misconceptions

**Meals at meetings:** Not automatically unallowable. Meals provided to
participants in a training or conference setting (where the primary purpose is
substantive) may be allowable under 2 CFR 200.432, but require justification
showing the meal is necessary (e.g., the session spans the meal period and
participants would otherwise have to leave the venue).

**Membership dues:** Allowable when membership is in organizations relevant to
the program's work (2 CFR 200.454). Unallowable if the organization engages in
lobbying or if the primary benefit is social.

**Participant support costs:** Costs such as stipends, training materials,
travel for participants, and similar costs are allowable when clearly authorized
in the award (2 CFR 200.456). These must be budgeted in a separate participant
support costs line and cannot be shifted to other cost categories.

**Indirect costs included in a subaward:** If a subrecipient's subaward budget
includes indirect costs, the pass-through entity must verify the subrecipient's
indirect cost rate is either federally negotiated or the de minimis 10% rate
(see `references/indirect-cost-rates.md`).

---

## Additional Unallowable Categories

### Selling and Marketing — 2 CFR 200.422 (partial)

Costs incurred in connection with selling and marketing any products or services
of the non-Federal entity are unallowable except as specifically provided for
as allowable costs in other sections. An organization selling branded merchandise
or running a fee-for-service program alongside its grant-funded activities must
maintain a clear separation between those commercial costs and the grant.

### Goods or Services for Personal Use — 2 CFR 200.445

Costs of goods or services for personal use of the non-Federal entity's
employees are unallowable regardless of whether the cost is reported as taxable
income to the employees. This includes gym memberships, personal electronic
devices purchased for primarily personal use, and personal subscriptions charged
to a grant.

### Legal Proceedings — 2 CFR 200.435 (partial)

Costs incurred in connection with any criminal, civil, or administrative
proceeding commenced by the Federal government against the non-Federal entity
are generally unallowable. Legal fees for routine organizational legal work
(lease review, HR compliance) may be allowable as indirect costs but must not
be charged directly to a grant without prior written approval.

### Selected Items Requiring Prior Written Approval — § 200.407

Several cost types are neither automatically allowable nor unallowable — they
are allowable only with prior written approval. Budget narratives that include
these items must note that prior approval has been requested or obtained:

- **Pre-award costs** incurred more than 90 days before the award start date.
- **Capital expenditures** (renovation, new construction, major equipment above
  the capitalization threshold).
- **Incentive compensation** beyond established organizational pay scales.
- **Printing and publication costs** for materials that serve a promotional
  purpose broader than the funded program.

---

## How Auditors Use This Checklist

Federal auditors performing a Single Audit (required when a non-Federal entity
expends $750,000 or more in Federal awards in a year) review costs charged to
Federal awards against the 2 CFR 200 selected-items-of-cost list. The most
common audit findings for nonprofit grantees:

1. **Unallowable costs charged to a grant** — typically entertainment, alcohol,
   or lobbying buried in "Other Direct" or charged as indirect. The organization
   must return the disallowed amounts and may face increased scrutiny in
   subsequent years.

2. **Inadequate documentation** — a cost passes the allowability test but lacks
   supporting documentation (missing receipt, no mileage log, no time-and-effort
   report). The auditor disallows the cost because it cannot be verified, even
   if it was legitimate.

3. **Costs not allocable to the award** — a cost was charged to the wrong grant,
   or a cost that benefits multiple programs was charged 100% to one award
   without an allocation methodology.

4. **Fringe benefits rate incorrectly applied** — the rate applied to a grant
   does not match the rate documentation, or the rate includes benefit types
   not applicable to the employee class.

Running `budget_reconciliation.py` before submission and before each reporting
period provides early detection for items 1 and 3. Items 2 and 4 require the
finance officer's direct review of the documentation.

---

## Script Integration Note

The `budget_reconciliation.py` script reads the table in the "Parsed Unallowable
Cost Table" section above. The parser looks for Markdown table rows where the
first column (keyword) contains a non-empty, non-header, non-separator value and
the second column contains the CFR citation. The keyword is matched as a
case-insensitive substring against each budget line item description. A match
emits an `unallowable` finding with the CFR citation.

This is a heuristic: "entertainment" will match "Entertainment — Staff Retreat"
but will also match "Entertainment and Education Services" if that phrase appears
in a description. The finance officer must review all flagged items before
accepting the reconciliation report.

To extend the checklist, add a new row to the Markdown table in the "Parsed
Unallowable Cost Table" section. The format must be:
`| keyword | cfr_citation | why_unallowable |`
The keyword column must be a single phrase (no pipe characters). The parser
ignores rows where the keyword column starts with `-` or equals `keyword`.
