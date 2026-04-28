# Adaptation Patterns

Retrieving a boilerplate block is not the same as using it. A canonical 400-word
capacity statement cannot be pasted into a 120-word foundation letter-of-inquiry
field. A past-performance block written for a federal program officer who values
statistical precision needs a different register than the same content written for
a community foundation program officer who values narrative specificity.

This document provides repeatable patterns for adapting boilerplate blocks to word
limits and funder registers without losing the fundable claims.

---

## Core Principle: Keep the Claims, Change the Frame

When adapting a block, the claims — the organization's numeric outcomes, credentials,
audit status, years of operation, geographic reach — are the non-negotiables. They
are what make the paragraph fundable. Everything else — historical context, transitional
phrases, supporting detail, rhetorical framing — is compressible.

The adaptation rule: **compress prose, not data**. If you must cut 50 words from a
capacity statement, cut the explanatory background ("We established our Finance and
Audit Committee in 2017 in response to board governance feedback") before cutting
the credential claim ("5 directors with master's-level credentials").

The `boilerplate_retriever.py` compression heuristic implements this at the sentence
level: it retains the first and last sentences (which typically carry the anchor
claim and the closing assertion) and fills the middle with budget-fitting sentences.
The `[ADAPTED]` marker signals to the human reviewer that the text has been truncated
and requires review.

---

## Pattern 1: Compress for Word Limit

**Situation.** A foundation's capacity section asks for "no more than 100 words"
but the canonical capacity block is 140 words.

**Goal.** Retain all numeric claims and credentials; cut filler and context.

**Steps.**

1. Identify all numeric claims in the block: staff count, credential level, audit
   opinion year, indirect cost rate, SAM.gov UEI, FY participant count.
2. List each claim on a line. These are your mandatory survivors.
3. Identify transitional and contextual phrases that carry zero factual weight:
   - "Our finance infrastructure includes..."
   - "We are proud to note that..."
   - "As part of our commitment to transparency..."
4. Reconstruct the paragraph by leading with the strongest claim (usually the one
   that directly maps to the funder's stated capacity criterion), stacking the
   remaining claims in descending order of funder relevance, and closing with a
   single sentence that ties capacity to the proposed project.

**Example — 140 words → 90 words.**

Original (140 words): "Harborline Community Services has a demonstrated track record
of managing multi-year, multi-funder grants with strong fiscal controls and program
outcomes. Our finance infrastructure includes a full-time Director of Finance and
Operations, a 7-member board Finance and Audit Committee, and annual independent
audits conducted by a certified public accounting firm. Our FY2023 audit received
an unmodified opinion with no material weaknesses or significant deficiencies.
Harborline maintains active SAM.gov registration (UEI: HCS7XK2NQ4PL), a negotiated
indirect cost rate of 12%, and compliance with 2 CFR 200 for all federally funded
programs. Our program staff includes 5 directors with master's-level credentials in
social work, public health, and counseling, supported by 13 front-line staff and a
robust volunteer program that contributed over 4,200 hours in FY2024."

Adapted (88 words): "Harborline has managed multi-year, multi-funder grants with
strong fiscal controls. Our FY2023 independent audit received an unmodified opinion
with no material weaknesses. We maintain active SAM.gov registration (UEI:
HCS7XK2NQ4PL), a 12% negotiated indirect cost rate, and full 2 CFR 200 compliance.
Five program directors hold master's-level credentials in social work, public health,
and counseling; 13 front-line staff deliver services daily; and our volunteer corps
contributed 4,200 hours in FY2024."

What was cut: two transitional opener sentences ("has a demonstrated track record
of...," "Our finance infrastructure includes..."), the board committee description.
What was kept: every number and every credential.

---

## Pattern 2: Stat-Forward vs. Story-Forward Register Shift

**Situation.** The canonical past-performance block leads with narrative context
before delivering numbers ("In a community where housing instability is endemic...").
A federal program officer reading 200 applications per cycle wants the numbers
first. A community foundation officer wants the narrative first.

**Goal.** Adapt the same block to two different funder registers by reordering,
not rewriting.

**Choosing the register.**

Use **stat-forward** when:
- The funder is a federal agency (HRSA, SAMHSA, NIH, HUD, DOE).
- The RFP explicitly lists "past performance" as a scored criterion.
- The evaluation criteria include point weights for outcomes or track record.
- The funder publishes grant awards with outcome metrics prominently displayed.

Use **story-forward** when:
- The funder is a private or community foundation.
- The RFP uses language like "tell us about your impact" or "describe your
  community's experience."
- The funder's annual report features beneficiary narratives rather than data tables.
- The LOI asks for a project narrative of 500 words or fewer (foundations value
  succinctness from narrative, not from statistical density).

**Stat-forward template (federal).**
Lead sentence: state the key metric against target immediately.
Second sentence: provide the denominator and timeframe.
Third sentence: explain what the number means in program terms.
Closing sentence: tie to a benchmark, if available.

Example: "Harborline's FY2024 Youth Mentoring Initiative served 134 youth, exceeding
its 120-participant target by 12%. All participants completed the full 12-month
program cycle. Pre/post CASEL assessments showed a 28-point average gain in
social-emotional composite scores. This outcome exceeded the national MENTOR
benchmark by 6 percentage points."

**Story-forward template (community foundation).**
Lead sentence: anchor the number to a person or household, not a percentage.
Second sentence: explain what the program did for them.
Third sentence: give the aggregate number and how it compared to plan.
Closing sentence: connect the outcome to the funder's stated priority.

Example: "For each of the 134 young people who completed Harborline's mentoring
program last year, 40 hours of structured relationship-building with a trained adult
mentor produced measurable gains in academic engagement and self-regulation skills.
Program-wide, participants exceeded our 120-youth target and showed a 28-point
average gain on social-emotional assessments. This reflects Harborline's sustained
commitment to the kind of deep, relationship-centered youth development that [FUNDER
NAME] has prioritized since [YEAR]."

---

## Pattern 3: Preserving DEI Claims Through Compression

**Situation.** A foundation's DEI section has a 75-word limit but the canonical DEI
block is 133 words.

**Challenge.** DEI blocks contain multiple demographic statistics that are all
fundable — cutting the wrong one signals to an equity-focused funder that the
organization does not take their stated priority seriously.

**Rule.** For DEI blocks, cut context before data. Retain every demographic
percentage and every structural analysis claim.

**What to cut in DEI compression.**
- Process descriptions: "We invest in equitable hiring practices and ongoing staff
  training in anti-racist and trauma-informed approaches" → can be cut if over budget.
- Co-creation language: "community advisory processes that ensure program design
  is co-created with the people we serve" → compress to "program design co-created
  with community members" or cut entirely.
- Transitional connectives: "Our board, leadership team, and front-line staff
  include..." → "Board and staff include..."

**What to retain in DEI compression.**
- All demographic percentages (65% youth of color, majority-Latino, 70% below 50% AMI).
- Lived-experience claim (staff/board lived experience).
- Structural analysis framing ("structural inequities that drive the disparities
  our programs work to reduce") — this is the single most valuable sentence to a
  foundation that uses equity language.

**Example — 133 words → 72 words.**

Adapted: "Harborline is committed to addressing structural inequities through
reflective hiring and community-centered design. Sixty-five percent of our mentoring
youth identify as youth of color; our food pantry serves a majority-Latino community;
and over 70% of housing navigation households earn below 50% AMI. Board, leadership,
and front-line staff include people with lived experience of food insecurity,
housing instability, and child welfare involvement."

---

## Pattern 4: Updating Stale Numeric Claims

**Situation.** The `staleness_scanner.py` flags a past-performance block because
it was last updated in FY2023 and a new program year has closed.

**Process.**
1. Pull the latest outcomes data from the OKB (`outcomes/*.yaml`).
2. Identify which numbers in the canonical text are now outdated.
3. Make in-place substitutions: "FY2023" → "FY2024," "134 youth" → "[NEW COUNT]."
4. Do not alter the sentence structure or framing — only the numbers and fiscal
   year references.
5. Bump the version per the versioning strategy (usually MINOR if the sentence
   structure is unchanged; MAJOR if the program itself changed).
6. Update `updated_at`, set `provenance.manual_curation: true`.
7. Run `staleness_scanner.py` to confirm the flag clears.

**Do not.** Do not substitute numbers from memory or from an unverified dashboard.
Always pull from the canonical OKB `OutcomesData` record. The OKB's `outcomes/`
directory is the single source of truth. If the OKB has not been updated with
FY2025 outcomes yet, do not update the block — flag it as stale and wait for
the OKB to be updated first.

---

## Pattern 5: Funder-Specific Variant Creation

**Situation.** A specific funder uses terminology, priorities, or framing that
diverges significantly from the canonical block's language. The canonical mission
block says "food security and housing navigation"; the funder's program guidelines
say "basic needs stabilization and housing justice."

**Process.**
1. Create a new entry in the block's `adapted_variants` array.
2. Set `funder_ref` to the funder's ID in the OKB FunderProfile.
3. Write the variant text using the funder's preferred terminology.
4. Set `length` to the appropriate tier (short/medium/long) based on the
   funder's word limit.
5. Do not alter the canonical block's text — variants are additive.
6. Note: `boilerplate_retriever.py` will prefer a funder-specific variant
   when `--funder-ref` is passed and the variant fits within `--max-words`.

**Caution.** Funder-specific variants should adapt vocabulary, not substance.
The adaptation is "reframing," not "misrepresenting." A program that delivers
food pantry services is not a "food security ecosystem co-creation initiative"
regardless of the funder's language preferences. Apply the ethical-lines guidance
in `skills/funder-tone-adaptation/references/ethical-lines.md`.

---

## Adaptation Checklist

Before delivering any adapted block for use in a proposal:

- [ ] All numeric claims from the canonical text are present or explicitly removed
  with a note.
- [ ] No new claims were added that do not appear in the canonical text or the OKB.
- [ ] The adaptation does not introduce deficit framing (see
  `skills/proposal-drafting/references/deficit-framing-avoidance.md`).
- [ ] Word count is within the stated limit.
- [ ] The `[ADAPTED]` marker (if added by `boilerplate_retriever.py`) has been
  reviewed and either accepted or removed by a human.
- [ ] If a funder-specific variant was created, `funder_ref` is set and the variant
  is stored in `adapted_variants` for future reuse.
