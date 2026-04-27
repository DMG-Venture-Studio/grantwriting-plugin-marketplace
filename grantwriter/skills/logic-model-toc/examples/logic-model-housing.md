---
program_ref: housing-navigation
framework: kellogg
version: 0.1.0
created_at: "2026-04-24T00:00:00Z"
inputs:
  - id: case-managers
    text: Three full-time case managers trained in housing navigation and trauma-informed practice.
    assumptions:
      - id: staff-retention
        text: Case managers will remain employed and engaged for the full program year.
        evidence_ref: "Harborline HR data: 88% retention over last 3 years"
        strength: well-supported
      - id: caseload-manageable
        text: A caseload of 40–50 active households per case manager is manageable without service quality degradation.
        evidence_ref: "National Alliance to End Homelessness caseload guidance (2022)"
        strength: plausible
  - id: emergency-rental-funds
    text: Emergency rental assistance funds of up to $3,000 per household, disbursed within 5 business days of approval.
    assumptions:
      - id: funds-available
        text: Emergency funds will be sufficient to meet demand throughout the program year without gap periods.
        evidence_ref: null
        strength: unverified
  - id: landlord-partnerships
    text: Relationships with 35+ landlords and property managers in Port Crestwood who have agreed to participate in mediation and rapid re-housing placement.
    assumptions:
      - id: landlords-participate
        text: Partner landlords will honor agreements to hold units and engage in mediation when contacted by the program.
        evidence_ref: "Harborline landlord partner survey 2023: 91% rated relationship as positive"
        strength: well-supported
activities:
  - id: intake-assessment
    text: Conduct an intake and housing needs assessment within 48 hours of referral, using a standardized instrument.
    assumptions:
      - id: referrals-reach-program
        text: Households at imminent risk will be referred to the program before they lose housing, not after.
        evidence_ref: "Culhane et al. coordinated entry research on referral timing"
        strength: plausible
  - id: rental-assistance-navigation
    text: Navigate rental assistance applications, disburse emergency funds, and document outcomes in the case management database.
    assumptions:
      - id: applications-approvable
        text: The majority of households referred will meet eligibility requirements for at least one available rental assistance program.
        evidence_ref: "HUD Exchange: eviction prevention eligibility research brief 2021"
        strength: plausible
  - id: landlord-mediation
    text: Conduct landlord mediation and eviction diversion advocacy on behalf of the household, with case manager as intermediary.
    assumptions:
      - id: mediation-preferred-by-landlords
        text: Landlords will prefer mediated agreements over the cost and delay of formal eviction proceedings.
        evidence_ref: "National Apartment Association cost-of-eviction data 2022"
        strength: well-supported
  - id: rehousing-placement
    text: Coordinate rapid re-housing placements through the landlord partner network, targeting 14-day placement from intake.
    assumptions:
      - id: units-available
        text: Affordable units within Port Crestwood will be available to accept placements during the program period.
        evidence_ref: null
        strength: unverified
  - id: stability-checkins
    text: Conduct monthly stability check-ins for 6 months post-placement, shifting to quarterly at month 7–12.
    assumptions:
      - id: clients-reachable
        text: Clients will remain reachable by phone or in-person contact for the duration of the follow-up period.
        evidence_ref: "Harborline program data: 87% contact rate at 6-month follow-up (2023)"
        strength: well-supported
outputs:
  - id: households-assessed
    text: Number of households completing intake and housing needs assessment.
    assumptions:
      - id: intake-complete
        text: Households who complete intake are representative of the full eligible population and not systematically different from those who do not.
        evidence_ref: null
        strength: unverified
    produced_by_activities:
      - intake-assessment
  - id: households-assisted-with-funds
    text: Number of households receiving emergency rental assistance funds.
    assumptions:
      - id: funds-reach-intended
        text: Funds disbursed to households are used to resolve the immediate housing threat rather than other needs.
        evidence_ref: "Harborline exit-interview data 2022–2024"
        strength: well-supported
    produced_by_activities:
      - rental-assistance-navigation
  - id: evictions-diverted
    text: Number of households for whom eviction proceedings were halted or resolved through mediation or assistance.
    assumptions:
      - id: diversion-sustained
        text: Households whose evictions are diverted will not face a new eviction notice within 90 days absent further intervention.
        evidence_ref: "NAEH eviction prevention research brief 2021"
        strength: plausible
    produced_by_activities:
      - landlord-mediation
      - rental-assistance-navigation
  - id: households-placed
    text: Number of households placed in stable housing through the rapid re-housing placement process.
    assumptions:
      - id: placement-leads-to-lease
        text: Households placed through the program will successfully sign leases and take occupancy.
        evidence_ref: "Harborline program database 2023: 96% placement-to-lease conversion"
        strength: well-supported
    produced_by_activities:
      - rehousing-placement
outcomes:
  short_term:
    - id: immediate-housing-stability
      text: Households maintain or obtain stable housing within 30 days of program engagement.
      assumptions:
        - id: stability-not-disrupted
          text: No major external shocks (sudden rent increase, job loss) disrupt stability within the first 30 days.
          evidence_ref: null
          strength: unverified
      driven_by_outputs:
        - evictions-diverted
        - households-placed
    - id: reduced-crisis-urgency
      text: Households report reduced crisis urgency and improved ability to meet daily needs at 30-day check-in.
      assumptions:
        - id: crisis-relief-measurable
          text: Short-term relief from housing threat is sufficient to measurably reduce stress and improve daily functioning.
          evidence_ref: "Maslow hierarchy of needs; SAMHSA housing and mental health research"
          strength: plausible
      driven_by_outputs:
        - households-assisted-with-funds
  medium_term:
    - id: sustained-housing-stability-6mo
      text: 80% of placed households remain stably housed at 6-month follow-up.
      assumptions:
        - id: income-stabilizes
          text: Households will stabilize or increase income sufficiently to sustain rent obligations without emergency assistance after placement.
          evidence_ref: "HUD Rapid Re-Housing effectiveness literature review 2021"
          strength: plausible
        - id: landlord-relationships-maintained
          text: Positive landlord relationships established during placement will persist through the 6-month period.
          evidence_ref: "Harborline landlord partner survey 2023"
          strength: well-supported
      driven_by_outputs:
        - households-placed
    - id: connection-to-mainstream-services
      text: Households connect to mainstream benefits, employment services, or childcare within 6 months of placement.
      assumptions:
        - id: services-accessible
          text: Mainstream services (SNAP, Medicaid, workforce programs) are accessible and accepting new clients during the program period.
          evidence_ref: null
          strength: plausible
  long_term:
    - id: housing-stability-12mo
      text: 70% of placed households remain stably housed at 12-month follow-up without requiring emergency housing assistance.
      assumptions:
        - id: no-policy-disruption
          text: Federal and state housing assistance programs will remain funded and available throughout the period.
          evidence_ref: null
          strength: unverified
        - id: economic-conditions-stable
          text: Local rental market conditions will not deteriorate significantly during the program period.
          evidence_ref: null
          strength: unverified
      driven_by_outputs:
        - households-placed
    - id: reduced-returns-to-homelessness
      text: Households who were experiencing homelessness at intake do not return to homelessness within 12 months.
      assumptions:
        - id: one-episode-disruption
          text: A single episode of homelessness, if resolved with adequate support, does not predetermine future episodes.
          evidence_ref: "Culhane et al. pathway research on housing instability"
          strength: plausible
impact:
  - id: reduced-community-homelessness
    text: Measurable reduction in the number of households experiencing homelessness in Port Crestwood over a 5-year horizon.
    assumptions:
      - id: systems-change-not-required
        text: Individual household-level intervention at sufficient scale produces population-level reduction in homelessness without requiring upstream systems change.
        evidence_ref: "NAEH community-level outcomes research; HUD CoC data trends"
        strength: plausible
  - id: housing-stability-as-platform
    text: Households that maintain stable housing use it as a platform for improved health, educational, and economic outcomes for family members.
    assumptions:
      - id: stability-enables-wellbeing
        text: Housing stability is a necessary (though not sufficient) precondition for sustained improvement in health and economic outcomes.
        evidence_ref: "HUD and Robert Wood Johnson Foundation housing-health nexus research"
        strength: well-supported
theory_of_change_narrative: >-
  Harborline's Housing Navigation and Stability Services operates on the premise that
  households at imminent risk of eviction or experiencing homelessness can achieve and
  sustain stable housing when they receive timely, skilled, and coordinated support
  across the legal, financial, and relational dimensions of their housing crisis.

  The program deploys trained case managers (inputs) who conduct rapid needs assessments
  within 48 hours (activity: intake-assessment), ASSUMPTION: that referrals reach the
  program before households lose housing (assumption: referrals-reach-program). Case
  managers navigate emergency rental assistance applications and disburse funds within
  five business days (activity: rental-assistance-navigation), ASSUMPTION: that the
  majority of households will meet eligibility for available assistance programs
  (assumption: applications-approvable). This produces direct outputs: households
  assessed, households assisted with funds, and evictions diverted.

  For households whose eviction cannot be resolved through financial assistance alone,
  case managers conduct landlord mediation (activity: landlord-mediation), ASSUMPTION:
  that landlords will prefer mediated agreements over formal eviction (assumption:
  mediation-preferred-by-landlords), which is supported by cost-of-eviction data from
  the National Apartment Association. For households experiencing homelessness, rapid
  re-housing coordination with the landlord partner network (activity: rehousing-placement)
  produces the placed-households output, ASSUMPTION: that affordable units will be
  available (assumption: units-available) — this is the primary unverified assumption
  in the model and subject to Port Crestwood rental market conditions.

  Short-term outcomes — immediate housing stability and reduced crisis urgency — follow
  from the output of diverted evictions and secured placements, ASSUMPTION: that no
  major external shocks disrupt stability within 30 days (assumption:
  stability-not-disrupted). Medium-term outcomes depend on households stabilizing or
  increasing income to sustain rent without emergency assistance (assumption:
  income-stabilizes), on sustained landlord relationships (assumption:
  landlord-relationships-maintained), and on connection to mainstream services
  (assumption: services-accessible). The 12-month housing stability rate and reduction
  in returns to homelessness follow from these medium-term gains, subject to the
  assumption that federal and state housing programs remain funded and that local
  rental market conditions do not deteriorate (both unverified assumptions that
  constitute the primary external risk factors for this model).

  At the impact level, the program contributes to a measurable community-level
  reduction in homelessness in Port Crestwood over a 5-year horizon, ASSUMPTION:
  that individual-level intervention at sufficient scale produces population-level
  effects without requiring upstream systems change (assumption: systems-change-not-required).
  Housing stability is also understood as a platform for health and economic wellbeing
  for family members, grounded in the well-supported assumption that housing is a
  necessary precondition for sustained improvement in those domains.
external_factors:
  - "Port Crestwood rental vacancy rate and rental market affordability"
  - "Federal and state emergency rental assistance program availability and funding levels"
  - "Local economic conditions affecting household income stability (employment, wages)"
  - "Coordinated entry system capacity and referral pipeline volume"
  - "Changes to landlord-tenant law at state or municipal level"
---

# Logic Model: Housing Navigation and Stability Services

**Program:** Housing Navigation and Stability Services
**Organization:** Harborline Community Services (FICTIONAL)
**Framework:** W.K. Kellogg Foundation five-column logic model
**Version:** 0.1.0 | **Created:** April 2026

> Note: All data, names, and outcomes figures in this document are fictional and created for demonstration purposes only. The program described is Harborline Community Services, a fictitious nonprofit.

---

## Inputs

| ID | Description | Key Assumptions |
|----|-------------|-----------------|
| case-managers | Three full-time case managers trained in housing navigation and trauma-informed practice | Staff retention (well-supported); manageable caseload (plausible) |
| emergency-rental-funds | Emergency rental assistance up to $3,000/household, disbursed within 5 business days | Funds available throughout year (unverified) |
| landlord-partnerships | Relationships with 35+ landlords and property managers in Port Crestwood | Landlords honor participation agreements (well-supported) |

---

## Activities

| ID | Description | Key Assumptions |
|----|-------------|-----------------|
| intake-assessment | Intake and housing needs assessment within 48 hours of referral | Referrals reach program before housing loss (plausible) |
| rental-assistance-navigation | Navigate rental assistance applications and disburse emergency funds | Majority of households meet eligibility (plausible) |
| landlord-mediation | Conduct mediation and eviction diversion advocacy | Landlords prefer mediation over eviction (well-supported) |
| rehousing-placement | Coordinate rapid re-housing placements through landlord network | Affordable units available (unverified) |
| stability-checkins | Monthly check-ins for 6 months post-placement | Clients remain reachable (well-supported) |

---

## Outputs

| ID | Description | Produced By |
|----|-------------|-------------|
| households-assessed | Households completing intake and assessment | intake-assessment |
| households-assisted-with-funds | Households receiving emergency rental assistance | rental-assistance-navigation |
| evictions-diverted | Households with eviction halted or resolved | landlord-mediation, rental-assistance-navigation |
| households-placed | Households placed in stable housing | rehousing-placement |

---

## Outcomes

### Short-term (1–2 years)

- **immediate-housing-stability:** Households maintain or obtain stable housing within 30 days of engagement.
- **reduced-crisis-urgency:** Households report reduced crisis urgency and improved daily functioning at 30-day check-in.

### Medium-term (3–5 years)

- **sustained-housing-stability-6mo:** 80% of placed households remain stably housed at 6-month follow-up.
- **connection-to-mainstream-services:** Households connect to mainstream benefits, employment, or childcare within 6 months.

### Long-term (5–10 years)

- **housing-stability-12mo:** 70% of placed households remain stably housed at 12-month follow-up without emergency assistance.
- **reduced-returns-to-homelessness:** Households do not return to homelessness within 12 months.

---

## Impact

- **reduced-community-homelessness:** Measurable reduction in households experiencing homelessness in Port Crestwood over a 5-year horizon.
- **housing-stability-as-platform:** Stable housing serves as a platform for improved health, educational, and economic outcomes for family members.

---

## Theory of Change Summary

Timely, coordinated support across legal, financial, and relational dimensions of housing crisis — combined with strong landlord partnerships and sustained follow-up — produces individual housing stability that compounds at population level. The primary unverified assumptions are (1) availability of affordable units and (2) continued federal/state program funding. Both require monitoring as external factors.

---

## Assumption Risk Register

| Assumption | Strength | Risk if Wrong |
|------------|----------|---------------|
| funds-available | unverified | Service gaps during high-demand periods |
| units-available | unverified | Bottleneck in rapid re-housing placement |
| no-policy-disruption | unverified | Loss of 12-month stability for placed households |
| economic-conditions-stable | unverified | Increased returns to homelessness at 12-month mark |
