# grantvine_npo

Claude Code plugin development repo for grant-writing tooling. The plugin lives in `grantwriter/`.

## Quick start

```bash
cd grantwriter
uv sync                                              # one-time setup
uv run pytest                                        # 159 tests
uv run python scripts/validate_plugin.py             # manifest + structural invariants
bash scripts/e2e-dryrun.sh                           # end-to-end smoke
```

## Branch state

- Active: `feat/grantwriter-v0.1` (56 commits, tag `grantwriter-v0.1.0`).
- `main` is empty/stale — do all work on the feature branch until merge.

## Architecture

The plugin at `grantwriter/`:
- `skills/<name>/` — 13 skills, each with `SKILL.md` + `references/` + `examples/` + `scripts/`.
- `agents/` — 6 agents (4 product + plugin-validator + skill-reviewer).
- `commands/` — 13 commands (12 single-capability + `create.md` master workflow).
- `hooks/` — PreToolUse PII gate + PostToolUse disclosure log.
- `schemas/` — 13 JSON Schemas (Draft 7).
- `tests/` — one `test_<skill>.py` per skill + `test_hooks.py` + `test_schemas.py`.

## Key references (untracked at repo root)

- `grantwriter-plugin-handoff.md` — authoritative spec. Read this before any structural change.
- `draft-grantwriting-plugin.md` — domain source for skill content (playbook §2.X, §4.X, §6.7).
- `~/.claude/plans/grantwriter-plugin-handoff-md-sorted-cat.md` — implementation plan.

## Conventions

- **Per-skill scripts:** ≤200 lines (some ≤100/150 — see plan). Factor helpers into `_<skill>_utils.py` (no line limit).
- **SKILL.md body:** 1500–2000 words, imperative form (no `you`/`You`).
- **References:** ≥1500 words each.
- **Schemas:** `additionalProperties: false` at root AND every nested object level.
- **Examples:** grounded in fictional "Harborline Community Services" from `skills/organizational-knowledge-base/examples/sample-okb/`.
- **Determinism for binary fixtures:**
  - PDFs: `import reportlab.rl_config; reportlab.rl_config.invariant = True` BEFORE any reportlab use.
  - xlsx: zip-rewrite to fix timestamps (see `skills/budget-narrative/scripts/_build_examples.py`).
- **Cross-skill helper imports:** add idempotent `sys.path.insert` at module level:
  ```python
  if str(_SCRIPTS_DIR) not in sys.path:
      sys.path.insert(0, str(_SCRIPTS_DIR))
  ```

## Validation gates

- `uv run python scripts/validate_plugin.py` — must `PASS: 13 skills, 6 agents, 13 commands` after any structural change.
- `uv run python scripts/review_skill.py skills/<name>` — per-skill body discipline (frontmatter, body ≤3000 words, no second person, references resolve).

## Composition stance

The plugin DELEGATES file I/O to Anthropic's upstream skills:
- PDF reading → `pdf` skill (we wrap `pypdf` directly in v0.1).
- xlsx → `xlsx` skill (we wrap `openpyxl`; two-pass pattern: `data_only=False` for formulas, `data_only=True` for cached values).
- docx → `docx` skill (we wrap `python-docx`).
- pptx → reserved for v0.2.

Never reimplement file-format knowledge. Cite the upstream skill in SKILL.md `## Delegation to upstream skills`.

## Gotchas (caught by code review)

- **Hooks must unwrap `tool_input`.** Claude Code runtime sends `{"tool_name": ..., "tool_input": {"command": ..., "cwd": ...}}`. Reading top-level `command`/`cwd` returns None and silently disables the hook. See `hooks/_hook_utils.py:_resolve_tool_input`.
- **Draft 7 `format` keywords are advisory by default.** UUID/email/etc. validation requires `Draft7Validator(schema, format_checker=FormatChecker())`. Without it, any string passes.
- **openpyxl returns `None` for unevaluated formula cells.** Verify arithmetic via the two-pass pattern; emit a warning when the cached value is missing rather than silently passing.
- **Path-traversal in CLI args.** Any script accepting a user-supplied identifier that maps to a file path (e.g., `--ein <ein>` resolving to `<fixture-dir>/<ein>.json`) must `resolve()` and confirm the result is `relative_to(<fixture-dir>)`.
- **PDF/xlsx fixtures must be deterministic.** Tests/`source_pdf_sha256` fields rely on stable hashes across rebuilds.

## Out of scope (v0.1)

Per `grantwriter-plugin-handoff.md` §13: grant discovery, CRM connectors, live policy scraping, authoring UI, public marketplace distribution.

## Working in this repo

- Atomic commits per task. Prefixes: `feat(grantwriter)`, `fix(grantwriter)`, `docs(grantwriter)`, `release(grantwriter)`.
- Subagent-driven development pattern: implement → spec review → code quality review → fix → next task. Two-stage review consistently catches Critical bugs that tests-passing misses.
