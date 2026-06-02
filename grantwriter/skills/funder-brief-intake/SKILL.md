---
name: funder-brief-intake
description: This skill should be used when a foundation-outreach envelope from the npo-catalogue MCP is available, when the user says "ingest the outreach results", "build briefs from the candidate list", "queue the foundation matches for drafting", or after any structural-match query that returns candidate foundations needing to be turned into actionable writing input. Produces a per-candidate writing brief at <okb-root>/funders/<ein>-outreach-brief.json that downstream drafting skills consume in-context.
version: 0.2.0
---

# funder-brief-intake

## Overview

This skill ingests the JSON envelope emitted by the upstream `foundation-outreach`
skill in `npo-catalogue` (contract rev-2) and turns it into per-candidate **writing briefs** that
the proposal-drafting and funder-tone-adaptation skills consume directly. The envelope
is, by design, a writing brief in raw form: its high-leverage fields
(`web_enrichment.alignment_notes`, `prior_relationship.peer_grants_summary.example_purpose_text`)
are exactly the qualitative inputs a draft generator needs, but only if a consumer
projects them into named slots. That projection is what this skill does.

The envelope is consumed at contract **rev-2 (program-level enrichment)**: the funder's
offerings arrive as `web_enrichment.programs[]` (each with its own status, cap, window,
and mission-fit), and the host pre-computes `suggested_realistic_ask` (calibrated to the
best-fit program's cap, never to annual giving) plus an `application_path` naming the one
program to apply to. This skill carries all three into the brief so the drafter targets a
specific program at a realistic ask, and keeps `NONE`-fit programs visible as context.

The skill is structurally analogous to `rfp-analysis`: an external structured input
arrives, gets validated against a pinned JSON Schema, and emits a normalized artifact
that downstream skills can rely on. The contract is one-way and read-only against the
upstream MCP — this skill does not call the catalogue; the host orchestration is
responsible for producing the envelope and handing it in.

Every brief is a projection of one Candidate object into:

- **writing_slots** — opener framing, continuity hook, alignment phrases, required-section
  list, pre-submission checklist, submission format. These are what `proposal-drafting`
  reads when it generates a draft.
- **tone_seed** — vocabulary, thematic priorities, and a single corpus-source entry.
  `funder-tone-adaptation` folds these into its eventual VoiceBrief as one corpus among
  many.
- **provenance** — fetched URL, fetched-at timestamp, url_status. Lets consumers reason
  about freshness without re-fetching.

Briefs are written only for candidates whose `web_enrichment.url_status` is `live` or
`uninformative`. Everything else (`dead`, `wrong_target`, `not_yet_fetched`,
`recently_closed`, or any candidate with `web_enrichment: null`) is preserved in a
sidebar artifact so nothing is dropped. The full schema is documented at
`references/writing-brief-schema.md` and `schemas/outreach_writing_brief.schema.json`.

---

## When to Invoke

Invoke this skill when:

- The user supplies a foundation-outreach envelope JSON, mentions one by filename, or
  says "ingest the outreach results," "build briefs from the candidates," or
  "queue the foundation matches for drafting."
- The host orchestration just ran a structural-match query in `npo-catalogue` and
  produced an envelope: this skill is the next step before any drafting.
- A previous outreach run left candidates with `url_status: not_yet_fetched`, the host
  has now enriched them, and a refreshed envelope is available. This skill is idempotent
  on EIN — re-running overwrites the brief and updates `last_intake_at`.

Do not invoke this skill for:

- Calling the upstream MCP itself. This skill consumes envelopes; it does not produce them.
- Drafting narrative content. That is `proposal-drafting`'s job, which reads the brief
  this skill writes.
- VoiceBrief generation. The `tone_seed` is a partial input to `funder-tone-adaptation`,
  not a replacement for its corpus-indexing pipeline.

---

## Delegation to Upstream Skills

The source-of-truth for the envelope's shape is the `foundation-outreach` skill in
`npo-catalogue`, consumed at **contract rev-2 (program-level enrichment, 2026-06-01)**,
pinned to commit `2d20e25` (`DMG-Venture-Studio/npo-catalogue`, on `origin/main`).
The canonical contract memo is at
`npo-catalogue/docs/handoffs/2026-05-11-foundation-outreach-contract.md` (see its
"Schema revisions" section), with the rev-2 break described in
`npo-catalogue/docs/handoffs/2026-06-01-foundation-outreach-rev2-program-level.md`. The
mirror schema in this plugin (`schemas/outreach_envelope.schema.json`) tracks that
revision and carries the same constraints (`additionalProperties: false` everywhere, the
same enum values, the same nullability rules). rev-2 removed the flat `deadlines[]`,
replaced it with `programs[]`, and added `suggested_realistic_ask` + `application_path`.

When the upstream schema changes, the contract memo updates first; the schema in this
plugin is bumped in a tracked task, never silently. If stability matters to a host
deployment, pin both `npo-catalogue` and `grantwriter` to specific commit SHAs.

This skill does not delegate file I/O. The input is JSON, written by the upstream MCP
into the conversation context or onto disk — no `pdf` / `xlsx` / `docx` upstream-skill
wiring is required.

---

## Field→Action Mapping

This is the central table this skill makes operational. Every brief slot exists because
a human grant writer would ask for it before drafting:

| Envelope field | Brief slot | What the drafter does with it |
|---|---|---|
| `relationship_status` | `relationship_status` | Headline framing checked first — `existing` ("you've supported us before") vs `net_new` (first-time ask) |
| `structural_match.rationale` | `writing_slots.why_us_why_now` (seed) | Opening framing for "why us, why now"; establishes the foundation's track record |
| `web_enrichment.alignment_notes` | `writing_slots.why_us_why_now` (closer) + `writing_slots.alignment_phrases` + `tone_seed.vocabulary_preferred` | Current-priority phrases to mirror in narrative; vocabulary seed for tone adaptation |
| `prior_relationship.direct_grants[*].purpose_of_grant_text` | `writing_slots.continuity_hook` | Direct continuity hook — "you've supported us before, here's the next chapter" |
| `prior_relationship.peer_grants_summary.example_purpose_text` | `tone_seed.vocabulary_preferred` | Tone-and-format reference; mirrors the language the foundation has historically used |
| `structural_match.signals.sector_flags` | `tone_seed.thematic_priorities` | Ordered priorities the proposal narrative orients toward |
| `web_enrichment.suggested_realistic_ask` | `suggested_ask` | The ask amount, calibrated to the best-fit program's cap. Use this number directly; never derive an ask from annual giving. `is_current_cycle_open: false` ⇒ frame as a next-cycle ask |
| `web_enrichment.application_path` | `application_path` + `submit_by` | The specific program to apply to (name, window, portal, status). `submit_by` is the window when it is an ISO date |
| `web_enrichment.programs[]` | `programs` | Program menu, including `NONE`-fit programs kept as context only so the drafter sees the full picture and does not target an off-mission program |
| `web_enrichment.deadline_bucket` | `deadline_bucket` | Writing pipeline prioritization (program-derived upstream) — draft this week vs. queue for next cycle |
| `web_enrichment.submission.required_content` | `writing_slots.required_sections` | Deliverables checklist — defines drafting scope upfront |
| `web_enrichment.submission.ancillary` | `writing_slots.pre_submission_checklist` | Pre-submission task list — gates the timeline, not the draft |
| `web_enrichment.submission.format` + `portal_url` | `writing_slots.submission_format` + `portal_url` | Channel routing for the eventual submission |
| `web_enrichment.fetched_url` + `fetched_at` | `tone_seed.corpus_sources[0]` + `provenance` | Single `published_priorities` corpus entry plus freshness metadata |

The naive failure mode is treating the envelope as a flat data structure to render.
That leaves `alignment_notes` and `example_purpose_text` unused — the two
highest-leverage qualitative signals. This skill projects them into named slots so the
downstream consumer cannot accidentally miss them.

---

## Output Schema

The `OutreachWritingBrief` JSON shape in brief:

```json
{
  "funder_ein": "133957070",
  "funder_id": "ein:133957070",
  "relationship_status": "existing",
  "source_envelope_sha256": "...64-char hex...",
  "source_contract_ref": "npo-catalogue@2d20e25 / foundation-outreach",
  "intake_version": "0.2.0",
  "last_intake_at": "2026-05-09T12:00:00Z",
  "deadline_bucket": "open_90d_plus",
  "submit_by": "2026-09-15",
  "structural_score": 0.78,
  "suggested_ask": { "amount": 50000, "target_programs": ["Community Wellness Grants"], "basis": "...", "is_current_cycle_open": true },
  "application_path": { "program_name": "Community Wellness Grants", "window": "2026-09-15", "portal_url": "...", "status": "open" },
  "programs": [ { "program_name": "...", "status": "open", "max_award_amount": 50000, "application_window": "2026-09-15", "mission_fit": "STRONG" } ],
  "writing_slots": { "why_us_why_now": "...", "continuity_hook": "...", "...": "..." },
  "tone_seed": { "vocabulary_preferred": ["..."], "thematic_priorities": ["..."], "corpus_sources": [] },
  "provenance": { "fetched_url": "...", "fetched_at": "...", "url_status": "live" }
}
```

`suggested_ask` and `application_path` are `null` when upstream found no fitting program;
in that case `submit_by` is `null` and `programs` carries the off-mission menu as context.

Full field-by-field documentation: `references/writing-brief-schema.md`.
Bucket semantics and within-bucket sort: `references/bucket-and-routing.md`.

---

## Bucket Policy

Briefs are emitted in upstream order per candidate. The cross-candidate ordering is
captured in `<okb-root>/funders/_outreach-index.json`, which sorts by bucket precedence
then by `structural_score` descending. The bucket precedence is contract-defined and
must not be re-sorted by consumers:

1. `open_within_30d` — this week's drafting focus
2. `open_30_to_90d` — on-deck pipeline
3. `open_90d_plus` — plan-ahead pipeline
4. `rolling` — submit when ready
5. `invitation_only` — needs a warm intro, not a cold app
6. `recently_closed` — next-cycle planning

The full bucket taxonomy and routing rules are at `references/bucket-and-routing.md`.

---

## Self-Check Rules

Before any brief is written to `<okb-root>/funders/<ein>-outreach-brief.json`:

1. **The envelope must validate against `schemas/outreach_envelope.schema.json` with
   `FormatChecker` enabled.** Draft 7 `format` keywords (`date-time`, `uri`) are
   advisory by default and silently skipped without `FormatChecker`; the validator
   `scripts/outreach_envelope_validate.py` always enables it.
2. **The produced brief must validate against `schemas/outreach_writing_brief.schema.json`.**
   Same `FormatChecker` rule applies — uses the helper at `scripts/_outreach_utils.py`.
3. **`provenance.url_status` must be one of `live` or `uninformative`.** Any other
   status means the candidate is in the sidebar, not the brief output.
4. **`tone_seed.thematic_priorities` must be non-empty.** The schema enforces this;
   the helper falls back to a generic seed if upstream sector_flags is empty, but the
   common case is one priority per sector flag plus alignment-note themes.
5. **`source_envelope_sha256` matches the canonical-JSON hash of the source Candidate.**
   This lets downstream verify the brief corresponds to a specific upstream payload.
6. **The ask is the program cap, never annual giving (rev-2).** `suggested_ask` is carried
   verbatim from `web_enrichment.suggested_realistic_ask`; the skill never computes an ask
   from a foundation's annual-giving total. When no fitting program exists, `suggested_ask`
   and `application_path` are `null` and the drafter must not invent an amount.

Any validation failure halts the run before any file is written. The orchestrator
script `scripts/writing_brief_emit.py` reports the offending JSON path on stderr.

---

## Hand-Off

After all briefs are emitted:

1. **Hand off to `proposal-drafting`** for any candidate whose brief is to be drafted
   this cycle. The drafter reads `writing_slots` plus the brief's `tone_seed` directly,
   passed in-context. The drafter does not re-sort; it consumes the bucket order from
   `_outreach-index.json`.
2. **Hand off to `funder-tone-adaptation`** before tone adaptation begins. The
   tone-adaptation skill picks up `tone_seed.corpus_sources[]` as one corpus entry
   alongside whatever else the OKB has indexed for this funder. It does not consume
   the brief as a VoiceBrief; it uses the seed.
3. **Hand off to `compliance-reporting`** for any custom-foundation report template
   that needs the foundation's ancillary deliverable list. Read
   `writing_slots.pre_submission_checklist` for board resolutions, audit attachments,
   and fiscal-sponsor letters.

For candidates without a curated `<okb-root>/funders/<ein>.yaml`, this skill writes a
`FunderProfile` stub at the same path. The stub satisfies the OKB entity schema with
conservative defaults (`policy_profile: restrictive`, `name: "Foundation EIN <ein>"`)
and a single note flagging it as stub. See `references/foundation-profile-bridging.md`
for the migration path from stub to curated profile.

---

## Bundled Resources

### References
- `references/writing-brief-schema.md` — Field-by-field documentation of the OutreachWritingBrief schema including the canonical field→action table.
- `references/bucket-and-routing.md` — Bucket semantics, within-bucket sort rules, URL-status taxonomy, sidebar policy.
- `references/foundation-profile-bridging.md` — How the FunderProfile stub is generated, when it is preserved, migration path to a curated profile.

### Examples
- `examples/sample-outreach-envelope.json` — Input fixture mirroring the contract memo's lazy-enrichment example: one live + one not_yet_fetched + one dead candidate, grounded in Harborline Community Services.
- `examples/sample-writing-brief.json` — Output: the live candidate's brief.
- `examples/sample-writing-brief.md` — Human-readable summary mirror of the JSON brief.
- `examples/sample-outreach-sidebar.json` — Output: the two non-live candidates routed to the sidebar.
- `examples/sample-funder-profile-stub.yaml` — Output: the FunderProfile stub written for the live candidate's EIN.

### Scripts
- `scripts/outreach_envelope_validate.py` — Validate an envelope against the pinned schema with `FormatChecker` enabled.
- `scripts/writing_brief_emit.py` — Orchestrator: validate, partition, project, validate output, write briefs + stubs + index + sidebar.
- `scripts/funder_profile_stub.py` — Generate a minimal OKB FunderProfile stub when no curated profile exists for an EIN.
- `scripts/_outreach_utils.py` — Shared helpers (hashing, bucket sort, phrase extraction, sector-flag prose, schema location, sidebar building).
- `scripts/_build_examples.py` — Deterministic fixture regenerator. Run when example content changes; outputs are byte-stable across runs.

---

## HITL Gate

Briefs are an input artifact for drafting, not a final-output artifact. The HITL gate
here is lighter than the one on `rfp-analysis`: the brief itself is a projection of
contract-validated data, not a heuristic extraction, so silent failure is unlikely.
However, the following items should be surfaced to the user before any brief is used
for actual drafting:

1. **Sidebar candidates** — the user should see what was routed to the sidebar and why,
   so dead-URL or recently-closed candidates can be picked up via an alternate path
   (direct contact, next-cycle planning) rather than silently abandoned.
2. **FunderProfile stubs written** — each stub is a placeholder. The user should know
   which EINs now have stubs in the OKB and confirm whether each warrants curation
   into a real FunderProfile.
3. **Briefs with empty `alignment_phrases`** — when alignment_notes is present but the
   phrase extractor returned nothing, the tone seed lacks vocabulary. The user can
   either rewrite alignment_notes on the upstream side or supply phrases manually.
4. **Briefs with `continuity_hook: null` but `prior_relationship` non-null** — happens
   when direct_grants is empty or every entry's `purpose_of_grant_text` is null. The
   peer relationship is still real and should be acknowledged in the opener even
   though the continuity hook is absent.
5. **Briefs with `writing_slots.required_sections_complete: false`** — homepage fetch
   did not disclose application requirements, so the drafting scope is unknown. Before
   drafting, either prompt the host to re-enrich this candidate against program-page
   URLs, or prompt the user to confirm requirements via direct contact with the
   foundation. Drafting against an unknown scope produces a draft that may match
   neither what the foundation wants nor any standard format.
6. **Briefs with `suggested_ask.is_current_cycle_open: false`** — the best-fit program is
   currently closed. The brief is still useful for next-cycle planning, but it must not be
   submitted this cycle. Surface the `application_path.status`/`window` so the user can
   schedule the ask rather than send it now.
7. **Briefs with `suggested_ask: null`** — the live page surfaced only off-mission programs
   (every `programs[]` entry is `mission_fit: NONE`, kept as context). There is no realistic
   ask to make; route to the user for a judgment call rather than targeting an off-mission
   program or back-deriving an amount.

Record the user's confirmation in the session log. Do not consume briefs marked for
review without explicit go-ahead. This gate exists because downstream drafting allocates
narrative emphasis based on the brief; errors here shape every drafted paragraph.
