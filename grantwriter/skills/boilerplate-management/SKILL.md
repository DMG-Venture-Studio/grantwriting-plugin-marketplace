---
name: boilerplate-management
description: This skill should be used when the user says "boilerplate", "canonical paragraph", "refresh our mission statement", "extract reusable blocks", or "retrieve capacity statement". Extracts canonical paragraphs from a corpus, stores them versioned in the OKB, retrieves and adapts them to a new proposal's word limits and funder priorities.
version: 0.1.0
---

# boilerplate-management

## Overview

This skill manages a versioned library of canonical boilerplate blocks — the
reusable paragraphs that appear, adapted, across every proposal the organization
submits. It produces `BoilerplateBlock[]` written to the Organizational Knowledge
Base (OKB) and provides four operations: extract, retrieve, diff, and scan.

Every block is defined by the schema at `schemas/boilerplate_block.schema.json`.
Required fields include a kebab-case `id`, `title`, `canonical_text`, one or more
controlled `tags`, a semver `version`, ISO 8601 timestamps for creation, update,
and last use, a `usage_count`, a `contradicts_ids` array, `adapted_variants`, and
`provenance` metadata. OKB storage format is flat-file YAML.

Boilerplate is a managed asset, not a file-drawer. Treat every canonical block as
a versioned document with an owner, a review cadence, and an expiry trigger.

---

## When to Invoke

Invoke this skill when the user:

- Says "boilerplate," "canonical paragraph," or "our standard blocks."
- Asks to "refresh our mission statement," "update the capacity block," or
  "refresh the DEI statement."
- Says "extract reusable blocks" from a batch of past proposals.
- Asks for "our capacity statement" or "retrieve the past performance paragraph"
  with or without a word limit or funder context.
- Runs a quarterly or annual library review ("check what's stale," "scan the
  library," "what blocks need updating?").
- Is comparing two versions of a block ("what changed in the mission block?").
- Is building a proposal and needs a ready-to-adapt paragraph for a standard
  section.

---

## Operations

### Extract

Extract canonical blocks from a corpus of past proposal Markdown files.

1. Run `scripts/boilerplate_extractor.py --corpus <dir> --out <out.json>`.
2. The extractor walks `.md` files, splits on double-newlines, signatures each
   paragraph >= 50 words using a token-set approach, and clusters paragraphs with
   >= 70% Jaccard similarity that appear in >= 2 distinct files.
3. For each cluster, it picks the longest variant as canonical, infers tags via
   the keyword map in `scripts/_boilerplate_utils.py`, and generates a block ID
   from the first five words.
4. Output is a JSON array of `BoilerplateBlock` objects, each validated against
   the schema.
5. Review output before writing to the OKB. The extractor proposes; the human
   accepts. Set `provenance.manual_curation: true` after review.

Minimum corpus size for useful extraction: 5 proposals. Below that threshold,
paragraphs rarely repeat enough to form confident clusters.

### Retrieve

Retrieve the best-matching block from the library for a given tag and optionally
compress it to fit a word limit.

1. Run `scripts/boilerplate_retriever.py --library <dir> --tag <tag>
   [--max-words N] [--funder-ref <id>]`.
2. The retriever filters by tag, picks the highest `usage_count` block
   (tie-breaking by most recent `updated_at`), and returns the text.
3. If the canonical text exceeds `--max-words`, the retriever checks
   `adapted_variants` for a pre-existing fit. If none exist, it runs the
   heuristic compression algorithm: first sentence + budget-filling middle
   sentences + last sentence, appending `[ADAPTED]`.
4. On each retrieval, `usage_count` is incremented and `last_used_at` is updated
   on the source YAML file (OKB write-through).
5. Review `[ADAPTED]` text before using in a submitted proposal.

### Update and Version

When a block's canonical text changes:

1. Edit the `.yaml` file directly or use the OKB write-through workflow.
2. Run `scripts/boilerplate_diff.py --old <prior-version> --new <updated-version>`
   to assess the scope of change.
3. Apply the version bump per `references/versioning-strategy.md`:
   - PATCH (< 10% character change): typo, punctuation, whitespace.
   - MINOR (>= 10% change, no meaning change): tone, length, terminology adaptation.
   - MAJOR (meaning changed): new facts, new numbers, new strategic framing.
4. Update `updated_at` and, for MAJOR bumps, populate `contradicts_ids`.

### Diff

Compare two versions of any block before promoting a change.

1. Run `scripts/boilerplate_diff.py --old <old.yaml> --new <new.yaml> [--out diff.md]`.
2. The diff tool renders a `unified_diff` as Markdown and classifies the change
   as SUBSTANTIVE (>= 10% character change) or COSMETIC (< 10%).
3. SUBSTANTIVE changes require a human review step before the new version is
   promoted to canonical.

### Scan

Identify stale blocks and OKB consistency issues across the whole library.

1. Run `scripts/staleness_scanner.py --library <dir> [--okb <path>]
   [--threshold-months 6]`.
2. The scanner flags: blocks with `last_used_at: null` ("never_used") and blocks
   unused for longer than the threshold ("stale").
3. With `--okb` provided, the scanner extracts numeric claims from each block's
   `canonical_text` and compares them to numbers in the OKB `outcomes/*.yaml`
   files. Blocks whose numbers differ from OKB values by > 10% on a shared metric
   keyword are flagged as "contradicts_okb."
4. Exit code 1 if any flags were emitted; 0 if the library is clean.

---

## Tag Schema

Eight tags classify every block. The controlled vocabulary is mandatory — do not
invent new tags; extend by filing a schema revision.

| Tag | What it marks |
|---|---|
| `mission` | Org purpose, founding story, population, program portfolio |
| `capacity` | Staffing, credentials, SAM.gov, indirect cost rate, 2 CFR 200 |
| `dei` | Demographics served, equity practices, lived experience |
| `financial_health` | Revenue, audit opinion, reserves, funding mix |
| `past_performance` | Outcomes vs. targets, compliance record, benchmarks |
| `letter_intro` | Cover letter opener with placeholder tokens |
| `logic_model` | Inputs-to-activities framing, evidence-based framework citations |
| `evaluation_capacity` | Data systems, instruments, AEA/CASEL/USDA standards |

Full definitions, example phrasing, when-to-apply, and when-not-to-apply rules
live in `references/tagging-schema.md`.

---

## Retrieve = Adapt, Not Paste

Do not paste the canonical text directly into a proposal without checking the word
limit and funder context. This is the single most important discipline of this skill.

The canonical text is the maximum-information, highest-quality version of the block.
It is too long for most use cases. The job of retrieval is to adapt — compress or
register-shift — while preserving every fundable claim.

Two adaptation patterns to use most often:

1. **Stat-forward vs. story-forward.** Federal funders want numbers first; community
   foundations want narrative context first. Reorder the same sentences; do not
   rewrite the claims. Full patterns in `references/adaptation-patterns.md`.

2. **Compress for word limits.** Keep the numeric claims; cut transitional and
   contextual prose. A 140-word capacity block can reach 90 words by removing
   two transitional sentences without losing a single credential or compliance claim.

Never introduce new claims during adaptation. If a funder requires a claim the
library does not contain, go back to the OKB for source data before expanding the
block, and stage the new content for a block update through the OKB write-through
workflow.

---

## Quarterly Staleness Pass

Run `scripts/staleness_scanner.py` on the full library at least every three months,
or after any major program year close.

Trigger a mandatory review when:

- `last_used_at` is null (block was never used — may be redundant).
- `last_used_at` is more than 6 months ago (default threshold).
- The scanner flags `contradicts_okb` for any block.
- The OKB `outcomes/*.yaml` has been updated with a new fiscal year.
- A new strategic plan has been adopted.

For each flagged block, the development director decides: update the block, archive
it, or keep it with a manual override note in `provenance`. No flagged block should
be used in a submitted proposal until the flag is resolved.

---

## OKB Write-Through

Every retrieval and every block update must be reflected in the OKB.

On retrieval, `boilerplate_retriever.py` automatically increments `usage_count` and
writes `last_used_at` back to the source YAML file. No manual step required for
usage tracking.

On block creation or update, the human writer is responsible for writing the
`.yaml` file to the OKB's `boilerplate/` directory and committing via the OKB
write-through workflow. The `organizational-knowledge-base` skill's HITL gate
applies to all OKB writes. No boilerplate update is canonical until it has passed
that gate.

The OKB is the single source of truth. Do not maintain a separate "working copy"
of boilerplate outside the OKB. Divergence between the proposal and the library
creates the exact consistency problem this skill is designed to prevent.

---

## Hand-off

**To organizational-knowledge-base.** All writes to boilerplate blocks are OKB
writes and must pass the OKB's HITL gate (explicit user accept). The
`organizational-knowledge-base` skill owns the write convention and versioning
protocol. This skill calls that skill for any mutation to the canonical record.

**To proposal-drafting.** Retrieved and adapted blocks are consumed by the
`proposal-drafting` skill as input to section drafts. The proposal-drafting skill
is responsible for integrating the adapted block into the section narrative — it
does not re-adapt the block independently. Pass the block text with any `[ADAPTED]`
markers clearly visible so the proposal-drafting skill knows a human review step
is pending.

**To consistency-check.** When the staleness scanner identifies a block whose
numeric claims contradict OKB data, escalate to the `consistency-check` skill to
cross-reference the contradiction against any in-flight proposals that may already
contain the outdated claim.

---

## Bundled Resources

**References** (load on demand):

- `references/tagging-schema.md` — Full definitions for all 8 tags.
- `references/versioning-strategy.md` — When to bump MAJOR, MINOR, PATCH.
- `references/adaptation-patterns.md` — Compression and register-shift patterns.

**Example library**:

- `examples/sample-library/` — 8 tagged blocks for Harborline Community Services,
  covering all 8 tag types, with `adapted_variants` and `provenance` metadata.

**Scripts**:

- `scripts/boilerplate_extractor.py` — Corpus clustering; proposes canonical blocks.
- `scripts/boilerplate_retriever.py` — Best-match retrieval with word-limit adaptation.
- `scripts/boilerplate_diff.py` — Version comparison with substantive/cosmetic classification.
- `scripts/staleness_scanner.py` — Staleness and OKB consistency scanning.
- `scripts/_boilerplate_utils.py` — Shared helpers (tokenization, tag inference, schema validation).

---

## HITL Gate

Two mandatory human review gates:

1. **Quarterly staleness review.** The development director reviews every block
   flagged by `staleness_scanner.py`. Each flagged block must be explicitly accepted
   (retain as-is), updated (triggers version bump and OKB write), or archived
   (moved to `archive/` with `deprecated: true` in metadata). No flagged block
   enters a live proposal without a review decision.

2. **Canonical update acceptance.** Any edit to `canonical_text` that results in a
   MINOR or MAJOR version bump must be explicitly accepted by the development director
   or ED before the new version is used in a submitted proposal. The `boilerplate_diff.py`
   report serves as the supporting document for this review. For MAJOR bumps, this
   gate also triggers an update to `contradicts_ids` and a `staleness_scanner.py`
   run to identify downstream impact.

PATCH bumps (typo fixes, punctuation) do not require a formal gate; a grant writer
may apply them directly. All PATCH changes must still update `updated_at`.
