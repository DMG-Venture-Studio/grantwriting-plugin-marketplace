---
description: Adapt a draft's tone and register to a target funder while preserving all numeric and factual claims.
argument-hint: <draft-path> --funder <name>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:adapt

Rewrite an accepted section draft into the target funder's voice and register without altering any numeric or factual claim. Produces a `tone_shift_diff` and routes the adapted draft to the ED for review before it replaces the original. Use after a section clears the `proposal-drafting` HITL gate and before peer review.

## Steps

1. Read `<draft-path>` and retrieve the funder's `VoiceBrief` from the OKB via `--funder <name>`; if absent, construct one from funder priority documents first.
2. Invoke `funder-tone-adaptation` to produce an `AdaptedDraft` and `tone_shift_diff`; run `--strict-claims` to confirm no numeric or factual claim was dropped.
3. PAUSE — `funder-tone-adaptation` HITL gate (§5.6): present the diff to the ED. If `--strict-claims` flags a dropped claim, abort and return the section to `proposal-drafting` before re-running.
4. On ED acceptance, write the adapted draft to `applications/<application-id>/sections/<section-name>-v<n>-adapted.md` and log the tone-shift summary.

## Output

- `applications/<application-id>/sections/<section-name>-v<n>-adapted.md` — adapted section draft.
- `applications/<application-id>/sections/<section-name>-v<n>-tone-diff.md` — annotated diff of all register changes.

## Notes

- Adaptation that drops or alters a numeric claim is a hard abort; `--strict-claims` is always enforced.
- See `skills/funder-tone-adaptation/SKILL.md` for voice brief schema and register-shift rules.
