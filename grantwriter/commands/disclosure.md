---
description: Finalize the AI-disclosure log for a submission and emit the funder-specific disclosure paragraph.
argument-hint: <application-id>
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# /grantwriter:disclosure

Finalize the AI-disclosure log for a completed application and generate the funder-specific disclosure paragraph. Confirms all tool-use events are recorded, then routes the log to the ED and authorizing official for co-signature. Refuses if funder policy is `nih-style` and any `draft` action appears in the log.

## Steps

1. Invoke `disclosure_log.py list --application-id <application-id>` to enumerate all logged AI-tool-use events; verify no events are missing from the append-only log.
2. Invoke `disclosure_paragraph.py --application-id <application-id>` to render the funder-specific paragraph for the applicable policy class (permissive, disclosure-required, or nih-style).
3. PAUSE — `funder-policy-compliance` finalize HITL gate (§5.13): present the disclosure log and paragraph to the ED and authorizing official for co-signature. Do not declare the package complete until both have signed.
4. Write `applications/<application-id>/disclosure-log.jsonl` and `disclosure-paragraph.md`.

## Output

- `applications/<application-id>/disclosure-log.jsonl` — finalized append-only event log.
- `applications/<application-id>/disclosure-paragraph.md` — funder-specific disclosure text for inclusion in submission.

## Notes

- Refuses if funder policy is `nih-style` and any `draft` action appears in the log; cite NOT-OD-25-132 and halt.
- The disclosure log is append-only; no entries may be deleted or modified after the session begins.
- See `skills/funder-policy-compliance/SKILL.md` for policy-class definitions and log-entry schema.
