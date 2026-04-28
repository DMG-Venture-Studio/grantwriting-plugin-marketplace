# IRIS+ Reference Guide

IRIS+ (Impact Reporting and Investment Standards) is the generally accepted
system for measuring, managing, and optimizing impact. It is maintained by the
Global Impact Investing Network (GIIN) and serves as the lingua franca for
impact investors, development finance institutions, and social enterprises
reporting social and environmental performance. For nonprofits that receive
program-related investments, recoverable grants, or funding from foundations
that require impact reporting alignment, IRIS+ provides a structured, comparable
indicator vocabulary.

This reference covers: IRIS+ structure, how indicators are organized, when to
use IRIS+ versus other libraries in the grantwriter framework, indicator selection
guidance, and the key indicator codes most relevant to Harborline-style human
services programs.

---

## 1. Structure of IRIS+

IRIS+ organizes impact measurement through five interconnected layers:

### 1.1 Themes and Subthemes

IRIS+ uses a hierarchical Thematic Taxonomy. At the top level are broad Impact
Categories (Diversity & Inclusion, Financial Services, Food, Health, Housing,
Land & Conservation, Water, etc.). Each category breaks into Themes (e.g., under
Housing: Affordable Housing, Homelessness) and further into Subthemes (e.g.,
under Homelessness: Emergency Shelter, Rapid Rehousing, Street Outreach).

Nonprofits select the subtheme that most precisely describes their program. The
subtheme selection drives the recommended Core Metrics Set (see §1.3).

### 1.2 Indicators (Metrics)

Each IRIS+ indicator has:
- **IRIS+ code** (e.g., `PI8316`): a unique alphanumeric identifier.
- **Metric name** (e.g., "Housing Units Constructed, Rehabilitated, and/or Preserved").
- **Definition**: an operational definition specifying the unit, inclusion/exclusion
  criteria, and counting rules.
- **Calculation**: numerator/denominator or counting formula.
- **Guidance notes**: common measurement pitfalls and data source recommendations.
- **SDG alignment**: Sustainable Development Goal targets the metric contributes to.
- **HIPSO alignment**: Harmonized Indicators for Private Sector Operations, for
  development finance reporting.

**Important note for grantwriter use:** IRIS+ codes and metric names referenced
in this document reflect the IRIS+ system's published structure as of the knowledge
cutoff date. Always verify current codes and definitions at ImpactManagement.com
before using IRIS+ codes in a grant application or compliance report, as the GIIN
periodically revises indicator definitions and codes.

### 1.3 Core Metrics Sets

For each subtheme, IRIS+ publishes a Core Metrics Set: a short list (typically
3–8 indicators) considered essential for comparability across organizations in
that subtheme. Core Metrics Sets make reporting tractable: instead of selecting
from 1,000+ available indicators, an organization in the "Rapid Rehousing"
subtheme uses the 5–6 CoMS indicators as their baseline, adding additional
"General" or "Supplemental" metrics where funders require.

### 1.4 Stakeholder Categories

IRIS+ organizes indicator types by whom they measure:

- **Product/service metrics (PI)**: what the organization provides — units,
  clients, services (e.g., `PI8316` Housing Units...; `PI5597` Clients, Total).
- **Operational metrics (OI)**: how the organization operates internally —
  staff, governance, processes (e.g., `OI3300` Employees, Total;
  `OI3301` Employees, Female).
- **Client metrics (CI)**: outcomes for clients/beneficiaries served
  (e.g., `CI3360` Clients, Below Poverty Line).
- **Environmental metrics (EV)**: relevant for environmental programs.
- **Investor metrics**: not applicable for most nonprofit grantwriting.

Human services nonprofits primarily use **PI** (product/service), **CI** (client),
and **OI** (operational) indicator codes.

---

## 2. Key IRIS+ Indicators for Human Services

The indicators below are structure-only references drawn from the IRIS+ published
framework. Codes are cited as reference pointers; verify against current IRIS+
documentation before use in reporting.

### 2.1 Client Reach and Demographics (CI category)

| Code | Metric Name | Definition (summary) |
|---|---|---|
| CI3360 | Clients, Below Poverty Line | Number of clients served whose household income is below the local or national poverty line at the time of service. |
| CI3361 | Clients, Female | Number of female clients served. |
| CI3362 | Clients, Minority | Number of clients served who self-identify as members of a racial or ethnic minority group. |
| CI9141 | Clients, First Generation | Number of clients who are the first in their immediate family to access a specific service (e.g., higher education, homeownership). |
| CI7708 | Youth Served | Number of clients under 18 years of age served. |

**When to use:** These indicators are used to document reach and equity in any IRIS+ report. They align with the grantwriter framework's disaggregation requirement (race/ethnicity, age band, gender at minimum).

### 2.2 Housing and Homelessness (PI category, Housing theme)

| Code | Metric Name | Definition (summary) |
|---|---|---|
| PI8316 | Housing Units, Total | Number of housing units constructed, rehabilitated, or preserved during the reporting period. For supportive housing and rapid rehousing programs: number of units placed or maintained. |
| PI9121 | Individuals Housed, Total | Number of individuals placed into stable housing arrangements. |
| PI5597 | Clients, Total | Total number of clients receiving services. Used as the denominator for rate calculations. |

**When to use PI8316 vs. PI9121:** PI8316 counts *units*; PI9121 counts *individuals*. For rapid rehousing programs, PI9121 is usually more meaningful because one unit may house multiple household members (e.g., a family of 4 counts as one unit but four individuals). Use both when funders require both.

### 2.3 Education and Workforce Development

| Code | Metric Name | Definition (summary) |
|---|---|---|
| OI3300 | Employees, Total | Number of full-time equivalent employees. Used for capacity disclosure. |
| OI3301 | Employees, Female | Female FTEs. Used for governance and equity disclosure. |
| CI8895 | Education Level, Students | Enrollment and completion rates for education programs. |

### 2.4 Organizational Operations (OI category)

| Code | Metric Name | Definition (summary) |
|---|---|---|
| OI3300 | Employees, Total | Total FTEs across all programs. |
| OI3301 | Employees, Female | Percentage of female staff (equity in hiring). |
| OI7731 | Board Members, Total | Total board members for governance disclosure. |

---

## 3. When to Use IRIS+ vs. Other Libraries

### Use IRIS+ when:
- The funder is an impact investor, program-related investment funder, or
  development finance institution that requires IRIS+ alignment explicitly.
- The program is in the Housing, Food, Financial Services, or Land/Conservation
  themes and the funder uses GIIN-aligned reporting.
- The proposal is to a foundation with an "impact portfolio" that tracks grantee
  impact through a third-party platform (e.g., Sopact Sense, UpMetrics) that
  accepts IRIS+ codes for indicator mapping.
- The organization wants to benchmark performance against other organizations in
  the same IRIS+ subtheme.

### Use HUD Performance Measures instead when:
- The program is housing-focused and the primary funder is HUD (CoC, ESG,
  HOME, or HOPWA programs).
- HMIS data is already being collected — HUD performance measures map directly
  to HMIS data elements, making collection straightforward.
- The funder requires HUD-specific metrics (exits to permanent housing, returns
  to homelessness, length of homeless episode).
- See `references/hud-performance-measures.md` for the full HUD framework.

### Use SAMHSA URS instead when:
- The program provides behavioral health, substance use treatment, or mental
  health services funded through SAMHSA block grants (MHBG, SABG) or SAMHSA
  discretionary grants.
- The state behavioral health agency requires URS reporting.
- See `references/samhsa-urs.md`.

### Use United Way PM instead when:
- The primary funder is a United Way chapter that requires common indicator
  reporting using the United Way Performance Measurement framework.
- The program falls under United Way's focus areas (Education, Income/Financial
  Stability, Health) and must report against United Way common indicators.
- See `references/united-way-pm.md`.

### Use custom indicators when:
- No published library captures the program's specific theory of change.
- The funder has provided their own indicator list.
- The program is sufficiently novel that no standard framework applies.
- Document custom indicators thoroughly: operational definition, data source,
  calculation formula, and rationale for not using a published library code.

---

## 4. IRIS+ and the MeasurementPlan Schema

In the grantwriter `measurement_plan.schema.json`, each indicator has a
`library_ref_id` field. For IRIS+ indicators, populate this field with the
IRIS+ metric code (e.g., `"PI8316"`, `"CI3360"`). This enables:

1. Cross-reference checking: if two proposals cite different operational
   definitions for the same IRIS+ code, the consistency-check skill flags it.
2. Funder portfolio aggregation: funders who use IRIS+ alignment can match
   grantee data to their portfolio-level indicators.
3. Benchmarking: the GIIN periodically publishes aggregate benchmarks by
   subtheme; a correctly coded indicator allows comparison.

If the IRIS+ metric definition requires adaptation for the specific program
context, document the adaptation in the indicator's `definition` field and
note that it is "adapted from PI8316" — do not claim full equivalence unless
the operational definition is unchanged.

---

## 5. Feasibility Considerations for IRIS+

IRIS+ is a comprehensive framework designed for investment-grade reporting. Many
of its indicators assume data infrastructure that small and mid-capacity nonprofits
do not have. Common feasibility issues:

**Over-reach indicators for small/mid capacity:**
- IRIS+ investor-level metrics (returns attribution, additionality calculations,
  portfolio-level SROI) require large capacity and specialist evaluation staff.
  Rate as `over_reach` for small/mid orgs.
- IRIS+ metrics requiring external data matching (e.g., longitudinal tracking
  via tax records, wage data) require `large` capacity.

**Feasible at mid capacity:**
- PI (product/service) metrics — client count, units, services delivered.
- Basic CI (client) demographic metrics — below poverty line, female, minority.
  These data are typically collected on intake forms.
- OI (operational) metrics — staff FTEs, board composition.

**Selection guidance:**
Run `scripts/indicator_feasibility_check.py` with `--capacity` set to the
organization's level before finalizing an IRIS+ indicator set. Focus on Core
Metrics Set indicators first; add supplemental indicators only if capacity
supports collection.

---

## 6. Common Mistakes

1. **Conflating indicators across libraries.** IRIS+ `PI9121` (Individuals Housed)
   is not the same as HUD's "Exits to Permanent Housing" metric. The former counts
   total individuals placed; the latter is a rate (exits to permanent / total exits).
   Do not mix library codes without documenting the adaptation.

2. **Using IRIS+ codes without verifying currency.** IRIS+ is actively revised.
   A code cited in a 2022 proposal may have a different definition or may have
   been deprecated in the current version. Verify at impactmanagement.com before
   submission.

3. **Selecting too many indicators.** A common IRIS+ mistake is selecting 15–20
   indicators to "cover everything." The Core Metrics Set is 3–8 indicators by
   design. More indicators at moderate quality produce less insight than fewer
   indicators with high data quality and systematic disaggregation.

4. **Not disaggregating.** IRIS+ indicators are designed to be disaggregated by
   client demographics. A client count that is not disaggregated by race/ethnicity,
   gender, and age is incomplete by IRIS+ standards and insufficient for equity
   reporting to most impact-aligned funders.

5. **Using IRIS+ when HUD performance measures are required.** If the program
   is HUD-funded and reports to HMIS, use HUD performance measures as the primary
   framework. IRIS+ may be used as a secondary framework for non-HUD funders, but
   it does not replace HMIS reporting requirements.

---

## 7. IRIS+ Resources

- GIIN IRIS+ catalog: impactmanagement.com (login required for full access)
- GIIN Core Metrics Sets by subtheme: available as downloadable PDFs
- HIPSO alignment tables: available from GIIN for development finance alignment
- SDG crosswalk: each IRIS+ metric is mapped to relevant SDG targets in the
  catalog
