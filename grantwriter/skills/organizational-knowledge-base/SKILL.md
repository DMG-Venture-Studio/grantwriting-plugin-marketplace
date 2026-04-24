---
name: organizational-knowledge-base
description: This skill should be used when the user says "OKB", "organizational knowledge base", "read from our org profile", "update mission statement", "add funder profile", "our boilerplate", "add program", "update 990 link", or "new board member", or asks about reading/writing the nonprofit's canonical record. Provides CRUD + retrieval over the OKB entity schema (Organization, Program, Staff, Board, BoilerplateBlock, FunderProfile, Proposal, OutcomesData) with a flat-file Markdown+YAML adapter.
version: 0.1.0
---

# organizational-knowledge-base

## Overview

The Organizational Knowledge Base (OKB) is the shared data store every
grantwriter skill reads from and writes to. It holds the nonprofit's canonical
record: legal identity, program descriptions, outcomes data, staff and board
profiles, reusable boilerplate prose, funder intelligence, and proposal history.

The OKB is structured for two access patterns: retrieval-augmented generation
(text fields embedded for semantic search) and structured querying (typed fields
for consistency checks, referential integrity, and version discipline). Every
downstream skill — `proposal-drafting`, `rfp-analysis`, `funder-tone-adaptation`,
`compliance-reporting`, and others — reads from the OKB rather than asking the
user to re-enter organizational facts.

The flat-file Markdown+YAML adapter (authoritative in v0.1) stores each entity
as a single `.yaml` file in a directory tree. Use `scripts/okb_init.py` to
scaffold a new OKB, `scripts/okb_validate.py` to check integrity, and
`scripts/okb_retrieve.py` to read records.

Full schema: `references/okb-schema.md`.
Adapter options: `references/storage-adapters.md`.

## Entity Types

The OKB defines eight entity types. Each type is stored in its own subdirectory.
All entities share `id`, `type`, `version`, and `updated_at` base fields.

| Entity | Subdirectory | Purpose |
|--------|-------------|---------|
| `Organization` | root (`organization.yaml`) | Legal identity, mission, EIN, address, budget. Exactly one per OKB. |
| `Program` | `programs/` | Named service program with description, target population, budget, and outcomes indicators. |
| `Staff` | `staff/` | Paid staff member with bio, credentials, and FTE-on-grants allocation. |
| `Board` | `board/` | Board member with affiliation, tenure, and role. |
| `BoilerplateBlock` | `boilerplate/` | Reusable prose block with tags, usage count, and canonical text. |
| `FunderProfile` | `funders/` | Funder intelligence: priorities, past awards, tone brief, AI policy profile. |
| `Proposal` | `proposals/` | Proposal submission record with status, amounts, and section drafts. |
| `OutcomesData` | `outcomes/` | Aggregate, de-identified outcomes for a program and reporting period. |

**Concrete examples of populated records:**

- **Organization** — `id: harborline-community-services` with `mission` set to the board-approved canonical sentence; update `version` and `updated_at` whenever the mission is re-voted.
- **Program** — `id: youth-workforce-readiness` with `target_population: "youth ages 16–24 not in school or employment"`, a three-sentence `description`, and `annual_budget: 320000`; bump to `version: 1.2.0` after adding a new outcomes indicator mid-grant.
- **Staff** — `id: chen-priya` with `title: "Director of Programs"`, `fte_on_grants: 0.6`, and a 75-word `bio` used verbatim in key-personnel sections; update `fte_on_grants` each fiscal year when cost-allocation schedules are refreshed.
- **Board** — `id: rodriguez-elena` with `affiliation: "Pacific Coast Bank"`, `role: "Treasurer"`, and `tenure_start: "2021-03-01"`; the affiliation field feeds conflict-of-interest disclosures in federal proposals automatically.
- **BoilerplateBlock** — `id: org-history-para` tagged `["history", "overview"]` with `usage_count: 14`; increment `usage_count` and set `last_used_at` each time the block is inserted into a submitted proposal so retrieval statistics stay current.
- **FunderProfile** — `id: ford-foundation` with `priorities: ["economic justice", "civic participation"]`, a `tone_brief` describing Ford's preference for systemic-change framing, and `policy_profile: "disclosure_required"`; update `past_awards` after each submission cycle.
- **Proposal** — `id: ford-workforce-2024` with `status: "awarded"`, `amount_requested: 150000`, and `program_ref: youth-workforce-readiness`; the `program_ref` must resolve to an existing Program id or `okb_validate.py` will flag a referential-integrity error.
- **OutcomesData** — `id: youth-workforce-readiness-fy2023` with `participants_served: 127`, `completion_rate: 0.81`, and a `disaggregation` block broken out by broad age band; never include raw cell counts below N=5 — suppress the subgroup and note the reason in `collection_method`.

For full field-level documentation — required fields, types, cardinalities, and
enum values — read `references/okb-schema.md`.

## Storage Adapters

In v0.1, the flat-file Markdown+YAML adapter is authoritative. Each entity is
a `.yaml` file; the filename stem must match the entity's `id` field.

```
<okb-root>/
  okb.yaml                    # Control file: schema_version, created_at
  organization.yaml
  programs/<program-id>.yaml
  staff/<first-last>.yaml
  board/<first-last>.yaml
  boilerplate/<block-id>.yaml
  funders/<funder-id>.yaml
  proposals/<proposal-id>.yaml
  outcomes/<program-id>-<period>.yaml
```

Scaffold a new OKB:

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_init.py ./my-org-okb
```

For SQLite and Notion-via-MCP adapter descriptions (future implementations),
read `references/storage-adapters.md`.

## Retrieval Patterns

Read the OKB via `scripts/okb_retrieve.py`. The script filters by entity type,
optional name substring, and optional tag.

**By type:**

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type FunderProfile \
  --path ./my-org-okb
```

**By type and name substring (case-insensitive):**

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type FunderProfile \
  --name "Ford" \
  --path ./my-org-okb
```

**By tag (BoilerplateBlock):**

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type BoilerplateBlock \
  --tag mission \
  --path ./my-org-okb
```

**As JSON (for programmatic use):**

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type Staff \
  --name "Chen" \
  --json \
  --path ./my-org-okb
```

**All programs tagged "youth":**

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type Program \
  --tag youth \
  --path ./my-org-okb
```

This is useful when drafting proposals targeting youth populations: pipe the
output directly into the context window so the drafting skill picks up all
relevant program descriptions without manual copy-paste.

**Current indirect-cost rate (from Organization):**

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type Organization \
  --path ./my-org-okb \
  --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d[0].get('indirect_cost_rate',''))"
```

Or with `yq` if available: `... | yq '.[0].indirect_cost_rate'`. Pulling the
indirect-cost rate this way ensures the budget narrative always uses the
current negotiated rate rather than a stale value copied from a prior proposal.

**All funders whose AI policy requires disclosure:**

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_retrieve.py \
  --type FunderProfile \
  --path ./my-org-okb \
  --json | python3 -c "
import json, sys
for r in json.load(sys.stdin):
    if r.get('policy_profile') == 'disclosure_required':
        print(r['id'], r.get('name',''))
"
```

Run this before any proposal submission so the compliance-reporting skill can
automatically insert the required AI-disclosure language for every funder that
requires it.

Retrieval returns YAML by default (multi-document stream) or JSON array with
`--json`. Exit 0 with empty output means no records matched — not an error.

For boilerplate retrieval patterns and tag semantics, read
`references/boilerplate-tagging.md`.

## Write Conventions

Follow these rules on every OKB write:

**Version discipline.** Bump the entity's `version` field on every change:
patch for minor corrections, minor for adding new fields or significant updates,
major for structural changes. Never modify an entity's version field backward.

**Timestamps.** Set `updated_at` to the current ISO 8601 datetime
(`YYYY-MM-DDTHH:MM:SSZ`) on every write. Use UTC.

**ID matching.** The entity's `id` field must exactly match the filename stem
(kebab-case). `okb_validate.py` enforces this. If an entity is renamed, rename
both the file and the `id` field together and update all `_ref` fields pointing
to the old ID.

**Referential integrity.** Before writing a new Proposal or OutcomesData entity,
confirm that all referenced `funder_ref` and `program_ref` values point to
existing entity IDs. Run `okb_validate.py` after any write that touches `_ref`
fields.

**Boilerplate usage tracking.** When deploying a BoilerplateBlock in a proposal,
update the block's `usage_count` (increment by 1), `last_used_at` (set to
submission date), `updated_at`, and `version`. This keeps retrieval statistics
accurate.

**Schema version.** Bump `okb.yaml:schema_version` only when the OKB schema
itself changes (new entity type, new required field). For routine data updates,
leave `schema_version` unchanged. Use `scripts/okb_version.py` to bump:

```bash
uv run python skills/organizational-knowledge-base/scripts/okb_version.py \
  ./my-org-okb --bump patch
```

**Version and timestamp mechanics.** Every entity write must bump the entity's
`version` field (semver: patch for minor corrections, minor for new fields or
significant updates, major for structural changes) and refresh `updated_at` to
the current UTC instant in ISO 8601 format (`YYYY-MM-DDTHH:MM:SSZ`). The
`okb_version.py` script handles the schema-level bump recorded in `okb.yaml`;
entity-level bumps are the author's responsibility and are not automated. Never
set `version` backward — when an entity is at `1.3.0` and a correction is
minor, move it to `1.3.1`, not back to `1.2.0`.

**Referential integrity in practice.** The `program_ref` and `funder_ref`
fields found in `Proposal` and `OutcomesData` entities must resolve to an
existing entity `id` in the OKB. Run `okb_validate.py` after any write that
touches a `_ref` field. A concrete failure mode: renaming a program from
`id: youth-jobs` to `id: youth-workforce-readiness` without updating the
`program_ref` in three proposal files causes `okb_validate.py` to report three
dangling references and every downstream proposal draft that reads those files
will silently pull stale data.

**File-on-disk naming.** Each entity YAML is named `<id>.yaml` under the
appropriate subdirectory — for example, `funders/ford-foundation.yaml` must
have `id: ford-foundation` inside. `okb_validate.py` flags any id-to-filename
mismatch as an error. Kebab-case is required for all ids; do not use
underscores or spaces in entity ids.

**Concurrency.** The flat-file adapter assumes a single writer at any moment.
If two contributors both edit `organization.yaml` without pulling first, a git
merge conflict will result. Resolve it by accepting the version with the higher
`version` field as the authoritative base and re-applying any changes from the
other branch. The schema enforces no distributed locking; process discipline
and short-lived branches are the mitigation.

**Schema migrations.** When a breaking schema change is needed (adding a new
required field, removing an existing field, changing a field type), bump
`okb.yaml:schema_version` at the major or minor level using `okb_version.py`,
and add a migration note to the repository's `CHANGELOG.md` (when one exists)
describing what changed, what entities are affected, and how to migrate
existing files. Non-breaking additions (new optional fields) warrant only a
minor bump.

## PII Linking Rule

Outcomes data containing any beneficiary-identifying information must not be
written to the OKB directly. Bring all raw outcomes data through the
`pii-deidentification` skill first. The OKB stores only aggregate, de-identified
values — counts, percentages, averages, and breakdowns by broad subgroup category.

Never write into an `OutcomesData` entity any field that could identify an
individual: names, dates of birth, case numbers, addresses, or combinations of
demographic attributes that could re-identify a specific person. The
`pii-deidentification` skill produces a verified de-identified output suitable
for OKB storage.

When uncertain whether a proposed `disaggregation` breakdown is small enough
to risk re-identification (e.g., a subgroup with N < 5), suppress the
disaggregation value and note the suppression reason in the `collection_method`
field.

## Bundled Resources

This skill includes the following resources:

- `references/okb-schema.md` — authoritative prose schema reference: all 8 entity types, all fields, required-ness, cardinality, versioning rules, referential integrity rules.
- `references/storage-adapters.md` — flat-file adapter (authoritative, v0.1), SQLite adapter (future), and Notion-via-MCP adapter (future), each with pro/con analysis and implementation notes.
- `references/boilerplate-tagging.md` — tag taxonomy for BoilerplateBlock entities: 8 tags, definitions, 2–3 example paragraphs per tag, when-to-apply and when-not-to-apply guidance.
- `examples/sample-okb/` — complete fictional flat-file OKB for "Harborline Community Services," a $2.1M nonprofit. Includes `organization.yaml`, 3 programs, 6 outcomes files (2 years × 3 programs), 5 staff bios, 7 board members, 8 boilerplate blocks, 4 funder profiles (Ford Foundation and RWJF with clearly fictional past awards; HRSA MCH Bureau; one entirely fictional community foundation), and 3 proposals (1 awarded, 1 federal awarded, 1 declined).
- `scripts/okb_init.py` — scaffold a new OKB directory skeleton.
- `scripts/okb_validate.py` — validate all entity YAML files against the JSON Schema; check id-to-filename matching and referential integrity.
- `scripts/okb_retrieve.py` — retrieve entities by type, name substring, or tag; output YAML or JSON.
- `scripts/okb_version.py` — read or bump `schema_version` in `okb.yaml`.

The JSON Schema is at `grantwriter/schemas/okb_entity.schema.json` (shared
schemas directory, outside this skill directory).

## HITL Gate

Writes to the OKB require explicit user acceptance before committing. The OKB
is the organization's canonical record of its mission, programs, staff,
financials, and funder relationships. Errors propagate into every proposal that
reads from the OKB.

Before any OKB write:
1. Present the proposed change — show the exact YAML diff or the new entity content.
2. State which entity is being modified and why.
3. Wait for explicit accept ("yes", "confirm", "apply", or equivalent). Do not proceed on ambiguous acknowledgment.
4. After the write, run `okb_validate.py` and surface any new findings to the user.

If the user asks to bulk-update multiple entities (e.g., refreshing the organization
budget and all program budgets at once), present each change individually or as a
grouped diff and require a single explicit confirmation that covers the entire batch.

Do not auto-apply OKB writes triggered by other skills (e.g., `proposal-drafting`
updating `usage_count` on a boilerplate block). Surface those writes to the user
for confirmation unless the user has explicitly enabled auto-apply for a specific
session.
