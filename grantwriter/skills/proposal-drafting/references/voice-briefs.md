# Voice Briefs

*Reference for the `proposal-drafting` skill. Loaded when the user asks to draft in a
specific funder's voice or when the funder-tone-adaptation skill hands off a voice brief
for use during drafting. Voice briefs reduce the risk of tone-mismatch rejections by
anchoring the draft to the specific register a funder's reviewers are trained to recognize.*

---

## What a Voice Brief Is

A voice brief is a compact structured document — typically 200–400 words plus a data table —
that distills the linguistic and thematic fingerprint of a specific funder's preferred
proposal language. It is extracted from a corpus of the funder's own published text: annual
reports, grant guidelines, past award announcements, program officer blog posts, and publicly
available winning proposals.

The voice brief serves three functions:

1. **Pre-draft orientation.** Before Claude begins drafting a section, the voice brief
   provides the tone, vocabulary, and thematic priorities that should saturate the language.
   It is the difference between a generic first draft and a draft that reads as though it
   was written by someone who knows this funder.

2. **Post-draft calibration.** After a draft is complete, the voice brief is the rubric for
   the `funder-tone-adaptation` skill's review pass. Discrepancies between the draft's
   language and the voice brief's vocabulary list become specific revision targets.

3. **Institutional memory.** Once created, the voice brief is stored in the OKB FunderProfile
   and reused across multiple applications to the same funder, updated annually or when the
   funder's published priorities shift.

---

## Voice Brief Schema

A voice brief has eight required fields. Each field is described below with an example from
a fictional funder.

| Field | Type | Description |
|---|---|---|
| `funder` | string | OKB FunderProfile id or canonical funder name |
| `vocabulary` | list of strings | Words and short phrases that appear frequently in the funder's own published text and that reviewers will recognize as aligned |
| `thematic_priorities` | list of strings | 3–5 program themes the funder currently emphasizes, extracted from current grant guidelines |
| `register` | enum: `formal` / `conversational` / `technical` / `narrative-first` | The overall tone and sentence construction style |
| `sentence_length_target` | integer | Approximate average words per sentence; drives Plain Writing Act compliance for federal funders |
| `evidence_style` | enum: `citations-required` / `citations-preferred` / `narrative-ok` | How tightly the funder expects claims to be sourced |
| `ethical_line` | string | The specific boundary the funder has drawn around language or framing it considers problematic; informs where to be especially careful |
| `intensity` | enum: `low` / `medium` / `high` | How strongly to apply the voice brief during adaptation; `high` = maximize vocabulary alignment; `low` = light touch to preserve organizational voice |

---

## How to Extract a Voice Brief from a Funder Corpus

**Step 1: Assemble the corpus.** Gather at least three of the following source types from
the funder's public materials: current grant guidelines, most recent annual report, award
announcement language, program officer blog posts or public talks, funder FAQ documents.
The more recent, the better. Avoid sources older than three years.

**Step 2: Extract vocabulary.** Read through the corpus and flag words and phrases that
appear repeatedly and seem specific to this funder's framing. Common patterns:
- Does the funder say "systems change" or "root cause"? "Communities" or "neighborhoods"?
  "Grantees" or "partners"? "Evidence-based" or "learning-oriented"?
- Are there specific frameworks the funder references repeatedly (e.g., "collective impact,"
  "theory of change," "community-centered design")?
- Does the funder have language it uses to describe the people served (e.g., "community
  leaders," "residents with lived experience," "historically excluded communities")?

List 10–20 terms in the `vocabulary` field.

**Step 3: Identify thematic priorities.** Read the current grant guidelines and any program
officer public statements. What 3–5 themes recur? These are the conceptual frames the
funder's reviewers are trained to look for. List them as short phrases.

**Step 4: Assess register.** Is the funder's writing formal and policy-oriented (federal
agency style)? Conversational and mission-driven (community foundation style)? Technical
and evidence-centric (health or science funder style)? Narrative-first with story leading
before data (arts or human-services funder style)? Pick the closest enum value.

**Step 5: Estimate sentence length.** Count sentence lengths in 2–3 paragraphs of the
funder's own text. Federal agency text typically averages 18–24 words per sentence;
community foundation text may average 14–18 words; narrative-forward foundation text
may be shorter (12–16 words).

**Step 6: Assess evidence style.** Does the funder's RFP say "cite peer-reviewed sources"
or "reference research"? Or does it focus entirely on organizational fit and mission
alignment without mentioning evidence? Or somewhere between?

**Step 7: Define the ethical line.** Review the funder's equity and language guidance if
any exists. Does the funder have a stated policy about deficit framing, savior narratives,
or specific language they consider problematic? If the funder has not stated a preference,
default to asset-based framing per `references/deficit-framing-avoidance.md`.

**Step 8: Set intensity.** Low intensity preserves organizational voice and uses funder
vocabulary sparingly. High intensity maximizes vocabulary match and thematic alignment —
appropriate when the funder's portfolio is highly specific and reviewers are well-trained
to recognize in-vocabulary proposals. Most applications use medium intensity.

---

## Worked Example 1: Federal Agency (Fictional — NRSA-style Health Services Grant)

```yaml
funder: federal-health-services-nofa-fictional
vocabulary:
  - evidence-based practices
  - health equity
  - social determinants of health
  - underserved populations
  - care coordination
  - vulnerable populations
  - community health workers
  - culturally and linguistically appropriate services
  - quality improvement
  - performance measures
  - logic model
  - cost-effectiveness
thematic_priorities:
  - Reducing health disparities by race, ethnicity, and geography
  - Integrating behavioral health with primary care
  - Workforce development for frontline community health workers
  - Data-driven quality improvement
register: technical
sentence_length_target: 22
evidence_style: citations-required
ethical_line: >
  Federal reviewers flag proposals that use "deficit-framing" language in
  ways that pathologize populations rather than naming structural factors.
  However, regulatory terms like "underserved populations" and "vulnerable
  populations" are defined terms in the authorizing legislation and must
  appear in eligibility statements. Use them there; shift to asset-based
  language in the program narrative.
intensity: high
```

**Notes on applying this voice brief:**

When using this brief, every empirical claim must carry a citation (author, year, source).
The evidence style is `citations-required`, so phrases like "research shows" must be followed
by an actual source, not left floating. The vocabulary list includes several regulatory terms
("underserved populations," "vulnerable populations") — use them in eligibility and
compliance sections where the regulatory framework requires them, and shift to asset-based
alternatives in the narrative sections.

Sentence length target of 22 words reflects the Plain Writing Act compliance standard for
federal health agencies. Run `scripts/reading_level_check.py --target-grade 14` after
drafting to confirm compliance.

---

## Worked Example 2: Large Private Foundation (Fictional — Equity-Forward Community Funder)

```yaml
funder: harborview-foundation-fictional
vocabulary:
  - community-led
  - systems change
  - lived experience
  - resident-driven
  - structural racism
  - power-building
  - authentic partnership
  - root causes
  - narrative change
  - transformative
  - equity-centered design
  - historically excluded communities
thematic_priorities:
  - Shifting power to communities most affected by structural inequality
  - Addressing root causes rather than symptoms
  - Centering lived experience in program design and governance
  - Building long-term, trust-based funder-grantee relationships
register: narrative-first
sentence_length_target: 16
evidence_style: narrative-ok
ethical_line: >
  This funder has explicitly stated that it will not fund proposals that use
  "charity model" framing — descriptions of the organization as rescuing or
  fixing communities. The program officer team reads critically for savior
  narrative. Lead with community agency and power; position the organization
  as a partner and capacity-builder. Deficit framing is a disqualifying signal.
intensity: high
```

**Notes on applying this voice brief:**

This funder places vocabulary alignment above citation density. The evidence style is
`narrative-ok`, meaning the reviewer expects coherent causal logic and organizational
fit — not a literature review. The ethical line is explicit and severe: savior framing
will disqualify the application. Prioritize deficit-framing check (`scripts/self_score.py`)
before HITL accept.

The `narrative-first` register means the hook of the needs statement should be a specific
story or scene, not an opening statistic. Data and evidence follow the human anchor.

---

## Worked Example 3: Corporate Funder (Fictional — Regional Bank Foundation)

```yaml
funder: portside-bank-foundation-fictional
vocabulary:
  - economic mobility
  - workforce readiness
  - financial capability
  - small business development
  - community reinvestment
  - job creation
  - measurable outcomes
  - return on investment
  - leverage
  - scalable model
  - replicable
  - community impact
thematic_priorities:
  - Workforce development and job placement
  - Financial literacy and wealth-building for low- and moderate-income residents
  - Small business support in underinvested neighborhoods
  - CRA (Community Reinvestment Act) qualifying activities
register: formal
sentence_length_target: 18
evidence_style: citations-preferred
ethical_line: >
  Corporate funders are often less attuned to anti-deficit-framing discipline
  than equity-forward foundations, but the bank's community development team
  is sensitive to proposals that describe communities where the bank operates
  as "distressed" or "declining" — that characterization conflicts with the
  bank's interest in presenting its footprint positively. Frame neighborhood
  conditions in terms of opportunity gaps and investment deficits, not
  community deficits.
intensity: medium
```

**Notes on applying this voice brief:**

Corporate funders respond to concrete, measurable outcomes and economic framing. Use
economic vocabulary: "household income," "wage growth," "job placement rate," "return."
Avoid heavy equity theory language unless the program officer has signaled receptivity to it.

The `citations-preferred` evidence style means citations strengthen the proposal but are
not required for every claim. Focus citation energy on the evidence base for the specific
intervention model.

CRA-qualifying activities (supporting low- and moderate-income communities in the bank's
assessment area) are a primary filter for corporate bank foundations. Confirm the service
area qualifies as the funder's CRA assessment area before investing significant drafting
time.

---

## Voice Brief vs. Tone Brief

A **voice brief** is the full eight-field document described in this reference.

A **tone brief** is an informal shorthand — sometimes 2–3 sentences — summarizing the
register and key vocabulary for a specific draft pass. Tone briefs appear inside prompt
patterns (see `SKILL.md §Two prompt patterns`) when a full voice brief has not yet been
extracted.

Example tone brief:
> "Draft in the register of a community foundation that leads with story and mission alignment.
> Use 'community members with lived experience,' avoid 'beneficiaries.' Sentence length
> target 16 words. Do not open with a statistic — open with a scene."

When a full voice brief exists in the OKB FunderProfile, use the voice brief. When no voice
brief exists, construct a tone brief from available funder materials before beginning the
draft. Record the constructed tone brief in the draft provenance for future voice-brief
formalization.
