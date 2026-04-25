# Evaluation Rubric Patterns

This reference describes how federal agencies and private foundations structure their
evaluation rubrics. Understanding rubric shapes is essential for two tasks: (1) extracting
weights accurately from the source document, and (2) allocating narrative effort across
sections in proportion to how reviewers will score them.

---

## How to Read a Rubric in a NOFO

Most federal NOFOs describe evaluation criteria in a section titled "Review and Selection
Process," "Merit Review Criteria," "Evaluation Criteria," or "Scoring Criteria." Look for:

- A numbered or bulleted list of criteria.
- Point values in parentheses after each criterion name: `Statement of Need (25 points)`.
- A stated total: "Applications will be scored on a 100-point scale."
- Sub-criteria (sometimes called "review considerations") that do not carry independent
  point values but signal what reviewers will examine within each major criterion.

When the total is not stated, sum the individual weights to verify the scale.

---

## 100-Point Rubric (Most Common Federal Pattern)

The 100-point rubric is standard across HRSA, SAMHSA, HUD, and many other agencies.
The weights vary by program emphasis, but common distributions are:

| Agency / Program Type | Need | Approach | Capacity | Evaluation | Sustainability | Other |
|---|---|---|---|---|---|---|
| HRSA community health | 25 | 35 | 20 | — | 20 | — |
| SAMHSA behavioral health | 20 | 30 | 15 | 15 | 10 | 10 (Org. Capability) |
| HUD community development | 30 | 40 | 15 | — | 15 | — |
| DOE applied research | 10 | 40 | 20 | 20 | 10 | — |

**Extraction heuristic:** The rfp_extractor searches for patterns like
`Name (NN points)` or `Name: NN points`. Sub-criteria with no independent weight
are captured in the parent criterion's context.

---

## HRSA Rubric Characteristics

HRSA typically uses four to six criteria totaling 100 points. Program-specific variations:

- **Bureau of Health Workforce NOFOs:** Need (25), Approach (35), Capacity (20),
  Sustainability (20) is the most common distribution.
- **Maternal and Child Health NOFOs:** Needs Assessment (20), Objectives (20),
  Methods (30), Evaluation (20), Organizational Capacity (10).
- **Rural Health NOFOs:** Need (30), Approach (40), Organizational Capability (30).

Funding preferences (e.g., rural bonus, tribal bonus) are described separately and do not
affect the base score, but they can determine award priority among equally-scored applications.

---

## SAMHSA Rubric Characteristics

SAMHSA evaluation panels typically include both subject-matter experts and people with
lived experience of behavioral health challenges. Common rubric dimensions:

- **Project Narrative (most points):** Includes need documentation, population
  description, service model, evidence base, and staff qualifications.
- **Evaluation:** SAMHSA emphasizes the Government Performance and Results Act (GPRA)
  data collection requirements; proposals must commit to collecting SAMHSA-specified
  outcome measures.
- **Budget:** Budget review is a formal step; SAMHSA reviewers assess whether line items
  are reasonable and consistent with the narrative.

**Key extraction note:** SAMHSA sometimes presents sub-criteria as questions reviewers
must answer. These appear as numbered questions within each criterion, not as separate
scored items.

---

## NIH Rubric Characteristics

NIH grant applications (R01, R21, SBIR/STTR, etc.) are scored on a 1–9 scale per reviewer,
where 1 = exceptional and 9 = poor (inverted from common expectation). The composite
impact score is the average of reviewers' overall impact ratings, multiplied by 10
(yielding a 10–90 scale, lower is better).

**Core review criteria (all NIH):**
- Significance
- Investigator(s)
- Innovation
- Approach
- Environment

Each is scored 1–9 independently; the overall impact score is not a mathematical sum.
Reviewers also evaluate Additional Review Criteria (protection of human subjects, inclusion
of women/minorities, data safety monitoring, etc.) which do not contribute to the impact
score but can affect fundability.

**Extraction consideration:** NIH rubrics do not have point weights in the traditional sense.
The extractor will capture the five criteria with a weight of "1-9 scale" or similar. Manual
annotation of the program-specific guidance is often needed.

---

## NSF Rubric Characteristics

NSF uses two mandatory criteria for all programs:
- **Intellectual Merit:** The potential to advance knowledge within and across fields.
- **Broader Impacts:** The potential to benefit society and contribute to national goals.

Both are rated holistically; NSF does not publish point allocations. Some programs
add supplemental review criteria (e.g., education and broadening participation for ADVANCE).

**Practical weight for narrative effort:** Treat Intellectual Merit and Broader Impacts
as equal weight. Some NSF programs explicitly require a Broader Impacts statement in a
separate section.

---

## NEH Rubric Characteristics

NEH programs vary widely by division (Preservation and Access, Education Programs,
Public Programs, Research Programs, Challenge Grants). Common review considerations:

- Significance and scholarly quality
- Feasibility of work plan and qualifications of key personnel
- Clarity and appropriateness of proposed methods
- Potential for public impact and accessibility

NEH does not always publish numeric weights. Review the specific NOFO carefully; some
programs provide a rubric, others describe criteria without weighting.

---

## DOE Rubric Characteristics

DOE Office of Science and other applied R&D programs often use merit review panels with
explicit point scales, but the criteria shift depending on whether the grant is basic
research or technology deployment:

- Basic research: Scientific merit, relevance to program mission, qualifications of team.
- Applied/deployment: Technical approach (40), Management (20), Cost reasonableness (20),
  Relevance to DOE mission (20) — illustrative only, verify per NOFO.

---

## 1-5 Scale Rubric (Foundation Pattern)

Private foundations frequently use a 1–5 scale per criterion rather than a 100-point
aggregate. Key characteristics:

- Scores are advisory; final decisions rest with program officers or boards.
- Criteria often emphasize mission alignment, theory of change quality, and community
  relationships — dimensions that resist point-score reduction.
- A score of 3 ("adequate") typically means the proposal is fundable but not distinguished.
  Applications that score 3 across all criteria are rarely funded.

**Extraction heuristic:** The extractor recognizes patterns like `Name — 1-5 scale` or
`scored on a scale of 1 to 5`. When the rubric uses narrative descriptors (e.g., "weak /
developing / adequate / strong / exceptional"), the extractor may not capture individual
criteria cleanly; set a risk flag.

---

## Common Section Names and Their Rubric Mapping

The following table maps common NOFO section names to the criterion they most often satisfy.
Use this when the NOFO's section names and criterion names differ.

| NOFO Section Name | Often Scored Under |
|---|---|
| Statement of Need / Needs Assessment | Need |
| Program Description / Approach / Methods | Approach |
| Project Design | Approach |
| Logic Model | Approach or Evaluation |
| Evaluation Plan / Evaluation Framework | Evaluation |
| Organizational Capacity / Capability | Capacity |
| Key Personnel / Staff Qualifications | Capacity |
| Sustainability Plan | Sustainability |
| Budget Narrative | Budget (sometimes separate criterion) |
| Theory of Change | Approach or separate criterion |

---

## Extracting Sub-Criteria

Many NOFOs list "review considerations" or "sub-criteria" under each major criterion.
These are not independently scored but signal what reviewers examine. Example:

> **Criterion 2: Approach (35 points)**
> Reviewers will consider:
> - Cultural responsiveness of the training model
> - Quality of partnerships with community colleges
> - Clarity of work plan and milestones
> - Use of evidence-based CHW training curricula

These sub-criteria should be captured as notes in the narrative drafting phase, even though
they do not appear as separate entries in `evaluation_criteria[]`.

---

## Risk Flag Triggers for Rubric Extraction

Set a risk flag when:
- Extraction yields 0 criteria (foundation RFPs with narrative rubric descriptions).
- The stated total does not equal the sum of extracted weights.
- Criteria names are ambiguous or overlap (common in older HRSA NOFOs).
- Evaluation criteria are described in a table that the PDF extractor cannot parse (scanned
  documents, two-column layouts, complex table formatting).
