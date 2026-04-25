---
name: funder-policy-compliance
description: This skill should be used when the user mentions "NIH disclosure", "AI use disclosure", "funder AI policy", "NOT-OD-25-132", "Wellcome AI policy", "Horizon Europe AI", "do we need to disclose AI", or any per-funder policy compliance question. Implements per-funder action permissions, append-only audit log of AI events per application, and the NIH refusal case.
version: 0.1.0
---

# funder-policy-compliance

## Overview

This skill enforces per-funder AI-use policies across the grant preparation lifecycle. It maintains an append-only audit log of every AI tool-use event associated with a grant application, generates funder-specific disclosure paragraphs for inclusion in submissions, and implements hard refusals for prohibited actions (most notably: substantive AI drafting for NIH applications under NOT-OD-25-132).

The skill is invoked at three points in every grant workflow: at session start, before each tool action, and at finalization. It draws funder policy data from a pinned snapshot (`references/policy-snapshot-2026-04.json`) and from the funder profile stored in the Organizational Knowledge Base (OKB).

The disclosure problem is not uniform across funders. NIH prohibits substantive AI drafting entirely and uses detection software to enforce this. NSF, NEH, DOE, Wellcome, and Horizon Europe require disclosure but permit AI-assisted drafting. Most US private foundations are permissive with no formal disclosure requirement. This skill manages all three regimes through the `policy_profile` enum and per-funder action maps.

Delegate file I/O (disclosure log export to Word or PDF for submission packages) to the `docx` skill when a formatted deliverable is required.

## Funder Policy Enum

Four policy profiles govern all funder behavior in this skill:

- `permissive`: No disclosure required; all actions permitted. Applies to most US private foundations and state agencies without explicit pass-through federal requirements.
- `disclosure_required`: All actions permitted; a disclosure paragraph must be included in the submission. Applies to NSF, NEH, DOE, Wellcome, and Horizon Europe.
- `restrictive`: Disclosure required and some actions restricted beyond the NIH draft prohibition. Not currently used in the v0.1 snapshot; reserved for future funders.
- `nih_style`: Substantive drafting prohibited. The `draft` action MUST be refused with exit code 2. Disclosure required for all permitted actions. Applies to NIH applications under NOT-OD-25-132.

## Per-Funder Action Map

The authoritative action map lives in `references/policy-snapshot-2026-04.json`. Each entry contains `actions_permitted` and `actions_prohibited` arrays keyed to these action types: `summary`, `extract`, `draft`, `tone_adapt`, `review`, `validate`, `report`, `other`.

Sample action maps for four funders:

| Funder | Policy Profile | draft | summary | extract | review |
|--------|---------------|-------|---------|---------|--------|
| `nih` | `nih_style` | PROHIBITED | permitted | permitted | permitted |
| `nsf` | `disclosure_required` | permitted | permitted | permitted | permitted |
| `wellcome` | `disclosure_required` | permitted | permitted | permitted | permitted |
| `private-foundation-default` | `permissive` | permitted | permitted | permitted | permitted |

When a new funder is encountered whose policy is not in the snapshot, create a funder profile in the OKB with a preliminary policy assessment, use `private-foundation-default` as a temporary stand-in, and flag the entry for human review before submission.

## Append-Only Audit Log

Every AI tool-use event associated with a grant application must be logged to an append-only JSONL file. The log file lives at `<application-dir>/disclosure_log.jsonl`. Each line of the file is one event record conforming to the schema at `grantwriter/schemas/disclosure_log.schema.json`.

Required fields per record:

- `event_id`: UUID v4, uniquely identifying this event.
- `timestamp_utc`: ISO 8601 with Z suffix.
- `tool_name`: The grantwriter skill that ran (e.g., `proposal-drafting`, `rfp-analysis`).
- `skill`: Same as `tool_name` in v0.1.
- `section`: The proposal section being worked on (e.g., `needs_statement`), or null for non-section operations.
- `user`: The operator identifier; defaults to `default` when not configured.
- `funder_ref`: The funder_id from the OKB, or null if not set.
- `application_id`: The active application identifier (slug or UUID).
- `input_summary_hash`: SHA-256 hex of a short summary of the tool input.
- `output_summary_hash`: SHA-256 hex of a short summary of the tool output.
- `policy_profile`: The active funder policy profile at the time of the event.
- `action_type`: The class of action performed.

To append a record: `scripts/disclosure_log.py append <log.jsonl> <event.json>`.

To list all records: `scripts/disclosure_log.py list <log.jsonl>`.

The script validates each record against the schema before appending. Duplicate `event_id` values are rejected with exit code 2. The log file is opened in append mode; it is never truncated or rewritten. These guarantees make the log safe for use as an audit trail.

## When to Invoke

**At session start**: Read the funder profile from the OKB to determine the `policy_profile` for the current application. Set the active policy profile in the session context. Log a `summary` event to the disclosure log capturing the session-start state.

**Before any tool action**: Check whether the action is in the funder's `actions_prohibited` list. If so, refuse the action immediately with a message citing the specific policy notice and exit code 2. Do not proceed with the tool call. Log the refusal as an `other` event in the disclosure log.

If the action is permitted, proceed with the tool call and log a corresponding event after completion. The event record is written only after the tool run completes successfully; failed runs do not generate log entries.

**At finalization**: Run the validator (`validate` action) to confirm that:
1. The disclosure log is complete and covers all tool-use events in this session.
2. If the funder's `disclosure_required` is true, a disclosure paragraph has been generated and is ready for inclusion in the submission package.
3. The ED or authorizing official has co-signed the disclosure log (HITL gate — see below).
4. No prohibited actions appear in the log.

Render the disclosure paragraph using `scripts/disclosure_paragraph.py --funder <id> --action <type>`. For funders where disclosure is required, the paragraph must be included in the submission before finalization completes.

## Disclosure Paragraph Generator

Generate the funder-specific disclosure paragraph by running:

```
scripts/disclosure_paragraph.py --funder <funder_id> --action <action_type> [--snapshot <path>]
```

Default `--snapshot` resolves to `references/policy-snapshot-2026-04.json` relative to the script.

Behavior:
- For `nih_style` funders when `action=draft`: exits 2 with refusal text citing NOT-OD-25-132. No paragraph is generated.
- For `disclosure_required` funders: prints the `disclosure_text_template` from the snapshot. The template contains a `[DESCRIBE_USES]` placeholder that must be replaced with specific language drawn from the disclosure log before inclusion in the submission.
- For `permissive` funders: prints nothing to stdout; prints a "(disclosure not required)" notice to stderr; exits 0.

The paragraph templates in `references/policy-snapshot-2026-04.json` are plain text, not HTML or Markdown. They are designed for direct inclusion in grant application forms or narrative sections. Format them as the funder's submission system requires.

See `examples/wellcome-disclosure-paragraph.md` for a sample rendered paragraph with all placeholders completed.

## NIH Refusal Case

NIH NOT-OD-25-132 prohibits substantive drafting of grant applications. The skill REFUSES the `draft` action when the funder policy is `nih_style`. The refusal exit code is 2 and the message cites the policy notice.

The refusal message format is:

```
REFUSED: Funder '<name>' policy 'nih_style' prohibits action 'draft'.
See: https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html
```

This refusal is hard — it cannot be overridden by the user or by any other skill. If a session is configured for an NIH application and the `draft` action is invoked, the refusal fires before any model output is generated.

For NIH applications, the permitted tool-use events are: `extract` (requirements extraction from NOFO), `summary` (literature summarization for investigator review), `review` (peer-review simulation on investigator-written drafts), `validate` (compliance and formatting checks), `report` (disclosure log reporting), and `tone_adapt` with extreme caution (light grammar editing only — see `references/nih-not-od-25-132.md` for the gray-area analysis).

The substantive content of NIH applications — Specific Aims, Research Strategy, Biographical Sketches, Human Subjects sections — must be produced by human investigators. The plugin does not assist with this content generation. Investigators who need AI assistance with NIH proposals are referred to `references/nih-not-od-25-132.md` for the full policy treatment and to their institution's research compliance office.

## Pinned Snapshot Model (v0.1)

Policy data in v0.1 is pinned in `references/policy-snapshot-2026-04.json`. This snapshot was current as of April 15, 2026. It covers eight funders and reflects the state of published policies at that date.

The snapshot is not automatically updated. Updating it requires:

1. Running `scripts/policy_refresh.py --snapshot <path> --candidate <updated.json>` to produce a diff report.
2. Human review and acceptance of the diff.
3. Manual update of the snapshot file with a new date-stamped filename.
4. Committing the updated snapshot to version control.

To fetch current policy URLs for comparison (offline diff only; no auto-update): `scripts/policy_refresh.py --snapshot <path> --online --source-url <url> ...`.

The `--online` flag enables URL fetching via Python's standard urllib. The script reports diffs and fetched content but never modifies the snapshot file. All changes are applied by humans after review.

Live policy scraping is an explicit non-goal for v0.1. Funder policies change on an unpredictable cadence; the pinned snapshot approach ensures deterministic behavior and auditability of what policy rules were in effect for each application.

## Bundled Resources

References (loaded on demand):
- `references/nih-not-od-25-132.md` — NIH NOT-OD-25-132: Generative AI prohibition for applicants
- `references/nih-not-od-23-149.md` — NIH NOT-OD-23-149: Peer review confidentiality and AI
- `references/nsf-policy.md` — NSF PAPPG AI guidance and reviewer prohibitions
- `references/neh-policy.md` — NEH acknowledgment requirement and accuracy rule
- `references/doe-policy.md` — DOE attribution of AI-generated ideas requirement
- `references/wellcome.md` — Wellcome Trust AI policy including hallucination risk treatment
- `references/horizon-europe.md` — Horizon Europe AI disclosure, GDPR, and EU AI Act considerations
- `references/private-foundation-patterns.md` — Patterns across Ford, RWJF, Hewlett, OSF, and others

Snapshot (structured data):
- `references/policy-snapshot-2026-04.json` — Pinned policy snapshot for 8 funders, April 2026

Examples:
- `examples/nih-disclosure-log.jsonl` — Sample NIH disclosure log (3 entries: extract, summary, validate; no draft)
- `examples/wellcome-disclosure-paragraph.md` — Sample rendered Wellcome disclosure paragraph

Scripts:
- `scripts/disclosure_log.py` — Append-only audit log management (append, list)
- `scripts/disclosure_paragraph.py` — Funder-specific disclosure paragraph generator
- `scripts/policy_refresh.py` — Policy snapshot diff tool (offline default; --online for URL fetch)

## HITL Gate

The disclosure log for each application must receive an ED or authorizing-official co-signature before the application is submitted. This gate enforces two things:

1. **Awareness**: The ED has seen the complete record of AI tool use on this application and has confirmed it is consistent with the funder's policy requirements.
2. **Authorization**: The ED is the authorizing official for federal grant submissions and must be able to certify the accuracy of the disclosure statement included in the application.

The co-signature is implemented as a final review step in the `grant-drafting-agent` and `proposal-reviewer-agent` workflows. The agent presents the full disclosure log (via `disclosure_log.py list`) and the rendered disclosure paragraph, and asks for explicit ED confirmation before advancing to the submission-ready package stage.

No application proceeds to submission packaging without this confirmation. The disclosure log entry for the co-signature event uses `action_type: validate` and `tool_name: funder-policy-compliance`.
