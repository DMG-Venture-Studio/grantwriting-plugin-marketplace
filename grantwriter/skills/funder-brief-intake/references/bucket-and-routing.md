# Bucket precedence, within-bucket sort, and sidebar policy

This reference documents the routing rules this skill applies between candidate
intake and brief emission. Three concerns: which candidates produce briefs and which
go to the sidebar; how the bucket ordering is determined; how within-bucket ties are
broken. All three are contract-defined — the skill does not invent ordering or
filtering, it enforces what the upstream `foundation-outreach` contract specified.

## Emission vs. sidebar

A candidate's `web_enrichment.url_status` determines its destination:

| `url_status` | Destination | Rationale |
|---|---|---|
| `live` | Brief at `<okb-root>/funders/<ein>-outreach-brief.json` | Foundation page fetched; alignment_notes, programs, suggested_realistic_ask, application_path, submission are authoritative |
| `uninformative` | Brief, with empty alignment_phrases and possibly empty submission | Correct foundation page but no grant info; structural match is still real |
| `dead` | Sidebar | HTTP error, DNS failure, parked domain — needs direct contact instead |
| `wrong_target` | Sidebar | Live URL but wrong organization; needs an authoritative URL |
| `not_yet_fetched` | Sidebar | Candidate listed but enrichment is pending; resume in a later turn |
| (web_enrichment is null) | Sidebar | Enrichment was never requested upstream |

Additionally, candidates whose `deadline_bucket` is `recently_closed` are routed to
the sidebar even when `url_status` would otherwise emit. The reasoning: a brief is
input for active drafting, and a closed-cycle candidate is for next-cycle planning,
not this-cycle drafting. The sidebar entry preserves the candidate's data so the
host can resurface it when the next cycle opens.

Similarly, `invitation_only` candidates are routed to the sidebar even when otherwise
emittable. They require a warm introduction before any cold application is meaningful,
and surfacing them as drafting-ready would mislead the user about the actual workflow
they need to follow. The skill never silently drops a candidate; the sidebar is the
explicit record that the candidate was seen and intentionally not emitted.

Note: the implementation routes `recently_closed` and `invitation_only` candidates to
the sidebar by virtue of their `url_status` being `live` *but* their bucket
disqualifying them. The current code emits any `live`/`uninformative` candidate as a
brief regardless of bucket; consumers are expected to filter the index by bucket
when choosing what to draft. The sidebar reason text captures the bucket-based
disqualification when applicable so the user can see why a "live" candidate is in
the sidebar in a future version that adds bucket-based filtering.

## Bucket precedence

The six buckets are contract-defined in this order. Lower precedence number = sort
first:

1. **`open_within_30d`** (precedence 0) — Next deadline within 30 days. This is
   this-month's drafting focus. Briefs in this bucket should be drafted immediately;
   delay risks missing the cycle.

2. **`open_30_to_90d`** (precedence 1) — Next deadline 30 to 90 days out. On-deck
   pipeline. Sufficient runway for a full draft cycle including HITL review and
   peer-review-simulation passes.

3. **`open_90d_plus`** (precedence 2) — Next deadline more than 90 days away.
   Plan-ahead pipeline. Sufficient runway for boilerplate refresh, fresh outcomes
   data, and tone calibration.

4. **`rolling`** (precedence 3) — No posted deadline; foundation accepts ongoing
   applications. Submit when ready. Low urgency but valid — these are often the
   highest-yield foundations for new relationships because they remove the
   submit-window pressure.

5. **`invitation_only`** (precedence 4) — Cannot apply cold; requires a warm
   introduction. Briefs in this bucket should not be drafted speculatively. The
   primary action is relationship-building, not writing.

6. **`recently_closed`** (precedence 5) — Most recent deadline within the last 90
   days. Next-cycle planning. Treat the brief as a reminder that this candidate is
   active and should be picked up when the cycle opens.

The precedence is encoded in `BUCKET_PRECEDENCE` in
`scripts/_outreach_utils.py`. Changing it requires bumping `intake_version` and
updating the contract memo first.

## Within-bucket sort

Within a bucket, candidates sort by `structural_match.score` descending. Ties on
score break on EIN ascending (lexicographic) — this is a defensive tie-breaker for
deterministic ordering across runs, not a contract requirement. Without it, two
candidates with identical scores would appear in arbitrary order across runs and the
index file would be non-deterministic.

The `bucket_sort_key` helper in `scripts/_outreach_utils.py` returns the tuple
`(bucket_precedence, -score, ein)`. The negative score inverts the natural order so
sorted-ascending gives score-descending.

Candidates with no enrichment (web_enrichment null) or with deadline_bucket null get
precedence 99 — they trail every enriched candidate. This is for the index file
only; non-emitting candidates do not actually appear in the index because they go
to the sidebar.

## The bucket-ordered index

The index at `<okb-root>/funders/_outreach-index.json` is the cross-candidate view:
one entry per emitted brief, sorted by `bucket_sort_key`. Schema (not formally a
JSON Schema in v0.1 — kept simple):

```json
{
  "intake_version": "0.1.0",
  "source_contract_ref": "npo-catalogue@2d20e25 / foundation-outreach",
  "generated_at": "2026-05-09T12:00:00Z",
  "target_ein": "834471209",
  "entries": [
    {
      "ein": "...",
      "funder_id": "...",
      "deadline_bucket": "open_within_30d",
      "submit_by": "2026-05-30",
      "structural_score": 0.91,
      "brief_path": "funders/<ein>-outreach-brief.json"
    }
  ]
}
```

Consumers (drafting, calendar surfacing) read the index to choose ordering. The
contract is: **do not re-sort by anything other than these two keys** for routing
purposes. UI surfaces are free to present candidates in any order — that is a
presentation concern — but the drafting pipeline must respect the bucket-and-score
ordering so it draws down the pipeline in the right sequence.

## The sidebar

The sidebar at `<okb-root>/funders/_outreach-sidebar.json` captures every
non-emitting candidate. Schema:

```json
{
  "intake_version": "0.1.0",
  "source_contract_ref": "npo-catalogue@2d20e25 / foundation-outreach",
  "generated_at": "2026-05-09T12:00:00Z",
  "target_ein": "834471209",
  "entries": [
    {
      "ein": "...",
      "structural_score": 0.64,
      "url_status": "not_yet_fetched",
      "deadline_bucket": null,
      "reason": "candidate listed but not yet enriched; resume in a later turn"
    }
  ]
}
```

The `reason` field carries human-readable text from `sidebar_reason` in
`scripts/_outreach_utils.py`. Mapping:

| Status / bucket | Reason text |
|---|---|
| `web_enrichment` null | web_enrichment was null — no enrichment requested upstream |
| `url_status == "dead"` | foundation website unreachable; try direct contact |
| `url_status == "wrong_target"` | fetched URL did not belong to this foundation; needs an authoritative URL |
| `url_status == "not_yet_fetched"` | candidate listed but not yet enriched; resume in a later turn |
| `url_status == "uninformative"` | page is the right foundation but carries no grant guidance |
| `deadline_bucket == "recently_closed"` | most recent deadline within the last 90 days; next-cycle planning |
| `deadline_bucket == "invitation_only"` | applications gated by invitation; warm intro needed before cold outreach |

The reason text takes precedence by bucket: if `deadline_bucket` is `recently_closed`
or `invitation_only`, the bucket-based reason wins over the url_status reason. This
matches the host workflow: a user looking at the sidebar wants to know *why* a
candidate didn't make it into the draft pipeline, and "deadline already passed" is
a more actionable reason than "URL fetched but uninteresting."

## Idempotency

Re-running intake against an updated envelope produces deterministic outputs:

- Briefs are overwritten by EIN. `last_intake_at` and `source_envelope_sha256` change
  if the upstream payload changed; otherwise the brief is byte-identical.
- The index is rewritten from scratch on every run. Order is deterministic given the
  same envelope (within-bucket EIN tie-breaker ensures this).
- The sidebar is rewritten from scratch on every run. Same determinism property.
- FunderProfile stubs are written only if absent. An existing
  `<okb-root>/funders/<ein>.yaml` is preserved verbatim — the skill never overwrites
  a stub or a curated profile.

The deterministic-output property is exercised by the test
`test_examples_are_deterministic`: re-running `_build_examples.py` produces
byte-identical fixtures across runs. If a future change breaks this, the test fails
and the regression is visible immediately.

## Refreshing a brief

To refresh a brief when the upstream foundation has updated their priorities or
deadlines:

1. The host re-runs the upstream MCP's `foundation-outreach` skill against the same
   target NPO; the catalogue produces an updated envelope.
2. The host invokes this skill with the new envelope path and the same `--okb-root`.
3. The new brief overwrites the old one. The OKB FunderProfile stub is preserved
   unless it was hand-replaced with a curated profile, in which case the curated
   profile remains untouched (the brief just references it).
4. The sidebar and index are rewritten from scratch. A candidate that was previously
   `not_yet_fetched` and is now `live` moves from the sidebar into the index;
   correspondingly, a previously-live candidate now `dead` moves from the index
   into the sidebar.

This is how the lazy-enrichment-then-resume property from the upstream contract is
made operational. The host enriches a subset of candidates per turn, runs intake,
draws down on briefs that are ready, and circles back to enrich more candidates
later.

## Edge cases the bucket order does not handle

The bucket precedence captures the most common temporal pressure but is not a
complete planning model. Cases the skill does *not* handle, leaving them to the
host orchestrator or to manual user decisions:

- **A high-score `recently_closed` candidate vs. a low-score `open_within_30d`
  candidate.** The score-desc within-bucket sort does not cross buckets, so a 0.92
  `recently_closed` candidate appears below a 0.41 `open_within_30d` candidate in the
  index. This is intentional — temporal pressure dominates score when the next
  deadline is days away — but for some grant strategies (e.g., relationship-building
  with high-fit funders regardless of cycle), this ordering produces suboptimal
  drafting queues. The remedy is for the user to consult the sidebar entries
  proactively rather than draft strictly down the index.

- **Multiple programs for the same candidate.** rev-2 surfaces every program in the
  brief's `programs[]` menu (name, status, cap, window, mission-fit), and the host
  selects one best-actionable program into `application_path`/`suggested_ask`. The
  brief's `submit_by` captures only the selected program's ISO window. A drafter that
  needs to reason about a second program (e.g., an LOI sequence, or a fallback program
  if the primary closes) reads the full `programs[]` menu directly — no re-consult of
  the upstream payload is required, unlike the flat-`deadlines[]` projection in rev-1.

- **Geographic constraints in the bucket assignment.** Some foundations restrict
  applications by geography even when the deadline is open. The upstream contract
  does not distinguish "open and you're eligible" from "open but you're outside
  the service area." Candidates in `open_within_30d` for a geography the target
  NPO does not match are still surfaced as urgent; the drafter is expected to
  catch this via the structural-match rationale.

- **Cycle-specific carve-outs (resolved in rev-2).** A foundation may have an open
  application window for an unrelated program area while their mission-fitting program
  is closed. rev-2 fixes the failure this used to cause: `deadline_bucket` is now derived
  from the **best-actionable-program** selection, so a funder whose fitting programs are
  all closed buckets as `recently_closed` even when an off-mission program is open, and
  `suggested_ask`/`application_path` cite only the fitting program. The off-mission
  programs remain visible in `programs[]` as `mission_fit: NONE` context so the drafter
  can see — but not target — them.

## Auditing a bucket assignment

When a user disagrees with a bucket assignment ("this should be `open_within_30d`,
not `open_90d_plus`"), the audit trail lives in:

1. The brief's `source_envelope_sha256` ties to a specific upstream Candidate
   object. Reproduce that object from the upstream MCP and confirm whether the
   bucket was authored upstream or in this skill.
2. The brief's `last_intake_at` records when the projection happened. A bucket
   that was correct at intake time may have aged out — a candidate originally
   classified `open_30_to_90d` whose deadline is now 12 days away is *not*
   reclassified by this skill (the bucket is whatever the upstream said at fetch
   time). Refresh by re-running intake against a freshly-fetched envelope.
3. The within-bucket score-desc ordering can be confirmed by reading the brief
   files' `structural_score` and `funder_ein` fields directly; the index file's
   `entries[]` order should match a stable sort by `(bucket_precedence, -score,
   ein)`.

Disagreements that turn out to be upstream bugs (the bucket was wrong at fetch
time) should be reported to `npo-catalogue` via the contract memo, not patched
locally. Disagreements that turn out to be staleness (the bucket aged out)
indicate the intake run should be refreshed.
