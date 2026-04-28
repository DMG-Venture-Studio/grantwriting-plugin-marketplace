# United Way Performance Measurement Framework Reference

United Way chapters across the United States require their community investment
grantees to measure and report program outcomes using the United Way Performance
Measurement (PM) framework. The framework is not a single national standard —
individual United Way chapters set their own common indicators, often aligned
with United Way Worldwide's (UWW) three focus areas — but most chapters share
a consistent underlying structure: program logic models, outcome tracking by
participant cohort, and reporting against pre-defined performance targets.

For grantwriter purposes, the United Way PM framework is the correct indicator
library when:
- The primary funder is a United Way chapter that allocates multi-year community
  investment funding.
- The chapter requires "common indicator" reporting against a defined set of
  outcome metrics.
- The program falls within United Way's three focus areas: Education,
  Financial Stability/Income, or Health.

This reference covers: the UWW framework structure, the three focus area domains
and their common indicator shapes, program logic model requirements, reporting
formats, feasibility considerations, and MeasurementPlan schema mapping.

---

## 1. United Way Framework Structure

### 1.1 The Three Focus Areas

United Way Worldwide organizes community investment around three interconnected
focus areas:

**Education:** Children and youth meet grade-level benchmarks, graduate from
high school, and succeed in post-secondary education and career readiness.
Signature metric at the national level: third-grade reading proficiency.
Program-level metrics: academic performance, attendance, social-emotional
learning, high school graduation, post-secondary enrollment.

**Financial Stability (Income):** Individuals and families achieve economic
self-sufficiency through employment, financial education, benefits access,
and asset building. Signature metric: percentage of families with six months
of savings as a financial cushion. Program-level metrics: job placement rates,
wage levels, benefit enrollment (EITC, SNAP, Medicaid), credit score improvement,
savings account establishment.

**Health:** Individuals and communities achieve optimal health across the
lifespan. Signature metric varies; common focus areas include food security,
mental health access, substance use, and chronic disease management.
Program-level metrics: health screenings completed, health knowledge scores,
behavior change indicators, access to primary care.

### 1.2 Common Indicators vs. Custom Indicators

United Way chapters set **common indicators** — a standardized list of outcome
metrics that multiple grantees in the same program type are all required to
track. This allows the chapter to aggregate outcomes across its portfolio
(e.g., "15 youth-serving programs collectively improved academic standing for
4,200 youth").

Within the common indicator set, individual programs may add **custom indicators**
specific to their theory of change — but common indicators are the minimum and
are non-negotiable for funded programs.

**Practical implication:** Before finalizing a MeasurementPlan for a United Way
grantee, obtain the current chapter's common indicator list. It will specify
exact outcome definitions, denominator rules, and target thresholds. The
grantwriter framework treats the chapter's published common indicators as the
`library_ref_id` source.

### 1.3 Logic Model Requirement

Most United Way chapters require grantees to submit a program logic model as
part of the community investment application. The model maps inputs, activities,
outputs, and outcomes — consistent with the W.K. Kellogg Foundation template
used by the `logic-model-toc` skill. United Way outcome indicators align to the
outcomes column of this model.

**Key distinction United Way emphasizes:** Outputs (what the program did) are
not outcomes (what changed in participants). United Way program officers
consistently flag applications that present outputs as outcomes. A common error:
"120 youth attended 10 workshops" (output, not outcome) vs. "78% of youth
improved academic standing" (outcome). See the logic model skill's SKILL.md
for the full output vs. outcome distinction.

---

## 2. Education Domain — Common Indicator Shapes

### 2.1 Academic Performance

**Definition shape:** Percentage of youth enrolled in the program who showed
improvement in academic performance from program enrollment to program year-end,
defined by the chapter as one or more of:
- GPA increase (threshold varies: typically >= 0.3–0.5 points).
- Improvement in standardized test score (e.g., NWEA MAP growth at or above
  expected growth).
- Reduction in chronic absence (typically >= 20% reduction in unexcused absences).
- Movement from failing to passing in one or more core subjects.

**Data source:** School records (via release of information or school partner
data sharing agreement), teacher reports, or standardized assessment platforms.

**Disaggregation:** Race/ethnicity, gender, grade band, school. Some chapters
require disaggregation by income level (free/reduced lunch status as proxy).

### 2.2 School Engagement / Attendance

**Definition shape:** Percentage of youth with improved or maintained school
attendance from prior year to current year, or percentage meeting state-defined
"not chronically absent" threshold (typically present >= 90% of days enrolled).

**Data source:** School attendance records. Requires school partnership or
release of information signed at enrollment.

### 2.3 Social-Emotional Learning

**Definition shape:** Percentage of youth who showed improvement on a validated
SEL measure from pre to post, or percentage meeting a defined benchmark
(e.g., >= 75th percentile on prosocial subscale).

**Instrument:** Many United Way chapters specify the instrument: Devereux Student
Strengths Assessment (DESSA), Strengths and Difficulties Questionnaire (SDQ), or
a chapter-approved custom survey. Verify which instrument the chapter accepts
before selecting `validated_screener` as the instrument in MeasurementPlan.

### 2.4 Post-Secondary Readiness

For programs serving high school youth:
- High school graduation rate (cohort-tracking required).
- FAFSA completion rate.
- Post-secondary enrollment (college, vocational training, military, employment).

---

## 3. Financial Stability Domain — Common Indicator Shapes

### 3.1 Employment Placement

**Definition shape:** Percentage of adult participants who obtained employment
(or re-obtained employment) within 90 days of completing a job readiness or
workforce program.

**Data source:** Case manager follow-up call or participant self-report at 90-day
mark. Many chapters require a second contact at 180 days for retention tracking.

### 3.2 Wage and Income Gains

**Definition shape:** Average hourly wage at job placement; percentage of
participants who increased income from baseline to 6-month post-program.

**Data source:** Pay stubs, offer letters, or self-reported income at baseline
and 6-month follow-up.

### 3.3 Benefits Access

**Definition shape:** Percentage of participants enrolled in EITC, SNAP,
Medicaid/CHIP, or other applicable benefits to which they are entitled.

**Data source:** Benefits enrollment confirmation (case manager record of
enrollment, benefit confirmation letter, or database check via Benefits Data
Trust or similar platform).

---

## 4. Health Domain — Common Indicator Shapes

### 4.1 Food Security

**Definition shape:** Percentage of participants who moved from food insecure
(USDA 6-item Food Security Scale score >= 1 affirmative response) to food
secure (zero affirmative responses) from intake to exit.

**Instrument:** USDA Household Food Security Survey Module, 6-item short form
(standard 6-item scale administered at intake and exit). This is a widely
validated, freely available instrument.

### 4.2 Mental Health Access

**Definition shape:** Percentage of participants who were screened for depression
or anxiety and, if positive, connected to a mental health provider within 30 days.

**Instrument:** PHQ-2 (2-item Patient Health Questionnaire) as initial screen;
PHQ-9 (9-item) for positive screens. See `references/survey-instrument-patterns.md`
for full PHQ scoring guidance.

### 4.3 Chronic Disease Self-Management

**Definition shape:** Percentage of participants with a chronic condition
(diabetes, hypertension, asthma) who demonstrate improved self-management
behaviors at program exit compared to intake, as measured by a validated
self-management scale.

---

## 5. Performance Targets and the "Achieved / Not Achieved" Framework

United Way chapters require grantees to set annual performance targets for each
indicator at the start of the program year and report "Achieved" or "Not Achieved"
at year-end. The structure:

1. **Target setting:** Program sets realistic targets at the beginning of the
   year (e.g., "75% of youth will show improved academic standing"). Targets
   must be justified — a chapter may push back on targets that are too low
   (below sector norms) or suspiciously high (above any comparator program).

2. **Mid-year progress report:** Many chapters require a mid-year report with
   updated projections.

3. **Annual report:** Actual outcomes reported as a percentage, compared to
   target. "Achieved" = met or exceeded target; "Not Achieved" = missed target.

4. **Narrative explanations:** For "Not Achieved" results, grantees must explain
   root causes and corrective actions. Quality narrative analysis here is as
   important as the numbers — it demonstrates program learning and accountability.

**Target calibration guidance:**
- Use prior year data as baseline when available. First-year programs should use
  sector benchmarks (e.g., MENTOR National's mentor retention benchmark: 64%
  12-month retention nationally).
- Set targets that represent meaningful improvement, not just continuation of
  status quo: if 60% of youth improved academic standing last year, a target of
  62% is not meaningful improvement.
- Do not set targets above what the evidence base supports. A program without
  comparison group data should not target outcomes that imply causal attribution.

---

## 6. The United Way PM Reporting Cycle

Typical United Way program year cycle:

| Milestone | Timing |
|---|---|
| Application/renewal with logic model | March–April |
| Award notification | June |
| Program year begins | July 1 |
| Mid-year progress report | January 15 |
| Program year ends | June 30 |
| Annual report submission | August 15–September 1 |
| Site visit (funded programs) | October–November |

**Alignment with grantwriter data_collection_plan:** The `start_date` in
`data_collection_plan` should align with the program year start (July 1 for
most chapters). The `analysis_cadence` should be `quarterly` to support the
mid-year report; `annual` analysis produces the annual report submission.

---

## 7. MeasurementPlan Schema Mapping

When building a MeasurementPlan for a United Way grantee:

- Set `library_ref: "United_Way_PM"`.
- For `library_ref_id`, use a descriptive string: `"UW-PM-Education-AcademicPerformance"`,
  `"UW-PM-Mentoring-MatchRetention"`, `"UW-PM-Health-FoodSecurity"`, etc.
- Include `capacity_level` matching the organization size.
- `data_collection_plan.start_date` should align with the United Way program year
  start date (typically July 1).
- `analysis_plan.analysis_cadence` should be `"quarterly"` to support mid-year
  reports; annual analysis for the final report.

---

## 8. Feasibility Considerations

| Indicator Type | Small | Mid | Large |
|---|---|---|---|
| Output counts (attendance, sessions) | feasible | feasible | feasible |
| School records (with partner agreement) | stretch | feasible | feasible |
| Pre/post survey (program-developed) | stretch | feasible | feasible |
| Validated SEL screener (DESSA, SDQ) | over_reach | stretch | feasible |
| Employment placement (90-day follow-up) | stretch | feasible | feasible |
| Wage/income tracking (6-month follow-up) | over_reach | stretch | feasible |
| PHQ-9 or GAD-7 screening | stretch | feasible | feasible |

---

## 9. Common Pitfalls

1. **Reporting outputs as outcomes in the annual report.** United Way program
   officers will reclassify outputs submitted as outcomes and the program will
   fail to demonstrate impact against its targets.

2. **Target-setting without baseline data.** Programs that set targets without
   prior year data tend to either miss dramatically (aspirational targets without
   operational grounding) or hit easily (low targets set to guarantee "Achieved"
   status). Neither serves the program or its funder relationship.

3. **Losing denominator integrity in pre/post designs.** If 40% of enrolled
   participants do not complete the post-survey, the reported outcome rate is
   not representative of the full cohort. Document the denominator (enrolled vs.
   completed pre-survey vs. completed both pre and post) and report the paired
   pre/post n, not just the enrolled n.

4. **Not aligning with the chapter's current common indicator definitions.**
   United Way chapters revise their common indicator definitions periodically.
   Always obtain the current chapter's reporting template (typically provided at
   the time of application or renewal) rather than relying on prior year
   definitions.

5. **Conflating United Way PM with IRIS+ or HUD measures.** For multi-funder
   programs (e.g., a housing program funded by both United Way and a CoC grant),
   the MeasurementPlan should identify both the United Way common indicators
   and the HUD performance measures, with `library_ref` set to whichever is
   the primary reporting framework and custom indicators mapped to the secondary.
