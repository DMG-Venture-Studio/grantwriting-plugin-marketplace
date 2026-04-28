---
description: Run two-persona adversarial peer-review simulation on a section draft, producing a review memo and Markdown summary per persona.
argument-hint: <draft-path> [--persona skeptical_federal_po|generous_foundation_reviewer]
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:review

Run adversarial peer-review on a section draft using one or both built-in reviewer personas. The default behavior runs both the `skeptical_federal_po` and `generous_foundation_reviewer` personas sequentially. Pass `--persona <name>` to limit to a single persona. Produces a `ReviewMemo` JSON and paired Markdown summary per persona. Convergent `must_fix` findings from both personas are a blocking signal — those sections must return to `/grantwriter:draft` before submission.

## Steps

1. Read `<draft-path>` and the associated `RequirementsMap` (inferred from `applications/<application-id>/requirements-map.json`) to supply rubric context to each reviewer persona.
2. Invoke `peer-review-simulation` for each active persona; each run produces a `ReviewMemo` with scored criteria, `must_fix[]`, `should_fix[]`, and `commendations[]`.
3. Compare the two memos: flag any finding that appears in both `must_fix[]` arrays as a convergent block. Convergent blocks require return to `proposal-drafting` before the section is accepted.
4. Write `review-memo-<persona>.json` and `review-memo-<persona>.md` alongside the draft.

## Output

- `review-memo-skeptical-federal-po.json` + `.md`
- `review-memo-generous-foundation-reviewer.json` + `.md`
- Convergent `must_fix` findings surfaced as a summary at the terminal.

## Notes

- No HITL gate is required for this command; the memos are informational. Convergent `must_fix` items are a blocking signal by policy, not by gate.
- See `skills/peer-review-simulation/SKILL.md` for persona definitions and ReviewMemo schema.
