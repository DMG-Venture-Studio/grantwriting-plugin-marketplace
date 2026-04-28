---
program_ref: youth-mentoring
library_ref: United_Way_PM
version: 0.1.0
created_at: "2026-04-01T00:00:00Z"
capacity_level: mid
indicators:
  - id: academic-standing-improvement
    name: Academic Standing Improvement Rate
    definition: >-
      Percentage of enrolled youth who show measurable improvement in academic
      standing from program enrollment to program year-end, defined as:
      (a) GPA increase of >= 0.3 points, or (b) improvement from failing to
      passing in at least one core subject, or (c) reduction in unexcused
      absences by >= 20% compared to prior school year.
      Data source: school records obtained via signed release of information
      or school-reported data through school partner agreements.
    instrument: administrative_data
    cadence: annual
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
      - school_grade_band
    feasibility_rating: feasible
    library_ref_id: "UW-PM-Education-AcademicPerformance"
    tied_to_logic_model_outcome: short-term-academic-improvement
  - id: social-emotional-learning-pre-post
    name: Social-Emotional Learning Score (Pre/Post)
    definition: >-
      Change in mean score on a validated social-emotional learning (SEL)
      screener administered at program enrollment (pre) and program year-end
      (post). Instrument: Strengths and Difficulties Questionnaire (SDQ)
      self-report version for ages 11-17, or the SDQ parent-report version
      for youth ages 10-11. Positive outcome: mean total difficulties score
      decreases by >= 2 points from pre to post, or prosocial subscale score
      increases by >= 1 point.
    instrument: validated_screener
    cadence: pre_post
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
    feasibility_rating: stretch
    library_ref_id: "UW-PM-Youth-SocialEmotional"
    tied_to_logic_model_outcome: short-term-social-emotional-growth
  - id: mentor-retention-12mo
    name: Mentor Retention at 12 Months
    definition: >-
      Percentage of mentor-mentee matches that remain active (at least one
      documented contact in the last 30 days) at the 12-month anniversary of
      the match date. Numerator: active matches at month 12. Denominator: all
      matches initiated in the cohort with a 12-month anniversary date within
      the reporting period.
    instrument: program_participation_data
    cadence: annual
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
    feasibility_rating: feasible
    library_ref_id: "UW-PM-Mentoring-MatchRetention"
    tied_to_logic_model_outcome: short-term-trusted-adult-connection
  - id: trusted-adult-self-report
    name: Youth Report Having a Trusted Adult (Pre/Post)
    definition: >-
      Percentage of enrolled youth who, at program year-end (post), agree or
      strongly agree with the statement "I have at least one adult in my life
      I trust and can go to for advice." Baseline (pre): same item at program
      enrollment. Positive outcome: percentage increases by >= 10 percentage
      points from pre to post, or >= 70% of youth affirm at post.
      Survey: program-developed 5-item Likert survey (see
      examples/pre-post-survey-template.xlsx for template structure).
    instrument: pre_post_survey
    cadence: pre_post
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
    feasibility_rating: stretch
    library_ref_id: null
    tied_to_logic_model_outcome: short-term-trusted-adult-connection
  - id: workshop-attendance-rate
    name: Monthly Workshop Attendance Rate
    definition: >-
      Percentage of enrolled youth who attended at least one monthly group
      workshop in a given calendar month. Calculated monthly: numerator is
      youth with at least one workshop sign-in in the month; denominator is
      all youth with active enrollment status in the month.
      Data source: workshop attendance logs signed by facilitator.
    instrument: attendance_log
    cadence: monthly
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
    feasibility_rating: feasible
    library_ref_id: "UW-PM-Youth-ProgramParticipation"
    tied_to_logic_model_outcome: null
data_collection_plan:
  responsible_role: "Data and Evaluation Coordinator"
  start_date: "2026-07-01"
  quality_assurance_steps:
    - "Program enrollment and match dates entered in case management system within 24 hours of intake by Lead Mentor Coordinator."
    - "Attendance logs for all workshops submitted to Data and Evaluation Coordinator within 3 business days of each workshop."
    - "Pre-survey administered at enrollment meeting; post-survey administered at year-end celebration event or mailed if youth does not attend."
    - "School records request letters sent at enrollment with signed release; records requested annually in June."
    - "SDQ screener administered by Case Manager/Mentor Liaison at intake and year-end; scoring reviewed by Data Coordinator for completeness before entry."
    - "Quarterly data audit: random 10% sample of records reviewed against case management entries by Data and Evaluation Coordinator."
analysis_plan:
  analysis_cadence: quarterly
  summary_format: narrative_report
  disaggregation_priorities:
    - race_ethnicity
    - age_band
    - gender
    - zip3
    - school_grade_band
---

# Measurement Plan: Youth Mentoring Initiative (Workforce-Readiness Frame)

**Organization:** Harborline Community Services
**Program:** Youth Mentoring Initiative (`youth-mentoring`)
**Library:** United Way Performance Measurement Framework
**Capacity level:** Mid
**Version:** 0.1.0
**Created:** 2026-04-01

---

## Purpose

This measurement plan operationalizes outcome indicators for Harborline's Youth
Mentoring Initiative under the United Way Performance Measurement (PM) framework.
The United Way PM framework is appropriate for this program because Harborline
receives United Way allocations for the YMI and must report against United Way
common indicators. The workforce-readiness framing connects academic performance
and social-emotional development to longer-term economic mobility — relevant for
funders who evaluate youth programs on workforce pipeline outcomes.

This plan is designed for a mid-capacity organization. Three of five indicators
are rated `feasible` (collectible from existing program records); two are rated
`stretch` (require systematic survey administration or a validated screener).
No indicator is rated `over_reach`. See the HITL gate section for stretch
indicator confirmation requirements.

---

## Indicator Summary

| ID | Name | Instrument | Cadence | Feasibility |
|---|---|---|---|---|
| academic-standing-improvement | Academic Standing Improvement Rate | administrative_data | annual | feasible |
| social-emotional-learning-pre-post | SEL Score Pre/Post (SDQ) | validated_screener | pre_post | stretch |
| mentor-retention-12mo | Mentor Retention at 12 Months | program_participation_data | annual | feasible |
| trusted-adult-self-report | Youth Report Having a Trusted Adult | pre_post_survey | pre_post | stretch |
| workshop-attendance-rate | Monthly Workshop Attendance Rate | attendance_log | monthly | feasible |

---

## United Way PM Library Alignment

United Way's Performance Measurement framework uses a logic model structure and
tracks indicators across three domains: participation (who and how many),
outcomes (what changed), and cost-effectiveness (optional at this capacity level).

This plan covers participation (`workshop-attendance-rate`, `mentor-retention-12mo`)
and outcome (`academic-standing-improvement`, `social-emotional-learning-pre-post`,
`trusted-adult-self-report`) indicators. Cost-effectiveness calculation is deferred
to a future plan version (requires mid-to-large capacity for systematic tracking).

For details on the United Way PM framework, including common indicators, the
theory-of-change integration protocol, and the annual reporting template, see
`references/united-way-pm.md`.

---

## Validated Screener: SDQ

The `social-emotional-learning-pre-post` indicator uses the Strengths and
Difficulties Questionnaire (SDQ), a validated 25-item screening instrument with
well-established norms for ages 4–17. The SDQ is freely available for non-commercial
use from sdqinfo.org. Key properties:

- **Subscales:** Emotional problems, conduct problems, hyperactivity/inattention,
  peer problems, prosocial behavior.
- **Total Difficulties score:** Sum of first four subscales (range 0–40;
  lower = fewer difficulties).
- **Scoring:** Standardized cut-points for normal, borderline, and abnormal ranges.
- **Administration time:** ~5 minutes self-report; 10 minutes parent-report.

For a mid-capacity organization, SDQ administration at two time points per youth
is achievable but requires trained administration. The Case Manager/Mentor Liaison
must receive 2-hour training on SDQ administration before the first collection
wave. See `references/survey-instrument-patterns.md` for validated screener
administration guidance.

---

## Disaggregation Requirements

All indicators are disaggregated by `race_ethnicity`, `age_band`, `gender`, and
`zip3` at minimum. `academic-standing-improvement` is additionally disaggregated
by `school_grade_band` (elementary 3–5, middle 6–8, high school 9–12) because
academic trajectory varies substantially by grade level.

Cells with n < 10 are suppressed in external reporting. For the `trusted-adult`
and `social-emotional` indicators, suppression thresholds apply to each
disaggregated cell in the final analysis table.

Race/ethnicity categories: use the same OMB 2024 categories as in the enrollment
form. Do not recode or combine categories in analysis without explicit program
director approval.

---

## Stretch Indicators

**`social-emotional-learning-pre-post` (validated_screener):** Requires SDQ
forms at two time points and trained administration. Rated `stretch` for mid
capacity. HITL gate: evaluation lead confirms (a) staff trained on SDQ
administration before launch, (b) a protocol for reaching youth who do not
attend the year-end event for post-survey administration.

**`trusted-adult-self-report` (pre_post_survey):** Requires systematic survey
administration at enrollment and year-end. Rated `stretch` for mid capacity.
The pre-post survey template is at `examples/pre-post-survey-template.xlsx`.
HITL gate: evaluation lead confirms a non-event-dependent administration pathway
(mail/digital fallback) to preserve denominator integrity.

---

## HITL Gate

Before this plan is accepted for use in grant applications or United Way reporting,
the evaluation lead must confirm:

1. School partner agreements are in place for records release, or a signed
   release of information is collected at enrollment.
2. SDQ administration training is scheduled before the first program cohort
   pre-survey.
3. A post-survey fallback protocol (mail or digital survey) is in place so that
   youth not attending the year-end event are still reachable.
4. Attendance log workflow is integrated into the case management system or
   a designated form submitted within 3 business days.
5. Disaggregation fields (race/ethnicity, age, gender, ZIP) are present on
   the current enrollment form.
