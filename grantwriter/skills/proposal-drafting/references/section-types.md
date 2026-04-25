# Section Types Reference

*Reference for the `proposal-drafting` skill. Loaded when drafting or reviewing any proposal
section. Contains structural templates, word-count guidance, common mistakes, and quality
signals for each of the eight section types in the `SectionDraft` schema.*

---

## The Eight Section Types

The `section_type` enum in `schemas/section_draft.schema.json` covers the sections that
appear across the broadest range of federal and private foundation grant applications.
Not all funders require all eight; the `rfp-analysis` RequirementsMap specifies which sections
are required for a given opportunity.

---

## 1. `needs_statement`

**Purpose:** Establish the documented, specific problem or unmet need that this grant will
address — in this community, at this time, for this population. Justify why external funding
is necessary and what happens if the problem goes unaddressed.

**Typical word count:** 500–2,000 words. Federal applications often specify 1,000–1,500 words;
foundation LOI narrative may be as short as 500 words.

**Structural template:**

1. **Hook (50–100 words).** One or two sentences grounding the reader in a specific, vivid
   illustration of the problem. Not a statistic — a scene or a concrete consequence. The
   statistic follows immediately after.

2. **Demographic and geographic context (150–300 words).** Who is affected, where, and at
   what scale? Use data specific to the service area (ZIP code, county, census tract), not
   national averages. Cite each data point with source and year.

3. **Root cause analysis (150–300 words).** Name the structural conditions — policy failures,
   disinvestment, infrastructure gaps, systemic exclusion — that produce the documented
   disparity. Do not attribute the problem to the characteristics of the population.

4. **Consequence of inaction (100–200 words).** What happens to individuals and the community
   if this need is not addressed? Frame consequences as structural costs, not as moral failure.

5. **Call to action / bridge to program (100–200 words).** Connect the documented need to the
   specific intervention proposed. This sentence is the logical hinge between the needs
   statement and the program description.

**Common mistakes:**

- **Deficit framing.** Describing the population by what it lacks rather than by the structural
  conditions that create those gaps. See `references/deficit-framing-avoidance.md` for
  the full substitution table.
- **National statistics without local anchor.** "1 in 5 Americans experience food insecurity"
  tells a federal reviewer nothing about the specific community the proposal serves.
- **Unverified claims.** Statistics without source citations. Every number must have a source,
  a year, and a page reference. Run `scripts/claim_extractor.py` and verify every
  `must_verify` claim before submission.
- **Length mismatch.** A 2,000-word needs statement for a foundation that requests an 800-word
  program narrative signals that the applicant did not read the RFP.
- **Generic program description.** The needs statement is not the place to explain what
  the program does. That belongs in `program_description`.

**Quality signals:**
- Every statistic has a cited source with year, ideally within the last 5 years.
- At least one data point is specific to the service geography (not just national).
- No deficit-framing phrases (checked by `scripts/self_score.py`).
- FK grade level appropriate to funder type (checked by `scripts/reading_level_check.py`).

---

## 2. `program_description`

**Purpose:** Explain what the organization will do with the requested funds — the specific
activities, their sequence, their evidence base, who delivers them, and what outputs result.
The program description operationalizes the theory of change.

**Typical word count:** 800–3,000 words. Federal applications may allocate 2,000–3,000 words
for the project narrative section that includes program description; foundation applications
often want 800–1,500 words.

**Structural template:**

1. **Overview statement (100–150 words).** One paragraph naming the program, its target
   population, the key activities, and the primary outcome. Should be able to stand alone
   as a summary.

2. **Activity description (400–1,200 words).** For each major activity: what it is, who
   delivers it, how frequently, for how long, and what output it produces. Use structured
   formatting (numbered list or subheadings) for federal applications; narrative paragraphs
   for foundation applications.

3. **Evidence base (150–300 words).** Cite the research or model that grounds the methodology.
   For federal funders, "evidence-based" often has a technical definition (e.g., What Works
   Clearinghouse Tier 1 or 2); know the funder's standard. For foundation funders, "informed
   by evidence" with good citations is usually sufficient.

4. **Staffing and delivery (150–300 words).** Who on staff delivers each activity? What
   qualifications, credentials, and capacity? If subcontractors are involved, identify them.

5. **Timeline (100–200 words or table).** Key milestones from award through final report.
   Federal reviewers expect a Gantt-style table or milestone list; foundation reviewers
   typically prefer narrative.

**Common mistakes:**

- **Activity list without evidence base.** Describing activities in detail but not connecting
  them to research or a named model framework.
- **Staffing gaps.** Naming activities without identifying who has the qualifications to
  deliver them.
- **Misalignment with logic model.** The program description must be internally consistent
  with any logic model submitted as an attachment.
- **Federal/foundation voice mismatch.** Federal program descriptions use precise,
  numbered, rubric-aligned structure. Foundation descriptions lead with story and vision.
  See `references/prior-winning-drafts-library.md` for pattern notes.

---

## 3. `evaluation_plan`

**Purpose:** Describe how the organization will measure whether the program achieved its
intended outputs and outcomes, and how that data will be used for learning and improvement.

**Typical word count:** 400–1,500 words.

**Structural template:**

1. **Evaluation framework (100–200 words).** Name the evaluation approach (formative,
   summative, participatory, mixed-methods) and who conducts it (internal staff, external
   evaluator, community advisory panel).

2. **Output and outcome indicators (200–500 words or table).** For each major activity,
   specify: the indicator, the data source, the collection method, the collection frequency,
   the disaggregation fields (race, gender, age, geography), and the performance target.

3. **Data management and quality assurance (100–200 words).** How data is stored, who
   reviews it, and how discrepancies are resolved.

4. **Use of findings (100–200 words).** How evaluation findings feed back into program
   improvement, reporting to the funder, and organizational learning.

**Common mistakes:**

- **Outputs disguised as outcomes.** "We will train 50 mentors" is an output. "80% of
  participants will report improved social-emotional skills at 12-month follow-up" is an
  outcome. Funders distinguish these carefully.
- **Unmeasurable outcomes.** "Participants will feel more connected to their community" with
  no specified measurement instrument.
- **Evaluation by self-report only.** Single-method measurement without any corroboration.
- **Feasibility gap.** Proposing a rigorous RCT or longitudinal follow-up study that a
  $100K program cannot actually execute.

---

## 4. `sustainability`

**Purpose:** Demonstrate that the program or its impact will continue after the grant period
ends — through diversified revenue, institutional integration, community ownership, or
earned-income strategies.

**Typical word count:** 300–800 words.

**Structural template:**

1. **Current funding landscape (100–200 words).** What is the current funding mix? What
   percentage of the program's budget does this grant represent?

2. **Post-grant revenue plan (150–400 words).** What specific revenue sources will replace
   or supplement this grant after the period ends? Be concrete: named foundations, government
   contracts, earned revenue from fee-for-service arrangements, institutional budget lines.

3. **Partnership and integration (100–200 words).** What partnerships, MOUs, or institutional
   embedding will sustain the program's reach even if full funding does not continue?

**Common mistakes:**

- **"We will seek additional funding."** This is not a sustainability plan; it is a deferral.
  Name the specific funders you are cultivating or the specific contract mechanisms you are
  pursuing.
- **Over-reliance on one source.** A sustainability plan that depends entirely on one future
  grant is a risk flag.
- **Ignoring earned revenue.** For programs where any fee-for-service model is plausible,
  failure to address it reads as a gap.

---

## 5. `org_capacity`

**Purpose:** Demonstrate that the organization has the management systems, financial health,
qualified staff, governance, and track record to execute the proposed program at the
requested scale.

**Typical word count:** 400–1,000 words.

**Structural template:**

1. **Organization overview (100–150 words).** Legal name, EIN, founding year, budget, number
   of staff, service area, and core programs.

2. **Track record (150–300 words).** Prior experience delivering similar programs, including
   relevant outcomes. Prior performance with this funder is especially powerful.

3. **Management and governance (100–200 words).** Board composition, financial oversight
   structures, audit history (unmodified opinion = strong signal), and key staff credentials.

4. **Infrastructure for this grant (100–200 words).** What internal systems — financial
   management, data systems, HR — are already in place to manage and report on this award?

**Common mistakes:**

- **Generic capacity statement.** Reusing the same org-capacity paragraph without tailoring
  it to the specific grant requirements (federal vs. private, size of award, reporting burden).
- **Missing financial health signals.** Omitting mention of audit results, indirect cost rate,
  or reserve fund when these are relevant to federal compliance reviews.
- **Staff bios too long.** Federal applications often have specific character or word limits
  for key personnel.

---

## 6. `logic_model_narrative`

**Purpose:** Provide a prose explanation of the logic model — the causal chain from inputs
through activities, outputs, short-term outcomes, long-term impact, and the assumptions at
each link.

**Typical word count:** 300–800 words. Often submitted alongside a visual logic model table;
the narrative explains the causal logic that the table cannot fully convey.

**Structural template:**

1. **Inputs summary (75–150 words).** What resources — funding, staff, community relationships,
   physical space, partnerships — are the foundation for this program?

2. **Activities to outputs (100–200 words).** For each activity, what measurable outputs
   does it produce?

3. **Outputs to outcomes causal path (150–300 words).** What is the evidence-grounded
   mechanism by which outputs lead to short-term outcomes? Name the assumptions explicitly.

4. **Outcomes to impact (75–150 words).** What longer-term change does the theory of change
   predict, and over what time horizon?

**Common mistakes:**

- **Conflating outputs and outcomes.** See `evaluation_plan` notes above.
- **Unnamed assumptions.** "Participants who complete the program will have improved outcomes"
  — this is an assumption, not a mechanism. Name it and cite the evidence that supports it.

---

## 7. `dei_statement`

**Purpose:** Articulate the organization's commitment to diversity, equity, and inclusion in
its programs, governance, staffing, and evaluation — and demonstrate that this commitment
is operationalized in concrete practice, not just aspiration.

**Typical word count:** 300–800 words. Many foundation funders now require a standalone DEI
statement; federal funders increasingly include equity criteria in their rubrics.

**Structural template:**

1. **Equity philosophy (100–150 words).** What does the organization believe about the
   structural roots of the disparities it addresses, and how does that belief shape its
   work?

2. **Program design and participant engagement (100–200 words).** How is equity centered
   in the design of services? How are participants engaged as partners in program design,
   not just as recipients?

3. **Staffing and governance (100–200 words).** How does the organization's team and board
   reflect the communities served? What are the concrete practices (compensation equity,
   hiring pipelines, board recruitment processes) that produce this?

4. **Evaluation and accountability (75–150 words).** How does the organization disaggregate
   data by race, gender, age, and other dimensions? What accountability mechanisms exist
   if equity goals are not met?

**Common mistakes:**

- **Aspirational without concrete practice.** "We are committed to equity" with no evidence
  of what that commitment requires operationally.
- **Board diversity claim without specifics.** "Our board reflects our community" should be
  backed by actual demographic data.
- **DEI as separate silo.** The best DEI statements show that equity is woven into every
  section of the proposal, not isolated in one paragraph.

---

## 8. `past_performance_narrative`

**Purpose:** Demonstrate that the organization has successfully managed prior grants of
similar scope, complexity, and compliance requirements — and that it learned from prior
performance toward continuous improvement.

**Typical word count:** 400–1,000 words. Especially important for federal renewals,
competitive continuations, and new relationships with large institutional funders.

**Structural template:**

1. **Prior grant summary (150–300 words).** Name two to three relevant prior awards, their
   funders, amounts, periods, and the specific outcomes delivered. Use numbers whenever
   possible.

2. **Performance against targets (150–300 words).** Did the organization meet, exceed, or
   fall short of the targets it proposed? If it fell short, what did it learn and what
   changed?

3. **Funder relationship and compliance (100–200 words).** Were reports submitted on time?
   Were there any cost disallowances or audit findings? (If yes, address proactively.)

4. **Application to this grant (100–150 words).** What specific lessons from prior
   performance will improve execution of this proposed program?

**Common mistakes:**

- **Omitting underperformance.** Sophisticated federal reviewers check prior performance
  in grants.gov data. Omitting a year where targets were missed and the funder knows about
  it reads as evasion.
- **Generic claims without data.** "We have a strong track record" with no specific numbers,
  funders, or outcomes.
- **Mismatched scale.** Citing a $25K community garden grant as evidence of capacity to
  manage a $1.2M federal award is counterproductive.
