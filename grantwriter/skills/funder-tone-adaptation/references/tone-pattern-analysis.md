# Tone Pattern Analysis: What to Extract from a Funder Corpus

This reference explains how to analyze a funder's published materials to construct
a VoiceBrief. It covers vocabulary extraction, thematic clustering, register
signals, and sentence-length norms. Use `funder_corpus_indexer.py` to automate
the quantitative steps; use this reference to interpret and contextualize the
output.

---

## 1. Why Corpus Analysis Matters

Funder program officers read dozens to hundreds of proposals each cycle. They
develop strong pattern recognition for language that signals genuine alignment
versus surface mimicry. A proposal that uses a funder's vocabulary in the wrong
context — for example, writing about "power-building" for a program with no
organizing component when applying to a funder that exclusively supports
community organizing — will score lower than a proposal that uses simpler,
accurate language.

Corpus analysis works in the opposite direction from keyword stuffing. The goal
is to understand the funder's conceptual vocabulary well enough to use it
accurately, not to insert terms mechanically. A voice brief built from genuine
corpus analysis will include terms the funder uses frequently and exclude terms
the funder never uses — but it will also document why each term belongs to the
funder's framework, so that the writer can deploy it only where it is accurate.

---

## 2. Building the Corpus

### 2.1 Source Types

Collect all available materials from the target funder before running
`funder_corpus_indexer.py`. The quality of the voice brief depends directly on
the quality and representativeness of the corpus. Prioritize sources in this order:

**Tier 1 — highest signal:**
- Published program guidelines and RFP/NOFO language for the specific grant
  opportunity (not just the funder's general website).
- Grant announcements and award press releases from the past three years.
- Program officer talks and conference presentations (transcripts when available).

**Tier 2 — strong context:**
- Annual reports (past two years — language shifts, so older reports may reflect
  discontinued priorities).
- Strategic plan documents.
- Foundation blog posts authored by program officers (not communications staff).

**Tier 3 — supplementary:**
- 990-PF grants table (provides thematic distribution of actual awards, which
  may differ from stated priorities).
- Grantee reports posted publicly (shows what outcome language the funder
  accepted as satisfactory).
- Social media and newsletter content (lower signal but can confirm register).

See `references/funder-corpus-sources.md` for practical retrieval guidance.

### 2.2 Corpus Size

A minimum viable corpus for a voice brief is approximately 10,000 words across
at least three source types. Below this threshold, term frequency counts are
unreliable. An ideal corpus is 30,000–80,000 words. Above 100,000 words,
diminishing returns set in unless the funder has a very large publication
footprint (major foundations like Ford or MacArthur).

### 2.3 What to Exclude

Remove from the corpus before indexing:
- Boilerplate legal language (501(c)(3) status descriptions, disclaimer text,
  FOIA language in federal documents).
- Applicant-written text in public award announcements that reproduces grantee
  language rather than funder language.
- Navigation and header/footer text from websites.
- Lists of grantee organization names.

These exclusions prevent the indexer from surfacing high-frequency terms that
reflect legal conventions or geographic names rather than the funder's conceptual
vocabulary.

---

## 3. Vocabulary Pattern Extraction

### 3.1 Running the Indexer

Run `funder_corpus_indexer.py` with the assembled corpus:

```
uv run python skills/funder-tone-adaptation/scripts/funder_corpus_indexer.py \
  --in funders/corpus/ford/ \
  --out funders/index/ford-index.json \
  --top-n 100
```

The output JSON includes `top_terms` (term + frequency), `sentence_length_stats`
(mean/median/p25/p75), `corpus_size_words`, and `n_documents`.

### 3.2 Interpreting Top Terms

The raw top-50 terms from a funder corpus will include many generic nonprofit
words (community, program, support, funding, organization) that provide little
signal. Filter these in three steps:

**Step 1 — Remove sector-generic terms.** Terms like "nonprofit," "grantee,"
"program," "funding," "award," "application," and "organization" appear in every
funder's corpus. These belong in neither `preferred` nor `avoided` vocabulary;
they are neutral.

**Step 2 — Identify funder-specific high-frequency terms.** Compare the funder's
top terms against a baseline of generic nonprofit vocabulary. Terms that appear
significantly more often in this funder's corpus than in the baseline represent
the funder's actual vocabulary. Common examples: Ford Foundation surfaces
"structural," "inequality," "power," "equity," "civic" at rates far above
the nonprofit sector baseline. HRSA surfaces "evidence-based," "performance,"
"measures," "culturally," "linguistically" at similarly elevated rates.

**Step 3 — Cluster into semantic groups.** Group the funder-specific high-frequency
terms by the concepts they represent. This produces the `thematic_priorities`
field of the VoiceBrief and also guides the `vocabulary.preferred` list.

### 3.3 Constructing the Preferred List

The `vocabulary.preferred` list should contain 8–15 entries. Each entry should
meet two criteria:
1. It appears with above-baseline frequency in the funder's corpus.
2. Harborline can use it accurately given its actual programs.

Do not include terms that meet criterion 1 but not criterion 2. A term that is
accurate in a foundation context but does not describe Harborline's work will
produce adapted drafts that misrepresent the organization (see
`references/ethical-lines.md`).

### 3.4 Constructing the Avoided List

The `vocabulary.avoided` list should contain terms that:
- Appear in Harborline's standard drafts but are absent from or inconsistent
  with the funder's corpus.
- Carry conceptual associations that conflict with the funder's framework.

Common avoidance patterns by funder type:

| Funder Type | Terms to Avoid |
|---|---|
| Social-justice foundations (Ford, Open Society) | at-risk, disadvantaged, needy, beneficiaries, recipients, charity |
| Health equity foundations (RWJF, Kellogg) | patients (prefer participants), compliance (prefer engagement), adherence |
| Federal agencies (HRSA, SAMHSA, NIH) | innovative, transformative, game-changing, impact (use outcomes instead) |
| Community foundations | jargon-heavy acronyms, sector vocabulary not shared locally |

---

## 4. Thematic Cluster Analysis

### 4.1 Identifying Theme Clusters

After extracting high-frequency terms, group them by concept to identify the
funder's thematic clusters. Typical foundation clusters:

- **Structural causation**: structural inequality, systemic barriers, root causes,
  underlying conditions.
- **Agency and power**: power-building, civic agency, community voice, resident
  leadership, organizing.
- **Equity framing**: racial equity, gender equity, economic justice, health
  equity, intersectionality.
- **Evidence and data**: evidence-informed, measurable outcomes, data-driven,
  evaluation, learning.
- **Change theory**: systems change, transformation, policy change, movement building.

For federal funders (HRSA, SAMHSA, NIH), thematic clusters center on:
- **Evidence tiers**: evidence-based, evidence-informed, promising practice.
- **Compliance language**: measurable objectives, performance targets, logic model.
- **Population language**: underserved, rural, minority health disparities,
  special populations.

### 4.2 Mapping Clusters to VoiceBrief Fields

Each identified cluster maps to one entry in `thematic_priorities`. Order
the entries by relevance to the specific grant opportunity, not by general
funder importance. If the NOFO or guidelines emphasize one cluster over
others, place it first.

### 4.3 Detecting Thematic Shifts Over Time

Compare the current year's corpus against the previous year's corpus to detect
shifts in funder emphasis. A foundation that has added "technology and society"
to its current strategic plan but not prior ones requires updated voice briefs.
Run `funder_corpus_indexer.py` separately on each year's corpus and compare the
`top_terms` lists to surface movement. Set a regeneration reminder in the OKB
FunderProfile's `updated_at` field.

---

## 5. Register Signal Extraction

### 5.1 Sentence Length as a Register Proxy

The `sentence_length_stats` output from `funder_corpus_indexer.py` provides
the most direct quantitative signal of funder register. Interpretation:

| Mean Sentence Length | Register Signal |
|---|---|
| 10–15 words | Plain language / accessible / community-facing |
| 16–22 words | Formal / policy-level / professional |
| 23–30 words | Scholarly / technical / regulatory |
| 31+ words | Dense regulatory / legal / academic |

Ford Foundation annual reports historically average approximately 18–22 words
per sentence (formal, policy-level). HRSA NOFOs average approximately 16–20
words (formal, technical). A community foundation aimed at neighborhood groups
may average 12–16 words (accessible, plain language).

Set `sentence_length_target.mean_words` to the observed mean from the corpus.
Set `min_words` and `max_words` to the p25 and p90 of the sentence length
distribution respectively.

### 5.2 Passive vs. Active Voice

Count the proportion of sentences using passive construction ("is provided,"
"will be conducted," "has been achieved") versus active construction ("we
provide," "Harborline conducts," "the program achieves"). Federal funders
have a higher passive-voice tolerance than foundation funders. If the corpus
passive rate exceeds 25 percent, mark `register: formal` and document in
`ethical_line` that proposals should permit passive construction in technical
sections.

### 5.3 Hedging and Certainty Language

Note whether the funder's language hedges ("may," "could," "seeks to") or
asserts ("will," "demonstrates," "has achieved"). Foundations using hedging
language typically prefer proposals that acknowledge uncertainty and commit to
learning. Foundations using certainty language typically prefer proposals with
confident outcome projections backed by strong evidence.

---

## 6. Evidence Style Detection

### 6.1 Identifying the Dominant Evidence Style

Review the funder's grant announcements and published priorities for the ratio
of statistical evidence to narrative illustration.

**Stat-forward indicators:**
- Proposals cite specific datasets (Census, CDC, HUD).
- Award announcements list outcome numbers before describing program activities.
- Evaluation plans and data requirements are detailed.
- Required attachments include data collection instruments.

**Story-forward indicators:**
- Program officer talks emphasize community voice, resident testimonials,
  participatory design.
- Award announcements open with a narrative about a community member or place.
- Letters of intent ask for a narrative of need, not a data summary.

**Mixed indicators:**
- Both statistical and narrative elements are prominent in different sections.
- RFP instructions explicitly ask for both "data supporting the need" and
  "illustrative examples."

### 6.2 Setting the VoiceBrief Field

Set `evidence_style` to `stat_forward`, `story_forward`, or `mixed` based on
the preponderance of evidence across the corpus. When mixed, note in the SKILL.md
or voice brief body which sections warrant which approach (e.g., stat-forward for
needs statement, story-forward for organizational capacity).

---

## 7. Quality Control for Voice Briefs

Before committing a VoiceBrief to the OKB, validate against these checks:

1. **Preferred terms verified**: Each preferred term appears in the actual corpus,
   not just the funder's website tagline.
2. **Avoided terms have basis**: Each avoided term is absent from the corpus
   or appears in a clearly negative context.
3. **Thematic priorities are current**: The corpus dates are within the past
   18 months, or the funder's strategic plan has not changed since the corpus
   was built.
4. **Sentence length statistics are meaningful**: The corpus has at least 200
   sentences for reliable statistics (roughly 4,000+ words).
5. **Ethical line is specific**: The `ethical_line` field names at least one
   specific category of misrepresentation risk relevant to Harborline's programs —
   not generic language about "accuracy."
6. **Schema validates**: Run `jsonschema` against `voice_brief.schema.json`
   before committing.

---

## 8. Regeneration Cadence

Voice briefs decay because funders update their priorities. Schedule regeneration:

- **Annual report cycle**: Regenerate after each new annual report or strategic
  plan publication.
- **After a rejected application**: If a proposal is rejected, compare reviewer
  feedback language against the voice brief to identify vocabulary or thematic
  gaps.
- **After a program officer change**: Program officers bring personal vocabulary
  preferences; brief the new officer's talks and communications.
- **Maximum staleness**: A voice brief older than 24 months should be considered
  expired and rebuilt from scratch, regardless of whether any major funder
  publications have changed.

Set a regeneration date in the OKB FunderProfile `updated_at` field and flag
it for review in the quarterly boilerplate-management staleness scan.
