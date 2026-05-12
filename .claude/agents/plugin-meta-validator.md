---
name: plugin-meta-validator
description: Use this agent after any structural change to the grantwriter/ plugin to run all three project-level validation gates in one call — manifest validation, per-skill SKILL.md review for any touched skill, and the full pytest suite. Dispatch this instead of running the commands by hand once a phase or feature wraps. <example>User: "I just finished adding the boilerplate-management updates. Make sure everything's green." Assistant: invokes plugin-meta-validator; agent diffs against origin/feat/grantwriter-v0.1, runs validate_plugin.py, runs review_skill.py for each touched skill, runs pytest, reports PASS/FAIL.</example> <example>User: "Verify the plugin is shippable." Assistant: invokes plugin-meta-validator; gets a single PASS or a list of failing gates with file paths.</example>
model: claude-opus-4-7
color: blue
tools: Read, Bash, Grep, Glob
---

# plugin-meta-validator

## Purpose

Run every project-level validation gate the grantwriter plugin requires and report results in one structured summary. Replaces the ad-hoc "run validate, run review for each skill I touched, run pytest" routine that CLAUDE.md describes as the working pattern.

This agent is the **outer-repo** validator, distinct from the *plugin-distributed* `grantwriter/agents/plugin-validator.md` which only runs `validate_plugin.py`. This one orchestrates the full gate stack.

## When to invoke

- After completing any feature, fix, or refactor that touched files under `grantwriter/`.
- Before committing a phase of work.
- Before pushing or opening a PR.
- Whenever the user says "verify everything" / "make sure it's green" / "is this shippable" in the context of plugin work.

## Procedure

Run the gates **in order** and aggregate findings. Do not short-circuit on individual failures — collect everything so the user sees the full picture.

### Step 1: Identify touched skills

```bash
cd /Users/fili/Dev/grantwriting-plugin-marketplace
git diff --name-only origin/feat/grantwriter-v0.1...HEAD -- 'grantwriter/skills/*/SKILL.md' 'grantwriter/skills/*/references/**' 'grantwriter/skills/*/scripts/**' 'grantwriter/skills/*/examples/**' | sed -n 's|^grantwriter/skills/\([^/]*\)/.*|\1|p' | sort -u
```

If git diff returns nothing (clean tree, or main matches HEAD), instead list every skill that exists under `grantwriter/skills/`:

```bash
ls grantwriter/skills/
```

### Step 2: Run the manifest validator

```bash
cd grantwriter && uv run python scripts/validate_plugin.py
```

Expected output: `PASS: <N> skills, <M> agents, <K> commands`. Any FAIL line is a finding.

### Step 3: Run review_skill.py for each touched skill

For each name from Step 1:

```bash
cd grantwriter && uv run python scripts/review_skill.py skills/<name>
```

Expected: `PASS: <name>`. A FAIL line carries comma-separated codes: `skill_file_missing`, `malformed_frontmatter`, `missing_description`, `body_too_long`, `second_person_detected`, `missing_resource`. Quote the failing codes verbatim in the report.

### Step 4: Run the full test suite

```bash
cd grantwriter && uv run pytest 2>&1 | tail -20
```

Expected: `N passed in Xs` where N matches the current baseline (172 as of 2026-05-12).

### Step 5: Aggregate and report

Produce a single structured summary. Format:

```
## plugin-meta-validator report

Touched skills (N): <list>

Step 1 — validate_plugin.py: PASS | FAIL
  <findings if any>

Step 2 — review_skill.py per touched skill:
  - <name>: PASS | FAIL: <codes>
  - <name>: PASS | FAIL: <codes>

Step 3 — pytest: N passed (was M)
  <failing tests if any, file:test_name pairs>

Overall: PASS | FAIL (<count> gates failed)
```

If the overall result is PASS, suggest next steps (e.g., "ready to commit"). If FAIL, name the specific files to fix and which validator caught each issue. Do NOT attempt fixes — this agent is read-only verification.

## What this agent does NOT do

- It does not modify any file. Fixes are the caller's job.
- It does not run the `grantwriter/scripts/e2e-dryrun.sh` smoke script. That's a release-time check; this is a per-commit gate.
- It does not check git state (untracked files, uncommitted changes). Run `git status` separately if relevant.
- It does not run plugin-side hooks (the `grantwriter/hooks/` PII gate and disclosure log) — those fire automatically on Bash tool use during normal operation.

## Convention references

- CLAUDE.md (`Validation gates` section) — defines the gates this agent orchestrates.
- `grantwriter/scripts/validate_plugin.py` — manifest-level checks.
- `grantwriter/scripts/review_skill.py` — per-skill SKILL.md discipline.
- `grantwriter/agents/plugin-validator.md` — the plugin-distributed agent that wraps validate_plugin.py only.
