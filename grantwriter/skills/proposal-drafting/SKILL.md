---
name: proposal-drafting
description: This skill should be used when the user says "draft the needs statement", "write the program description", "draft the sustainability section", "generate section-by-section draft", or "draft this proposal". Produces section-level drafts grounded in OKB facts and aligned to the funder rubric, with mandatory rubric self-score, claims-needing-verification queue, deficit-framing detection, and reading-level check.
version: 0.1.0
---

# proposal-drafting

## Overview

This skill produces `SectionDraft` resources — section-level grant proposal narrative
grounded in Organizational Knowledge Base (OKB) facts and calibrated to the funder's
rubric and word limits. Every draft produced by this skill carries a self-score, a
claims-needing-verification queue, deficit-framing flags, and a reading-level assessment
before it reaches the HITL gate.

**Produces:** `SectionDraft` (see `schemas/section_draft.schema.json`).

**Consumed by:** `funder-tone-adaptation` (voice and register alignment, run after HITL
accept) and `peer-review-simulation` (adversarial review, run on completed section set).

**Depends on:**
- `organizational-knowledge-base` — for OKB facts, program data, and funder profiles.
- `rfp-analysis` — for the RequirementsMap (word limits, rubric, evaluation criteria).
- `pii-deidentification` — mandatory gate before any beneficiary data enters drafting.

## When to Invoke

Invoke this skill when the user says any of the following:
- "draft the needs statement"
- "write the program description"
- "draft the sustainability section"
- "draft the evaluation plan"
- "draft the org capacity section"
- "draft the DEI statement"
- "write the past performance section"
- "draft the logic model narrative"
- "generate section-by-section draft"
- "draft this proposal"
- "write a first draft of [section name]"

## Pre-conditions

Before beginning a draft, confirm all three conditions are met:

1. **RequirementsMap accepted.** The `rfp-analysis` skill has produced a RequirementsMap
   and the user has accepted the eligibility verdict. The RequirementsMap supplies the
   word limit (`target_word_limit`), evaluation criteria (rubric), and section requirements
   for the SectionDraft.

2. **Funder policy session started.** The `funder-policy-compliance` skill has been
   consulted and the applicable disclosure posture is known. For NIH applications, this
   skill will refuse to draft substantive narrative (NOT-OD-25-132 compliance).

3. **OKB present and validated.** The `organizational-knowledge-base` skill has confirmed
   the OKB is present, schema-valid, and contains the relevant organization, program, and
   funder profile records that this draft will reference.

4. **Optional: OutreachWritingBrief.** When the funder was surfaced through
   `funder-brief-intake`, a brief at `<okb-root>/funders/<ein>-outreach-brief.json` is
   available. Read its `writing_slots`: `why_us_why_now` seeds the opener,
   `continuity_hook` (when non-null) adds the prior-grant continuity line,
   `alignment_phrases` are the foundation's verbatim priority terms to mirror in
   narrative, and `required_sections` defines the drafting scope (do not draft
   sections outside this list). `pre_submission_checklist` is handled by
   `compliance-reporting`, not by this skill.

If any pre-condition is unmet, prompt the user to run the prerequisite skill before
proceeding.

## Two Prompt Patterns

### Pattern 1: Grounded Requirements Map

Use this pattern when a RequirementsMap from `rfp-analysis` is available. It produces the
most rubric-aligned drafts because every structural decision is anchored to documented
funder requirements. The trade-off is that heavy anchoring to the RequirementsMap can
produce prose that is accurate but dry — prioritize accuracy over vividness when funder
scoring criteria are explicit and weighted.

Structure the drafting context as follows:

- Set the role as a grant writing specialist familiar with the funder type (federal or
  foundation).
- Attach the full RequirementsMap for the relevant section: word limit, evaluation
  criterion weights, compliance requirements, and page citations.
- Attach the relevant OKB records: the organization profile, the specific program record,
  the funder profile with voice brief if one exists, and any prior proposals in provenance.
- Set the voice brief tone instruction: "Avoid deficit framing. Present strengths alongside
  structural barriers. Match funder vocabulary from the RequirementsMap and voice brief."
- Specify the section type enum value, the target word limit, and the rubric.
- Request the draft, then immediately request self-score against each rubric criterion on
  a point scale matching the rubric's maximum values.

After the draft is complete, run `scripts/self_score.py --rubric <rubric.json> --draft
<draft.md> --out <score.json>` to produce the deterministic keyword-coverage score and
deficit-framing flags. Run `scripts/claim_extractor.py --draft <draft.md> --out
<claims.json>` to populate the claims queue. Run `scripts/reading_level_check.py
--draft <draft.md> --target-grade <N> --json` to populate the reading_level object.

### Pattern 2: Persona-Plus-Rubric

Use this pattern when a full RequirementsMap is not available (e.g., rolling foundation
grants, pre-RFP drafting, or boilerplate development).

Structure the drafting context as follows:

- Set the role as a grant writer with deep knowledge of the specific funder type.
- Provide 2–3 excerpts from the funder's published priorities, past award announcements,
  or program officer communications to establish voice.
- State the voice brief explicitly in the prompt: vocabulary, register, ethical line,
  evidence style.
- Provide the OKB records for the program being described.
- State the section type, approximate word target, and any available rubric criteria.
- Request the draft, followed by a self-score against each rubric criterion.

Run the same three post-processing scripts as in Pattern 1. The trade-off with this
pattern is that persona-driven drafts are more vivid and persuasive but are more prone
to drifting from OKB facts — flag any sentence whose claim is not traceable to a specific
OKB entity id before presenting the draft at the HITL gate.

## Anti-Deficit Framing Rules

The substitution table is at `references/deficit-framing-avoidance.md`. The
`scripts/self_score.py` script parses this table and detects phrases automatically.

Detected deficit-framing phrases are emitted as `deficit_framing_flags[]` in the
SectionDraft and in the `--out` JSON from `self_score.py`. Treat every flag as a
MUST-FIX before the HITL accept step — do not advance a draft with open deficit-framing
flags to `funder-tone-adaptation` without explicit user override.

The one exception: regulatory terms defined in the authorizing legislation (e.g., "at-risk"
in HUD CFR 578.3, "underserved populations" in HRSA grant guidance) may be used in
eligibility sections where required by the funder's application format. When using a
regulatory term, add a note in the draft: `[REGULATORY TERM: cite the specific regulation]`
so the reviewer understands the context.

**Regulatory-necessity exception.** Some deficit phrases appear verbatim in funder
language — for example, "at-risk youth" is used in HUD CoC NOFOs and federal
continuum-of-care reporting requirements, and "underserved populations" appears throughout
HRSA grant guidance. When the deficit phrase is the funder's own term drawn from the NOFO,
authorizing legislation, or CFR definition section, document the citation explicitly and
use the funder's term once in the eligibility or definitions section with a footnote or
bracketed note (e.g., `[REGULATORY TERM: HUD CFR 578.3]`) pointing to context language
elsewhere in the proposal that reframes the population using asset-based framing. Do not
substitute a paraphrase in a section where the funder's scoring rubric expects the exact
regulatory term — doing so can create an eligibility mismatch that reviewers flag.

See `references/deficit-framing-avoidance.md` for the full substitution table, parsing
contract, and guidance on when regulatory exceptions apply.

## Self-Score Format

After every draft, populate the `rubric_self_score[]` array. Each entry has five required
fields. Example:

```json
{
  "criterion": "Need",
  "score": 20,
  "max": 25,
  "rationale": "Strong root-cause analysis and local data. Missing a direct citation for the 63% statistic.",
  "quoted_evidence": "63 percent of middle school students report no consistent adult mentor outside their immediate family"
}
```

The `scripts/self_score.py` heuristic produces a keyword-coverage score as a mechanical
sanity check. For editorial self-scoring, Claude reads the rubric and evaluates each
criterion substantively, using the quoted evidence to anchor the score rationale.

The full SectionDraft schema is at `schemas/section_draft.schema.json`. The schema
requires `additionalProperties: false` at the root and all nested objects — all required
fields must be populated before the draft is passed to the HITL gate.

## Claim Verification Queue

Run `scripts/claim_extractor.py --draft <draft.md> --out <claims.json>` after every draft.
The output populates `claims_needing_verification[]` in the SectionDraft.

Priority semantics:

- `must_verify` — blocks the HITL accept step. Every `must_verify` claim must be resolved
  (verified and OKB-annotated with `[OKB-CITED: entity-id]`, or removed from the draft)
  before the user can accept the section.
- `should_verify` — warns at the HITL accept step. The user sees the list and must
  consciously dismiss it. Claims with `[OKB-CITED: ...]` annotations are `should_verify`
  by default — still confirm the cited entity is current.
- `nice_to_verify` — informs. Listed for completeness; does not block accept.

## Reading Level Discipline

Run `scripts/reading_level_check.py --draft <draft.md> --target-grade <N> --json` after
every draft to populate the `reading_level` object.

Default targets:
- Federal funders: FK grade level <= 14 (Plain Writing Act compliance proxy).
- Foundation funders: FK grade level <= 16.

The `--target-grade` flag overrides the default. Exit code 1 = over target; exit code 0 =
meets target. An over-target reading level is a SHOULD-FIX before HITL accept for federal
drafts (it affects both Plain Writing Act compliance and program officer readability).

For federal applications, active voice and shorter sentences are the primary levers for
FK grade reduction. Passive voice and polysyllabic nominalization ("the implementation of
evidence-based programmatic interventions") are the primary causes of over-target scores.
Long sentences with multiple clauses joined by "and", "but", or semicolons inflate the
FK grade quickly — break them into two shorter sentences before running the score check
rather than rewriting them after the fact, which often introduces new errors.

## Hand-off

**To `funder-tone-adaptation`:** Only after the user has accepted the section draft at the
HITL gate. Pass the accepted SectionDraft (body_markdown + rubric_self_score + provenance)
and the funder's voice brief. The tone adaptation skill will return an AdaptedDraft with
a diff and tone_shifts[].

**To `peer-review-simulation`:** After all required sections are drafted and HITL-accepted,
the full set of SectionDrafts is passed to peer-review-simulation for adversarial review
under two reviewer personas (skeptical federal program officer; generous foundation reviewer).

## Bundled Resources

References (load on demand):
- `references/section-types.md` — purpose, word count, structural template, and common
  mistakes for all eight section type enum values.
- `references/voice-briefs.md` — voice brief schema (eight fields), extraction method,
  and three worked examples (federal, large foundation, corporate funder).
- `references/deficit-framing-avoidance.md` — substitution table parsed by self_score.py,
  structural reframing techniques, regulatory exception guidance.
- `references/prior-winning-drafts-library.md` — federal vs. foundation pattern notes,
  structural logic differences, evidence integration patterns.

Examples (load as reference when applicable):
- `examples/needs-statement-v1.md` — initial draft with deficit-framing and unverified claims.
- `examples/needs-statement-v2-after-self-score.md` — same draft after self-score revision.
- `examples/program-description-federal.md` — federal-style program description (~800 words).
- `examples/program-description-foundation.md` — foundation-style program description (~800 words).

Scripts (run as post-processors after each draft):
- `scripts/self_score.py` — keyword-coverage rubric score + deficit-framing detection.
- `scripts/reading_level_check.py` — Flesch-Kincaid grade level check.
- `scripts/claim_extractor.py` — numeric, temporal, factual, and attribution claim extraction.

## HITL Gate

Every SectionDraft is presented to the user with explicit Accept / Revise options before
it advances to `funder-tone-adaptation`.

The HITL gate cannot be bypassed if any of the following conditions remain open:

1. **Open `must_verify` claims.** Numeric or factual claims without OKB grounding block
   accept until verified or removed.
2. **Open `deficit_framing_flags[]`.** Deficit-framing phrases detected by `self_score.py`
   block accept unless the user explicitly overrides, citing regulatory necessity.
3. **Missing required schema fields.** The SectionDraft must pass schema validation
   (`schemas/section_draft.schema.json`) before being presented for accept.

Override workflow: if the user explicitly overrides a deficit-framing flag — for example,
citing regulatory necessity for a HUD CoC term — the override note is recorded as a new
entry in `claims_needing_verification[]` with `claim_type: "factual"` and
`priority: "should_verify"`, so that the `funder-tone-adaptation` skill in the next stage
knows the term is intentional and does not re-flag or paraphrase it during voice alignment.

Revision workflow: the user selects Revise, provides specific guidance, and the draft
returns to the top of this skill's instruction loop. After revision, re-run all three
post-processing scripts before re-presenting the HITL gate.

No section advances to `funder-tone-adaptation` without explicit user Accept. This
constraint is architectural, not advisory.
