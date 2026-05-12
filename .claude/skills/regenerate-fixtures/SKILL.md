---
name: regenerate-fixtures
description: Regenerate a grantwriter skill's example fixtures via its _build_examples.py script and verify byte-identical determinism across runs. Use after editing fixture content or the projection helpers, or whenever a fixture-hash test fails. Either invocation mode works — model-invocable so the assistant can run it inline when fixture drift is suspected, user-invocable so a developer can confirm cleanliness before committing.
version: 0.1.0
---

# regenerate-fixtures

## Purpose

Wrap the deterministic-rebuild verification pattern from CLAUDE.md into one named operation. Per the project's determinism convention, every `_build_examples.py` must produce byte-stable output across runs. Catching drift early (before commit, before tests) prevents the "regen on dev machine, hashes diff in CI" cycle.

This skill is idempotent and safe to invoke repeatedly. It does not modify any tracked file unless the underlying `_build_examples.py` produces different output — in which case the drift is itself the finding.

## When to invoke

- After editing any file in `grantwriter/skills/<name>/scripts/` (helper change might affect fixture output).
- After editing any reference data the fixtures pull from (e.g., adding a new sector flag to `sector_flag_to_priority`).
- When `pytest tests/test_<skill>.py::test_examples_are_deterministic` fails.
- Before committing a skill that ships example fixtures.
- After the upstream contract bumps and the source-of-truth data changes.

Do not invoke for skills that don't ship `_build_examples.py` — those have hand-curated fixtures and this skill has nothing to verify.

## Inputs

One argument: the skill name (e.g., `funder-brief-intake`). The skill resolves to `grantwriter/skills/<name>/`.

## Procedure

### Step 1: Confirm the skill ships a build-examples script

```bash
NAME=<skill-name>
test -f grantwriter/skills/$NAME/scripts/_build_examples.py || {
  echo "FAIL: skill $NAME does not ship _build_examples.py — nothing to verify"
  exit 1
}
```

### Step 2: Hash existing fixtures

```bash
EX=grantwriter/skills/$NAME/examples
(cd $EX && shasum -a 256 $(ls)) > /tmp/fixtures-before.txt
```

The literal `ls` (no globbing patterns) catches every file in the examples directory regardless of extension — `.json`, `.md`, `.yaml`, `.pdf`, `.xlsx`, etc.

### Step 3: Regenerate

```bash
cd grantwriter && uv run python skills/$NAME/scripts/_build_examples.py
```

If the build script reports failure, surface its stderr and stop — the drift question is moot if the build itself broke.

### Step 4: Hash again and diff

```bash
EX=grantwriter/skills/$NAME/examples
(cd $EX && shasum -a 256 $(ls)) > /tmp/fixtures-after.txt
diff /tmp/fixtures-before.txt /tmp/fixtures-after.txt
```

Three possible outcomes:

| diff result | Meaning | Action |
|---|---|---|
| Empty (exit 0) | Byte-identical rebuild. Fixtures are deterministic. | PASS — report `deterministic ✓` |
| Non-empty (exit 1) | At least one fixture has different content. | FAIL — report which files diff, and inspect to determine: (a) intentional change (commit the new fixtures), (b) unintentional drift (debug the build script) |
| Hash file missing | Build produced fewer files than before. | FAIL — likely a build-script regression that dropped an output |

### Step 5: Report

Format:

```
## regenerate-fixtures report — <skill-name>

Build script: PASS | FAIL
Fixture count: N (was M)
Determinism: PASS | FAIL

Diffs:
  <file>: <before-hash> -> <after-hash>
  ...
(or: "No diffs.")
```

If FAIL, suggest the next step:
- For drift, inspect the diff with `diff` or `git diff -- $EX/...` to see whether the change is meaningful content or noise (e.g., a non-stable timestamp slipped in).
- For non-determinism root causes, common offenders are: `datetime.now()` calls without a `FIXED_NOW` override, `dict` iteration order in Python < 3.7 contexts, `set()` ordering, `uuid.uuid4()` without a seed, `reportlab` without `rl_config.invariant = True`, xlsx without zip-rewrite, hash randomization (`PYTHONHASHSEED`).

## Related

- `tests/test_<skill>.py::test_examples_are_deterministic` — the per-skill regression test that catches drift in CI. This skill is the interactive counterpart.
- CLAUDE.md — the "Determinism for binary fixtures" gotchas (reportlab invariant flag, xlsx zip-rewrite).
- `scaffold-skill` — generates the `_build_examples.py` template this skill consumes.

## What this skill does NOT do

- It does not commit the regenerated fixtures. If the rebuild produced legitimate changes, the developer commits them via the normal flow.
- It does not debug the build script when determinism fails. It reports the diff and suggests inspection — the fix is the developer's job.
- It does not run the test suite. Pair this with `pytest tests/test_<skill>.py` to confirm tests also pass against the regenerated fixtures.
