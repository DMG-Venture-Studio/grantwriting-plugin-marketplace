# HUD CoC and ESG Performance Measures Reference

The U.S. Department of Housing and Urban Development (HUD) requires grantees
receiving Continuum of Care (CoC) and Emergency Solutions Grants (ESG) funding
to track and report a defined set of performance measures. These measures are
embedded in the Homeless Management Information System (HMIS) data standards
and are used by HUD to evaluate program performance, allocate future funding,
and assess system-level progress toward ending homelessness.

For nonprofits like Harborline Community Services operating housing navigation,
rapid re-housing, and eviction diversion programs, HUD performance measures are
the natural primary indicator library. This reference covers: the five core HUD
performance measures, HMIS data elements that drive them, calculation formulas,
common pitfalls, and how to map these measures to the grantwriter MeasurementPlan
schema.

---

## 1. The Five Core HUD Performance Measures

HUD's performance measurement framework is organized around five measures that
apply across CoC and ESG program types. Each measure has a system-level version
(measuring the entire CoC) and a project-level version (measuring a single
program or grantee). Grantees report project-level measures; CoC leads aggregate
to system-level.

### Measure 1: Length of Time Persons Remain Homeless

**Definition:** Average and median number of days a person is homeless,
measured from first homeless service contact (or shelter entry) to permanent
housing exit or program exit.

**Calculation:**
- *Numerator:* Total bed nights (days in shelter or unsheltered status) for all
  participants who exited to permanent housing during the reporting period.
- *Denominator:* Number of participants who exited to permanent housing.
- *Additional reporting:* Both mean and median. Outliers (> 365 days) are
  included in the calculation but flagged separately.

**Data elements used:**
- `3.10 Project Start Date` — enrollment date.
- `3.11 Project Exit Date` — exit date.
- `3.12 Destination` — to identify permanent housing exits.
- For street outreach: `4.1 Date of Engagement` as the start date when project
  start date predates formal enrollment.

**Program performance benchmark (HUD guidance):**
HUD's national target is to reduce average length of homeless episode. Point-in-
time benchmarks vary by CoC geography; consult the local CoC's annual performance
targets for the applicable benchmark.

**HMIS note:** HMIS calculates this measure automatically in most compliant
systems (e.g., Clarity Human Services, ServicePoint, HMIS.org) using the bed
night/service transaction records. Verify that HMIS is configured to include
all applicable project types (emergency shelter, transitional housing, rapid
rehousing) in the calculation.

---

### Measure 2: Returns to Homelessness After Exits to Permanent Housing

**Definition:** Percentage of participants who exited to permanent housing
and returned to homelessness within 6 months, 12 months, and 24 months of
their permanent housing exit date.

**Calculation:**
- *6-month return rate:*
  - Numerator: participants with a permanent housing exit who re-entered shelter
    or unsheltered status (per HMIS enrollment or outreach engagement) within
    180 days of the exit date.
  - Denominator: all participants with a permanent housing exit in the reporting
    period who have at least 180 days of follow-up time available.
- *12-month and 24-month:* same structure with 365 and 730 day windows.

**Interpretation:** Lower rates are better. HUD tracks this as a system
effectiveness measure. A program that achieves high rates of exits to permanent
housing but high return rates is considered less effective than one with both
high exit rates and low return rates.

**Data elements used:**
- `3.11 Project Exit Date` — exit date for the original permanent housing exit.
- `3.12 Destination` — destination code must be a permanent housing destination
  (codes 3, 10, 11, 19, 20, 21, 22 per HMIS Data Standards 2024).
- Return detection: requires checking whether the participant has a subsequent
  HMIS enrollment in any project in the CoC system after the exit date.
  This requires HMIS access at the CoC level (deduplicated data), not just the
  program's own records.

**Feasibility note:** Return rate calculation requires cross-project HMIS access.
A program operating in isolation (without access to the full CoC HMIS) cannot
calculate this measure independently. Coordinate with the CoC HMIS lead to
obtain the deduplicated return data. For grantwriter purposes, rate this as
`feasible` only if CoC HMIS access is confirmed; rate as `stretch` if access
requires a new data sharing agreement.

---

### Measure 3: Number of Homeless Persons (Point-in-Time)

**Definition:** Count of persons experiencing homelessness on a single night
in January (Point-in-Time count), broken out by sheltered (in emergency shelter
or transitional housing on that night) and unsheltered (sleeping in places not
meant for human habitation).

**Calculation:** Count-in-period, not a rate. HUD provides detailed PIT count
methodology guidance each year.

**Program-level relevance:** The PIT count is primarily a CoC-level system
measure, not a project-level performance measure. Individual programs contribute
to PIT count data but do not track it independently. **Do not include as a
project-level indicator in a MeasurementPlan**; it belongs in needs assessment
narrative, not program evaluation indicators.

---

### Measure 4: Employment, Income, and Housing Stability for Households Exiting CoC Programs

**Definition:** Three sub-measures for participants exiting CoC-funded programs:
a. Percentage who achieved and maintained income gains while enrolled.
b. Percentage who achieved employment or increased earnings.
c. Percentage who exited to permanent housing.

**Calculation (sub-measure c — most commonly tracked):**
- Numerator: exits to permanent housing (HUD destination codes 3, 10, 11, 19–22).
- Denominator: all exits with a known destination during the reporting period.
- Excludes exits to deceased, no-exit destination code, and exits to
  institutional settings without a permanent housing plan.

**Income gain sub-measure (a):**
- Tracks changes in total monthly income from enrollment to exit using HMIS
  income and sources questions (`4.2 Income and Sources`).
- Measures absolute income change (in dollars) and whether participant moved
  from zero income to any income.

**Feasibility note:** Income tracking requires systematic collection of HMIS
`4.2 Income and Sources` at entry, annual update, and exit. Many programs
collect this at intake but miss the exit update. Verify exit update compliance
before including income sub-measures in a MeasurementPlan.

---

### Measure 5: Returns to Homelessness for Permanent Housing Exits in CoC-Funded Projects (System-Level)

**Definition:** Same as Measure 2, but aggregated at the CoC system level rather
than the project level. Used in HUD's annual CoC consolidated funding competitions.

**Program-level relevance:** Like Measure 3, this is primarily a system measure.
Individual programs track Measure 2 at the project level; the CoC aggregates to
Measure 5. Do not duplicate Measure 2 and Measure 5 in a project MeasurementPlan.

---

## 2. ESG Performance Measures

Programs funded through Emergency Solutions Grants (ESG) track a parallel set
of performance measures. ESG-specific measures include:

### ESG Measure: Exits from Emergency Shelter to Permanent Housing

**Definition:** Percentage of participants exiting emergency shelter (including
emergency hotel/motel vouchers) to permanent housing.

**Calculation:** Same permanent destination code logic as CoC Measure 4c.
ESG report template (HUD ESG Consolidated Annual Performance and Evaluation
Report — CAPER) requires this rate disaggregated by:
- Households with children vs. households without children.
- Veteran status.
- Chronically homeless status.

**Key difference from CoC measure:** ESG includes hotel/motel voucher placements
in the denominator; CoC measures typically focus on shelter beds. Verify the
correct project type configuration in HMIS.

### ESG Measure: Eviction Prevention — Households Stabilized

**Definition:** For ESG Homelessness Prevention component programs — percentage
of participants who received homelessness prevention assistance (rental assistance,
mediation, legal services) and remained stably housed for at least 6 months
after the last assistance payment.

**Calculation:**
- Numerator: participants with documented housing stability (lease still active
  or new lease signed) at 6-month follow-up contact.
- Denominator: all participants who completed the homelessness prevention
  assistance and had a 6-month anniversary within the reporting window.

**Feasibility note:** This requires a 6-month follow-up contact protocol.
Rate as `stretch` for mid-capacity organizations unless a systematic follow-up
workflow is already in place.

---

## 3. HMIS Data Elements Driving HUD Measures

The table below maps each HUD performance measure to the HMIS data elements
required. All element numbers reference HMIS Data Standards v2024.

| Performance Measure | Required HMIS Elements |
|---|---|
| Length of homeless episode | 3.10 (Start), 3.11 (Exit), 3.12 (Destination) |
| Returns to homelessness | 3.11, 3.12 + cross-project enrollment check |
| Exits to permanent housing | 3.11, 3.12 |
| Income at entry/exit | 4.2 (Income and Sources) |
| Eviction prevention stability | 3.11, 3.12, follow-up contact record |

**Disaggregation elements (always required):**
- `3.03 Race` and `3.04 Ethnicity` (or combined `Race/Ethnicity` in 2024 standards)
- `3.06 Gender`
- `3.07 Age` (calculate age band from date of birth: `3.03.A Date of Birth`)
- `3.08 Veteran Status`
- `3.16 Relationship to Head of Household` (for household-type disaggregation)

All HUD performance measures must be reported disaggregated by race/ethnicity
and gender at minimum. CoC funding competitions additionally require disaggregation
by veteran status and chronically homeless status.

---

## 4. Permanent Housing Destination Codes

The following HMIS destination codes (v2024) constitute "permanent housing" for
HUD performance measure calculations:

| Code | Destination Description |
|---|---|
| 3 | Permanent housing for formerly homeless persons (HUD-funded) |
| 10 | Rental by client, no ongoing housing subsidy |
| 11 | Owned by client, no ongoing housing subsidy |
| 19 | Rental by client, with VASH housing subsidy |
| 20 | Rental by client, with other ongoing housing subsidy |
| 21 | Rental by client, with RRH or equivalent subsidy |
| 22 | Permanent housing (other) |
| 23 | Owned by client, with ongoing housing subsidy |

**Non-permanent destinations (do not count for exits to permanent housing):**
Emergency shelter (codes 1, 2), transitional housing (code 2), staying with
friends/family temporarily (codes 6, 12), institutions (codes 4, 5, 7, 15, 25),
deceased (code 24), unknown/refused (codes 8, 9, 17, 30, 99).

---

## 5. MeasurementPlan Schema Mapping

When building a MeasurementPlan for a HUD-funded housing program:

- Set `library_ref: "HUD_performance"`.
- For each indicator's `library_ref_id`, use the HUD measure name string
  (e.g., `"HUD-CoC-PM-Exits-Permanent"`, `"HUD-CoC-PM-Returns-Homelessness"`,
  `"HUD-CoC-PM-Length-of-Stay"`). These are not HUD-official codes (HUD uses
  measure numbers, not codes), but serve as consistent references within the
  grantwriter framework.
- Set `instrument: "program_participation_data"` for measures driven entirely
  by HMIS enrollment records; `"administrative_data"` for measures requiring
  cross-project or system-level HMIS access.
- Feasibility: `"feasible"` if HMIS data is already collected for the required
  elements; `"stretch"` if new data elements must be added to the intake workflow.

---

## 6. Common Pitfalls

1. **Including Measure 3 (PIT count) and Measure 5 (system-level returns) in
   project-level plans.** These are system measures; include them in needs
   assessment narrative, not indicator tables.

2. **Missing exit destination data.** If case managers do not record exit
   destinations in HMIS, exits-to-permanent-housing rates cannot be calculated.
   A data quality audit should confirm what percentage of exits have a recorded
   destination before committing to this indicator.

3. **Using wrong denominator for return rates.** The denominator is participants
   with a permanent housing exit who have >= 180 days of follow-up time — not
   all exits. Including participants with < 180 days of follow-up inflates the
   apparent non-return rate.

4. **Ignoring household type in disaggregation.** HUD requires disaggregation
   by household type (adults only, adults with children, unaccompanied youth).
   This is a required disaggregation dimension, not optional.

5. **Conflating project-level and system-level HMIS pull.** Return rates require
   checking re-enrollment in any CoC project, not just the program's own records.
   This requires a CoC-level HMIS query. A project-level HMIS pull will
   undercount returns, making the program look more effective than it is.
