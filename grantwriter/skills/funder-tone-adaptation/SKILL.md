---
name: funder-tone-adaptation
description: This skill should be used when the user says "adapt tone to funder", "match the funder's voice", "rewrite for Ford Foundation style", "tune this draft for HRSA", or "build a voice brief for". Extracts linguistic and thematic patterns from a funder's corpus, rewrites a draft into that register, and produces a diff log with preserve-claims discipline.
version: 0.1.0
---

# funder-tone-adaptation

## Overview

This skill takes a `SectionDraft` produced by `proposal-drafting` and rewrites
it into the linguistic register and thematic vocabulary of a target funder,
producing two outputs:

- `VoiceBrief` — a structured document (`schemas/voice_brief.schema.json`) that
  captures the funder's vocabulary preferences, thematic priorities, evidence
  style, register, sentence-length norms, and ethical boundaries. Store the
  VoiceBrief in the OKB funder profile directory for reuse across cycles.
- `AdaptedDraft` — the rewritten section draft, grounded in the VoiceBrief,
  accompanied by a Markdown diff log produced by `scripts/tone_shift_diff.py`.

The `AdaptedDraft` feeds downstream into `peer-review-simulation`, which reads
it to assess how the adapted language scores against the funder's rubric.
If the diff log shows dropped claims, return to `proposal-drafting` to regenerate
the affected section before the adapted draft advances.

---

## When to Invoke

Invoke this skill when:
- The user asks to "adapt tone to funder" or "match the funder's voice."
- The user names a specific funder and asks to "rewrite for [Funder Name] style."
- The user asks to "build a voice brief for [Funder Name]."
- A `SectionDraft` has been accepted in `proposal-drafting` and the next step is
  funder-specific calibration.
- A VoiceBrief for the target funder is absent from the OKB, indicating one must
  be built from corpus before adaptation can begin.

Do not invoke this skill before a `SectionDraft` exists. Do not invoke it on
a section that has not cleared the `proposal-drafting` Accept gate — adapting
an unreviewed draft compounds errors rather than correcting them.

---

## Voice Brief Shape

The VoiceBrief is the skill's primary intermediate artifact. Its schema is
defined in `schemas/voice_brief.schema.json`. Every field is required. The
eight most important fields to understand:

**`funder_id`**: Must match the `id` field of the FunderProfile in the OKB.
Retrieve the FunderProfile with `okb_retrieve.py funder_profile --id <id>` before
building a VoiceBrief.

**`vocabulary`**: Object with `preferred` (terms to use) and `avoided` (terms to
omit) arrays. Each list should have 8–15 entries. Derive these from corpus analysis
via `scripts/funder_corpus_indexer.py`. See `references/tone-pattern-analysis.md`
for extraction methodology.

**`thematic_priorities`**: Ordered array of the funder's thematic concerns as
expressed in their published materials. Order by relevance to the specific
grant opportunity, not general funder importance.

**`register`**: One of `formal`, `informal`, `scholarly`, or `plain`. Foundation
program officers typically warrant `formal`; federal agencies `formal`; community
foundations may warrant `plain`. Inform this with the `sentence_length_stats`
output from the corpus indexer.

**`sentence_length_target`**: Object with `min_words`, `max_words`, and `mean_words`.
Read these from the `p25`, `p75`, and `mean` fields of `sentence_length_stats` in
the corpus index output.

**`evidence_style`**: One of `stat_forward`, `story_forward`, or `mixed`. Federal
funders are almost always `stat_forward`. Foundation funders vary widely — see
`references/tone-pattern-analysis.md` section 6 for detection methodology.

**`ethical_line`**: Free-text field documenting the specific misrepresentation
risks for this funder/organization combination. Must name at least one concrete
risk, not generic language. See `references/ethical-lines.md` for examples.

**`intensity`**: One of `low`, `medium`, or `high`. Governs the depth of
rewriting. Set based on the gap between the organization's register and the
funder's register — see the Intensity Enum section below.

### Optional input: outreach-derived tone seed

When the funder was surfaced through `funder-brief-intake`, a writing brief exists
at `<okb-root>/funders/<ein>-outreach-brief.json` carrying a `tone_seed` sub-object.
Treat `tone_seed.corpus_sources[]` as one additional corpus entry to feed into
`funder_corpus_indexer.py` alongside other sources (annual reports, prior winning
proposals). Treat `tone_seed.vocabulary_preferred[]` as a vocabulary seed: candidate
phrases that should be checked against the broader corpus before being promoted into
`vocabulary.preferred`. The seed is not authoritative — it is one input among many,
useful when no other corpus has been indexed yet, ignorable when richer corpus
material is available.

---

## Intensity Enum

### low

Light vocabulary alignment. Replace `vocabulary.avoided` terms with their
`vocabulary.preferred` equivalents. Do not restructure sentences or paragraphs.
Do not alter evidence sequencing or argumentative structure.

Use `low` when:
- Harborline's register already closely matches the funder's (e.g., a health
  equity foundation and Harborline's existing health-framing language).
- The grant opportunity is a renewal or continuation where the original proposal
  language was already accepted.
- Federal funders (HRSA, SAMHSA, NIH, NSF) — register shift risks introducing
  language that federal reviewers mark as jargon or non-compliance.

At `low` intensity, the adapted draft differs from the source primarily in
individual word and phrase substitutions. The diff will show many small changes
and no paragraph-level restructuring.

### medium

Vocabulary alignment plus thematic emphasis. Apply all `low` changes. Additionally,
restructure opening sentences of paragraphs to lead with the funder's thematic
priorities rather than Harborline's internal framing. Adjust evidence sequencing
within paragraphs to match the funder's `evidence_style`.

Use `medium` when:
- Harborline's programs align substantively with the funder's priorities but
  the framing does not foreground those priorities.
- The funder has a recognizable conceptual framework (Ford's structural inequality
  lens, RWJF's health equity framework) that should shape how program activities
  are described.
- The organization has used the same draft for multiple funders and needs
  targeted reorientation for one specific opportunity.

Medium is the default intensity for most foundation applications. The adapted
draft differs from the source in vocabulary, paragraph leads, and evidence
sequence — but the program description, logic model claims, and numeric outcomes
are unchanged.

### high

Full register shift. Apply all `medium` changes. Additionally, adjust sentence
length toward the `sentence_length_target` mean, shift passive/active voice
balance to match the corpus register, and restructure sections to foreground
thematic priorities throughout.

Use `high` only when:
- The source draft is in a radically different register from the funder's
  corpus (e.g., a plain-language internal document being adapted for a scholarly
  foundation).
- The funder has explicitly stated that applications must follow their vocabulary
  framework (some foundations provide required terminology glossaries).
- The section being adapted is secondary (e.g., an organizational history that
  can be restructured freely without affecting core claims).

High intensity carries the greatest ethical risk and the greatest probability of
claim drift. Always run `tone_shift_diff.py --strict-claims` after high-intensity
adaptation. If the diff shows structural changes to the logic model or evaluation
plan sections, reduce intensity and regenerate.

---

## The Ethical Line

The distinction between acceptable vocabulary adoption and unacceptable values
misrepresentation is the central ethical constraint of this skill. Playbook
§2.5 identifies the risk explicitly: "there is an ethical line between adopting
a funder's vocabulary and implying values the organization doesn't hold."

Vocabulary adoption is acceptable: replacing "at-risk youth" with "youth
navigating structural barriers" is a vocabulary substitution that describes the
same population in a more accurate (and more funder-resonant) way. No program
component has been invented; no commitment has been implied.

Values misrepresentation is not acceptable: describing Harborline's case-management
housing program as "movement infrastructure" to align with a funder that supports
community organizing is a misrepresentation. The adapted language implies program
components, outcomes, and a theory of change that do not exist.

The `ethical_line` field in the VoiceBrief is the operational control. Populate
it with specific statements of what would cross the line for this
funder/organization combination. Before accepting an adapted draft, verify that
no adapted language violates the `ethical_line` constraint.

See `references/ethical-lines.md` for detailed examples, the evidence-base
inflation problem, and the edge case of genuine values misalignment between
funder and organization.

---

## Diff Format

The diff artifact produced by `scripts/tone_shift_diff.py` is a Markdown document
with three sections:

1. **Dropped Claims** (present only if claims were dropped): A bulleted list of
   `WARNING: claim dropped: <claim>` annotations.
2. **Line-by-Line Changes**: A fenced code block containing the unified diff
   output from `difflib.unified_diff`, with `BEFORE` and `AFTER` as file labels.
3. **Claim Preservation Report** (present only if claims were dropped): A summary
   table of dropped claims with warnings and, in strict mode, a notice that the
   build fails.

Run the diff in strict mode for all final proposal packages:
```
uv run python skills/funder-tone-adaptation/scripts/tone_shift_diff.py \
  --before source_draft.md --after adapted_draft.md --out diff.md --strict-claims
```

Exit code 0 means the adapted draft may advance. Exit code 1 means claims were
dropped and the draft must not replace the source until the claims are restored.

---

## Preserve-Claims Discipline

Every numeric and factual claim in the source draft (BEFORE) must survive
verbatim in the adapted draft (AFTER). This is a zero-tolerance rule.

Claims include: participant counts, outcome rates, dollar amounts, staff counts,
date and duration assertions, named evidence sources, named program models,
named credentials, and geographic assertions.

Use the `[CLAIM: ...]` annotation convention to mark claims explicitly in source
drafts before tone adaptation begins. Example:

```markdown
We served [CLAIM: 1,200 families] navigating housing insecurity in 2024.
```

The `tone_shift_diff.py` script extracts these annotations and checks that
the quoted claim text appears in the adapted draft. This is more reliable than
free-text matching for claims that may appear in different syntactic positions
after adaptation.

If the `peer-review-simulation` skill identifies a weak claim after adaptation,
return to `proposal-drafting` to revise the source draft, then re-run tone
adaptation from the revised source. Do not attempt to strengthen claims by
editing the adapted draft in place — this bypasses the preserve-claims check
and may introduce inconsistencies.

---

## Hand-off

**To peer-review-simulation**: Pass the `AdaptedDraft` and the `VoiceBrief`
as context. The peer review skill will evaluate the adapted draft against the
funder's rubric. A well-adapted draft should score higher on vocabulary and
thematic alignment criteria than the unadapted source.

**Back to proposal-drafting**: Return if the diff log exits with code 1 (claims
dropped). Include the list of dropped claims and the diff output as context
for regeneration. Instruct `proposal-drafting` to anchor the dropped claims
with `[CLAIM: ...]` annotations before returning the new source draft for
another adaptation pass.

**To consistency-check**: After adapting proposals for multiple funders
simultaneously, run `consistency-check` across all adapted drafts to verify
that numeric claims and organizational facts are consistent across applications.

---

## Bundled Resources

**References** (load on demand):
- `references/tone-pattern-analysis.md` — vocabulary extraction methodology,
  thematic clustering, register signals, sentence-length norm analysis.
- `references/ethical-lines.md` — vocabulary adoption vs. values misrepresentation
  distinction, evidence-base inflation, preserve-claims discipline, HITL gate.
- `references/funder-corpus-sources.md` — where to gather funder priorities
  (annual reports, 990-PF grants table, program officer talks, prior proposals).

**Examples** (load on demand):
- `examples/voice-brief-ford.md` — complete VoiceBrief for Ford Foundation with
  rationale for every field. YAML frontmatter validates against the schema.
- `examples/voice-brief-hrsa.md` — complete VoiceBrief for HRSA Maternal and
  Child Health Bureau. Demonstrates low-intensity federal register guidance.
- `examples/tone-adaptation-before-after.md` — a full needs-statement before
  and after adaptation for Ford Foundation with diff annotations and
  preserve-claims report.

**Scripts** (execute, rarely read):
- `scripts/funder_corpus_indexer.py` — build a retrieval index over a funder
  corpus of `.md`/`.txt` files. Outputs `top_terms` and `sentence_length_stats`.
- `scripts/tone_shift_diff.py` — render a readable Markdown diff with
  preserve-claims annotation. Supports `--strict-claims` for fail-fast mode.

---

## HITL Gate

The Executive Director reviews the diff output before any adapted draft replaces
the source draft in the active proposal package. This gate is required — the ED
is the authorizing official whose signature appears on the application, and the
adapted framing must accurately reflect the organization's values and commitments.

The review artifact is the diff Markdown file. The ED should verify:
1. The preserve-claims report shows exit code 0 (no claims dropped).
2. No adapted language violates the `ethical_line` constraint in the VoiceBrief.
3. The adapted program description accurately describes the program as currently
   operated.

If the ED flags a concern, return to the appropriate step: a vocabulary concern
returns to this skill with a revised `vocabulary` section in the VoiceBrief; a
structural concern returns to `proposal-drafting` for section regeneration. Do not
advance to `peer-review-simulation` or submission package assembly until the ED
gate is cleared.
