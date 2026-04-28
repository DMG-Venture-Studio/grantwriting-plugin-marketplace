# SAMHSA Uniform Reporting System (URS) Reference

The Substance Abuse and Mental Health Services Administration (SAMHSA) Uniform
Reporting System (URS) is the federal data collection framework for states
receiving SAMHSA block grant funding: the Community Mental Health Services Block
Grant (MHBG) and the Substance Abuse Prevention and Treatment Block Grant (SABG).
States submit URS data annually to SAMHSA, and many states require their
sub-grantees — community behavioral health agencies, substance use disorder
treatment programs, peer support organizations — to report against the same
URS indicators as part of their state contracts.

For nonprofit grantwriter purposes, the SAMHSA URS is the correct indicator
library when:
- The program provides behavioral health, substance use disorder treatment, or
  mental health services.
- Funding is through a SAMHSA block grant, a SAMHSA discretionary grant, or
  state behavioral health agency contract funded through block grant pass-through.
- The funder requires alignment with SAMHSA reporting standards.

This reference covers: URS structure, table-level indicator organization, key
indicators for common program types, feasibility considerations, and MeasurementPlan
schema mapping.

---

## 1. URS Structure

The URS is organized as a set of **tables**, not individual indicators. Each
table corresponds to a reporting domain. States complete all applicable tables;
sub-grantees complete the subset required by their state behavioral health agency
contract.

### 1.1 MHBG Tables (Mental Health Block Grant)

| Table | Domain |
|---|---|
| 1 | Mental Health Services: Adults with Serious Mental Illness (SMI) |
| 2 | Mental Health Services: Children with Serious Emotional Disturbance (SED) |
| 3 | Mental Health Organizations and Services |
| 4 | Expenditures |
| 5 | Mental Health Workforce |
| 6 | Evidence-Based Practice Implementation |
| 7 | Consumer Survey Results (CSR) — optional but required by many states |
| 8 | Performance Measures |

### 1.2 SABG Tables (Substance Abuse Block Grant)

| Table | Domain |
|---|---|
| 1 | Admissions |
| 2 | Clients Served |
| 3 | Discharges |
| 4 | Facilities and Capacity |
| 5 | Expenditures |
| 6 | Pregnant Women and Women with Dependent Children |
| 7 | Intravenous Drug Users |
| 8 | Performance Measures |
| 9 | Prevention Services |

### 1.3 Performance Measures (Table 8 in both systems)

Table 8 is the primary accountability table. It contains the annual performance
targets that states must set and against which they must report "Achieved" or
"Not Achieved." Failure to achieve targets requires a corrective action narrative.

---

## 2. MHBG Key Indicators

### 2.1 Adults with Serious Mental Illness (Table 1)

The MHBG defines **Serious Mental Illness (SMI)** as a diagnosable mental,
behavioral, or emotional disorder in adults 18 or older that results in serious
functional impairment, substantially interfering with major life activities.

Key Table 1 indicators:

- **SMI adults served:** Total number of adults with SMI receiving MHBG-funded
  services during the reporting year. Disaggregated by age group, race/ethnicity,
  and gender.
- **SMI adults with housing:** Number and percentage of SMI adults served who
  have stable housing at the end of the reporting year. Housing stability is a
  required performance measure.
- **SMI adults with competitive employment:** Number and percentage with
  competitive integrated employment.
- **Arrests and incarcerations:** Number of SMI adults served who were arrested
  or incarcerated, and whether this number changed from the prior year.
- **Psychiatric hospitalizations:** Number of inpatient psychiatric admissions
  and total inpatient days for SMI adults served.

**Instrument implications:** These indicators require case-level tracking in a
clinical or case management information system. Appropriate instruments:
- `administrative_data` for service counts, housing status, employment status.
- `validated_screener` for functional impairment measures (GAF, BASIS-32,
  or WHODAS 2.0 are commonly used in MHBG reporting).

### 2.2 Children with Serious Emotional Disturbance (Table 2)

**SED** is defined as a diagnosable mental, behavioral, or emotional disorder
in persons ages 17 and younger that results in substantial functional impairment
in family, school, or community activities.

Key Table 2 indicators:

- **SED youth served:** Total, disaggregated by age group, race/ethnicity, gender.
- **SED youth in school:** Number and percentage attending school (regular or
  alternative) — a required performance measure.
- **SED youth in community:** Number and percentage living with families in
  the community (vs. institutional placement).
- **SED youth juvenile justice involvement:** Number with juvenile justice contacts
  and whether this changed.

### 2.3 Consumer Survey Results (Table 7)

Table 7 collects the results of the Consumer Survey — a standardized survey of
mental health services consumers. SAMHSA provides the standard Consumer Survey
instrument; states may use it or a state-approved equivalent. Key domains:

- **Access:** I got services when I needed them.
- **Quality:** Services helped me deal more effectively with my problems.
- **Satisfaction:** I would recommend these services to a friend or family member.
- **Outcome:** I am better able to function in daily activities.
- **Social connectedness:** I do things that are meaningful to me.

The Consumer Survey uses a 5-point Likert scale (Strongly Agree to Strongly
Disagree). Required reporting: percentage agreeing or strongly agreeing with
each item.

**Instrument implications:** `validated_screener` or `pre_post_survey` (if the
state uses the standard SAMHSA Consumer Survey instrument).

---

## 3. SABG Key Indicators

### 3.1 Admissions and Services (Tables 1–3)

- **Total admissions:** Number of individuals admitted to substance use disorder
  treatment (any level of care) during the year. Disaggregated by primary
  substance (alcohol, opioids, stimulants, cannabis, other), age, race/ethnicity,
  gender, and treatment setting.
- **Completions/discharges:** Number who completed treatment (vs. dropped out,
  transferred, or were administratively discharged). Completion rate is a
  primary performance measure.
- **Retention:** Number of admissions active at 30 days, 90 days. Retention
  rates are a key quality indicator for residential and outpatient programs.

**Instrument implications:** `program_participation_data` (SAMHSA Treatment Episode
Data Set — TEDS — compatible admission and discharge records). Many state behavioral
health agencies require TEDS-formatted data submission.

### 3.2 Pregnant Women and Women with Dependent Children (Table 6)

SABG has a specific carve-out requirement for pregnant women and women with
dependent children: states must provide preferential admissions and a full
continuum of services. Table 6 tracks:

- Admissions for pregnant women (by trimester at admission).
- Admissions for women with dependent children.
- Children served in residential family treatment programs.

### 3.3 Intravenous Drug Users (Table 7)

- **IDU admissions:** Number of persons who inject drugs admitted to treatment.
- **HIV/AIDS services:** Number of IDU admissions who received HIV/AIDS education,
  testing, and referral.
- **Syringe services referrals:** Where applicable.

### 3.4 Prevention Services (Table 9)

- **Population reached:** Number of persons receiving SABG-funded prevention
  services, disaggregated by age, race/ethnicity, risk level.
- **Evidence-based prevention programs:** Percentage of prevention programming
  using SAMHSA-designated evidence-based practices (NREPP registry or current
  equivalent).
- **Strategic Prevention Framework:** States must document SPF compliance.

---

## 4. SAMHSA Performance Measures and Targets

### 4.1 MHBG Required Performance Measures

States set annual targets for each; sub-grantees report actual data.

1. **Adults with SMI who have stable housing:** Target typically >= 70%.
2. **Adults with SMI with competitive employment:** Target varies by state.
3. **Decrease in arrests/incarcerations among SMI adults served:** Direction target.
4. **SED youth in school:** Target typically >= 85%.
5. **SED youth living in the community:** Target typically >= 90%.
6. **Consumer satisfaction:** Percentage satisfied/very satisfied >= 60% (varies).

### 4.2 SABG Required Performance Measures

1. **Completion rate:** Percentage of admissions completing planned treatment.
2. **Retention at 30 days:** Percentage still engaged at 30 days.
3. **Employment/education at discharge:** Percentage with employment or school
   enrollment at treatment discharge.
4. **Housing at discharge:** Percentage with stable housing at discharge.
5. **Decrease in substance use:** Percentage reporting reduced use at discharge
   compared to intake (self-report or biological measure).

**Behavioral measure instruments:** For substance use change, the ASI (Addiction
Severity Index), AUDIT-C (for alcohol), or DAST-10 (for drugs) are commonly used.
These are validated screeners appropriate for mid/large capacity organizations.
For small capacity, the AUDIT-C (3 items) is the most feasible option.

---

## 5. Disaggregation Requirements

SAMHSA requires disaggregation of all URS indicators by:
- **Race/ethnicity:** Using OMB Statistical Policy Directive 15 categories.
- **Gender:** Male, Female, Non-binary/Other (2024 standards include
  non-binary per SAMHSA's updated data standards).
- **Age group:** 0–11, 12–17, 18–25, 26–34, 35–49, 50–64, 65+ (varies by table).

Additional required disaggregations for specific tables:
- **Primary substance** (SABG admissions tables)
- **Veteran status** (MHBG adults table)
- **Sexual orientation** (increasingly required in state contracts under the
  LGBTQ+ equity provisions of the 2022 SAMHSA guidance)

All disaggregation cells with n < 10 must be suppressed in public reports per
SAMHSA's privacy guidance. Internal reporting to state agencies uses unsuppressed
counts.

---

## 6. MeasurementPlan Schema Mapping

When building a MeasurementPlan for a SAMHSA-funded behavioral health program:

- Set `library_ref: "SAMHSA_URS"`.
- For `library_ref_id`, use the URS table and item designation
  (e.g., `"MHBG-T1-Housing-Stability"`, `"SABG-T8-Completion-Rate"`).
  These are not official SAMHSA identifiers but consistent references within
  the grantwriter framework.
- Instrument selection:
  - `program_participation_data` or `administrative_data` for service counts,
    housing status, and employment status from case management system.
  - `validated_screener` for GAF, BASIS-32, AUDIT-C, DAST-10, ASI, SDQ.
  - `pre_post_survey` for Consumer Survey and standardized satisfaction items.

---

## 7. Feasibility by Capacity Level

| Indicator Type | Small | Mid | Large |
|---|---|---|---|
| Service counts (admissions, discharges) | feasible | feasible | feasible |
| Housing status at exit | feasible | feasible | feasible |
| Consumer satisfaction (simple 3-item survey) | stretch | feasible | feasible |
| Validated screener (AUDIT-C, DAST-10) | stretch | feasible | feasible |
| Full ASI or BASIS-32 | over_reach | stretch | feasible |
| Biological substance use testing | over_reach | over_reach | feasible |
| Longitudinal follow-up (6mo+) | over_reach | stretch | feasible |

Use `scripts/indicator_feasibility_check.py` to apply the standard feasibility
matrix. For instruments not listed in the matrix (e.g., ASI, BASIS-32), map to
the closest equivalent: ASI → `validated_screener` (mid minimum); BASIS-32 →
`validated_screener`.

---

## 8. Common Pitfalls

1. **Conflating MHBG and SABG reporting.** A program providing co-occurring
   mental health and substance use services must report to both block grants
   (if funded by both) with separate indicators and separate performance targets.
   Do not cross-report MHBG indicators in the SABG tables or vice versa.

2. **Ignoring state-specific requirements.** SAMHSA sets the minimum URS
   requirements; states routinely add additional indicators. Always request
   the state behavioral health agency's current sub-grantee reporting template
   before building a MeasurementPlan.

3. **Choosing too many validated screeners.** The ASI, GAF, BASIS-32, PHQ-9,
   and AUDIT-C each take trained staff 5–45 minutes to administer. A small
   program that commits to four screeners at intake and discharge will fail
   to administer them reliably. Choose one primary outcomes screener per
   clinical domain.

4. **Missing the discharge data collection window.** Many programs lose clients
   before the planned discharge visit, especially in outpatient settings. If
   > 30% of clients do not have a completed discharge assessment, the indicator
   data is unreliable. Build a "discharge contact protocol" into the workflow
   before including discharge-dependent indicators in a MeasurementPlan.

5. **Treating "Not Achieved" as a failure in a grant proposal.** SAMHSA allows
   states and programs to miss performance targets in any given year with a
   corrective action narrative. A grant proposal that presents a history of
   honest "Not Achieved" results with credible corrective actions is stronger
   than one that claims 100% target achievement, which reviewers will view as
   either inflated targets or unreliable data collection.
