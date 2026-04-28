# grantwriter

Grant-writing toolkit for Claude Code — skills, agents, and commands for drafting, budgeting, compliance reporting, boilerplate curation, and funder-policy-aware disclosure.

## Status

v0.1.0 (in development, not yet published).

## How it composes with `docx` / `xlsx` / `pptx` / `pdf`

grantwriter does NOT reimplement file-format knowledge from these upstream skills; it composes with them.

**`docx`**: The `compliance-reporting` skill delegates all final report document rendering (SF-425 narratives, HRSA progress reports, foundation final reports) to the `docx` skill. The `funder-policy-compliance` skill delegates disclosure log export to `docx` when a formatted deliverable is required for submission packages. The `proposal-drafting` skill will delegate board memo rendering to `docx` in v0.2+.

**`xlsx`**: The `budget-narrative` skill delegates workbook I/O to the `xlsx` skill for budget reconciliation, indirect-cost checks, and budget-line-item narrative cross-referencing. The `outcome-framework-design` skill delegates survey-template workbook creation and plan-versus-actual table formatting to `xlsx`.

**`pdf`**: The `rfp-analysis` skill delegates NOFO and RFP PDF text extraction to the `pdf` skill. In v0.1 the skill wraps pypdf directly (the same library the upstream `pdf` skill uses internally); v0.2+ will call the skill's tools directly for richer extraction.

**`pptx`**: Reserved for the future `board-materials` skill in v0.2. No grantwriter v0.1 skill delegates to `pptx`.

## Skills catalogue

| Skill | Purpose | SKILL.md |
|---|---|---|
| `boilerplate-management` | Extract canonical paragraphs from a corpus, store them versioned in the OKB, retrieve and adapt them under word limits | [SKILL.md](skills/boilerplate-management/SKILL.md) |
| `budget-narrative` | Reconcile budget workbook to prose narrative; flag unallowable costs (2 CFR 200) and arithmetic discrepancies | [SKILL.md](skills/budget-narrative/SKILL.md) |
| `compliance-reporting` | Generate federal and foundation compliance-report narratives (SF-425, HRSA, SAMHSA, foundation final) from program data | [SKILL.md](skills/compliance-reporting/SKILL.md) |
| `consistency-check` | Cross-reference numeric and factual claims across in-flight proposals; flag contradictions; propose OKB canonical updates | [SKILL.md](skills/consistency-check/SKILL.md) |
| `funder-policy-compliance` | Per-funder action permissions, append-only disclosure log, NIH substantive-drafting refusal | [SKILL.md](skills/funder-policy-compliance/SKILL.md) |
| `funder-tone-adaptation` | Extract linguistic patterns from a funder corpus; rewrite a draft into that register with preserve-claims discipline | [SKILL.md](skills/funder-tone-adaptation/SKILL.md) |
| `logic-model-toc` | Generate a five-column logic model and theory-of-change narrative with named assumptions per causal link | [SKILL.md](skills/logic-model-toc/SKILL.md) |
| `organizational-knowledge-base` | CRUD and retrieval over the nonprofit's canonical OKB record (Organization, Program, Staff, FunderProfile, Proposal, OutcomesData) | [SKILL.md](skills/organizational-knowledge-base/SKILL.md) |
| `outcome-framework-design` | Propose indicators, data-collection instruments, cadence, and disaggregation fields against IRIS+/HUD/URS libraries | [SKILL.md](skills/outcome-framework-design/SKILL.md) |
| `peer-review-simulation` | Two-persona adversarial review against a published rubric; produces per-criterion scores, quoted passages, prioritized revisions | [SKILL.md](skills/peer-review-simulation/SKILL.md) |
| `pii-deidentification` | Mandatory privacy gate — k-anonymity, date-shifting, geo generalization, prohibited-data detection before any drafting skill | [SKILL.md](skills/pii-deidentification/SKILL.md) |
| `proposal-drafting` | Section-level drafts grounded in OKB facts; mandatory rubric self-score, claims queue, deficit-framing detection, reading-level check | [SKILL.md](skills/proposal-drafting/SKILL.md) |
| `rfp-analysis` | Extract RequirementsMap from NOFO/RFP PDF; eligibility, evaluation criteria, compliance flags, risk flags, timeline | [SKILL.md](skills/rfp-analysis/SKILL.md) |

## Agents catalogue

| Agent | Role |
|---|---|
| `boilerplate-curator-agent` | Scheduled health scan of the boilerplate library; proposes canonical paragraph updates to the OKB |
| `compliance-reporting-agent` | End-of-period federal and foundation compliance report generation pipeline |
| `grant-drafting-agent` | Full end-to-end grant-drafting workflow from RFP through submission-ready package |
| `plugin-validator` | Validates plugin manifest shape and confirms all named skill/agent/command files exist on disk |
| `proposal-reviewer-agent` | Pre-submission gate — runs peer-review, consistency check, disclosure log, and PII audit before submission |
| `skill-reviewer` | Reviews a SKILL.md for progressive-disclosure discipline, frontmatter shape, and on-disk reference resolution |

## Commands catalogue

| Command | Purpose | Argument hint |
|---|---|---|
| `/adapt` | Adapt a draft's tone and register to a target funder while preserving all numeric and factual claims | `<draft-path> --funder <name>` |
| `/boilerplate` | Manage the boilerplate library — extract canonical paragraphs, retrieve under a word limit, update, or scan for staleness | `<extract\|retrieve\|update>` |
| `/budget-narrative` | Reconcile a budget xlsx workbook against its narrative, flagging unallowable costs and arithmetic discrepancies | `<xlsx-path>` |
| `/consistency` | Cross-reference numeric and factual claims across in-flight and recently-submitted proposals | `[--window 12m]` |
| `/create` | 8-phase end-to-end grant workflow from discovery through submission-ready package; dispatches to grant-drafting-agent | `<rfp-uri-or-path>` |
| `/deidentify` | Run the PII de-identification gate on a CSV before any drafting, review, or compliance skill reads beneficiary data | `<csv-path>` |
| `/disclosure` | Finalize the AI-disclosure log for a submission and emit the funder-specific disclosure paragraph | `<application-id>` |
| `/draft` | Draft a proposal section (or all sections) grounded in OKB facts and aligned to the funder rubric | `<section-type\|all>` |
| `/extract` | Extract a RequirementsMap from an NOFO/RFP PDF without creating application scaffolding | `<pdf-path>` |
| `/logic-model` | Generate a five-column logic model and aligned theory-of-change narrative for a program | `<program-id>` |
| `/new` | Initialize a new grant opportunity from an RFP URI or path; writes scaffolding under `applications/<id>/` | `<rfp-uri-or-path>` |
| `/report` | Generate a federal or foundation compliance report for a specified period using a named template | `<template-id> <period>` |
| `/review` | Run two-persona adversarial peer-review simulation on a section draft | `<draft-path> [--persona skeptical_federal_po\|generous_foundation_reviewer]` |

## HITL gates

Each skill that owns a mandatory human-in-the-loop gate:

- **`rfp-analysis`**: Eligibility verdict and any `risk_flags` require explicit user confirmation before any downstream skill may consume the RequirementsMap. Risk flags are a hard gate, not advisory.
- **`proposal-drafting`**: Every SectionDraft is presented with Accept / Revise options before advancing to `funder-tone-adaptation`. Gate cannot be bypassed with open deficit-framing flags, unverified claims, or reading-level failures.
- **`budget-narrative`**: Finance officer sign-off required on the reconciliation report before the budget narrative is accepted. Two-part gate: reconciliation sign-off plus indirect-cost check review.
- **`logic-model-toc`**: Two-step gate — schema validation (`logic_model_validator.py` exit 0) then explicit program lead acceptance of every assumption rated `unverified`.
- **`outcome-framework-design`**: Three-step gate per §5.9 — schema validation, capacity feasibility confirmation, stretch-indicator acknowledgment.
- **`funder-tone-adaptation`**: Executive Director reviews the diff output before any adapted draft replaces the source draft. ED is the authorizing official; the adapted framing must accurately reflect the organization's values.
- **`consistency-check`**: Mandatory gate before any OKB canonical update is written. Development director is the authority on canonical numbers; no canonical value is written to the OKB without explicit human confirmation per §5.11.
- **`boilerplate-management`**: Two gates — quarterly staleness review (development director accepts/rejects each flagged block) and per-proposal OKB write confirmation.
- **`organizational-knowledge-base`**: All writes require explicit user acceptance before committing. Errors propagate into every proposal that reads from the OKB.
- **`funder-policy-compliance`**: Disclosure log must receive ED or authorizing-official co-signature before submission. Ensures the ED has seen the complete record of AI tool use and can certify accuracy of the disclosure statement.
- **`compliance-reporting`**: Program director and finance director joint sign-off required before any compliance report is submitted. No report is submission-ready until both sign-offs are recorded in `compliance_flags.signoffs_present`.
- **`pii-deidentification`**: Gate is enforced by the PreToolUse hook (see Hooks below). No additional manual approval step is required beyond the automatic hook enforcement; the `deidentification_log.json` token is the evidence the hook checks.

## Hooks

Two hooks run automatically on every Claude Code tool invocation within this plugin:

- **PII gate (PreToolUse / Bash)**: `hooks/pii_gate.py` inspects the tool input before any Bash command executes. If a file path matches `beneficiary|client|patient|case|intake` and no `deidentification_log.json` exists alongside it dated within the last 24 hours, the hook blocks the operation and surfaces a message directing the user to run `/deidentify` first. This is the automated enforcement mechanism for the `pii-deidentification` HITL gate.

- **Disclosure log (PostToolUse / Bash)**: `hooks/disclosure_append.py` fires after every Bash command completes. It appends a structured event record to the application's disclosure log (`disclosure_log.jsonl`) when a drafting, tone-adaptation, or review skill has produced output. The log is append-only and cryptographically tied to each event via `input_summary_hash` and `output_summary_hash` fields. This log is the audit trail the `funder-policy-compliance` skill finalizes and co-signs before submission.

## Installation

This plugin is distributed via the `grantvine` marketplace. Inside Claude Code:

```
/plugin marketplace add DMG-Venture-Studio/grantwriting-plugin-marketplace
/plugin install grantwriter@grantvine
```

To test a local checkout against an unpublished branch, point the marketplace at a local path:

```
/plugin marketplace add /path/to/grantvine_npo
/plugin install grantwriter@grantvine
```

Development setup (run from the `grantwriter/` directory):

```
uv sync
uv run pytest
```

## Tests

Run the full unit and integration test suite from the `grantwriter` root:

```
uv run pytest
```

159 tests pass as of v0.1.0. Tests cover all 13 skill scripts, schema validators, hook logic, and example fixtures.

For end-to-end exercise of the core skill scripts against the bundled sample files:

```
bash scripts/e2e-dryrun.sh
```

The e2e dry-run exercises rfp-analysis, OKB validation, proposal-drafting self-score, budget-narrative reconciliation, peer-review-simulation, and funder-policy-compliance disclosure log append — then confirms plugin-validator PASS. Exits non-zero on first failure.

## Status and contributing

v0.1.0. The entity schemas (OKB, RequirementsMap, SectionDraft, BudgetReconciliation, ReviewMemo, MeasurementPlan, LogicModel, ComplianceReport, DisclosureLogEntry) are stable and should not change without a schema version bump. The Python scripts are heuristic v0.1 scaffolding — they provide deterministic baselines for CI and enforce structural constraints, while Claude performs the substantive editorial work in production usage.

Contributions: open an issue or pull request against the `feat/grantwriter-v0.1` branch. All new skills must include a SKILL.md passing `scripts/review_skill.py`, at least 10 pytest tests, and at least one fixture example.

## License

MIT. See [LICENSE](LICENSE).
