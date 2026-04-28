---
name: consistency-check
description: This skill should be used when the user says "multi-funder consistency", "are our numbers consistent", "check for contradictions across applications", or "consistency report". Cross-references factual claims (numbers served, outcome rates, staff credentials, budget figures) across in-flight and recently-submitted proposals; flags contradictions and tonal inconsistencies; proposes OKB canonical updates.
version: 0.1.0
---

# consistency-check

## Overview

The consistency-check skill cross-references factual claims across in-flight and recently-submitted grant applications and produces a `ConsistencyReport`. It detects numeric disagreements, temporal mismatches, staffing changes, outcome drift, and tonal inconsistencies across the application portfolio. When contradictions are found, it proposes canonical updates to the Organizational Knowledge Base (OKB) for the development director to confirm.

The skill reads application directories, each containing a `manifest.json` and one or more Markdown draft files. It delegates claim extraction to `scripts/claim_extractor.py` (a symlink to the shared extractor in `proposal-drafting`), then runs cross-application comparison logic in `scripts/contradiction_finder.py`. The output is a JSON document validated against `schemas/consistency_report.schema.json`.

The `ConsistencyReport` is consumed by the development director, who resolves each flagged contradiction and confirms or rejects proposed OKB canonical updates. Confirmed updates flow to the `organizational-knowledge-base` skill for persistence.

## When to invoke

Invoke this skill when the user says any of the following:

- "multi-funder consistency"
- "are our numbers consistent"
- "check for contradictions across applications"
- "consistency report"
- "do our proposals agree"
- "cross-check our drafts"
- "are we saying the same thing to every funder"
- "inconsistent numbers across proposals"

Also invoke proactively when the `proposal-drafting` skill produces a new draft and two or more applications are in-flight to different funders during the same window.

## Window default

The default lookback window is **12 months**. Applications submitted more than 12 months before today are excluded from comparison. Override with `--window-months N` on the `contradiction_finder.py` CLI, or via the `window_months` field in the `ConsistencyReport` schema.

The 12-month default reflects the grant cycle reality: most funders operate on annual or biannual cycles, so claims from applications more than one year old are less likely to conflict with current drafts without context. For organizations with multi-year federal awards still in reporting mode, consider extending the window to 24 or 36 months.

## Claim types tracked

The skill tracks the following categories of factual claims:

**Numeric claims** are the most consequential category. These include:

- People served (families, youth, students, clients, participants, residents, individuals, households, members, seniors, children, adults)
- Budget figures (dollars, grants, awards)
- Programmatic counts (sessions, sites, schools, programs, hours, days, weeks, months)
- Outcome rates (percent, %)
- Staff and volunteer counts (staff, employees, volunteers, mentors, mentees)

Numeric claims are extracted with a regex that requires the number to be immediately followed by a recognized unit word. The extractor captures `1,200 families` but not a bare number like `1,200` unless it precedes a unit. This reduces false-positive contradictions on incidental numbers (grant amounts, ZIP codes, years).

**Temporal claims** capture year references tied to program activity: "in 2024", "since 2018", "as of 2023", "starting 2022". A temporal inconsistency is flagged when two applications reference the same topic but different years within the same lookback window.

**Staffing claims** appear when one application names a staff credential or role that differs across applications (e.g., "our licensed clinical social worker" vs. "our certified counselor"). In v0.1, staffing claims are surfaced as `other` contradictions. Full staffing-change detection is a v0.2 roadmap item.

**Outcome rates** (percentage claims) are treated as numeric claims and compared the same way. A 72% graduation rate in one application and a 58% graduation rate in another for the same program period is a high-severity numeric disagreement.

**Budget figures** referencing the same program, period, and funder category are compared. Budget contradictions are frequently the result of a draft being updated mid-cycle while a previously submitted application was not corrected. The `proposed_resolution` for budget contradictions references the OKB `FunderProfile.past_awards` field.

## Contradiction severity

Severity is assigned per contradiction based on the magnitude of divergence:

| Severity | Numeric threshold | Temporal threshold |
|---|---|---|
| `high` | Percent difference > 50% | Any year mismatch on claims within the same window |
| `medium` | Percent difference 10–50% | N/A (temporal is always high) |
| `low` | Percent difference < 10% (but still > 5% or ≥ 1 absolute when values < 20) | N/A |

Development directors should treat `high` severity findings as mandatory blocks: do not submit an additional application in the window until the canonical value is confirmed in the OKB. `medium` findings warrant review. `low` findings are informational and may reflect rounding differences across program years.

## Canonical numbers SOP

When a contradiction is detected, the development director follows the canonical-numbers standard operating procedure to resolve it. The full procedure is documented in `references/canonical-numbers-sop.md`. The summary:

1. Identify which application contains the most recently measured value (not the most recently written draft).
2. Confirm the canonical value against primary data sources: attendance sheets, grant reports, M&E system exports, or audited financials.
3. Record the canonical value in the OKB entity that best fits the claim type: `OutcomesData` for program participant counts and outcome rates; `FunderProfile.past_awards` for award amounts and reporting figures; `Organization` for staff credentials and organizational capacity claims.
4. Update all in-flight draft applications to cite the OKB-verified value using an `[OKB-CITED: EntityID]` annotation inline.
5. Mark the `confirmed_by_user: true` flag on the `okb_canonical_updates` entry in the `ConsistencyReport`.

The `contradiction_finder.py` script proposes the most-recent value (by date) as the canonical default, but this is a suggestion only. The development director retains final authority.

## Tonal inconsistency

Beyond factual contradictions, the skill checks whether the register (reading level) is consistent across the application portfolio. Tonal drift matters because funders sometimes share program officers, attend joint site visits, or read competing applications from the same organization. Inconsistent register signals disorganization or, worse, that different staff members wrote different applications with no coordination.

Three tonal patterns are tracked (v0.1 detects register drift only; the others are flagged by the development director manually using `references/tonal-inconsistency-patterns.md` as a guide):

**Register drift** is flagged automatically when the Flesch-Kincaid grade-level difference between any two applications exceeds 4 grade levels. The `reading_level_check.py` script in `proposal-drafting` provides the FK computation; this skill re-uses it. A foundation proposal at FK grade 9 and a federal NOFO application at FK grade 14 may both be appropriate for their audiences, but a community foundation application at FK grade 8 alongside a city-grants application at FK grade 13 for the same program probably reflects an editing inconsistency rather than an intentional audience calibration.

**Evidence-style flip** occurs when one application leads with statistics and a second leads with narrative client stories for the same program. Neither style is wrong, but when a funder can see both (e.g., a community funder that funds multiple programs in the same portfolio), an unexplained flip raises questions about which story the organization actually believes. Document this manually in the tonal review.

**Persona drift** occurs when one application uses first-person plural voice ("we serve", "our team") and another uses third-person distancing ("Harborline Youth Center serves", "the organization provides"). Again, neither is wrong, but both in the same submission cycle from the same staff should be intentional.

For detailed pattern descriptions, remedies, and examples, see `references/tonal-inconsistency-patterns.md`.

## Hand-off

After the development director reviews the `ConsistencyReport` and confirms canonical updates, hand off to the `organizational-knowledge-base` skill:

1. Pass each confirmed `okb_canonical_updates` entry to the OKB adapter.
2. The OKB adapter writes the new canonical value to the appropriate entity file.
3. The development director re-runs `proposal-drafting` on any in-flight applications that cited the now-corrected value, regenerating the `[OKB-CITED: EntityID]` annotation.
4. Re-run `consistency-check` to confirm the `ConsistencyReport` now shows zero contradictions.

The OKB is the single source of truth. Once a canonical value is confirmed and written to the OKB, no draft application should contain a conflicting number. The consistency-check skill is the enforcement mechanism that catches divergence before it reaches a funder's desk.

## Bundled resources

Every file in this skill by relative path:

- `references/canonical-numbers-sop.md` — Full canonical-numbers standard operating procedure: how contradictions are resolved, who has authority, how values are recorded in the OKB, and how in-flight drafts are updated.
- `references/tonal-inconsistency-patterns.md` — Catalog of tonal inconsistency patterns (register drift, evidence-style flip, persona drift, deficit-framing shift), when each is acceptable, and when it is a red flag requiring reconciliation.
- `examples/consistency-report.md` — A complete worked example of a `ConsistencyReport` for the fictional Harborline Youth Center, showing two applications with a youth-served disagreement and the proposed OKB resolution.
- `scripts/claim_extractor.py` — Symlink to `../../proposal-drafting/scripts/claim_extractor.py`. Extracts verifiable claims (numeric, temporal, attribution, factual) from a Markdown draft. Shared with the `proposal-drafting` skill; do not duplicate.
- `scripts/_consistency_utils.py` — Shared helpers: claim extraction, severity bands, calendar-month window check, filesystem walking, pair-comparison logic, field-path inference, and OKB-update builder. Imported by `contradiction_finder.py`; no line-count limit.
- `scripts/contradiction_finder.py` — Primary script. Orchestrates `walk_apps`, `compare_app_pair`, `find_tonal_inconsistencies`, and `build_okb_updates` from `_consistency_utils.py`, then outputs a `ConsistencyReport` JSON document.

## HITL gate

This skill enforces a mandatory human-in-the-loop gate before any OKB canonical update is written. The gate works as follows:

1. `contradiction_finder.py` emits a `ConsistencyReport` with `confirmed_by_user: false` on every `okb_canonical_updates` entry.
2. The development director reviews each contradiction and proposed resolution.
3. For each update the development director accepts, they set `confirmed_by_user: true` in the report JSON (or via the `/consistency` command UI).
4. Only confirmed updates are passed to the `organizational-knowledge-base` skill for persistence.
5. Rejected updates are discarded; the development director documents the reason in the application narrative or an internal note.

The development director is the authority on canonical numbers. The skill is an audit tool, not a decision-maker. No canonical value is written to the OKB without explicit human confirmation per handoff §5.11.
