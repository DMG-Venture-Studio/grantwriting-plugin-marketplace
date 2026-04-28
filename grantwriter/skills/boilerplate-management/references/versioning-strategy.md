# Boilerplate Versioning Strategy

Boilerplate blocks follow **semantic versioning** (semver: MAJOR.MINOR.PATCH)
because their revision history must be auditable. A funder who received version 0.2.0
of Harborline's capacity statement in their FY2023 proposal should be able to
confirm that version 0.3.0 — used in the FY2025 renewal — contains no claims that
contradict the earlier submission. Without versioning discipline, the library
degenerates into an undated pile of fragments.

The problem this discipline solves is concrete: most nonprofits update boilerplate
informally — a grant writer opens last year's capacity paragraph, changes a number,
saves it, and does not record what changed. Six months later a different staff member
uses the "current" version without realizing the number changed. Two proposals in the
same grant cycle contain different participant counts. A federal program officer notices.
Versioned boilerplate closes that gap by making every change explicit, timestamped,
and tied to a human acceptance decision.

This document specifies when each version tier bumps, how to handle the bump in
practice, and what the HITL gate requires before promoting a version change.

---

## Semver Tiers for Boilerplate Blocks

### MAJOR bump (`1.0.0 → 2.0.0`)

A MAJOR bump signals that the **meaning of the block has changed substantively** —
the organization is asserting different facts, making different claims, or the
programmatic substance has shifted enough that a past-submitted version would appear
to contradict the new one if a funder compared them.

Trigger conditions for a MAJOR bump:

- The mission statement has been revised to reflect a new strategic plan, a new
  program portfolio, or an updated service area.
- Numeric claims have changed significantly: a new program year's outcomes replace
  the prior year's, budget figures have changed by more than 10%, or staff counts
  have shifted meaningfully.
- The organization's legal status, headquarters, or founding narrative has changed.
- A past-performance block now references a different fiscal year than its prior
  version (FY2023 → FY2024).
- A capacity block reflects a material change in governance or compliance posture
  (e.g., the organization has obtained or lost a negotiated indirect cost rate,
  resolved an audit finding, or changed its SAM.gov registration).

**HITL gate for MAJOR bumps.** Require explicit Executive Director or Development
Director acceptance before promoting. The `staleness_scanner.py` will flag any
downstream proposals that referenced the previous MAJOR version. Resolve those flags
before the new version is used in live proposals.

**Example.** A mission block at version 0.3.0 says "we served more than 900 unique
community members in FY2024." After FY2025 closes with 1,100 participants, bump to
1.0.0 and update the claim. The 0.3.0 version remains in the provenance record so
past proposals can be audited.

---

### MINOR bump (`0.1.0 → 0.2.0`)

A MINOR bump signals an **adaptation to a new context that does not change the
underlying facts**. The organization is the same, the numbers are the same, but the
prose is better calibrated to a funder's register, length requirement, or
terminology preference.

Trigger conditions for a MINOR bump:

- A length-adapted variant (short/medium/long) is promoted to the canonical text
  because it represents a better default.
- A funder-specific rewrite reveals improvements to the original that should be
  back-ported: clearer sentence structure, better transitions, stronger opening
  hook — without changing the claims.
- Tone is adjusted to align with a new strategic communications standard (e.g.,
  the org adopted asset-based language org-wide, replacing deficit-framing terms).
- A new `adapted_variants` entry is added and the block's metadata is updated.
- A DEI block is expanded to include a new community advisory process that was
  established after the previous version but before any strategic-plan revision.

**HITL gate for MINOR bumps.** Development Director or senior grant writer review
is sufficient. No ED signature required unless the language is being used in an
active federal application where the prior version was already submitted.

**Example.** A capacity block at 0.1.0 uses the phrase "staff members with advanced
degrees." The communications team standardizes to "directors with master's-level
credentials in social work, public health, and counseling." The underlying claim
(5 credentialed directors) is unchanged. Bump to 0.2.0.

---

### PATCH bump (`0.1.0 → 0.1.1`)

A PATCH bump signals a **cosmetic change** — a correction that does not alter
meaning, tone, or claims.

Trigger conditions for a PATCH bump:

- Typo correction (e.g., "publc health" → "public health").
- Punctuation fix (comma splice resolved, stray apostrophe removed).
- Whitespace normalization (line break moved, trailing space removed).
- A placeholder token updated (e.g., `[YEAR]` updated to reflect the current
  grant cycle in a letter-intro block, without changing the surrounding text).

**HITL gate for PATCH bumps.** No review required; a staff grant writer or editor
may merge directly. Record the change in the `updated_at` timestamp.

**`boilerplate_diff.py` guidance.** The diff tool reports < 10% character change
as COSMETIC (PATCH candidate) and >= 10% character change as SUBSTANTIVE (MINOR
or MAJOR candidate). Use that output as the first signal; apply the rules above
to determine the exact tier.

---

## Version Lifecycle

### Initial creation: `0.1.0`

All new blocks start at `0.1.0`. The initial version is always considered a draft
unless `provenance.manual_curation` is `true`, which signals that a human has
reviewed and approved the canonical text. A block with `manual_curation: false`
should not be used in a submitted proposal without human review.

### Deprecation: do not delete, archive

When a block is superseded by a MAJOR bump, **do not delete the old file**. Options:

1. Retain both files with distinct IDs: `mission-0.3.0.yaml` and `mission-1.0.0.yaml`.
2. Or move the superseded file to an `archive/` subdirectory within the library.
3. Update the `contradicts_ids` field of the new block to reference the old block
   if the two versions assert different numeric claims.

Deletion loses audit trail. If a funder questions why the FY2023 proposal said 800
families and the FY2025 proposal says 1,100 families, the archived version 0.3.0
with its `provenance.source_proposal_ref` provides the chain of evidence.

### `contradicts_ids` maintenance

When a MAJOR bump changes a numeric claim:
1. Add the old block's `id` to the new block's `contradicts_ids` array.
2. Run `staleness_scanner.py` to identify any active proposals that reference
   the old block.
3. Update those proposals to use the new version before submission.

The `boilerplate_diff.py` output should be preserved as a comment or attachment in
the library's version history for MAJOR bumps.

---

## Version Stamping in Practice

When updating a block:

1. Open the YAML file.
2. Edit `canonical_text` (and any affected `adapted_variants`).
3. Determine the bump tier using the rules above and `boilerplate_diff.py`.
4. Increment `version` accordingly.
5. Update `updated_at` to the current UTC timestamp.
6. Update `provenance.manual_curation` to `true` if a human has reviewed.
7. If the bump is MAJOR, add the previous block ID to `contradicts_ids`.
8. Run `staleness_scanner.py` to verify no downstream conflicts.
9. Commit the change through normal OKB write-through workflow (see `SKILL.md`).

---

## Example Version History Table

The following illustrates the expected version history for Harborline's mission block:

| Version | Date | Bump Type | Change |
|---|---|---|---|
| 0.1.0 | 2022-03-01 | Initial | Extracted from rwjf-health-equity-2022 proposal. |
| 0.2.0 | 2023-05-15 | Minor | Rewrote opening sentence for clarity; added FY2023 participant count to intro sentence. Claims unchanged. |
| 0.3.0 | 2024-08-01 | Minor | Updated FY2023 → FY2024 participant count (900+). Minor because the strategic narrative was unchanged and the fiscal year tick is an expected annual update. |
| 1.0.0 | 2025-09-01 | Major | Strategic plan revised; mission reframed to emphasize systems advocacy alongside direct service. New claim: "serving 1,100 community members." Contradicts 0.3.0. |

---

## Common Mistakes

**Mistake 1: Updating numbers without bumping the version.**
A grant writer edits the `past_performance` block to reflect FY2025 outcomes and
forgets to bump the version. The OKB now has a block whose version (0.2.0) implies
it is the FY2024 update but whose content references FY2025 data. Proposals submitted
after the edit will have inconsistent audit trails. Rule: any edit to `canonical_text`
must result in a version bump and an `updated_at` timestamp change.

**Mistake 2: MAJOR-bumping a cosmetic change.**
A grant writer corrects a typo in the mission block and bumps from 0.3.0 to 1.0.0
because they were nervous about getting the tier wrong. This incorrectly signals to
the system that the block now contradicts previous submissions. Use `boilerplate_diff.py`
first; < 10% change is almost always a PATCH.

**Mistake 3: Deleting superseded blocks.**
Covered above under deprecation. Never delete; always archive.

**Mistake 4: Version-bumping an adapted_variant without bumping the parent block.**
If a length-adapted variant is changed substantively, the parent block must also
receive a version bump. Variants are part of the block; they inherit the block's
version.

---

## Version Discipline by Tag

Different tag types have different natural version cadences. The following guidance
helps calibrate how aggressively to apply versioning rules by block type.

**`past_performance` blocks.** These are the most version-sensitive blocks in the
library. Outcome numbers — participants served, benchmark comparisons, on-time
reporting stats — change every fiscal year. A `past_performance` block should be
reviewed and version-bumped every year after program data is finalized. Treat the
fiscal-year tick as a trigger for a MINOR bump (if only the year and numbers change)
or a MAJOR bump (if the program itself was redesigned). Any `past_performance` block
that has not been bumped in over 12 months is almost certainly stale and should be
flagged for review before use.

**`financial_health` blocks.** Audit opinions, current ratios, and budget figures
change annually. The version cadence should follow the organization's audit cycle.
After each completed audit, the development director should review the `financial_health`
block, update any changed figures, and bump the version. If the organization completes
a capital campaign or takes on significant new revenue, bump the version mid-cycle.

**`mission` blocks.** These change least frequently — typically only with a strategic
plan revision, a program portfolio change, or a rebranding. A mission block may go
2 to 3 years without a MAJOR bump. However, MINOR bumps are common when the
communications team refines terminology (e.g., transitioning from "low-income
families" to "families navigating economic hardship" as part of a language audit).
Every strategic-plan cycle should trigger a review of the mission block even if no
change is needed.

**`capacity` blocks.** Capacity statements should be reviewed after any significant
hiring change, particularly changes to the leadership team or credential mix. The
negotiated indirect cost rate should be verified annually; if the rate changes, bump
the version. SAM.gov registration expiry is a recurring compliance event and should
be tracked separately from the block version, but if the UEI or registration status
appears in the block, update it when the registration is renewed.

**`dei` blocks.** These change when the organization's demographic composition,
equity practices, or community partnership structures change. A new community advisory
board, a new data-sharing agreement with a community partner, or a formal commitment
to anti-racist organizational development practices all warrant a MINOR bump. Strategic
plan revisions that re-center equity as an organizational priority may warrant a MAJOR
bump if the framing changes significantly.

---

## Integration with OKB Write-Through

Every version bump is an OKB write. The flow:

1. Identify the need for a version bump (triggered by: staleness scanner flag, new
   program year data, communications review, or strategic plan cycle).
2. Run `boilerplate_diff.py` to classify the change (COSMETIC vs. SUBSTANTIVE).
3. Apply the appropriate bump tier.
4. Edit the YAML file: update `canonical_text`, `version`, `updated_at`, and
   `provenance.manual_curation`.
5. If MAJOR: update `contradicts_ids` and add the previous block ID.
6. Pass the updated YAML to the `organizational-knowledge-base` skill's write
   workflow for formal acceptance.
7. After acceptance, the `staleness_scanner.py` flag for the old version should clear.

Do not use an updated block in a live proposal until the OKB write is accepted.
Draft proposals that are in-flight when a MAJOR bump occurs should be reviewed to
confirm they are referencing the correct version before submission.

---

## Why Semver and Not Date Versioning

An alternative approach — naming blocks by date (e.g., `mission-2024-08.yaml`) —
is tempting because dates are intuitive. Semver is preferable for three reasons:

1. **Semantic clarity.** Semver communicates the nature of the change, not just
   when it happened. A reviewer who sees `0.3.0 → 1.0.0` knows immediately that
   something substantive changed; `2024-08 → 2025-02` tells them only that time
   passed.
2. **Contradiction detection.** The `contradicts_ids` field pairs naturally with
   semver because a MAJOR bump is the trigger to populate that field. Date versioning
   has no analogous tier structure.
3. **Standard tooling.** The `boilerplate_diff.py` COSMETIC / SUBSTANTIVE
   classification maps directly to PATCH / MINOR-or-MAJOR. This makes the human
   decision easier because the tool's output aligns with the versioning vocabulary.

Date-based file naming is still useful for archiving superseded versions (e.g.,
keeping `mission-v0.3.0-archived-2025-09.yaml` for audit trail). Use dates for
archive file names; use semver for the `version` field inside the YAML.
