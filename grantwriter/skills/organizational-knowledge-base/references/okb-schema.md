# OKB Schema Reference

This document is the authoritative prose reference for the Organizational Knowledge Base (OKB) data model. For the machine-readable version, see `grantwriter/schemas/okb_entity.schema.json`.

Every entity shares a common base and then declares type-specific required and optional fields. All filenames use kebab-case. All IDs use kebab-case and must match the filename stem.

---

## Common Base Fields

Every OKB entity, regardless of type, must carry these four fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | yes | Kebab-case unique identifier; must match the `.yaml` filename stem. Pattern: `^[a-z0-9]+(-[a-z0-9]+)*$`. |
| `type` | string (const per entity) | yes | Entity type discriminator. One of: `Organization`, `Program`, `Staff`, `Board`, `BoilerplateBlock`, `FunderProfile`, `Proposal`, `OutcomesData`. |
| `version` | string (semver) | yes | Semantic version of this record (e.g. `0.1.0`). Bump on any field change. Pattern: `^[0-9]+\.[0-9]+(\.[0-9]+)?$`. |
| `updated_at` | string (ISO 8601) | yes | Date or datetime of last update. Minimum pattern: `YYYY-MM-DD`. Full form: `YYYY-MM-DDTHH:MM:SSZ`. |

---

## Entity Types

### Organization

Cardinality: exactly one per OKB (stored at `organization.yaml`).

Represents the nonprofit's legal and operational identity. Every downstream entity belongs to this organization.

**Required fields** (in addition to base): `legal_name`, `ein`, `mission`, `year_founded`, `budget_annual`, `address`, `website`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `legal_name` | string | yes | Full legal name as registered with the IRS. |
| `ein` | string | yes | Employer Identification Number. Pattern: `XX-XXXXXXX`. |
| `uei` | string | no | Unique Entity Identifier from SAM.gov (12 alphanumeric characters). Required for federal grant applications. |
| `sam_status` | string enum | no | `active`, `inactive`, `not_registered`, or `expired`. |
| `date_501c3` | string (YYYY-MM-DD) | no | Date of IRS 501(c)(3) determination. |
| `mission` | string | yes | Official mission statement (1–3 sentences). |
| `vision` | string | no | Vision statement. |
| `values` | string[] | no | Organizational values (short phrases). |
| `theory_of_change` | string | no | Narrative theory of change. |
| `dei_statement` | string | no | Diversity, equity, and inclusion statement. |
| `capacity_statement` | string | no | Short organizational capacity summary for grant proposals. |
| `year_founded` | integer | yes | Year organization was founded (1800–2100). |
| `budget_annual` | number | yes | Most recent fiscal year total revenue in USD. |
| `indirect_cost_rate` | number | no | Negotiated indirect cost rate as a decimal (e.g. `0.12` for 12%). Range: 0–1. |
| `address` | object | yes | Object with required `street`, `city`, `state`, `zip`; optional `country`. |
| `website` | string (URI) | yes | Organization website URL. |
| `form_990_links` | array of objects | no | Each object: `year` (integer), `url` (string). |

**Versioning rule**: bump `version` when any field changes. Bump the OKB control file (`okb.yaml`) `schema_version` only when the schema itself changes (not on routine data updates).

---

### Program

Cardinality: zero or more per OKB. Stored under `programs/<program-id>.yaml`.

Represents a named service program delivered by the organization.

**Required fields** (in addition to base): `name`, `description`, `target_population`, `budget_annual`, `started`, `status`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | yes | Program name. |
| `description` | string | yes | Full program description (2–6 sentences). |
| `target_population` | string | yes | Demographics and geography of people served. |
| `activities` | string[] | no | List of core program activities. |
| `outcomes_indicators` | string[] | no | Named outcome indicators (links to OutcomesData entities). |
| `evidence_base` | string[] | no | Citations or references supporting the program model. |
| `logic_model_ref` | string | no | Relative path or URI to a logic model document. |
| `budget_annual` | number | yes | Annual program budget in USD. |
| `started` | string | yes | Program launch date (YYYY-MM-DD or YYYY). |
| `status` | string enum | yes | `active`, `pilot`, `paused`, or `ended`. |

**Referential integrity**: `id` values of Program entities are used as the value of `program_ref` in OutcomesData and Proposal entities. If a program is deleted, run `okb_validate.py` to catch dangling references.

---

### Staff

Cardinality: zero or more per OKB. Stored under `staff/<staff-id>.yaml`. ID convention: `first-last` (e.g. `maria-chen`).

Represents a paid staff member relevant to grant applications.

**Required fields** (in addition to base): `name`, `title`, `bio`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | yes | Full name. |
| `title` | string | yes | Job title. |
| `bio` | string | yes | Professional biography (2–4 sentences). |
| `credentials` | string[] | no | Degrees, licenses, certifications. |
| `fte_on_grants` | number | no | Fraction of FTE allocated to grant-funded work (0.0–1.0). |
| `program_refs` | string[] | no | IDs of Program entities this staff member works on. |

---

### Board

Cardinality: zero or more per OKB. Stored under `board/<board-member-id>.yaml`.

Represents a board member. Board lists are required for most grant applications.

**Required fields** (in addition to base): `name`, `title`, `affiliation`, `tenure_start`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | yes | Full name. |
| `title` | string | yes | Board role (e.g. Chair, Treasurer, Member). |
| `affiliation` | string | yes | Employer or primary professional affiliation. |
| `tenure_start` | string | yes | Date board service began (YYYY-MM-DD or YYYY). |
| `tenure_end` | string | no | Date board service ended, if applicable. |
| `bio` | string | no | Short board member biography. |

---

### BoilerplateBlock

Cardinality: zero or more per OKB. Stored under `boilerplate/<block-id>.yaml`.

Represents a reusable prose block for grant proposals. The canonical text is the authoritative version; all proposals that use the block should adapt from this version, not maintain independent copies.

**Required fields** (in addition to base): `title`, `canonical_text`, `tags`, `usage_count`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `title` | string | yes | Block name (e.g. "Mission and Organization Overview"). |
| `canonical_text` | string | yes | The authoritative prose block. |
| `word_count` | integer | no | Word count of `canonical_text`. |
| `tags` | string[] (enum) | yes | One or more tags from the taxonomy (see `references/boilerplate-tagging.md`). Minimum 1. Valid values: `mission`, `capacity`, `dei`, `financial_health`, `past_performance`, `letter_intro`, `logic_model`, `evaluation_capacity`. |
| `last_used_at` | string | no | Date last used in a submitted proposal (YYYY-MM-DD). |
| `usage_count` | integer | yes | Number of proposals this block has been used in. |
| `source_proposal_ref` | string | no | ID of the Proposal entity this block was first extracted from. |

**Write convention**: update `updated_at`, bump `version`, and increment `usage_count` each time a boilerplate block is deployed in a new proposal. Update `last_used_at` to the submission date.

---

### FunderProfile

Cardinality: zero or more per OKB. Stored under `funders/<funder-id>.yaml`.

Represents a funding organization (foundation, federal agency, state program, or corporate funder). Centralizes intelligence about funder priorities, past relationship history, and AI/disclosure policy.

**Required fields** (in addition to base): `name`, `funder_type`, `priorities`, `policy_profile`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | yes | Funder's full name. |
| `funder_type` | string enum | yes | `federal`, `foundation`, `state`, `corporate`, or `community_foundation`. |
| `contact` | object | no | Object with optional `name`, `email`, `phone`, `url`. |
| `priorities` | string[] | yes | Stated funding priorities. Minimum 1. |
| `past_awards` | array of objects | no | Each: `year` (int), `amount_awarded` (number), `project_title` (string); optional `grant_period`, `notes`. |
| `past_declines` | array of objects | no | Each: `year` (int), `project_title` (string); optional `reason`. |
| `avg_grant_size` | number | no | Typical grant size in USD. |
| `policy_profile` | string enum | yes | AI/technology disclosure posture: `permissive`, `disclosure_required`, `restrictive`, or `nih_style`. |
| `tone_brief` | string | no | Short guidance on communication style for this funder. |
| `language_patterns` | string[] | no | Recurring phrases or framings preferred by this funder. |
| `notes` | string[] | no | Free-text notes about this funder relationship. |

**Policy profile meanings**:
- `permissive` — funder has no stated restrictions on AI tool use.
- `disclosure_required` — funder requires disclosure of AI use in proposals or funded work.
- `restrictive` — funder discourages or prohibits AI-generated content in proposals; human verification required.
- `nih_style` — follows NIH's specific detection-and-disqualification regime; see `funder-policy-compliance` skill.

---

### Proposal

Cardinality: zero or more per OKB. Stored under `proposals/<proposal-id>.yaml`.

Represents a single grant proposal submission and its post-award record.

**Required fields** (in addition to base): `funder_ref`, `title`, `submitted_at`, `status`, `amount_requested`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `funder_ref` | string | yes | ID of the FunderProfile this proposal was submitted to. Must point to an existing entity. |
| `title` | string | yes | Proposal title. |
| `submitted_at` | string (YYYY-MM-DD) | yes | Date of submission. |
| `status` | string enum | yes | `draft`, `submitted`, `under_review`, `awarded`, `declined`, or `withdrawn`. |
| `amount_requested` | number | yes | Amount requested in USD. |
| `amount_awarded` | number | no | Amount actually awarded; absent if not yet decided. |
| `program_refs` | string[] | no | IDs of Program entities this proposal covers. |
| `sections` | array of objects | no | Each: `section_type` (string), `content` (string), optional `author`, `ai_usage_log`. |
| `budget_ref` | string | no | Relative path to the budget spreadsheet. |
| `narrative_ref` | string | no | Relative path to the full narrative document. |
| `post_award` | object | no | Object with optional `notice_of_award` (string) and `reports` (string[]). |

**Referential integrity**: `funder_ref` must match the `id` of an existing FunderProfile entity. `program_refs` values must match existing Program entity IDs.

---

### OutcomesData

Cardinality: zero or more per OKB. Stored under `outcomes/<outcomes-id>.yaml`. Convention for ID: `<program-id>-<year>` (e.g. `youth-mentoring-2024`).

Represents de-identified, aggregate outcomes data for a program and period. All data in this entity must have passed through the `pii-deidentification` skill before being written to the OKB.

**Required fields** (in addition to base): `program_ref`, `period`, `indicators`.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `program_ref` | string | yes | ID of the Program entity these outcomes belong to. Must point to an existing entity. |
| `period` | string | yes | Reporting period (e.g. `2024`, `2024-Q1`, `2023-2024`). |
| `collection_method` | string | no | How data was gathered. |
| `verification_status` | string enum | no | `unverified`, `internally_verified`, or `third_party_verified`. |
| `indicators` | array of objects | yes | Minimum 1 indicator. Each: `name` (string, required), `value` (number or string, required), optional `denominator` (number or null), optional `disaggregation` (object, additionalProperties allowed). |

**PII rule**: outcomes data containing any beneficiary-identifying information must not be written to the OKB directly. Run all raw data through the `pii-deidentification` skill first. The OKB stores only aggregate, de-identified values.

---

## Versioning Rules

1. **Entity version** (`version` field): bump on any change to the entity's data fields. Use semantic versioning (`MAJOR.MINOR.PATCH`). Increment patch for minor corrections; minor for adding new fields or significant data updates; major for structural changes.
2. **OKB schema version** (`okb.yaml:schema_version`): bump only when the OKB schema itself changes (new entity type, new required field, removed field). Use `okb_version.py --bump patch|minor|major` to perform this bump.
3. **updated_at**: set to the current ISO 8601 datetime on every write.

---

## Referential Integrity Rules

The OKB maintains the following cross-entity references, all validated by `okb_validate.py`:

| Field | In Entity | Must Point To |
|-------|-----------|---------------|
| `program_ref` | OutcomesData | Program `id` |
| `funder_ref` | Proposal | FunderProfile `id` |
| `program_refs[]` | Proposal | Program `id`(s) |
| `program_refs[]` | Staff | Program `id`(s) |
| `source_proposal_ref` | BoilerplateBlock | Proposal `id` (soft reference; not validated for existence, to allow blocks that predate the proposal record) |

---

## Directory Layout (flat-file adapter)

```
<okb-root>/
  okb.yaml                    # control file
  organization.yaml           # Organization entity (exactly one)
  README.md                   # optional human-readable description
  programs/                   # Program entities
  staff/                      # Staff entities
  board/                      # Board entities
  boilerplate/                # BoilerplateBlock entities
  funders/                    # FunderProfile entities
  proposals/                  # Proposal entities
  outcomes/                   # OutcomesData entities
```

All YAML files under `<okb-root>/` (except `okb.yaml`) are treated as entity files by `okb_validate.py` and `okb_retrieve.py`. Do not place non-entity YAML files in subdirectories.
