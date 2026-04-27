---
program_ref: youth-mentoring
framework: kellogg
version: 0.1.0
created_at: "2026-04-24T00:00:00Z"
inputs:
  - id: trained-mentors
    text: 108 trained adult mentors recruited from the Port Crestwood community, each completing 12 hours initial training plus quarterly coaching.
    assumptions:
      - id: mentors-complete-training
        text: Recruited mentors will complete the full 12-hour initial training and commit to quarterly coaching sessions.
        evidence_ref: "MENTOR National: Elements of Effective Practice for Mentoring (4th ed.)"
        strength: well-supported
      - id: mentor-pool-diverse
        text: The mentor pool will reflect sufficient demographic diversity to enable culturally aligned matching for participants.
        evidence_ref: "Harborline mentor recruitment data 2023: 61% mentors of color"
        strength: well-supported
  - id: program-curriculum
    text: Structured curriculum for monthly group workshops covering financial literacy, career exploration, and wellness, adapted for ages 10–14 and 15–18.
    assumptions:
      - id: curriculum-evidence-aligned
        text: The workshop curriculum is aligned with evidence-based frameworks for adolescent social-emotional development.
        evidence_ref: "CASEL SEL framework; DuBois et al. (2002) mentoring meta-analysis"
        strength: well-supported
  - id: school-partnerships
    text: Formal data-sharing agreements with Port Crestwood Unified School District for academic standing reports.
    assumptions:
      - id: school-data-timely
        text: School district will provide academic standing data within 60 days of each semester close.
        evidence_ref: null
        strength: plausible
  - id: program-staff
    text: Program Director, two Program Coordinators, and a part-time Data Coordinator managing program operations and data collection.
    assumptions:
      - id: staff-capacity
        text: Staff capacity is sufficient to manage 150 active matches simultaneously without compromising support quality.
        evidence_ref: "Harborline operational review 2024"
        strength: plausible
activities:
  - id: mentor-matching
    text: Match each enrolled youth with a mentor using a structured compatibility assessment; complete match within 30 days of enrollment.
    assumptions:
      - id: matching-quality-matters
        text: Higher-quality matches — based on shared interests, geographic proximity, and communication style — produce stronger relationships and better outcomes.
        evidence_ref: "Karcher, M. (2005) connectedness and mentoring outcomes meta-analysis"
        strength: well-supported
  - id: weekly-sessions
    text: Facilitate weekly one-on-one mentor-mentee sessions (minimum 1 hour/week) focused on academic support, goal setting, and relationship building.
    assumptions:
      - id: frequency-drives-outcomes
        text: Weekly contact at a minimum of 1 hour is sufficient to build the relationship quality necessary for social-emotional and academic impact.
        evidence_ref: "DuBois et al. (2002) effectiveness of mentoring programs meta-analysis"
        strength: well-supported
  - id: group-workshops
    text: Deliver monthly group workshops on financial literacy, career exploration, and wellness for all enrolled youth, with age-group differentiation.
    assumptions:
      - id: group-learning-complements-mentoring
        text: Peer group learning in structured workshops complements one-on-one mentoring and reinforces skill acquisition.
        evidence_ref: "MENTOR National: group programming supplement guidance"
        strength: plausible
  - id: academic-checkins
    text: Conduct academic check-ins using school partner data each semester; connect youth to tutoring as needed.
    assumptions:
      - id: academic-barriers-addressable
        text: Academic barriers identified through check-ins can be addressed within the program's tutoring and referral capacity.
        evidence_ref: null
        strength: plausible
  - id: family-engagement
    text: Host quarterly family engagement events; maintain contact with guardians to support youth participation and reinforce skills at home.
    assumptions:
      - id: family-reinforcement-matters
        text: Guardian engagement and reinforcement of skills at home significantly increases skill retention and academic gains.
        evidence_ref: "CASEL family engagement research summary"
        strength: plausible
outputs:
  - id: active-matches
    text: Number of active mentor-mentee matches at any point during the program year.
    assumptions:
      - id: matches-persist
        text: The majority of matches established at enrollment will persist through the 12-month commitment period.
        evidence_ref: "Harborline program data 2023: 84% mentor retention at 12 months"
        strength: well-supported
    produced_by_activities:
      - mentor-matching
  - id: workshop-completions
    text: Number of youth completing at least 8 of 12 monthly workshops during the program year.
    assumptions:
      - id: workshop-threshold-meaningful
        text: Attending 8 or more workshops is sufficient dose to produce measurable skill acquisition.
        evidence_ref: null
        strength: plausible
    produced_by_activities:
      - group-workshops
  - id: academic-supports-delivered
    text: Number of youth connected to tutoring or academic support services through the program.
    assumptions:
      - id: tutoring-accessible
        text: Tutoring and academic support resources will be available and geographically accessible to enrolled youth.
        evidence_ref: null
        strength: plausible
    produced_by_activities:
      - academic-checkins
  - id: family-events-attended
    text: Number of family members attending quarterly engagement events.
    assumptions:
      - id: families-engage
        text: Guardians of enrolled youth will prioritize attendance at quarterly events given work and family demands.
        evidence_ref: null
        strength: unverified
    produced_by_activities:
      - family-engagement
outcomes:
  short_term:
    - id: mentor-relationship-quality
      text: Youth report a trusted, consistent adult relationship with their mentor at 6-month check-in.
      assumptions:
        - id: trust-develops-within-6mo
          text: Sufficient relationship quality to constitute a trusted adult connection typically develops within 6 months of regular contact.
          evidence_ref: "Karcher (2005) relationship development timeline"
          strength: plausible
      driven_by_outputs:
        - active-matches
    - id: improved-academic-engagement
      text: Youth show improved academic engagement (attendance, assignment completion) in the semester following enrollment.
      assumptions:
        - id: mentoring-affects-engagement-quickly
          text: The accountability and encouragement structure of mentoring produces measurable changes in academic engagement within one semester.
          evidence_ref: "DuBois et al. (2002) meta-analysis short-term academic effects"
          strength: well-supported
      driven_by_outputs:
        - active-matches
        - academic-supports-delivered
  medium_term:
    - id: improved-academic-standing
      text: 76% of youth show improved academic standing (GPA or grade-level performance) over the program year.
      assumptions:
        - id: academic-gains-measurable-via-school-data
          text: Changes in academic standing are reflected in school district performance data and accessible through the data-sharing agreement.
          evidence_ref: "Harborline school partner MOU 2023"
          strength: well-supported
        - id: mentoring-sufficient-for-academic-gain
          text: Mentoring alone, without intensive tutoring, is sufficient for the majority of youth to show academic improvement.
          evidence_ref: "DuBois et al. (2002); Karcher (2005)"
          strength: plausible
      driven_by_outputs:
        - active-matches
        - academic-supports-delivered
    - id: increased-social-emotional-skills
      text: 74% of youth show increased social-emotional skills scores on the adapted CASEL-aligned instrument at end of program year.
      assumptions:
        - id: instrument-sensitive-to-change
          text: The adapted social-emotional instrument is sensitive enough to detect meaningful changes over a 12-month period.
          evidence_ref: "CASEL instrument validation research"
          strength: plausible
        - id: skill-transfer-to-daily-life
          text: Skills measured by the instrument reflect real-world behavioral changes, not only survey responses.
          evidence_ref: null
          strength: unverified
      driven_by_outputs:
        - active-matches
        - workshop-completions
  long_term:
    - id: workforce-readiness
      text: Youth who complete the full 12-month program report increased career awareness, financial literacy, and confidence in post-secondary planning at exit.
      assumptions:
        - id: financial-literacy-retained
          text: Financial literacy and career awareness knowledge gained through workshops is retained and applied beyond the program period.
          evidence_ref: "Jump$tart Coalition financial literacy retention research"
          strength: plausible
        - id: mentor-network-persists
          text: The mentor relationship and the professional network exposure it provides persist beyond the formal 12-month commitment.
          evidence_ref: null
          strength: unverified
      driven_by_outputs:
        - active-matches
        - workshop-completions
    - id: post-secondary-pathway
      text: Youth who complete the program are more likely to pursue post-secondary education or credentialed training than matched peers without mentoring.
      assumptions:
        - id: mentoring-affects-aspiration
          text: Consistent adult role modeling and structured career exploration meaningfully increases post-secondary aspiration and follow-through among youth navigating housing instability or foster care involvement.
          evidence_ref: "MENTOR National longitudinal outcomes study 2014"
          strength: plausible
impact:
  - id: economic-mobility
    text: Youth served by the program achieve improved economic outcomes — higher rates of employment, post-secondary completion, and income — relative to similar youth without mentoring in Port Crestwood.
    assumptions:
      - id: program-effect-attributable
        text: Observed improvements in economic outcomes among program alumni are substantially attributable to program participation, not solely to selection effects.
        evidence_ref: "DuBois et al. (2002) meta-analysis controlling for selection bias"
        strength: plausible
  - id: community-social-capital
    text: Cross-generational relationships formed through the program strengthen community social capital and civic participation in Port Crestwood.
    assumptions:
      - id: relationships-extend-beyond-program
        text: Mentor-mentee relationships established during the program persist after formal closure and contribute to community-level social cohesion.
        evidence_ref: null
        strength: unverified
theory_of_change_narrative: >-
  Harborline's Youth Mentoring Initiative operates on the premise that young people
  navigating housing instability, foster care involvement, or poverty can develop
  the social-emotional skills and career awareness necessary for post-secondary and
  workforce success when they have consistent, quality relationships with trained adult
  mentors and structured peer learning experiences.

  The program's inputs — trained mentors, a structured curriculum, school partnerships,
  and program staff — enable a set of activities whose effectiveness rests on several
  key assumptions. The quality of mentor matching (activity: mentor-matching) is
  foundational, ASSUMPTION: that higher-quality matches produce stronger relationships
  and better outcomes (assumption: matching-quality-matters), which is supported by
  Karcher's (2005) meta-analysis. Weekly one-on-one sessions (activity: weekly-sessions)
  require a minimum of 1 hour per week to be effective, ASSUMPTION: that this frequency
  is sufficient to build the relationship quality necessary for impact (assumption:
  frequency-drives-outcomes), supported by DuBois et al. (2002).

  Monthly group workshops (activity: group-workshops) complement one-on-one mentoring,
  ASSUMPTION: that peer group learning reinforces individual skill acquisition
  (assumption: group-learning-complements-mentoring). Academic check-ins using school
  data (activity: academic-checkins) enable targeted support, ASSUMPTION: that
  identified academic barriers are addressable within the program's referral capacity
  (assumption: academic-barriers-addressable). Family engagement events
  (activity: family-engagement) reinforce skills at home, ASSUMPTION: that guardian
  involvement significantly increases skill retention (assumption:
  family-reinforcement-matters).

  These activities produce outputs — active matches, workshop completions, academic
  supports delivered, and family event attendance — that drive short-term outcomes:
  trusted mentor relationships at 6 months (assumption: trust-develops-within-6mo)
  and improved academic engagement within one semester (assumption:
  mentoring-affects-engagement-quickly). Medium-term outcomes — improved academic
  standing (76% target) and increased social-emotional skills scores (74% target)
  — follow from sustained match quality and adequate dose, subject to the assumption
  that the social-emotional instrument is sensitive to real-world behavioral change
  (assumption: skill-transfer-to-daily-life, unverified).

  Long-term outcomes in workforce readiness and post-secondary pathway require that
  financial literacy knowledge is retained after program exit (assumption:
  financial-literacy-retained) and that mentor relationships persist beyond the
  formal 12-month period (assumption: mentor-network-persists, unverified). At the
  impact level, the program contributes to economic mobility for Port Crestwood youth
  and community social capital, subject to the assumption that observed outcomes are
  substantially attributable to program participation and not only selection effects
  (assumption: program-effect-attributable).
external_factors:
  - "Local labor market conditions and employment opportunities for young adults"
  - "Post-secondary enrollment costs and financial aid availability in Port Crestwood"
  - "School district academic support infrastructure and counselor capacity"
  - "Housing stability of enrolled youth during the program year"
  - "Volunteer mentor labor supply and community awareness of the program"
---

# Logic Model: Youth Mentoring Initiative (Workforce-Readiness Pipeline)

**Program:** Youth Mentoring Initiative
**Organization:** Harborline Community Services (FICTIONAL)
**Framework:** W.K. Kellogg Foundation five-column logic model
**Note:** This example maps the Youth Mentoring Initiative as a workforce-readiness pipeline, highlighting long-term career and economic mobility outcomes alongside the core mentoring model.
**Version:** 0.1.0 | **Created:** April 2026

> Note: All data, names, and outcomes figures in this document are fictional and created for demonstration purposes only.

---

## Inputs

| ID | Description | Key Assumptions |
|----|-------------|-----------------|
| trained-mentors | 108 trained adult mentors with 12-hr initial training + quarterly coaching | Mentors complete training (well-supported); diverse pool (well-supported) |
| program-curriculum | Structured workshop curriculum for ages 10–14 and 15–18 | Curriculum is evidence-aligned (well-supported) |
| school-partnerships | Data-sharing agreements with Port Crestwood Unified | District provides timely academic data (plausible) |
| program-staff | Program Director, 2 Coordinators, part-time Data Coordinator | Staff capacity sufficient (plausible) |

---

## Activities

| ID | Description | Key Assumptions |
|----|-------------|-----------------|
| mentor-matching | Structured match using compatibility assessment, complete within 30 days | Match quality drives outcomes (well-supported) |
| weekly-sessions | Weekly 1-hour one-on-one sessions | Weekly frequency sufficient for impact (well-supported) |
| group-workshops | Monthly workshops on financial literacy, career, wellness | Group learning complements mentoring (plausible) |
| academic-checkins | Semester academic check-ins using school data | Barriers addressable within program capacity (plausible) |
| family-engagement | Quarterly family events; guardian contact throughout | Family reinforcement increases retention (plausible) |

---

## Outputs

| ID | Description | Produced By |
|----|-------------|-------------|
| active-matches | Active mentor-mentee matches at any point in the year | mentor-matching |
| workshop-completions | Youth completing 8+ of 12 workshops | group-workshops |
| academic-supports-delivered | Youth connected to tutoring or academic support | academic-checkins |
| family-events-attended | Family members attending quarterly events | family-engagement |

---

## Outcomes

### Short-term (1–2 years)

- **mentor-relationship-quality:** Youth report a trusted, consistent adult mentor relationship at 6-month check-in.
- **improved-academic-engagement:** Youth show improved academic engagement (attendance, assignments) in the first semester.

### Medium-term (3–5 years)

- **improved-academic-standing:** 76% of youth show improved academic standing over the program year.
- **increased-social-emotional-skills:** 74% of youth show increased social-emotional skills scores.

### Long-term (5–10 years)

- **workforce-readiness:** Youth completing the 12-month program report increased career awareness, financial literacy, and post-secondary confidence.
- **post-secondary-pathway:** Program completers more likely to pursue post-secondary education or credentialed training than matched peers.

---

## Impact

- **economic-mobility:** Youth achieve improved employment, post-secondary completion, and income outcomes relative to similar peers without mentoring.
- **community-social-capital:** Cross-generational relationships strengthen Port Crestwood community social capital and civic participation.

---

## Assumption Risk Register

| Assumption | Strength | Risk if Wrong |
|------------|----------|---------------|
| skill-transfer-to-daily-life | unverified | Social-emotional outcomes may be survey artifacts, not real behavior change |
| mentor-network-persists | unverified | Long-term workforce benefits may not materialize if relationships end at program close |
| families-engage | unverified | Family reinforcement benefits lost if guardian attendance is low |
| relationships-extend-beyond-program | unverified | Impact-level community effects not measurable without longitudinal tracking |
