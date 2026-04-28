# Hooks

Two Claude Code hooks enforce safety and auditability invariants during every
grantwriter tool invocation.

## What the hooks do

### PreToolUse: PII gate (`pii_gate.py`)

Runs before every `Bash` tool call.  If the command invokes a drafting skill
(`proposal-drafting`, `funder-tone-adaptation`, `peer-review-simulation`, or
`compliance-reporting`) **and** references a file path whose name contains any
of the terms `beneficiary`, `client`, `patient`, `case`, or `intake`, the hook
checks whether a `deidentification_log.json` exists in the same directory with
an mtime within the last 24 hours.

- If the log is present and fresh: exit 0 (pass-through).
- If the log is absent or stale: exit 2 with a `BLOCK:` message on stderr
  that tells the operator to run `/grantwriter:deidentify <path>` first.

See `skills/pii-deidentification/SKILL.md` for the full de-identification
policy and k-anonymity requirements.

### PostToolUse: disclosure log (`disclosure_append.py`)

Runs after every `Bash` tool call.  Appends one structured event (a
`DisclosureLogEntry`) to `<application_dir>/disclosure_log.jsonl`.  Always
exits 0 — logging failures are printed to stderr but never block the workflow.

The event includes: `event_id` (UUID v4), `timestamp_utc` (ISO 8601 Z),
`tool_name`, `skill`, `section`, `user`, `funder_ref`, `application_id`,
`input_summary_hash`, `output_summary_hash`, `policy_profile`, and
`action_type`.

## How they are wired (`hooks.json`)

Both hooks match on the `Bash` tool.  In grantwriter v0.1 every skill
executes via `uv run python skills/.../scripts/...`, which Claude Code sees as
a `Bash` tool call.  A future version may match on named sub-tools once the
plugin runtime supports per-skill tool registration.

```json
{
  "hooks": {
    "PreToolUse":  [{ "matcher": "Bash", "hooks": [{ "type": "command", "command": "uv run python ... pii_gate.py" }] }],
    "PostToolUse": [{ "matcher": "Bash", "hooks": [{ "type": "command", "command": "uv run python ... disclosure_append.py" }] }]
  }
}
```

The full configuration lives in `hooks/hooks.json`.

## How to test locally

```bash
cd /Users/mattfili/Dev/npo/grantvine_npo/grantwriter
uv run pytest tests/test_hooks.py -v
```

You can also exercise the hooks manually by piping a JSON payload:

```bash
# Should exit 2 (BLOCK) — beneficiary path, no log:
echo '{"command":"uv run python skills/proposal-drafting/scripts/draft.py /tmp/beneficiary_intake.csv"}' \
  | uv run python hooks/pii_gate.py; echo "exit: $?"

# Should exit 0 — no beneficiary pattern:
echo '{"command":"uv run python skills/proposal-drafting/scripts/draft.py /tmp/budget.xlsx"}' \
  | uv run python hooks/pii_gate.py; echo "exit: $?"

# Append a disclosure event (set GRANTWRITER_APPLICATION_DIR first):
export GRANTWRITER_APPLICATION_DIR=/tmp/my-grant-app
mkdir -p $GRANTWRITER_APPLICATION_DIR
echo '{"tool_name":"proposal-drafting","command":"uv run python skills/proposal-drafting/scripts/draft.py"}' \
  | uv run python hooks/disclosure_append.py
cat $GRANTWRITER_APPLICATION_DIR/disclosure_log.jsonl | python -m json.tool
```

## Environment variable contracts

| Variable | Purpose | Default |
|---|---|---|
| `GRANTWRITER_APPLICATION_DIR` | Absolute path to the active application directory.  If set, disclosure events are written here. | Unset |
| `USER` / `USERNAME` | Operator identity recorded in disclosure events. | `"default"` |

When `GRANTWRITER_APPLICATION_DIR` is not set and no `.grantwriter/application_id`
sentinel file exists under `cwd`, `disclosure_append.py` exits 0 silently
without writing anything.

## Reference

- PII policy: `skills/pii-deidentification/SKILL.md`
- Disclosure schema: `schemas/disclosure_log.schema.json`
- Disclosure log writer: `skills/funder-policy-compliance/scripts/disclosure_log.py`
