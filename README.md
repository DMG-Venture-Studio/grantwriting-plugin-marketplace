# grantvine_npo

Development repo for [grantwriter](./grantwriter) — a Claude Code plugin that helps nonprofits draft, budget, review, and submit grant proposals while staying inside funder AI-disclosure policies.

## Status

**v0.1.0** shipped (tag `grantwriter-v0.1.0`).

- 13 skills, 6 agents, 13 commands, 2 hooks.
- 159 tests passing.
- Pinned 2026-04 funder-policy snapshot (NIH, NSF, NEH, DOE, Wellcome, Horizon Europe, plus foundation/state defaults).
- `plugin-validator` passes; `skill-reviewer` passes on every skill; end-to-end dry-run passes.

## What grantwriter does

| Workflow | Skill / Command |
|---|---|
| Parse a NOFO / foundation RFP into a structured requirements map | `rfp-analysis` / `/grantwriter:extract` |
| Draft a section grounded in your org's facts and the funder's rubric | `proposal-drafting` / `/grantwriter:draft` |
| Generate a logic model with named assumptions per causal link | `logic-model-toc` / `/grantwriter:logic-model` |
| Reconcile a budget workbook against its narrative; flag unallowables (2 CFR 200) | `budget-narrative` / `/grantwriter:budget-narrative` |
| Adapt tone to a funder while preserving every numeric claim | `funder-tone-adaptation` / `/grantwriter:adapt` |
| Two-persona adversarial peer review against the funder rubric | `peer-review-simulation` / `/grantwriter:review` |
| Cross-application contradiction detection with OKB canonical updates | `consistency-check` / `/grantwriter:consistency` |
| Generate compliance reports (SF-425, HRSA NCCPR, SAMHSA, foundation final) | `compliance-reporting` / `/grantwriter:report` |
| De-identify beneficiary CSVs (k-anonymity, date shifting, geo generalization) | `pii-deidentification` / `/grantwriter:deidentify` |
| Manage the boilerplate library (extract, retrieve under word limit, staleness scan) | `boilerplate-management` / `/grantwriter:boilerplate` |
| Per-funder AI-disclosure log + paragraph generator (refuses NIH substantive drafting) | `funder-policy-compliance` / `/grantwriter:disclosure` |

The full SKILL.md catalogue, agent roster, command reference, and HITL gate map live in [`grantwriter/README.md`](./grantwriter/README.md).

## Quick start

```bash
cd grantwriter
uv sync                                       # install deps
uv run pytest                                 # run all tests
uv run python scripts/validate_plugin.py      # confirm structural invariants
bash scripts/e2e-dryrun.sh                    # end-to-end smoke
```

Install from this marketplace inside Claude Code:

```
/plugin marketplace add DMG-Venture-Studio/grantwriting-plugin-marketplace
/plugin install grantwriter@grantvine
```

To test a local checkout before publishing changes:

```
/plugin marketplace add /path/to/grantvine_npo
/plugin install grantwriter@grantvine
```

## Layout

```
.
├── grantwriter/                       # the plugin (everything that matters lives here)
│   ├── .claude-plugin/plugin.json     # manifest
│   ├── skills/<name>/                 # 13 skills, each with SKILL.md + references/ + examples/ + scripts/
│   ├── agents/                        # 6 agents
│   ├── commands/                      # 13 commands
│   ├── hooks/                         # PreToolUse PII gate + PostToolUse disclosure log
│   ├── schemas/                       # 13 JSON Schemas (Draft 7)
│   ├── scripts/                       # validate_plugin.py + review_skill.py + e2e-dryrun.sh
│   └── tests/                         # one test_<skill>.py per skill
├── grantwriter-plugin-handoff.md      # authoritative spec
├── draft-grantwriting-plugin.md       # domain source (playbook)
├── nonprofit-ai-deep-research-prompt.md
├── CLAUDE.md                          # repo conventions for Claude Code sessions
└── README.md                          # this file
```

## Development conventions

See [CLAUDE.md](./CLAUDE.md) for the full list. Highlights:

- All work happens on `feat/grantwriter-v0.1`. `main` is empty.
- `uv` for dependency management; Python ≥ 3.11.
- SKILL.md bodies are 1500–2000 words, imperative form.
- Per-skill scripts ≤200 lines; shared helpers go in `_<skill>_utils.py`.
- All examples grounded in fictional "Harborline Community Services" from the sample OKB.
- Atomic commits with `feat(grantwriter)` / `fix(grantwriter)` / `docs(grantwriter)` prefixes.

## Out of scope (v0.1)

Per `grantwriter-plugin-handoff.md` §13: grant discovery and prospecting, CRM/grants-management connectors, live funder-policy scraping, an authoring UI, and public marketplace distribution.

## License

MIT — see [`grantwriter/LICENSE`](./grantwriter/LICENSE).
