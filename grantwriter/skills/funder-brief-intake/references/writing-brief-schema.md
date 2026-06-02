# OutreachWritingBrief — field-by-field reference

This document is the prose companion to `schemas/outreach_writing_brief.schema.json`.
Where the schema enforces structure (`additionalProperties: false`, type constraints,
enums, required fields), this reference explains why each field exists, what value
shape is expected, and how the field maps back to the upstream `foundation-outreach`
contract from `npo-catalogue` (rev-2, program-level enrichment).

The brief is the product of one Candidate object's projection. Each candidate whose
`web_enrichment.url_status` is `live` or `uninformative` produces one brief, written
to `<okb-root>/funders/<ein>-outreach-brief.json`. Non-emitting candidates are routed
to the sidebar — see `references/bucket-and-routing.md`. The brief is meant to be
consumed in-context by downstream drafting skills, not parsed by a UI.

## Top-level identity

### `funder_ein` (string, pattern `^[0-9]{9}$`)

Nine-digit EIN with no hyphen, mirroring the upstream contract's convention. This is
the canonical key under which the brief is stored on disk (`<ein>-outreach-brief.json`)
and the key referenced from the sidebar and the bucket-ordered index. The OKB
`Organization` schema uses hyphenated EINs (`XX-XXXXXXX`); briefs deliberately do not
match that style because the upstream contract is hyphen-free and translating would
introduce a coupling point where one schema's drift could silently break the other.

### `funder_id` (string)

The OKB FunderProfile id this brief maps to. When no curated profile exists yet, this
falls back to `ein:<ein>` — the same value the stub generator writes into the OKB.
Once a human curates a FunderProfile with a meaningful slug (e.g., `ford-foundation`),
this field is updated on subsequent intakes so downstream skills find the curated
profile instead of the stub. The `ein:` prefix avoids any collision with slug-based
ids in the funders directory.

### `source_envelope_sha256` (string, pattern `^[0-9a-f]{64}$`)

SHA-256 hex digest of the canonical JSON of the source Candidate object. "Canonical
JSON" means sorted keys, UTF-8, and `(",", ":")` separators — the helper at
`scripts/_outreach_utils.py` does this consistently. This field lets a consumer
verify the brief was generated from a specific upstream payload; if the upstream MCP
re-runs and emits a Candidate with the same structural data but a different
`fetched_at`, the hash changes, and downstream can decide whether to refresh the
draft. Without this digest, a brief is just dated metadata; with it, the brief is
cryptographically tied to its source.

### `source_contract_ref` (string)

Free-text reference to the upstream contract version, pinned to a npo-catalogue commit
SHA, e.g. `"npo-catalogue@2d20e25 / foundation-outreach"` (rev-2). This is the pinning mechanism: the
contract memo at `npo-catalogue/docs/handoffs/2026-05-11-foundation-outreach-contract.md`
is the source of truth, and this field declares which version of that memo the brief
was produced against. When the upstream contract evolves, this string changes; old
briefs in the OKB still carry the older ref so historical reasoning remains intact.

### `intake_version` (string, semver `^\d+\.\d+\.\d+$`)

Semantic version of the `funder-brief-intake` skill that produced this brief. Bumps
when the projection logic changes — e.g., a smarter phrase extractor, a new writing
slot, a deprecated field. Consumers that need to reason about brief vintage check
this field; the schema version is implicit in the `intake_version` since both ship
together.

### `last_intake_at` (string, RFC 3339 datetime in UTC)

ISO 8601 datetime in UTC when this brief was produced or refreshed. The skill is
idempotent on EIN — re-running intake against an updated envelope overwrites the
brief and bumps this timestamp. The pattern enforces a strict format
(`YYYY-MM-DDTHH:MM:SSZ` or with offset) so consumers can sort briefs by freshness
without parsing variants.

## relationship_status

### `relationship_status` (enum: `existing` | `net_new`)

Verbatim from upstream `Candidate.relationship_status` (rev-1 gate, always present).
This is the first thing the drafter checks: `existing` means the EIN-matched gate
found a prior direct grant (`prior_relationship.direct_grants` is non-empty) and the
opener should be "you have supported us before, here is the next chapter"; `net_new`
means no EIN-matched direct grant in either direction and the framing is a first-time
ask. Trust this over a name match — the gate resolves fiscal-sponsor and DBA cases
that string matching misses.

## Program path and ask (rev-2)

rev-2 of the contract replaced the flat `deadlines[]` with per-program intelligence.
The host selects a single best-actionable program and pre-computes the ask and path;
the brief carries them so the drafter targets one named program at a realistic amount.

### `deadline_bucket` (enum)

One of the six contract-defined buckets. See `references/bucket-and-routing.md` for
full taxonomy. Derived upstream from the **best-actionable-program** selection (a
funder whose mission-fitting programs are all closed buckets as `recently_closed`
even if an off-mission program is open). Carries through from
`web_enrichment.deadline_bucket` verbatim except when that field is null (which can
happen for `uninformative` URLs); in that fallback case the bucket defaults to
`rolling` so the schema enum is satisfied without surfacing the candidate as urgent.

### `submit_by` (string|null, ISO date)

The selected program's application window, taken from `application_path.window`, when
that window is an exact ISO date (`YYYY-MM-DD`). Null when there is no fitting program,
or when the window is rolling, invitation-only, or a descriptive-only window like
"Q3 2026". Consumers use this to drive calendar surfaces; the bucket is the coarse
sort, `submit_by` is the fine sort within a bucket.

### `suggested_ask` (object|null)

Verbatim from `web_enrichment.suggested_realistic_ask`. Carries `amount` (the selected
program's cap — **never** funder annual giving), `target_programs`, a human-readable
`basis`, and `is_current_cycle_open`. The drafter uses `amount` directly as the request
size. When `is_current_cycle_open` is `false`, the best-fit program is closed and the
brief is a next-cycle plan, not a this-cycle submission. `null` when the live page
surfaced no fitting program — there is no realistic ask, and the drafter must not
back-derive one from giving totals.

### `application_path` (object|null)

Verbatim from `web_enrichment.application_path`: `program_name`, `window`, `portal_url`,
`status`. Names the one program to apply to, so the drafter targets a specific program
rather than the funder at large. `null` when no fitting program exists.

### `programs` (array)

The program menu projected from `web_enrichment.programs[]`, one entry per program with
`program_name`, `status`, `max_award_amount`, `application_window`, `reopens`, and
`mission_fit`. `reopens` carries the next-cycle date for `closed_until` programs (null
otherwise), so a drafter can judge whether a closed program is worth waiting for.
`NONE`-fit programs are deliberately **retained as context only** — the drafter sees the
full menu and can confirm it is not mistakenly targeting an off-mission program (the
failure rev-2 was designed to prevent: an ask aimed at an open-but-off-mission program).
Empty when upstream surfaced no programs.

### `structural_score` (number, 0.0–1.0)

Verbatim copy of `structural_match.score`. Used to break ties within a deadline
bucket. The contract does not commit to a particular scoring scheme — only that
higher means better — so consumers should treat this as a ranking signal, not a
probability.

## writing_slots

This is the field-to-action projection from the contract memo, materialized as named
slots. Each slot is what a downstream draft generator reads when it allocates words,
chooses framing, or routes a section.

### `why_us_why_now` (string, non-empty)

Concatenation of `structural_match.rationale` and `web_enrichment.alignment_notes`
when both are present, falling back to either alone, with a final minimal-anchor
fallback if both are empty (which should be rare for an emitted brief). The expected
use is as the seed for the proposal's opening paragraph: rationale establishes the
foundation's track record with peer NPOs, and alignment_notes pins down the
current-year priority match. The drafter is not required to use this verbatim — it
should rewrite into proposal voice — but the brief tells it what to say.

### `continuity_hook` (string|null)

The `purpose_of_grant_text` of the most recent prior direct grant. Null when there
are no prior direct grants (first-time relationship is normal — `prior_relationship`
can still be non-null with peer-grants but no direct history). When present, this is
the "you have funded us before, here is what came next" framing. The drafter folds
this into the opener as a continuity line; absent that, the opener relies on
structural-match rationale alone.

### `alignment_phrases` (array of strings)

Noun-phrase-ish extractions from `alignment_notes`. The helper prefers quoted phrases
(`'place-based wellness'` from the contract example) because the upstream MCP tends
to mark verbatim foundation priority terms that way. When no quotes are present, it
falls back to comma-split fragments with at least two alphabetic words. The list is
deduplicated, order-preserving. These are the phrases the proposal narrative should
literally mirror — they are not paraphrases, they are the foundation's own language.

### `required_sections` (array of strings)

Verbatim copy of `web_enrichment.submission.required_content`. Defines the drafting
scope: only draft these sections, in this order. If the foundation says "LOI (2
pages max), Project budget, Most recent 990," the drafter does not invent a Theory
of Change section just because the OKB has one. The brief is the scope contract.

### `required_sections_complete` (boolean)

Signals whether `required_sections` is authoritative. The contract memo's Sample 1
commentary highlights why this matters: a foundation's homepage often does not
disclose application requirements, so a homepage-only fetch returns
`submission.required_content: []` even though the foundation does have a defined
application format. Treating that empty list as "no requirements" misleads the
drafter into producing no scope; treating it as "scope unknown" prompts a follow-up
fetch of program pages.

Decision table:

| `url_status` | `required_content` | `required_sections_complete` | Meaning |
|---|---|---|---|
| `live` | non-empty | `true` | Scope is what's listed; draft these sections |
| `live` | empty | `false` | Homepage didn't disclose; fetch program pages or ask user for direct contact |
| `uninformative` | empty | `true` | Foundation page is correct but discloses nothing; additional fetches will not help; ask user for direct contact |
| `uninformative` | non-empty | `true` | Unusual but valid — uninformative URL still surfaced some requirements |

Drafters MUST check this boolean before consuming `required_sections`. An empty
list with `required_sections_complete: true` is a genuine zero-section requirement
(rare — typically invitation-only funders that surface no application format at
all). An empty list with `required_sections_complete: false` is a TODO: do not
draft against it.

### `pre_submission_checklist` (array of strings)

Verbatim copy of `web_enrichment.submission.ancillary`. These gate the timeline,
not the draft. Board resolutions, fiscal-sponsor letters, and audit attachments are
items the user must produce alongside the narrative — they are not drafted by
`proposal-drafting`. The `compliance-reporting` skill consumes this list when it
generates a custom-foundation submission checklist.

### `submission_format` and `portal_url`

Channel routing. `submission_format` is one of `online_portal`, `email`, `mail`,
`unknown`. `portal_url` is non-null only when `submission_format == "online_portal"`
and the upstream contract supplied a URL. Drafting does not depend on these; they
are routing metadata for the eventual submission step.

## tone_seed

A partial input to `funder-tone-adaptation`'s eventual VoiceBrief. The
`tone_seed` does not validate as a VoiceBrief — VoiceBrief requires 11 fields
including `register`, `sentence_length_target`, `evidence_style`, and `intensity`
that the upstream contract does not provide. Instead, the tone-adaptation skill
folds the seed in as one corpus source alongside its other ingest pipelines.

### `vocabulary_preferred` (array of strings)

Phrases lifted from `alignment_notes` and `peer_grants_summary.example_purpose_text`.
Deduplicated, order-preserving. These are vocabulary candidates, not authoritative —
the tone-adaptation skill validates them against its corpus index before promoting
to a VoiceBrief's `vocabulary.preferred[]`. The expectation is that 60–80% of these
phrases survive corpus validation; the rest are dropped because they appear too
infrequently to be a tone signal.

### `thematic_priorities` (array of strings, minItems 1)

Ordered priorities. Composition: sector_flags translated to human-readable phrases
first, then alignment_phrases as secondary themes. Schema requires at least one
entry — the helper falls back to a generic seed if upstream sector_flags is empty,
but well-formed envelopes always carry sector flags so this is a defensive measure
rather than a routine path.

### `corpus_sources` (array of objects)

At most one entry in v0.1: when `web_enrichment.fetched_url` and `fetched_at` are
both present, the seed carries a single `published_priorities` corpus source pointing
at the fetched URL. This matches one of the existing enum values in
`schemas/voice_brief.schema.json#corpus_sources.type`, so the tone-adaptation
skill's corpus indexer ingests it without special-casing. When no URL is available
(e.g., `url_status == "uninformative"` and the fetched_url is null), the array is
empty.

## provenance

### `fetched_url` and `fetched_at`

Verbatim copies of `web_enrichment.fetched_url` and `fetched_at`. Provide freshness
metadata so consumers can decide whether to refresh a brief without re-running the
upstream MCP. A brief older than the foundation's typical refresh cadence (often
quarterly) should be re-validated before drafting.

### `url_status` (enum: `live` or `uninformative`)

The schema constrains this to `live` or `uninformative` because briefs are only
emitted for those statuses. Any other status — `dead`, `wrong_target`,
`not_yet_fetched`, `recently_closed` — routes the candidate to the sidebar
(`<okb-root>/funders/_outreach-sidebar.json`) without producing a brief. This
distinction matters for downstream: a brief in hand means the foundation page was
fetchable; the sidebar means it was not.

## Schema discipline notes

- `additionalProperties: false` at every nested object level, matching the grantwriter
  schema convention. New fields require a schema bump, not a silent addition.
- `format` keywords (`date-time`, `uri`) are present alongside `pattern` regexes.
  Validators must use `Draft7Validator(schema, format_checker=FormatChecker())` —
  per CLAUDE.md, format keywords are advisory by default and silently skipped without
  `FormatChecker`. The validator at `scripts/_outreach_utils.py:validate_against`
  always enables it.
- Nullability is explicit: nullable fields use `["string", "null"]` (or similar)
  rather than omitting the field. This matches the upstream contract style and keeps
  the JSON shape stable across candidates with different enrichment outcomes.
