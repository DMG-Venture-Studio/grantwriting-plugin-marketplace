---
program_ref: housing-navigation
library_ref: HUD_performance
version: 0.1.0
created_at: "2026-04-01T00:00:00Z"
capacity_level: mid
indicators:
  - id: exits-to-permanent-housing
    name: Exits to Permanent Housing
    definition: >-
      Percentage of program participants who exited to a permanent housing
      destination (owned or rented housing, living with family without
      time limit) during the reporting period, divided by total participants
      with a known exit destination. HUD permanent housing destination codes
      apply (codes 3, 10, 11, 19, 20, 21, 22 per HMIS Data Standards).
    instrument: program_participation_data
    cadence: quarterly
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
      - household_type
    feasibility_rating: feasible
    library_ref_id: "HUD-CoC-PM-Exits-Permanent"
    tied_to_logic_model_outcome: short-term-exits-to-permanent
  - id: returns-to-homelessness-6mo
    name: Returns to Homelessness within 6 Months
    definition: >-
      Percentage of participants who exited to permanent housing and returned
      to homelessness (re-entered shelter or unsheltered status as recorded in
      HMIS) within 180 days of their permanent housing exit date.
      Numerator: participants with a re-entry date within 180 days.
      Denominator: all participants with a permanent housing exit in the
      look-back period with sufficient follow-up time (>= 180 days since exit).
    instrument: administrative_data
    cadence: annual
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
      - household_type
    feasibility_rating: feasible
    library_ref_id: "HUD-CoC-PM-Returns-Homelessness"
    tied_to_logic_model_outcome: medium-term-housing-stability
  - id: length-of-stay-homelessness
    name: Average Length of Homeless Episode (Days)
    definition: >-
      Mean number of days between a participant's intake (first contact or
      shelter entry date) and their exit to permanent housing. Calculated
      only for participants with a confirmed permanent housing exit.
      Outliers above 365 days are reported separately but included in the mean.
    instrument: program_participation_data
    cadence: quarterly
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
    feasibility_rating: feasible
    library_ref_id: "HUD-CoC-PM-Length-of-Stay"
    tied_to_logic_model_outcome: short-term-exits-to-permanent
  - id: housing-self-efficacy-pre-post
    name: Housing Self-Efficacy (Pre/Post Survey Score Change)
    definition: >-
      Change in mean score on a 5-item Likert self-efficacy survey administered
      at intake (pre) and at case closure or 90 days post-enrollment (post).
      Scale: 1 (Strongly Disagree) to 5 (Strongly Agree). Positive change is
      defined as a mean score increase of >= 0.5 points from pre to post.
      The survey instrument is `examples/pre-post-survey-template.xlsx` q1 and q2.
    instrument: pre_post_survey
    cadence: pre_post
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
    feasibility_rating: stretch
    library_ref_id: null
    tied_to_logic_model_outcome: short-term-service-knowledge
  - id: eviction-diversion-rate
    name: Eviction Diversion Rate
    definition: >-
      Percentage of participants referred with an active eviction notice who
      successfully avoided formal eviction judgment and remained housed at
      90 days post-case-closure. Numerator: participants with no eviction
      judgment and confirmed housing at 90-day follow-up contact.
      Denominator: all participants referred with an active eviction notice
      who completed the diversion process (closed cases only).
    instrument: administrative_data
    cadence: quarterly
    disaggregation_fields:
      - race_ethnicity
      - age_band
      - gender
      - zip3
      - household_type
    feasibility_rating: feasible
    library_ref_id: "HUD-ESG-CV-Eviction-Diversion"
    tied_to_logic_model_outcome: short-term-exits-to-permanent
data_collection_plan:
  responsible_role: "Data and Evaluation Coordinator"
  start_date: "2026-07-01"
  quality_assurance_steps:
    - "Intake data entered in HMIS within 48 hours of first contact by case manager."
    - "Monthly HMIS data quality report reviewed by Data and Evaluation Coordinator; errors corrected within 5 business days."
    - "Pre-survey administered at intake; post-survey administered at case closure or 90-day mark, whichever comes first."
    - "10% random sample of case files audited quarterly against HMIS entries for accuracy."
    - "Annual external data quality review by contracted evaluator (C-01 in federal budget)."
analysis_plan:
  analysis_cadence: quarterly
  summary_format: narrative_report
  disaggregation_priorities:
    - race_ethnicity
    - household_type
    - age_band
    - gender
    - zip3
---

# Measurement Plan: Housing Navigation and Stability Services

**Organization:** Harborline Community Services
**Program:** Housing Navigation and Stability Services (`housing-navigation`)
**Library:** HUD CoC and ESG Performance Measures
**Capacity level:** Mid
**Version:** 0.1.0
**Created:** 2026-04-01

---

## Purpose

This measurement plan operationalizes the outcome indicators for Harborline's
Housing Navigation and Stability Services program. Indicators are drawn from
the HUD Continuum of Care and ESG performance measure framework, which is the
natural standard for housing programs seeking federal CoC or ESG funding and
aligns with HMIS data already collected by the program.

This plan is designed for a mid-capacity organization: instruments are
achievable with existing HMIS infrastructure and a 0.25 FTE data coordinator.
The housing self-efficacy pre/post survey is rated `stretch` — it is feasible
but requires systematic administration discipline not yet embedded in the
intake workflow. See the HITL gate section below.

---

## Indicator Summary

| ID | Name | Instrument | Cadence | Feasibility |
|---|---|---|---|---|
| exits-to-permanent-housing | Exits to Permanent Housing | program_participation_data | quarterly | feasible |
| returns-to-homelessness-6mo | Returns to Homelessness within 6 Months | administrative_data | annual | feasible |
| length-of-stay-homelessness | Average Length of Homeless Episode | program_participation_data | quarterly | feasible |
| housing-self-efficacy-pre-post | Housing Self-Efficacy Pre/Post | pre_post_survey | pre_post | stretch |
| eviction-diversion-rate | Eviction Diversion Rate | administrative_data | quarterly | feasible |

---

## HUD Library Alignment

All feasible indicators map to named HUD CoC or ESG performance measures.
HMIS data elements used:

- **3.10 Project Start Date** — establishes length-of-stay calculation start.
- **3.11 Project Exit Date** — establishes exit date for all measures.
- **3.12 Destination** — determines permanent vs. non-permanent exit (codes 3, 10, 11, 19–22).
- **3.16 Housing Move-In Date** — used in eviction diversion 90-day follow-up.
- Custom intake flag for eviction-notice referrals (added to intake form).

For indicator `returns-to-homelessness-6mo`, the look-back query requires at
least 180 days of follow-up data. Annual cadence is appropriate; quarterly
reporting would produce unreliable denominators for most cohorts.

---

## Disaggregation Requirements

All indicators are disaggregated by `race_ethnicity`, `age_band`, `gender`,
`zip3`, and `household_type` (where applicable) per equity-baseline norms.
Cells with n < 10 are suppressed in external reporting per PII protocol
(see `pii-deidentification` skill and playbook §4.5). Internal dashboards
may show unsuppressed counts for program management but must not be shared
externally without aggregation.

Race/ethnicity categories follow OMB Statistical Policy Directive 15 (2024
revision), consistent with HMIS Data Standards 2024.

---

## Stretch Indicator: Housing Self-Efficacy Pre/Post Survey

The `housing-self-efficacy-pre-post` indicator is rated `stretch` for a
mid-capacity organization. The instrument requires:

1. Survey administration at two time points per participant (intake and 90-day
   or case closure).
2. Matching of pre and post records by `participant_id`.
3. Data entry workflow that is separate from HMIS (survey is paper or
   Google Form, not HMIS-native).

Before accepting this indicator at the HITL gate, the evaluation lead must
confirm that a systematic administration protocol is in place. See
`examples/pre-post-survey-template.xlsx` for the instrument template and
`references/survey-instrument-patterns.md` for administration guidance.

---

## Data Collection Plan

**Responsible role:** Data and Evaluation Coordinator (0.25 FTE)
**Data collection start:** 2026-07-01

QA steps are embedded in the YAML frontmatter above.

---

## HITL Gate

Before this plan is accepted and used for grant applications or compliance
reports, the evaluation lead must confirm:

1. `exits-to-permanent-housing`, `returns-to-homelessness-6mo`,
   `length-of-stay-homelessness`, and `eviction-diversion-rate` are collectible
   from existing HMIS data with no new infrastructure.
2. The `stretch` rating for `housing-self-efficacy-pre-post` is accepted with
   a named protocol for systematic administration (or the indicator is deferred
   to a future plan version when capacity supports it).
3. Disaggregation fields for all indicators are confirmed as collectible from
   intake forms (race/ethnicity, age, gender, ZIP code are on the current
   intake form; household type is already an HMIS element).
