# Hooks

Two Claude Code hooks enforce safety and auditability invariants during every
grantwriter tool invocation.

## What the hooks do

### PreToolUse: PII gate (`pii_gate.py`)

Runs before every `Bash` tool call. If the command invokes a drafting skill
(`proposal-drafting`, `funder-tone-adaptation`, `peer-review-simulation`, or
`compliance-reporting`) **and** references a file path containing any of the
terms `beneficiary`, `client`, `patient`, `case`, or `intake`, the hook checks
whether a `deidentification_log.json` exists in the same directory with an
mtime within the last 24 hours.

- Fresh log present: exit 0 (pass-through).
- Log absent or stale: exit 2 with a `BLOCK:` message on stderr directing the
  operator to run `/grantwriter:deidentify <path>` first.

See `skills/pii-deidentification/SKILL.md` for the full de-identification
policy and k-anonymity requirements.

### PostToolUse: disclosure log (`disclosure_append.py`)

Runs after every `Bash` tool call. Appends one `DisclosureLogEntry` to
`<application_dir>/disclosure_log.jsonl`. Always exits 0 — logging failures
are printed to stderr but never block the workflow.

Each event records: `event_id`, `timestamp_utc`, `tool_name`, `skill`,
`section`, `user`, `funder_ref`, `application_id`, `input_summary_hash`,
`output_summary_hash`, `policy_profile`, and `action_type`.

## Wiring (`hooks.json`)

Both hooks match on the `Bash` tool. In v0.1 every skill runs via
`uv run python skills/.../scripts/...`, which Claude Code sees as a `Bash`
call. The full configuration is in `hooks/hooks.json`.

## Testing locally

```bash
cd /path/to/grantwriter
uv run pytest tests/test_hooks.py -v

# Smoke-test real runtime payload format (should exit 2, BLOCK):
echo '{"tool_name":"Bash","tool_input":{"command":"uv run python skills/proposal-drafting/scripts/draft.py data/beneficiary_intake.csv"}}' \
  | uv run python hooks/pii_gate.py; echo "exit: $?"
```

## Environment variables

| Variable | Purpose | Default |
|---|---|---|
| `GRANTWRITER_APPLICATION_DIR` | Active application directory for disclosure events. | Unset |
| `USER` / `USERNAME` | Operator identity in disclosure events. | `"default"` |

When `GRANTWRITER_APPLICATION_DIR` is unset and no `.grantwriter/application_id`
sentinel exists under `cwd`, `disclosure_append.py` exits 0 silently.

## Reference

- PII policy: `skills/pii-deidentification/SKILL.md`
- Disclosure schema: `schemas/disclosure_log.schema.json`
- Disclosure log writer: `skills/funder-policy-compliance/scripts/disclosure_log.py`
