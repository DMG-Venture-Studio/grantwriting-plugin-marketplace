# Canonical Numbers Standard Operating Procedure

*For: Development Directors, Grant Writers, Program Staff*
*Applies to: All grant applications submitted by the organization*
*Version: 0.1 — reviewed annually*

---

## Purpose

This SOP establishes the process for creating, verifying, and maintaining a single authoritative set of numerical claims across all grant applications. When two applications disagree on how many youth the organization served, which year a program launched, what percentage of participants achieved a defined outcome, or how many staff hold a particular credential, this SOP governs how the contradiction is resolved and how the resolution is recorded so it does not recur.

The governing principle is simple: **every number that appears in a grant application must trace to a record in the Organizational Knowledge Base (OKB)**. Numbers that exist only in draft documents are not canonical. Numbers that live in a spreadsheet that only one staff member can find are not canonical. A canonical number is one that has been verified against a primary data source, recorded in the OKB under the correct entity and field, and annotated inline in every draft that cites it with an `[OKB-CITED: EntityID]` marker.

---

## Scope

This SOP covers the following categories of numerical claims:

- Program participant counts (people served, families enrolled, youth reached, households assisted)
- Outcome rates (percentage of participants who achieved a defined goal, graduation rates, employment placement rates)
- Programmatic capacity figures (number of sites, sessions offered per year, maximum enrollment per cohort)
- Staff credentials and headcount (number of licensed staff, FTE allocation, years of relevant experience in the aggregate)
- Budget figures cited in narrative (total program budget, grant-funded portion, matching funds, cost per participant)
- Historical award figures (amount received from a specific funder in prior years)
- Demographic breakdown figures (percentage of participants who are low-income, first-generation, English-language learners, etc.)

The SOP does not cover internal financial projections that are not cited in grant narratives, nor does it govern program design parameters that are not expressed as numerical claims.

---

## Authority and Roles

**Development Director** holds final authority over all canonical numbers. No number is canonical until the Development Director confirms it. When the Development Director is unavailable, the Executive Director may serve as backup authority, but this should be documented in the resolution record.

**Program Staff** are the primary source for participant counts, outcome rates, and session/site data. When a contradiction is detected, the Development Director contacts the responsible program staff member to confirm the correct figure against primary data.

**Finance Staff** are the primary source for budget figures, cost-per-participant calculations, and award history. They confirm figures against the accounting system.

**Data or M&E Staff**, where they exist, are the primary source for outcome rates and evaluation findings. Where no dedicated M&E staff exists, program staff use the most recent grant report or attendance log as the primary source.

**The AI system** (this plugin) surfaces contradictions and proposes resolutions but does not confirm them. All `confirmed_by_user` flags in the `ConsistencyReport` start as `false` and must be set to `true` by the Development Director explicitly.

---

## Step 1 — Contradiction Detection

Run the consistency-check skill's `contradiction_finder.py` script against the active applications directory:

```
uv run python skills/consistency-check/scripts/contradiction_finder.py \
  --apps /path/to/applications \
  --window-months 12 \
  --json \
  --out reports/consistency-report-$(date +%Y%m%d).json
```

The script scans every application subdirectory that contains a `manifest.json` with a `submitted_at` timestamp within the lookback window. It extracts all numeric and temporal claims from every Markdown draft file in each application directory, then cross-compares claims that share the same unit word (families, youth, students, etc.) across applications. When two applications claim different values for the same unit, a `numeric_disagreement` contradiction is emitted.

Review the output `ConsistencyReport`. For each contradiction, the report includes:

- `claim_a`: the value, the application it came from, and the source sentence
- `claim_b`: the competing value and its source
- `severity`: `high`, `medium`, or `low` based on the percentage difference
- `proposed_resolution`: a suggested action referencing the appropriate OKB entity

Do not dismiss `low` severity findings without review. A 3% discrepancy in a participant count may reflect rounding in different program periods, which is acceptable with a note, but it may also reflect a data entry error in an earlier report that has propagated forward.

---

## Step 2 — Identify the Primary Source

For each contradiction, identify which value traces to the most authoritative primary source:

**For participant counts:**

Priority order: (1) M&E system export or database query for the stated period, (2) grant report submitted to another funder for the same period (because these are signed attestations), (3) program sign-in sheets or enrollment records, (4) program staff estimate.

When the period cited in the two drafts is different (a temporal inconsistency rather than a numeric one), verify which period was intended. An application that says "we served 1,200 families in 2023" and another that says "we served 1,400 families in 2024" may both be correct — they cover different years. Confirm the intended period with program staff before declaring a contradiction.

**For outcome rates:**

Priority order: (1) formal evaluation report, (2) survey or assessment data from the M&E system, (3) grant report attestation, (4) program staff estimate.

Outcome rates derived from small samples are particularly prone to year-over-year volatility. If the organization served 40 participants and 34 achieved the outcome, the rate is 85%. If the following year 38 of 45 achieved it, the rate is 84.4%. Both are correct; the apparent discrepancy is rounding. Document this in the resolution record.

**For budget figures:**

Priority order: (1) executed grant agreement for past awards, (2) signed budget submitted with the application, (3) finance system report.

Never use a draft budget as a canonical figure for narrative purposes. Always trace to the executed agreement or the final submitted budget.

**For staff credentials:**

Priority order: (1) HR file or credential verification, (2) state licensing board lookup, (3) staff resume on file.

Staff credential claims are especially sensitive because they can constitute material misrepresentation if incorrect. When in doubt, use conservative language ("staff with backgrounds in social work" rather than "licensed social workers") until credentialing is verified.

---

## Step 3 — Record the Canonical Value in the OKB

Once the correct value is identified and verified against a primary source, record it in the OKB entity that best matches the claim type. The `field_path` in the `okb_canonical_updates` entries of the `ConsistencyReport` provides a suggested destination, but the Development Director may override it.

**OKB entity mapping for common claim types:**

| Claim type | Recommended OKB entity and field |
|---|---|
| Annual participant count | `OutcomesData.people_served` (with `year` and `program_name` qualifiers) |
| Outcome rate | `OutcomesData.outcome_rate` (with `outcome_definition` and measurement period) |
| Award history from a specific funder | `FunderProfile.past_awards[].amount` and `.reporting_period` |
| Total program budget | `Organization.program_budgets[].total` |
| Cost per participant | `OutcomesData.cost_per_participant` |
| Staff credential count | `Organization.staff_credentials[]` |
| Number of program sites | `Organization.sites_active` |

The flat-file OKB adapter in v0.1 stores each entity as a YAML-frontmatter Markdown file under `skills/organizational-knowledge-base/data/`. The Development Director edits the relevant file directly or uses the `/grant boilerplate --update-okb` command to update via the plugin interface.

When editing an `OutcomesData` record, always include the measurement period (fiscal year, calendar year, program year) and the measurement method (survey, attendance log, grant report attestation, M&E system). This context is what prevents the next contradiction: a grant writer who sees `OutcomesData.youth_served = 1,200 [FY2024, attendance log]` knows exactly what to cite and exactly what they are asserting.

---

## Step 4 — Annotate In-Flight Drafts

After the canonical value is recorded in the OKB, update every in-flight draft application that cites the now-canonical value. The `proposal-drafting` skill's claim extractor looks for `[OKB-CITED: EntityID]` annotations inline in draft text. Add this annotation to the sentence that contains the canonical claim:

```
The program served 1,200 families during fiscal year 2024. [OKB-CITED: OutcomesData.FY2024.families_served]
```

The annotation does not appear in the submitted application — it is a metadata marker for the AI system and the internal review process. When the Development Director submits the application, the annotations are stripped from the exported document.

Annotating drafts with OKB citations serves two purposes: (1) the next run of `contradiction_finder.py` will recognize the citation and treat the claim as `should_verify` rather than `must_verify`, reducing noise in future reports; (2) it creates a traceable record of which OKB value each claim derives from, which is useful for post-award compliance reporting.

---

## Step 5 — Confirm the Update in the ConsistencyReport

Return to the `ConsistencyReport` JSON file. For each `okb_canonical_updates` entry that has been resolved, set `confirmed_by_user: true`. This is the Development Director's attestation that the value has been verified and recorded in the OKB.

If an entry in `okb_canonical_updates` is rejected (the proposed new value is not correct), do not set `confirmed_by_user: true`. Instead, document the reason in an internal note or the application file. A rejected canonical update means the `contradiction_finder.py` script will flag the same issue again on the next run — which is the intended behavior. The contradiction should remain visible until the underlying drafts are corrected.

---

## Step 6 — Re-Run and Confirm Zero Contradictions

After all confirmed updates are written to the OKB and all in-flight drafts are annotated, re-run the consistency-check:

```
uv run python skills/consistency-check/scripts/contradiction_finder.py \
  --apps /path/to/applications \
  --window-months 12 \
  --json
```

The `contradictions` array in the new report should be empty, or should contain only items the Development Director has explicitly accepted as acceptable divergences (different program periods, intentional rounding differences, etc.).

A `ConsistencyReport` with zero contradictions — or with every remaining contradiction documented and explained — is the standard for portfolio consistency. Do not submit an application to a new funder while `high` severity contradictions remain unresolved.

---

## Handling Acceptable Divergences

Not every apparent numerical contradiction is a real one. Common acceptable divergences:

**Different program periods.** "We served 1,200 families in FY2023" and "we served 1,400 families in FY2024" are both correct. The `temporal_inconsistency` detection catches year mismatches, but if the years are different and both correct, the Development Director simply confirms each draft is referencing the right period and annotates both with OKB citations.

**Different program scopes.** One application covers the organization's housing program only; another covers housing plus food access. The participant counts will differ because the scopes differ. Add a scope qualifier to each OKB citation to prevent false-positive contradictions on future runs.

**Rounding conventions.** A 72.3% rate expressed as "72%" in one draft and "73%" in another is a rounding difference, not a contradiction. The Development Director may choose to standardize on one decimal place or no decimal places organization-wide, documented in the OKB entity record.

**Intentional audience calibration.** A high-level community-funder application may say "over 1,200 families" (round number, accessible language) while a federal NOFO application says "1,247 unduplicated households" (precise, with the correct federal terminology). Both are accurate; the federal application is simply more precise. Document the convention: the OKB holds `1,247` as the canonical figure, and narrative language may round or qualify it for audience appropriateness.

For each accepted divergence, document the reason in a note attached to the relevant OKB entity or in the application file. This creates an audit trail that the next Development Director (or the next AI consistency check) can consult.

---

## Escalation

When a numerical contradiction cannot be resolved by the Development Director alone — because the primary data source does not exist, because program staff disagree with each other, or because the discrepancy is large enough to suggest a systemic data collection problem — escalate as follows:

1. **Suspend the affected applications** from submission until the underlying data is reconciled.
2. **Convene a brief data-reconciliation meeting** with the Development Director, the responsible program staff, and (if relevant) finance staff. The goal is to identify which data collection point failed and what the correct number is.
3. **Document the corrected figure and the reconciliation process** in the OKB entity record and in an internal note. This note becomes evidence of due diligence if a funder ever questions the figure.
4. **If the correct figure cannot be determined before a grant deadline**, use conservative language that does not assert a specific number ("more than 1,000 families annually" rather than "1,247 families"). Do not submit an inaccurate specific number under deadline pressure.

Submitting a grant application with a knowingly inaccurate material fact is not a time-management problem — it is a legal and reputational risk. The canonical-numbers SOP exists to prevent exactly this scenario.

---

## Maintenance

Review this SOP annually or whenever:

- The organization changes its data collection systems or M&E platform
- A new grant writer or Development Director joins the team
- The organization receives a finding from a funder or auditor related to inconsistent reporting
- The `consistency-check` skill is updated to track new claim types

The SOP is stored in `skills/consistency-check/references/canonical-numbers-sop.md` and versioned with the plugin. The Development Director is responsible for keeping it current.
