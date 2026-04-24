# OKB Storage Adapters

The Organizational Knowledge Base (OKB) is adapter-agnostic by design. The schema
(`schemas/okb_entity.schema.json`) describes the data model; the adapter determines
where and how that data is stored. This document describes the three adapters
considered for the grantwriter plugin.

**v0.1 authoritative adapter: flat-file Markdown+YAML.**
SQLite and Notion-via-MCP are documented here for planning purposes but are not
implemented in v0.1.

---

## 1. Flat-File Markdown+YAML (Authoritative in v0.1)

### Overview

All OKB entities are stored as individual `.yaml` files in a directory tree.
Each file's name matches the entity's `id` field. The directory structure
mirrors the entity type taxonomy.

### Directory Layout

```
<okb-root>/
  okb.yaml                    # Control file: schema_version, created_at, last_version_bump
  organization.yaml           # Organization entity (exactly one)
  README.md                   # Optional human-readable description
  501c3-letter.md             # Optional 501(c)(3) placeholder or scan reference
  programs/
    <program-id>.yaml
  staff/
    <first-last>.yaml
  board/
    <first-last>.yaml
  boilerplate/
    <block-id>.yaml
  funders/
    <funder-id>.yaml
  proposals/
    <proposal-id>.yaml
  outcomes/
    <program-id>-<year>.yaml
```

### Control File (`okb.yaml`)

```yaml
schema_version: "1.0"
created_at: "2024-09-01T00:00:00Z"
last_version_bump: "2024-09-01T00:00:00Z"
```

`schema_version` tracks the OKB schema version (bumped with `okb_version.py`), not
the data version of any individual entity. `created_at` is set once at init and
never changed.

### Entity File Format

Each entity file is a valid YAML mapping. The top-level keys correspond to the
JSON Schema fields for that entity type. Example:

```yaml
id: ford-foundation
type: FunderProfile
version: 0.2.0
updated_at: "2024-08-01T00:00:00Z"
name: Ford Foundation
funder_type: foundation
priorities:
  - Reducing inequality
  - Economic justice
policy_profile: disclosure_required
```

### Naming Conventions

- All filenames: kebab-case, no uppercase, no spaces.
- Entity `id` must match filename stem exactly. `okb_validate.py` checks this.
- Program outcomes: `<program-id>-<period>.yaml` (e.g. `youth-mentoring-2024.yaml`).
- Staff and board: `first-last.yaml` (e.g. `maria-chen.yaml`).

### Script Inventory

| Script | Purpose |
|--------|---------|
| `scripts/okb_init.py <path>` | Scaffold a new OKB directory skeleton. |
| `scripts/okb_validate.py <path>` | Validate all entity files against the JSON Schema; check referential integrity. |
| `scripts/okb_retrieve.py --type T [--name N] [--tag T] [--json] --path P` | Filter and print entities. |
| `scripts/okb_version.py <path> [--bump patch\|minor\|major]` | Read or bump `schema_version` in `okb.yaml`. |

### Pros

- **Zero dependencies for storage.** Files live alongside other repo assets. No database server, no external service.
- **Git-native.** Entity changes are visible as diffs; history is the audit trail. Merge conflicts surface data inconsistencies.
- **Portable.** Move or copy the directory to migrate the OKB. No export step.
- **Human-readable.** Any team member can open and edit YAML files in a text editor.
- **Works offline.** No network required for reads or writes.
- **Composable with CI.** `okb_validate.py` can run as a pre-commit hook or GitHub Actions step.

### Cons

- **No concurrent writes.** Two writers editing the same file simultaneously will conflict. Acceptable for single-developer or small-team use; a problem for multi-user real-time editing.
- **No full-text search across entities.** Retrieval is by type, name substring, and tag. No vector embedding or full-text index in v0.1.
- **Manual schema migrations.** Adding a required field to the schema requires updating every entity file manually or via a migration script.
- **Scale ceiling.** With hundreds of boilerplate blocks or thousands of proposals, directory scanning becomes slow. Acceptable for the OKBs of organizations up to ~$20M budget; larger organizations should consider the SQLite adapter.
- **No access control.** All files readable/writable by anyone with filesystem access.

### Migration Path to SQLite

Run `okb_validate.py` to confirm flat-file OKB is clean, then use the SQLite
migration script described in Section 2 to ingest all entities into the database.
The flat-file directory can remain as a backup source-of-truth.

---

## 2. SQLite (Future Adapter — Not Implemented in v0.1)

### Overview

All OKB entities are stored in a single SQLite database file (`okb.db`). Each
entity type maps to a table. YAML files from the flat-file adapter can be ingested
via a migration script.

### Suggested Schema

```sql
-- Common columns shared by all entity tables
-- (implemented as a single denormalized table with a JSONB blob for entity-specific fields)

CREATE TABLE entities (
    id              TEXT PRIMARY KEY,
    entity_type     TEXT NOT NULL,
    version         TEXT NOT NULL,
    updated_at      TEXT NOT NULL,
    payload         TEXT NOT NULL,  -- full entity as JSON
    created_at_db   TEXT DEFAULT (datetime('now'))
);

CREATE INDEX idx_entity_type ON entities(entity_type);
CREATE INDEX idx_updated_at  ON entities(updated_at);

-- Full-text search index on key text fields
CREATE VIRTUAL TABLE entities_fts USING fts5(
    id,
    entity_type,
    name,
    canonical_text,
    bio,
    mission,
    description,
    content=entities,
    content_rowid=rowid
);
```

Optionally, create typed views for each entity type:

```sql
CREATE VIEW organizations AS
  SELECT id, json_extract(payload,'$.legal_name') AS legal_name,
         json_extract(payload,'$.mission') AS mission,
         payload
  FROM entities WHERE entity_type = 'Organization';

CREATE VIEW funder_profiles AS
  SELECT id, json_extract(payload,'$.name') AS name,
         json_extract(payload,'$.funder_type') AS funder_type,
         json_extract(payload,'$.policy_profile') AS policy_profile,
         payload
  FROM entities WHERE entity_type = 'FunderProfile';
```

### Migration from Flat-File

```python
# Pseudocode for migration script (not in v0.1)
import sqlite3, json, yaml
from pathlib import Path

def migrate(okb_path: Path, db_path: Path):
    conn = sqlite3.connect(db_path)
    conn.execute(CREATE_TABLE_SQL)
    for yaml_file in okb_path.rglob("*.yaml"):
        if yaml_file.name == "okb.yaml":
            continue
        data = yaml.safe_load(yaml_file.read_text())
        conn.execute(
            "INSERT OR REPLACE INTO entities(id,entity_type,version,updated_at,payload) VALUES(?,?,?,?,?)",
            (data["id"], data["type"], data["version"], data["updated_at"], json.dumps(data))
        )
    conn.commit()
    conn.close()
```

### Pros

- **Full-text search** via FTS5 index — retrieve boilerplate by keyword, not just tag.
- **Concurrent reads** — multiple processes can read simultaneously.
- **Faster at scale** — scanning 10,000 entities is faster via SQL than directory walk.
- **Atomic writes** — SQLite transactions prevent partial-write corruption.
- **Referential integrity** — can be enforced via foreign key constraints.

### Cons

- **Binary file** — not human-readable, not diff-friendly in git.
- **Additional tooling** — requires a migration script and a SQLite-aware adapter layer.
- **No native cloud sync** — sharing across team members requires syncing the `.db` file (e.g. via Dropbox, GitHub LFS, or a shared network drive).
- **Schema migrations** — ALTER TABLE operations are required when the OKB schema changes.

### When to Consider SQLite

Switch from flat-file to SQLite when:
- The OKB has more than 500 entities across all types.
- Multiple staff members write to the OKB simultaneously.
- Full-text search across boilerplate canonical text is needed.
- The organization wants to query OKB data from external tools (BI, reporting).

---

## 3. Notion-via-MCP (Future Adapter — Not Implemented in v0.1)

### Overview

Each OKB entity type maps to a Notion database. Reads and writes go through the
Notion MCP server (`@modelcontextprotocol/server-notion` or equivalent). Claude Code
interacts with Notion via MCP tool calls, enabling real-time collaborative editing
by development staff in a familiar interface.

### Required MCP Server

The Notion MCP server must be configured and running. Reference:
- `@modelcontextprotocol/server-notion` — official Notion MCP integration.
- Environment variable: `NOTION_API_KEY` — Notion internal integration token.
- Environment variable: `NOTION_OKB_ROOT_PAGE_ID` — the Notion page ID of the OKB root.

Each entity type maps to a Notion database identified by a page ID:

```
NOTION_DB_ORGANIZATION=<database-page-id>
NOTION_DB_PROGRAM=<database-page-id>
NOTION_DB_STAFF=<database-page-id>
NOTION_DB_BOARD=<database-page-id>
NOTION_DB_BOILERPLATE=<database-page-id>
NOTION_DB_FUNDER_PROFILE=<database-page-id>
NOTION_DB_PROPOSAL=<database-page-id>
NOTION_DB_OUTCOMES_DATA=<database-page-id>
```

### Notion Database Schema per Entity Type

Each Notion database must have the following property columns:

- `id` (Title) — kebab-case entity ID.
- `type` (Select) — entity type discriminator.
- `version` (Text) — semver string.
- `updated_at` (Date) — ISO 8601.
- Entity-specific properties as additional columns (Text, Number, Select, Multi-select, etc.).
- `payload_json` (Text) — full entity as JSON blob for round-trip fidelity.

### Read Pattern

```
Tool call: notion_mcp.query_database(
    database_id=NOTION_DB_FUNDER_PROFILE,
    filter={property: "name", text: {contains: "Ford"}}
)
```

### Write Pattern

```
Tool call: notion_mcp.create_page(
    parent={database_id: NOTION_DB_BOILERPLATE},
    properties={
        "id": {title: [{text: {content: "mission"}}]},
        "type": {select: {name: "BoilerplateBlock"}},
        ...
    }
)
```

### Pros

- **Collaborative editing** — development staff can edit funder profiles, boilerplate, and board lists directly in Notion without touching YAML files.
- **Richer UI** — Notion's rich text, relational properties, and gallery views are more accessible for non-technical users.
- **Real-time sync** — changes are immediately visible to all users with workspace access.
- **Existing Notion adoption** — many nonprofits already use Notion for knowledge management; this meets them where they are.

### Cons

- **External dependency** — requires Notion API access and a running MCP server. Network failure means OKB is inaccessible.
- **Cost** — Notion Business plan ($15+/month/user) required for API access at scale.
- **Schema drift** — Notion properties can be renamed or deleted by any workspace admin, breaking the OKB integration silently.
- **No local validation** — `okb_validate.py` cannot run directly against Notion without an export step.
- **MCP latency** — each read/write involves an HTTP round-trip; bulk operations are slow.
- **Data residency** — OKB data lives on Notion's servers (US by default); may conflict with client data agreements.

### When to Consider Notion-via-MCP

Use this adapter when:
- The primary users of the OKB are non-technical development staff who prefer a GUI over YAML files.
- The organization already has a Notion Business workspace.
- Real-time multi-user collaboration on funder profiles and boilerplate is a priority.
- A technical team member can maintain the MCP server and Notion database schema.
