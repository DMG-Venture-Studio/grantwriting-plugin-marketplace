---
name: peer-review-simulation
description: This skill should be used when the user says "peer review", "simulate a reviewer", "score this draft", or "adversarial review". Two-persona adversarial review against the funder's published rubric — produces a structured ReviewMemo with per-criterion scores, quoted passages, prioritized revisions, and a tone summary.
version: 0.1.0
---

# peer-review-simulation

## Overview

This skill simulates a competitive grant review panel by scoring a `SectionDraft` against the
funder's evaluation rubric. Input is a completed draft (or any section of it) paired with the
`RequirementsMap` produced by the `rfp-analysis` skill, which carries the `evaluation_criteria`
rubric as structured JSON. Output is a `ReviewMemo` — a machine-readable JSON document that
records per-criterion scores with verbatim quoted passages, a prioritized revision list, and a
persona-flavored tone summary.

The skill is adversarial by design. Running it once per persona — `skeptical_federal_po` first,
then `generous_foundation_reviewer` — surfaces the real gap between how a skeptical federal
program officer and a receptive community foundation reviewer would score the same text.
That gap is the revision target. Proposals that score well under the skeptical federal persona
tend to also score well under the generous one, but not the reverse.

The `ReviewMemo` schema is defined at `schemas/review_memo.schema.json`. Every field is required
(or nullable only where the spec permits), and `additionalProperties: false` enforces at every
nesting level. The schema is the contract between this skill and any downstream consumer.

## When to invoke

Invoke this skill when the user says any of the following, or any close paraphrase:

- "peer review this draft"
- "simulate a reviewer"
- "score this draft"
- "adversarial review"
- "what would a program officer say about this?"
- "would this pass federal review?"
- "score against the rubric"
- "pre-submission review"
- "reviewer persona"

The skill is also invoked automatically at the end of a `proposal-drafting` run when the
grant-drafting agent is operating in full-workflow mode — the agent calls peer review on each
completed section before assembling the final package.

## Persona enum

Three values are defined. Each anchors on different evidence standards and scores accordingly.

### `skeptical_federal_po`

Background: A federal program officer who has reviewed 150–300 applications in the current
funding cycle. Operates under a scoring matrix where every point must be justified to agency
leadership and an Office of Inspector General audit trail. Looks for: quantified need statements
with source citations, explicit methodology aligned to an evidence-based model (MENTOR NEEP,
SAMHSA evidence registry, What Works Clearinghouse, etc.), organizational track record with
measurable outcomes, and a sustainability plan anchored to identifiable revenue streams. Discounts:
general enthusiasm, vague "communities we serve" language, sustainability plans relying entirely
on future grants, and claims without data citations.

Scoring behavior: applies a 0.85 multiplier to the base keyword-coverage score. This models
the structural skepticism of federal review — the same objective evidence earns fewer points
because the reviewer holds a higher bar for specificity and sourcing.

### `generous_foundation_reviewer`

Background: A program officer at a community or family foundation, reviewing 30–80 applications
per cycle. Operates with mission-alignment as a primary filter; once alignment is established,
reads for organizational credibility and realistic planning rather than strict evidentiary
standards. Looks for: authentic community voice, alignment with the foundation's published
priority areas, evidence of organizational learning and adaptation, realistic budgets, and
partnerships that extend reach. Discounts: overly bureaucratic language that signals copy-paste
from federal templates, proposals that don't mention the community by name, and logic models
that read as compliance artifacts rather than genuine planning tools.

Scoring behavior: applies a 1.10 multiplier to the base score (capped at max). This models
the charitable interpretation a foundation reviewer extends to aligned organizations.

### `custom`

A neutral baseline persona applying no multiplier (factor 1.0). Use this when the funder has
provided a scoring rubric but no information about reviewer culture. The `custom` persona
produces the raw keyword-coverage score without persona adjustment, which is the most
deterministic and auditable output. In production Claude-powered runs, `custom` is also the
entry point for providing a persona description in the prompt instead of selecting a preset.

## Two-pass default

The recommended workflow is to run this skill twice on every draft — once with
`skeptical_federal_po` and once with `generous_foundation_reviewer` — and compare the two
`ReviewMemo` outputs side by side. The diff surfaces:

1. Criteria where both personas score low: structural gaps that must be addressed regardless
   of funder type.
2. Criteria where only the federal persona scores low: evidence-bar gaps that matter for federal
   applications but may be acceptable for foundation submissions.
3. Criteria where both personas score high: confirmed strengths to preserve through editing.

The `grant-drafting-agent` automates this two-pass run and presents the diff as a revision
priority matrix. When operating without the agent, run the `rubric_score.py` script manually
with each persona flag and compare the `overall_score` fields and `prioritized_revisions` arrays.

When the federal persona scores a criterion below 60% but the foundation persona scores above 80%, the underlying issue is usually rubric-language mismatch (the draft uses foundation-style framing for federal-style criteria), and the fix lives in funder-tone-adaptation rather than additional drafting.

The two-pass pattern is described in the domain playbook as "Pattern 3: The two-persona
adversarial review" (§3.2). The critical insight from that pattern: requiring each
persona to name specific quoted passages from the draft before assigning a score forces the
model to surface weak spots it would otherwise paper over with generic praise.

## Memo format

The `ReviewMemo` JSON structure:

- `persona` — enum value used for this run.
- `funder_ref` — OKB FunderProfile id.
- `rubric_ref` — path or URI of the rubric source; `null` if rubric was provided inline.
- `version` — semver of the scoring script that produced the memo.
- `created_at` — ISO 8601 timestamp.
- `draft_ref` — path or URI of the source draft.
- `per_criterion_scores[]` — one entry per rubric criterion. Each entry carries: `criterion`
  name, `score`, `max`, `quoted_passages` array (minimum 1 entry), and `assessment` rationale.
- `overall_score` — sum of all criterion scores.
- `overall_max` — sum of all criterion max values.
- `prioritized_revisions[]` — entries for criteria scoring below 60 % of max. Each entry
  carries `priority` (must_fix / should_fix / nice_to_fix), `criterion`, `revision` text, and
  optional `expected_score_lift`.
- `tone_summary` — 2–3 sentence persona-flavored overall impression.

The full JSON Schema with `additionalProperties: false` at every level is at
`schemas/review_memo.schema.json` (relative to plugin root).

## Quoted passage discipline

Every `per_criterion_scores[]` entry must include at least one verbatim passage from the draft
in its `quoted_passages` array. This is a hard schema constraint (`minItems: 1`). The discipline
serves two purposes:

First, it grounds the score in observable text rather than impression. A score without a
quoted passage is an opinion; a score with a quoted passage is auditable evidence. When the
grant writer disputes a low score, the passage is the shared referent for the conversation.

Second, it forces the reviewer to read carefully. In the heuristic v0.1 scorer, passages are
extracted by keyword match. In Claude-powered production runs, the model must identify and
quote the specific text that supports or contradicts each criterion — which means it must
actually locate that text, not infer its presence from general draft length or structure.

When no verbatim passage can be found for a criterion, the scorer emits a bracketed
`[No verbatim passage found for criterion '...']` marker. This is a deliberate signal, not a
silent null: it tells the grant writer that the criterion is unaddressed in the draft, which
is exactly the gap that needs to close before submission.

Quoted passages must be byte-exact substrings of the draft — paraphrased quotes are an automatic FAIL because the reviewer is supposed to be reading what the funder reviewer would read.

## Hand-off

After the `ReviewMemo` is produced, two downstream paths are available:

**Path A — must_fix items present.** Hand off to `proposal-drafting` with the
`prioritized_revisions[]` array as the revision brief. The drafting skill reads the array,
identifies the specific criteria and missed evidence, and generates targeted revisions for
each `must_fix` entry. The revision cycle repeats until no `must_fix` items remain.

**Path B — no must_fix items.** Hand off to `consistency-check`. The consistency checker
reads the `ReviewMemo` alongside all other in-flight proposals and flags any numeric claims
or organizational statements in this draft that conflict with claims in other concurrent
applications. Claims that survive consistency checking are added to the claims register.

The `proposal-reviewer-agent` orchestrates this hand-off logic automatically. When running
without the agent, the grant writer makes the routing decision manually based on the
`prioritized_revisions[]` content.

## Bundled resources

- `references/reviewer-personas.md` — detailed background, scoring anchors, and discount
  patterns for each persona.
- `references/scoring-calibration.md` — how to interpret 1-5 vs. 1-100 scales, inter-rater
  consistency notes, what 60 % of max means structurally, and how to translate rubric
  percentages to letter grades for reviewer panels that use them.
- `examples/federal-review-memo.md` — worked review memo for the Harborline needs statement
  under the `skeptical_federal_po` persona, with full criterion-by-criterion scoring,
  quoted passages, and prioritized revisions.
- `examples/foundation-review-memo.md` — same draft, `generous_foundation_reviewer` persona,
  showing the persona difference concretely.
- `scripts/rubric_score.py` — deterministic v0.1 heuristic scorer. CLI reference above.

## HITL gate

None required for this skill. The `ReviewMemo` is informational: it informs revision
decisions but does not gate submission or commit to any funder-facing claim. Per handoff §5.7,
no approval gate is required before the memo is consumed by downstream skills.

The grant writer retains full discretion over which `prioritized_revisions` to implement.
The reviewer simulation is a decision-support tool, not an authoritative pass/fail verdict.
When the `proposal-reviewer-agent` is active, it surfaces the memo as a review card and
routes to revision automatically — but always with an Accept/Override affordance so the grant
writer can skip a revision recommendation with a documented reason.

If both personas converge on the same prioritized revisions and the must_fix list is non-empty, hand back to proposal-drafting before any tone adaptation; foundation-tone shifts cannot rescue federal-grade gaps.
