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

---

## Anti-Patterns: Rubrics That Change Meaning Across Agencies

The same criterion name can carry fundamentally different meaning and weight depending on
the agency. Treating a word like "Need," "Approach," or "Capacity" as a stable concept
across funders is a common extraction and drafting error.

### "Need"

- **HRSA community health:** Need is a discrete section worth 20–30 points (out of 100).
  Reviewers expect quantitative burden data — HRSA Data Warehouse statistics, county health
  rankings, primary-care shortage area designations. A narrative description of community
  suffering without numbers scores low. HRSA defines "need" as demonstrated gap relative
  to a target population, not organizational motivation.

- **SAMHSA behavioral health:** The analogous criterion is often called "Statement of
  Need" and weighted similarly (15–25 points). However, SAMHSA reviewers additionally
  expect GPRA-aligned baseline data — specifically the indicators that will be tracked
  post-award. A "Need" section that does not foreshadow the evaluation plan is incomplete
  in SAMHSA terms even if the community statistics are solid.

- **NSF:** NSF has no criterion called "Need." The closest analog is the "Significance"
  component embedded within Intellectual Merit — but Significance at NSF is about advancing
  knowledge in a field, not documenting a community health gap. Confusing health-equity
  framing with NSF's knowledge-advancement framing is a disqualifying mismatch. NSF
  reviewers are researchers, not program officers concerned with service delivery.

### "Approach"

- **HRSA:** Approach is typically the highest-weighted criterion (30–40 points). Reviewers
  want a step-by-step implementation narrative: activities, timeline, responsible staff,
  partners, and how each activity links to an outcome. A vision statement or theory of
  change that does not specify who does what by when scores poorly.

- **SAMHSA:** "Approach" is embedded within a broad Project Narrative criterion that also
  covers need, evidence base, and population description. The evidence-base subsection is
  critical: SAMHSA expects citations to SAMHSA-listed evidence-based practices. An
  innovative but unlisted practice requires a justification that adds length and risk.

- **NSF:** NSF's "Approach" criterion is about research methodology and technical feasibility.
  Reviewers are peers evaluating whether the experimental design is sound, the methods are
  appropriate, and the timeline is realistic for a research project. Community partnerships,
  outreach activities, and service delivery logistics are irrelevant here and will be
  ignored or viewed as scope creep.

### "Capacity"

- **HRSA:** Organizational Capacity (15–25 points) focuses on the applying organization's
  track record with federal grants, relevant staff credentials, facilities, and existing
  community partnerships. A strong Capacity section lists prior federal awards with amounts
  and outcomes.

- **SAMHSA:** SAMHSA's equivalent ("Organizational Capability" or "Staff Qualifications")
  emphasizes lived-experience staff and peer specialists alongside clinical credentials.
  An all-clinical staff roster without peer support roles is a weakness in SAMHSA
  behavioral health reviews.

- **NSF:** Capacity at NSF is assessed as "Investigator(s)" — primarily the PI's and
  co-PI's publication records, prior NSF awards, and institutional support (facilities,
  equipment access). Organizational track record in service delivery is not relevant.
  An excellent community health nonprofit with no research publication record would score
  very low on this criterion in an NSF review.

---

## Reading Committee Composition

Understanding who sits on a review panel changes what you emphasize and how you write.

### Federal Review Panels

Federal grant review panels are assembled by the program office and typically include:

- **Subject-matter experts (2–3 per application):** Researchers, clinicians, or program
  practitioners with direct expertise in the topic area. They read every section and score
  each criterion independently before a consensus call. For HRSA and SAMHSA, these are
  often practicing clinicians, public health professionals, or academics with community
  health backgrounds. For NIH and NSF, they are active researchers in the relevant field.

- **Statistician or evaluator (not always present, but common in NIH):** Reviews the
  evaluation design, sample size justification, and data analysis plan. A weak methods
  section is penalized disproportionately when a statistician is on the panel.

- **Program officer (non-scoring observer):** Present to ensure process integrity and
  answer procedural questions. The program officer does not score applications in most
  federal review processes, but their institutional knowledge of the agency's current
  priorities can shape how the panel interprets borderline cases in the consensus discussion.

- **Reviewer with lived experience (SAMHSA-specific):** SAMHSA increasingly seats
  reviewers who have personal experience with the behavioral health conditions being
  addressed. These reviewers evaluate authenticity of community engagement claims and
  whether the applicant's language is respectful and recovery-oriented.

### Foundation Review

Foundation review processes are more varied and less transparent, but the common structure is:

- **Program officer (primary reader):** The program officer reads every application in
  their portfolio area and makes a recommendation. Their read is the most influential
  factor in most foundation decisions. Unlike federal panels, foundation program officers
  often make or effectively determine the final award decision.

- **Outside reader (sometimes):** Larger foundations may commission an external content
  expert for complex or technical proposals. This reader typically scores on a rubric and
  returns comments to the program officer, who weighs them alongside their own assessment.

- **Board committee:** The board's program or grants committee ratifies the program
  officer's recommendations at regular intervals (quarterly or semi-annually). In practice,
  boards rarely override a program officer's recommendation unless the grant amount is
  unusually large or the applicant is unknown to the foundation.

- **Peer organizations (rare):** Some community foundations use participatory grantmaking
  processes where organizations from the same sector review and score peer applications.
  If this process is disclosed in the RFP, adjust tone and framing accordingly — a peer
  reviewer from a similar organization will notice overclaiming and vague partnership language
  more readily than an external funder.

---

## How Rubric Weights Signal Reviewer Priorities

The point distribution in a rubric is a direct signal of what the funder values most.
Read weights as instructions, not just scoring buckets:

- **A 35-point Approach criterion** means the reviewer will spend the most time on
  methodology. A vision statement in that section is insufficient. The reviewer expects
  a detailed, step-by-step plan with named activities, responsible parties, milestones,
  and an explicit link from each activity to each outcome. Budget and staffing details
  that appear in other sections should be echoed here. "We will implement evidence-based
  X" with no specifics will score in the bottom quartile.

- **A 25-point Need criterion** means burden data must dominate the opening section.
  If the rubric allocates 25 points to Need and your Need section is one paragraph,
  you are signaling to the reviewer that you have not read the rubric. Reviewers
  score against the stated considerations; if the NOFO says "extent and severity of
  the problem in the target area," provide county-level statistics, not national averages.

- **A 20-point Evaluation criterion** means the reviewer will verify that outcomes are
  measurable and that a credible data-collection plan exists. If the funder is SAMHSA,
  this means GPRA measures must be named. If the funder is HRSA, this means the logic
  model must link activities to short- and long-term outcomes with a timeline.

- **A 10-point Sustainability criterion** means sustainability matters but is not the
  deciding factor. One page with a concrete plan (diversified funding sources, in-kind
  support, institutional commitment letters) is sufficient. Do not over-invest narrative
  effort in a low-weight criterion at the expense of high-weight ones.
