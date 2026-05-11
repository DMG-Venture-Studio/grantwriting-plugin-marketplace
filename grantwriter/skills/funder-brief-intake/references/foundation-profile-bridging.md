# Bridging an outreach hit into the OKB FunderProfile

This reference documents how this skill bridges a foundation discovered through the
upstream `foundation-outreach` MCP into the OKB's FunderProfile entity model. The
bridging matters because every downstream funder-aware skill — `funder-tone-adaptation`,
`funder-policy-compliance`, `boilerplate-management`, `proposal-drafting` — looks
up funders by their OKB id. A candidate without any OKB representation is
invisible to those skills, so an outreach hit needs a profile (even a placeholder
one) before drafting can proceed.

The bridge is opinionated: a minimal stub is written when no curated profile exists,
and an existing profile is never overwritten. The user is the only path that
promotes a stub into a fully-curated FunderProfile.

## When a stub is written

The orchestrator at `scripts/writing_brief_emit.py` checks, for each emitting
candidate, whether `<okb-root>/funders/<ein>.yaml` exists. If it does, the stub is
not written and a `SKIP` line is logged. If it does not, `scripts/funder_profile_stub.py`
generates a minimal FunderProfile dict and writes it to that path.

The check uses the EIN-keyed filename, not a slug. Curated profiles tend to use
slugs (`ford-foundation.yaml`, `pacific-coast-community-foundation.yaml`), and the
two filename namespaces deliberately do not collide. A user who curates a profile
slug-side does not have to also remove an EIN-side stub for the curation to take
effect — but the stub will remain on disk as a historical record of the outreach
intake. To clean up, the user can delete the stub file directly. Future versions
might add an index that maps EINs to slugs and prunes stubs when a curated profile
covers the same EIN, but v0.1 keeps the layout deliberately simple: one EIN, one
stub file, until a human acts.

## Stub field mapping

The stub satisfies all eight required fields of
`schemas/okb_entity.schema.json#FunderProfile`. Mapping:

| Stub field | Source | Notes |
|---|---|---|
| `id` | `ein:<ein>` | The `ein:` prefix prevents id collision with slug-based curated profiles |
| `type` | `"FunderProfile"` | Schema discriminator |
| `version` | `"0.1.0"` | Stub version, distinct from intake_version |
| `updated_at` | UTC now (deterministic with `--now-iso`) | ISO 8601 UTC; matches the rest of the OKB datetime convention |
| `name` | `"Foundation EIN <ein>"` | Fallback because the upstream contract does not carry a foundation display name in v0.1. A curated profile must replace this with the real name. |
| `funder_type` | `"foundation"` | Hardcoded; the upstream MCP is foundation-scoped. Federal/state/corporate funders come through different paths. |
| `priorities` | `sector_flags` translated to prose phrases | `grants_to_health` → `"health care and health equity"`, etc. The `sector_flag_to_priority` helper carries the mapping; unknown flags fall back to a slug-prettified form. |
| `policy_profile` | `"restrictive"` | Safe default for unknown foundations. A curated profile may downgrade to `disclosure_required` or `permissive` once the funder's actual AI-use policy is known. |

Optional fields the stub includes when present in the upstream payload:

- `tone_brief` — set to `web_enrichment.alignment_notes` verbatim. This gives
  `funder-tone-adaptation` an immediate seed even before a curated voice brief is
  available.
- `past_awards[]` — populated from `prior_relationship.direct_grants[]`, with each
  grant mapped to `{year, amount_awarded, project_title}`. A grant with a null
  `purpose_of_grant_text` gets the placeholder `"Purpose not stated in 990"` so
  the schema requirement `project_title` is satisfied.
- `contact.url` — set to `web_enrichment.fetched_url` when the URL is present.
  Gives `compliance-reporting` and other consumers a starting URL even if no
  contact name/email is known.

Always-included scaffolding:

- `notes[]` carries a single human-readable warning: "Auto-generated stub from
  funder-brief-intake. Replace with a curated FunderProfile before relying on this
  for tone adaptation or compliance." This is the user-facing signal that the
  profile is provisional.

## What the stub does NOT carry

The stub deliberately omits:

- `past_declines` — outreach has no signal here, and inferring "no recent grant
  found" as a decline would be wrong (more often it just means peer matching
  didn't surface a relevant grant).
- `avg_grant_size` — direct_grants is too small a sample, and peer_grants_summary
  aggregates across peer NPOs that may not resemble the target. Curated profiles
  should fill this in from a wider 990 scan.
- `language_patterns[]` — this is the curated VoiceBrief's domain. The
  alignment_notes go into `tone_brief` (free-text) rather than into a structured
  patterns list because v0.1 does not have a reliable way to break alignment_notes
  into pattern atoms.
- `contact.name`, `contact.email`, `contact.phone` — the upstream contract does
  not carry these. A user curating the profile fills them in from external
  research (the foundation's contact page, prior correspondence, an introduction).

The omitted fields are *optional* in the OKB FunderProfile schema, so the stub
validates without them. A curated profile can add them later without bumping the
stub's structure.

## When a stub is preserved (never overwritten)

The skill is conservative: it never overwrites an existing
`<okb-root>/funders/<ein>.yaml`. This is true whether the file is a stub from a
prior intake run or a hand-curated profile.

The reasoning: a stub may have been edited by a user to add real fields, and a
hand-curated profile is by definition not safe to overwrite. The orchestrator logs
a `SKIP` line when it finds an existing file. To explicitly refresh a stub from a
new envelope, the user can delete the file and re-run intake.

## Migration: stub → curated profile

The expected workflow for promoting a stub to a curated profile:

1. The user sees a brief in the index (`_outreach-index.json`) and decides the
   foundation is worth pursuing. They open the stub at
   `<okb-root>/funders/<ein>.yaml`.

2. The user replaces fields with researched content:
   - `name` becomes the real foundation name.
   - `priorities` are rewritten from the foundation's own published priorities
     (not the inferred sector_flags translation).
   - `policy_profile` is set based on the foundation's AI-use policy.
   - Optional fields (`avg_grant_size`, `language_patterns`, full `contact{}`)
     are added.

3. The user changes `id` from `ein:<ein>` to a slug like `pacific-coast-community-foundation`.
   This is the marker that the profile is curated rather than stub.

4. The user moves the file from `<ein>.yaml` to `<slug>.yaml` to match the existing
   curated-profile naming convention. The brief still works — the
   `funder_id` field in the next intake run will be updated to point at the
   curated slug instead of `ein:<ein>` because the orchestrator can look up curated
   profiles by EIN at intake time. (Note: in v0.1, the orchestrator does not do
   this lookup. The `funder_id` field is always `ein:<ein>` until manually
   reconciled. A future version will add the EIN→slug index.)

5. The next intake run preserves the curated file (a stub of the same EIN would
   have been written had the curated file not existed; since it does, the
   orchestrator SKIPs).

This workflow is intentionally manual. v0.1 does not automate stub-to-curation
because the curated content (the real name, real priorities, real policy_profile)
cannot be derived from the upstream envelope. Automating it would produce
plausible-but-wrong profiles that drift from reality.

## Validation guarantee

Every stub validates against `okb_entity.schema.json` before being written. The
validator at `scripts/_outreach_utils.py:validate_against` uses `Draft7Validator`
with `FormatChecker` enabled, so format keywords (`date-time`) are enforced rather
than silently passed. A stub that would not validate (which should not happen given
the field mapping, but a regression could cause it) halts the intake run before
any file is written. The brief that triggered the stub is also not written, so the
OKB never ends up in a state where a brief references a non-existent or
schema-invalid stub.

## Variant foundation types

The upstream contract is foundation-scoped but the `is_*_foundation` signal flags
distinguish three variants: family, corporate, and community foundations. The stub
generator does not encode the variant in the FunderProfile because the OKB schema's
`funder_type` enum has a single `foundation` value plus a separate
`community_foundation` value, no dedicated `family_foundation` or
`corporate_foundation` entries.

The variant signal is preserved in `priorities[]` instead: a candidate with
`is_corporate_foundation: true` will have `"corporate-foundation giving"` appended
to its priorities by the sector-flag translation. A curated profile can move this
to a richer field structure later (e.g., a new `funder_subtype` field if the OKB
schema gains one) without losing the original signal — the priorities entry stays
until the user removes it during curation.

For `is_community_foundation: true`, a future version of this skill may set
`funder_type: community_foundation` directly rather than `foundation`. v0.1 plays
it safe with `foundation` so the stub is always conservatively typed; a curated
profile can promote to `community_foundation` when the user verifies.

## Filename namespace concerns

The funders directory mixes two filename conventions: slug-based curated profiles
(`ford-foundation.yaml`) and EIN-based stubs (`133957070.yaml`). The two namespaces
are disjoint because slugs are alphanumeric-with-dashes and EINs are nine digits.
The orchestrator only ever writes to the EIN-based namespace. A user curating a
profile is responsible for choosing a slug that does not collide with another
curated profile.

The cost of mixing namespaces is that a directory listing of `funders/` shows
both stub and curated files without an obvious visual distinction. In practice
this is acceptable in v0.1 because the volume is small (a few hundred funders at
most for any single NPO's OKB). A v0.2 may add a `_stubs/` subdirectory to
physically separate provisional records from curated ones; the migration would be
transparent to consumers because lookup is by content id, not by path.

## OKB write-through workflow

This skill writes directly into the OKB filesystem rather than going through a
proxy. The OKB layout is already file-based (boilerplate blocks at
`boilerplate/<block-id>.yaml`, organization at `organization.yaml`), and adding a
service layer for stub writes would be inconsistent.

The `--okb-root` argument is resolved with `Path.resolve()` and confirmed to be an
existing directory before any write occurs. Path traversal (`..` segments) is
refused as defense in depth per CLAUDE.md. The skill writes only to
`<okb-root>/funders/` and never traverses out of it; the test
`test_path_traversal_rejected` exercises this guard.

The orchestrator does not commit to git or trigger external sync. Whether the OKB
is git-tracked is a deployment decision; if it is, the user commits stub writes
separately. A future version may wire this into the
`organizational-knowledge-base` skill's write-through workflow.

## Interaction with funder-tone-adaptation

The stub's `tone_brief` field is plain text carrying upstream `alignment_notes`
verbatim. This is not a VoiceBrief — VoiceBrief is a separate, richer artifact at
`<okb-root>/funders/<funder-id>-voice-brief.json` when one exists. The
tone-adaptation skill consults both: a VoiceBrief takes precedence for tone
shifts, and the FunderProfile's `tone_brief` plus `language_patterns[]` (when
curated) is consulted as supplementary context.

The stub's `tone_brief` is therefore a low-priority signal — useful when no
VoiceBrief has been built yet, ignored when one has. The brief's `tone_seed` is a
higher-priority signal because it explicitly targets the tone-adaptation skill's
corpus-indexing input with a typed `corpus_sources` entry the existing
`funder_corpus_indexer.py` script ingests directly. The two signals are
complementary, not redundant: `tone_brief` is for ad-hoc prose use;
`tone_seed.vocabulary_preferred` is for structured corpus indexing. A curated
profile typically replaces both — a VoiceBrief is built from a real corpus, and
`tone_brief` is replaced with `language_patterns[]`.
