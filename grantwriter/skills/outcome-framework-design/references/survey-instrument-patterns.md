# Survey Instrument Patterns Reference

Survey instruments are the most commonly proposed — and most commonly
misimplemented — data collection method in nonprofit program evaluation. This
reference covers: pre/post survey design principles, validated screener selection
and administration, Likert scale calibration, disaggregation-aligned instrument
design, common administration failures, and instrument selection by capacity level.

---

## 1. Pre/Post Survey Design

A pre/post survey design measures the same construct at two time points —
before program exposure (pre) and after program exposure (post) — and calculates
change as a metric of program effect. Pre/post designs are the most feasible
outcomes methodology for mid-capacity nonprofits: they do not require a control
group, can be administered entirely within program operations, and produce
defensible evidence for funders that accept "pre-experimental" designs.

### 1.1 Design Principles

**Minimum time between pre and post:** The program must deliver sufficient
"dose" between pre and post to expect detectable change. Administering pre and
post within the same week is invalid — the change will reflect measurement noise,
not program effect. As a rule of thumb, the program must deliver its core
intervention (the activities most likely to drive the target outcome) before the
post survey is administered.

**Paired vs. unpaired analysis:** Paired analysis compares pre and post scores
for the same individual, matched by a stable `participant_id`. Unpaired analysis
compares the mean of the pre-survey cohort to the mean of the post-survey cohort
without matching individuals. Paired analysis is more statistically powerful
and more defensible; always design for paired analysis and flag any unpaired
results clearly.

**Denominator integrity:** Define the denominator before data collection begins.
Options:
- All enrolled participants (including those who do not complete the post survey).
- Only paired (pre AND post) participants.
Report both: the enrolled denominator (total program reach) and the paired
denominator (participants included in the outcomes analysis). A paired n that
is < 50% of enrolled n suggests a post-survey administration problem, not a
program effectiveness problem — fix the administration protocol first.

**Pre-survey timing:** Administer at or before program enrollment, before any
program activities occur. A pre-survey administered after the first program
session is no longer truly "pre" — it measures change from the post-first-session
baseline, not the true pre-program baseline.

**Post-survey timing:** Administer at program completion or at a defined time
point (e.g., 90 days, 6 months post-enrollment). For programs with rolling
enrollment and variable completion timing, define "post" as: program completion
OR 90 days after enrollment (whichever comes first), with a makeup protocol for
participants who disengage early.

### 1.2 The `examples/pre-post-survey-template.xlsx` Structure

The grantwriter template at `examples/pre-post-survey-template.xlsx` has three
sheets:

**Pre-Survey sheet:** `participant_id`, `date`, `q1_likert`, `q2_likert`,
`q3_open`, `demographics_age`, `demographics_race`. The `participant_id` field
is the matching key — it must be identical in Pre-Survey and Post-Survey for
paired analysis to work.

**Post-Survey sheet:** Identical column structure. The same `participant_id`
values link pre to post rows.

**Codebook sheet:** Question text, scale description, and scoring rules for
each item. The Codebook sheet is the authoritative reference for how each
question is scored and disaggregated. Never score survey data without
consulting the Codebook.

### 1.3 Custom Survey Development vs. Validated Instruments

**Custom surveys** are appropriate when:
- No validated instrument measures the specific construct the program targets.
- The construct is simple enough that face validity is sufficient (e.g., "I know
  where to call if I face an eviction notice").
- The funder does not require a validated instrument.

**Limitations of custom surveys:**
- No established reliability/validity evidence.
- Cannot benchmark against other programs or populations.
- May not survive peer review if the proposal claims evidence-based outcomes.

**When to use a validated instrument:**
- The construct is complex (social-emotional skills, depression, anxiety,
  substance use severity, food security).
- The funder requires comparison to external norms.
- The program description cites an evidence base that used a specific instrument.
- The program is building toward a rigorous evaluation design.

---

## 2. Validated Screeners

### 2.1 PHQ-9 (Patient Health Questionnaire — 9 item)

**Purpose:** Screen for depression severity in adults 18+.

**Items:** 9 items, each scored 0–3 (Not at all, Several days, More than half
the days, Nearly every day). Total score range: 0–27.

**Scoring:**
- 0–4: Minimal depression
- 5–9: Mild depression
- 10–14: Moderate depression
- 15–19: Moderately severe
- 20–27: Severe depression

**Standard cut-point:** >= 10 is a positive screen for moderate or greater
depression. Positive screens should trigger clinical assessment and referral.

**Short form (PHQ-2):** Items 1 and 2 of the PHQ-9 (anhedonia and depressed
mood). Use as initial screening instrument; follow positive PHQ-2 (score >= 3)
with full PHQ-9. PHQ-2 is appropriate for small-capacity organizations or
settings where full PHQ-9 administration is not feasible.

**Administration notes:**
- Self-administered or interviewer-administered; approximately 3 minutes.
- Validated in primary care, community health, and social service settings.
- Freely available at phqscreeners.com.
- Do not administer without a protocol for what happens when a participant
  scores in the moderately severe or severe range — this is an ethical
  requirement, not just a design recommendation.

**Feasibility rating in the grantwriter matrix:** `pre_post_survey` → `mid`.
For mid-capacity organizations with a trained case manager administering and
a referral protocol in place: `feasible`. For small organizations without a
clinical referral pathway: `stretch`.

**MeasurementPlan instrument key:** Use `validated_screener` (not `pre_post_survey`)
for PHQ-9 because it is a clinically validated instrument, not a program-developed
survey.

### 2.2 GAD-7 (Generalized Anxiety Disorder — 7 item)

**Purpose:** Screen for generalized anxiety disorder severity in adults.

**Items:** 7 items, scored 0–3. Total score range: 0–21.

**Scoring:**
- 0–4: Minimal anxiety
- 5–9: Mild anxiety
- 10–14: Moderate anxiety
- 15–21: Severe anxiety

**Standard cut-point:** >= 10 for moderate or greater anxiety.

**Administration notes:** Identical to PHQ-9; 2–3 minutes; freely available.
Typically administered alongside PHQ-9 as a combined mental health screener
(PHQ-9 + GAD-7 = 16 items, approximately 7 minutes combined).

**Feasibility:** Same as PHQ-9. Requires referral protocol for high-scorers.

### 2.3 SDQ (Strengths and Difficulties Questionnaire)

**Purpose:** Screen for emotional and behavioral difficulties in children and
youth ages 4–17.

**Versions:**
- Parent-report (ages 4–17): completed by parent or caregiver, 5–10 minutes.
- Teacher-report (ages 4–17): completed by teacher, 5–10 minutes.
- Self-report (ages 11–17): completed by the young person, approximately 5 minutes.

**Subscales (5):**
- Emotional symptoms (5 items)
- Conduct problems (5 items)
- Hyperactivity/inattention (5 items)
- Peer relationship problems (5 items)
- Prosocial behavior (5 items — positive subscale)

**Total Difficulties Score:** Sum of first four subscales (range 0–40; lower = better).
**Prosocial score:** Fifth subscale (range 0–10; higher = better).

**Scoring:** Published norms (normal, borderline, abnormal cut-points) by age
band and informant. Available at sdqinfo.org. Free for non-commercial use.

**Administration notes:** The most widely used screening tool for youth social-
emotional development in UK and Commonwealth contexts; increasingly used in US
nonprofit settings. Standard choice for United Way and other funders requiring
SEL outcomes for youth programs. Requires scorer training (approximately 2 hours
for consistent application of norms).

**Feasibility rating:** `validated_screener` → `mid` minimum.
- Small capacity without trained staff: `over_reach`.
- Mid capacity with trained case manager and parent consent protocol: `stretch`.
- Mid/large capacity with systematic administration at enrollment and exit: `feasible`.

### 2.4 AUDIT-C (Alcohol Use Disorders Identification Test — Consumption)

**Purpose:** Screen for hazardous or harmful alcohol use.

**Items:** 3 items (frequency of drinking, typical quantity, frequency of
heavy drinking). Each scored 0–4. Total range: 0–12.

**Cut-points:** >= 3 (women) or >= 4 (men) indicates hazardous drinking.

**Administration:** Self-administered, approximately 1 minute. Validated in
primary care and emergency settings; increasingly used in social service intake.

**Feasibility:** `validated_screener` → `mid` (straightforward to administer
but requires protocols for positive screens and a sensitivity-appropriate
intake setting — e.g., do not administer in a group setting).

### 2.5 USDA 6-Item Food Security Survey Module (Short Form)

**Purpose:** Classify household food security status as food secure, marginally
food insecure, low food security, or very low food security.

**Items:** 6 items with "yes/no" or frequency responses, administered via interview
or self-report. Affirmative responses indicate food insecurity events.

**Scoring:**
- 0 affirmatives: food secure.
- 1–2 affirmatives: marginally food insecure.
- 3–4 affirmatives: low food security.
- 5–6 affirmatives: very low food security.

**Administration:** 2–3 minutes; freely available from USDA Economic Research
Service. Standard choice for food-security outcome measurement in nutrition,
food pantry, and community health programs.

**Feasibility rating:** `validated_screener` → `mid` (simple to administer,
but context matters — household size and income questions may be sensitive in
some populations).

---

## 3. Likert Scale Calibration

### 3.1 Scale Length

**5-point Likert:** The most common choice for social service program surveys.
Provides adequate variance for change detection while being simple for
participants to complete. Standard labels:
1 = Strongly Disagree, 2 = Disagree, 3 = Neutral/Neither, 4 = Agree, 5 = Strongly Agree.

**4-point Likert (forced choice):** Removes the neutral midpoint. Use when the
construct requires participants to express a direction; avoid in sensitive topics
where a genuine neutral response is meaningful.

**7-point Likert:** Provides additional variance and is theoretically more
sensitive to small changes. Use for research-grade data collection where
statistical power calculations justify the added response options. Typically
not appropriate for program evaluation surveys administered to low-literacy or
high-stress populations.

### 3.2 Item Writing Rules

1. **One construct per item.** "I feel confident and able to find housing" is
   two constructs (confidence + ability). Split: "I feel confident that I can
   find stable housing" and "I have the skills to navigate the housing application
   process."

2. **Avoid double negatives.** "I do not feel unable to find help" is ambiguous.
   Rewrite as "I feel able to find help."

3. **Use the same time reference.** All items should refer to the same time
   window: "In the past 30 days..." or "Right now, at this moment..." Mixing
   time references invalidates score aggregation.

4. **Match the scale to the question.** Agreement scales ("I agree that...")
   are not appropriate for frequency items ("How often do you...") or quality
   items ("How good was...").

### 3.3 Minimum Detectable Change

For a 5-point Likert scale with typical inter-item correlation in social service
surveys (r ≈ 0.3–0.5), a change of 0.5–1.0 points on a composite score is
generally considered a meaningful practical difference. A change of 0.2 points
or less is typically within measurement noise. Set pre/post change thresholds
accordingly: a threshold of >= 0.5 points on a 3-item composite scale is a
reasonable benchmark for most housing self-efficacy or service knowledge items.

---

## 4. Disaggregation-Aligned Instrument Design

### 4.1 Required Disaggregation Fields (Equity Baseline)

Every measurement plan in the grantwriter framework requires disaggregation of
all indicators by at minimum:
- `race_ethnicity`
- `age_band`
- `gender`
- `zip3` (or equivalent geographic unit)

This is a non-negotiable minimum per playbook §4.5 and the equity-baseline norm
embedded in the MeasurementPlan schema (`disaggregation_fields` minimum items: 1,
but program practice sets the floor higher).

### 4.2 Collecting Disaggregation Data on Survey Instruments

Demographic items must be on every survey instrument administered, or linked
to intake records that are merged at analysis time. Do not assume that program
records and survey responses can be linked without a `participant_id` bridge.

**Race/ethnicity:** Use OMB Statistical Policy Directive 15 (2024 revision)
categories. The 2024 revision added "Middle Eastern or North African" as a
distinct category and updated the combined race/ethnicity question format.
Standard response options:
- American Indian or Alaska Native
- Asian
- Black or African American
- Hispanic or Latino
- Middle Eastern or North African (OMB 2024 addition)
- Native Hawaiian or Other Pacific Islander
- White
- Multiracial (or "More than one race")
- Prefer not to answer

**Age:** Collect age at survey administration (not date of birth, which is PII).
Compute age bands at analysis: 0–11, 12–17, 18–24, 25–34, 35–44, 45–54, 55–64, 65+.

**Gender:** Include non-binary/gender non-conforming options per SAMHSA 2024
data standards guidance. Standard response options:
- Female, Male, Non-binary, Transgender female, Transgender male,
  Gender non-conforming, Prefer not to answer, Self-describe (open text).

### 4.3 Privacy Protections for Survey Data

- Do not collect full name and date of birth on the same form as sensitive
  survey responses (PHQ-9, substance use screeners, housing instability items).
- Use `participant_id` as the linking key; keep the `participant_id` to name
  lookup table in a separate, secured system.
- Suppress cells with n < 10 in all disaggregated reporting.
- Geographic data: report at ZIP-3 level (first three digits of ZIP code) in
  external reports; ZIP-5 only for internal program management.
- See `pii-deidentification` skill and playbook §4.5 for the full PII protocol.

---

## 5. Common Administration Failures

1. **Administering the post-survey on the last day of the program in a group
   setting.** Participants completing the survey in a group with a program staff
   member present will show inflated positive responses (social desirability
   bias). Administer post-surveys privately, ideally after program completion
   with no staff present.

2. **Not having a makeup protocol.** If the post-survey is only administered
   at the final program session and 30% of participants miss that session, 30%
   of data is lost. Build in a mail/email/phone makeup within 2 weeks of
   program completion.

3. **Mismatching participant IDs.** If the `participant_id` on the pre-survey
   does not match the post-survey (spelling variation, use of nickname vs.
   legal name, data entry error), the records cannot be paired. Use a
   computer-generated ID assigned at intake, not a name.

4. **Administering a complex validated screener without training.** SDQ, AUDIT-C,
   and PHQ-9 have administration instructions that affect validity. An untrained
   staff member who explains questions incorrectly or fails to create appropriate
   privacy conditions will generate unreliable data.

5. **Not reviewing the Codebook before analysis.** All scoring and disaggregation
   rules are in the Codebook sheet. Analyzing Likert responses without the
   Codebook produces arbitrary numeric results that do not correspond to the
   construct the instrument was designed to measure.
