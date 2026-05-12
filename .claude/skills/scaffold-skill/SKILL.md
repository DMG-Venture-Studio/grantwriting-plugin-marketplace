---
name: scaffold-skill
description: Scaffold a new grantwriter skill directory mirroring the rfp-analysis pattern. User-invocable only — writes files. Use when starting a new skill to avoid the 80% boilerplate phase of copy-pasting frontmatter, schema discipline, validator wiring, and test fixtures from an existing skill. Produces a skill directory with SKILL.md scaffold, schema with additionalProperties:false at every level, _utils.py with the find_schema + validate_against helpers, CLI validator, _build_examples.py with the deterministic-fixture pattern, and a test file pre-wired to the project's test conventions.
disable-model-invocation: true
---

# scaffold-skill

## Purpose

Bootstrap a new grantwriter skill at `grantwriter/skills/<name>/` with all the structural conventions from CLAUDE.md already in place: SKILL.md frontmatter and section headings, schema with `additionalProperties: false` everywhere, helper-utility factoring, `FormatChecker`-enabled validator, deterministic example fixtures, test file mirroring `tests/test_rfp_analysis.py`.

This skill is user-only because it writes files. Invoke it manually with the new skill's name as an argument.

## When to invoke

- Starting any new skill that follows the rfp-analysis pattern (external structured input → schema validation → normalized artifact for downstream consumption).
- Migrating an ad-hoc script into a proper skill structure.

Do not invoke for:
- Modifying an existing skill (use direct edits or the `regenerate-fixtures` skill).
- Skills that don't ingest external structured input (e.g., pure prose-rewriting skills). The template assumes the rfp-analysis shape; using it for a different pattern produces noise.

## Inputs

The user supplies:
- **skill name** (kebab-case, e.g., `funder-shortlist-rank`). Becomes the directory name and SKILL.md frontmatter `name` field.
- **one-sentence description** with trigger phrases and output artifact. Becomes the SKILL.md frontmatter `description`.
- **schema title** (PascalCase, e.g., `FunderShortlist`). Becomes the schema's `title` field.

## Procedure

### Step 1: Create the directory tree

```bash
NAME=<skill-name>
SCHEMA=<schema-title>     # e.g., FunderShortlist
SCHEMA_FILE=<schema-file> # e.g., funder_shortlist
mkdir -p grantwriter/skills/$NAME/{scripts,references,examples}
```

### Step 2: Copy templates and substitute placeholders

```bash
TPL=${CLAUDE_PROJECT_DIR}/.claude/skills/scaffold-skill/references/skill-template
sed -e "s|{{SKILL_NAME}}|$NAME|g" \
    -e "s|{{SCHEMA_TITLE}}|$SCHEMA|g" \
    -e "s|{{SCHEMA_FILE}}|$SCHEMA_FILE|g" \
    $TPL/SKILL.md.tmpl > grantwriter/skills/$NAME/SKILL.md

sed -e "s|{{SCHEMA_TITLE}}|$SCHEMA|g" \
    -e "s|{{SCHEMA_FILE}}|$SCHEMA_FILE|g" \
    $TPL/schema.json.tmpl > grantwriter/schemas/$SCHEMA_FILE.schema.json

sed -e "s|{{SKILL_NAME}}|$NAME|g" \
    -e "s|{{SCHEMA_FILE}}|$SCHEMA_FILE|g" \
    $TPL/_utils.py.tmpl > grantwriter/skills/$NAME/scripts/_${SCHEMA_FILE}_utils.py

sed -e "s|{{SKILL_NAME}}|$NAME|g" \
    -e "s|{{SCHEMA_FILE}}|$SCHEMA_FILE|g" \
    $TPL/validate.py.tmpl > grantwriter/skills/$NAME/scripts/${SCHEMA_FILE}_validate.py

sed -e "s|{{SKILL_NAME}}|$NAME|g" \
    -e "s|{{SCHEMA_FILE}}|$SCHEMA_FILE|g" \
    $TPL/_build_examples.py.tmpl > grantwriter/skills/$NAME/scripts/_build_examples.py

sed -e "s|{{SKILL_NAME}}|$NAME|g" \
    -e "s|{{SCHEMA_TITLE}}|$SCHEMA|g" \
    -e "s|{{SCHEMA_FILE}}|$SCHEMA_FILE|g" \
    $TPL/test.py.tmpl > grantwriter/tests/test_${NAME//-/_}.py
```

### Step 3: Register the skill in the manifest

Edit `grantwriter/scripts/validate_plugin.py` — append the new skill name to the `SKILLS` list (alphabetical order not required but consistent with existing entries):

```python
SKILLS = [
    ...
    "funder-policy-compliance", "funder-brief-intake",
    "<new-skill-name>",
]
```

Edit `grantwriter/.claude-plugin/plugin.json` if the skill introduces a new subcategory; otherwise no change needed.

### Step 4: Write the references and fixtures

The templates leave these as stubs. The developer must:

- Write `references/<topic>.md` files (≥1500 words each per CLAUDE.md convention).
- Replace fixture stubs in `_build_examples.py` with real domain data (grounded in Harborline per CLAUDE.md).
- Run `_build_examples.py` and verify determinism (re-run, check hashes match — or invoke the `regenerate-fixtures` skill).

### Step 5: Confirm gates pass

```bash
cd grantwriter
uv run python scripts/validate_plugin.py    # expect PASS: <N+1> skills, ...
uv run python scripts/review_skill.py skills/<new-skill-name>
uv run pytest tests/test_<new_skill_name>.py
```

The first two should pass immediately on a scaffolded skill (no broken references, valid frontmatter). pytest will fail until fixtures exist — that's expected; running the build_examples script produces the fixtures, then the tests pass.

## Bundled templates

All templates live under `references/skill-template/`:

- `SKILL.md.tmpl` — frontmatter + 10 conventional sections (Overview, When to Invoke, Delegation to Upstream Skills, Field→Action Mapping, Output Schema, Self-Check Rules, Hand-Off, Bundled Resources, HITL Gate).
- `schema.json.tmpl` — Draft 7 schema skeleton with `additionalProperties: false` at root and every nested object level. Includes `$schema`, `$id`, `title`, `description` per project convention.
- `_utils.py.tmpl` — helper module pre-wired with `find_schema`, `validate_against`, `format_errors`, `resolve_okb_root`. Mirrors `funder-brief-intake/scripts/_outreach_utils.py`.
- `validate.py.tmpl` — CLI validator using `Draft7Validator(schema, format_checker=FormatChecker())`. Includes the `_path_str` error-formatter helper.
- `_build_examples.py.tmpl` — deterministic fixture builder with a `FIXED_NOW` constant pattern. Uses `json.dumps(..., sort_keys=False, separators=(",", ":"), ensure_ascii=False)` for byte stability.
- `test.py.tmpl` — pytest file mirroring `tests/test_rfp_analysis.py`. Includes the `_run` subprocess helper, `_fresh_okb` tmp-path helper, and a Draft 7 + FormatChecker validation fixture.

## Placeholder reference

The templates use three `{{...}}` placeholders:

| Placeholder | Example | Used in |
|---|---|---|
| `{{SKILL_NAME}}` | `funder-shortlist-rank` | SKILL.md frontmatter name, references in test file |
| `{{SCHEMA_TITLE}}` | `FunderShortlist` | Schema `title` field, prose docs |
| `{{SCHEMA_FILE}}` | `funder_shortlist` | Filename stems, Python module names |

Note the casing convention: kebab-case for skill names (matches directory names + plugin manifest), PascalCase for schema titles (matches existing schemas like `OutreachWritingBrief`), snake_case for filenames (matches Python module convention).

## Post-scaffold checklist

After running the scaffold:

1. Write the 3 reference docs in `references/` (each ≥1500 words).
2. Fill `_build_examples.py` with real fixture data grounded in Harborline.
3. Run the build script. Verify byte-stable rebuild (run twice, diff hashes).
4. Add downstream cross-references in `proposal-drafting/SKILL.md`, `funder-tone-adaptation/SKILL.md`, or `compliance-reporting/SKILL.md` as relevant.
5. Update `tests/test_schemas.py` to add the new schema filename to the `expected` set.
6. Run the `plugin-meta-validator` agent or the gates manually.
7. Commit with prefix `feat(grantwriter): add <new-skill-name> skill ...`.

## What this skill does NOT do

- It does not write reference docs or example fixtures — those require domain knowledge the template cannot supply.
- It does not register the skill's hand-off relationships in downstream skills' SKILL.md files. Those are additive edits the developer makes when the new skill becomes a consumer.
- It does not enforce that the new skill follows the rfp-analysis pattern. If the developer extends the skill into a shape the template doesn't anticipate (e.g., no schema, or output-only with no input validation), they're expected to discard the unused template files.

## Convention references

- `grantwriter/skills/rfp-analysis/` — the canonical template-source skill.
- `grantwriter/skills/funder-brief-intake/` — second example of the pattern in production.
- CLAUDE.md — script line limits, schema discipline, determinism gotchas, helper-factoring convention.
