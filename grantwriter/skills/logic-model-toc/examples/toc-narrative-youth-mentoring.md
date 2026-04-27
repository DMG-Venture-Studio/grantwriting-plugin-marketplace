---
program_ref: youth-mentoring
framework: kellogg
version: 0.1.0
created_at: "2026-04-24T00:00:00Z"
inputs:
  - id: mentors
    text: Trained adult volunteer mentors committed to a minimum 12-month relationship.
    assumptions:
      - id: mentor-commitment-honored
        text: Mentors who commit to a 12-month engagement will follow through and maintain consistent contact.
        evidence_ref: "Harborline program data: 84% mentor retention at 12 months (2024)"
        strength: well-supported
  - id: youth-enrollment
    text: Young people ages 10–18 enrolled from Port Crestwood ZIP codes 94521 and 94522, with priority for youth experiencing housing instability, foster care, or poverty.
    assumptions:
      - id: enrollment-reaches-priority-youth
        text: Outreach and referral channels will successfully reach and enroll youth with the greatest need, not only those with motivated guardians.
        evidence_ref: null
        strength: plausible
  - id: curriculum-and-staff
    text: Evidence-aligned group workshop curriculum and a program team with capacity to manage 150 active matches.
    assumptions:
      - id: staff-curriculum-quality
        text: Workshop facilitators deliver curriculum with sufficient fidelity to produce intended learning outcomes.
        evidence_ref: "MENTOR National fidelity monitoring guidance"
        strength: plausible
activities:
  - id: one-on-one-mentoring
    text: Weekly one-on-one sessions between mentor and youth, minimum 1 hour per week, focused on academic support, goal setting, and relationship building.
    assumptions:
      - id: relationship-depth-from-consistency
        text: Consistent weekly contact over 12 months produces the depth of relationship necessary for social-emotional influence.
        evidence_ref: "DuBois et al. (2002) meta-analysis; Karcher (2005)"
        strength: well-supported
  - id: group-workshops
    text: Monthly group workshops on financial literacy, career exploration, and wellness.
    assumptions:
      - id: peer-context-reinforces-learning
        text: The peer group context of workshops reinforces and extends learning beyond what one-on-one mentoring alone produces.
        evidence_ref: "CASEL research on peer learning and SEL"
        strength: plausible
  - id: family-engagement
    text: Quarterly family events and regular guardian contact to reinforce skills at home.
    assumptions:
      - id: home-environment-affects-outcomes
        text: Guardian support and home-environment reinforcement of skills is a meaningful moderator of youth outcomes.
        evidence_ref: "CASEL family engagement research"
        strength: plausible
outputs:
  - id: matches-sustained
    text: Active mentor-mentee matches sustained through the 12-month commitment period.
    assumptions:
      - id: match-persistence-predicts-outcomes
        text: Matches that persist to 12 months produce meaningfully stronger outcomes than matches that close early.
        evidence_ref: "MENTOR National: match length and outcome correlation data"
        strength: well-supported
    produced_by_activities:
      - one-on-one-mentoring
  - id: workshops-attended
    text: Youth completing at least 8 of 12 group workshops.
    assumptions:
      - id: dose-threshold-met
        text: Eight or more workshops constitutes sufficient dose for measurable skill acquisition.
        evidence_ref: null
        strength: plausible
    produced_by_activities:
      - group-workshops
outcomes:
  short_term:
    - id: trusted-adult-relationship
      text: Youth identify their mentor as a trusted adult at 6-month check-in, as measured by the program's relationship quality instrument.
      assumptions:
        - id: relationship-quality-measurable
          text: The relationship quality instrument captures genuine trust rather than social desirability bias in youth responses.
          evidence_ref: "MENTOR National relationship quality instrument validation"
          strength: plausible
      driven_by_outputs:
        - matches-sustained
    - id: academic-engagement-improved
      text: Youth show improvement in academic engagement indicators (attendance, assignment completion) within the first program semester.
      assumptions:
        - id: mentoring-shifts-academic-engagement
          text: Adult accountability and encouragement from a mentor relationship shifts academic engagement behaviors within one semester.
          evidence_ref: "DuBois et al. (2002) short-term effects on academic engagement"
          strength: well-supported
      driven_by_outputs:
        - matches-sustained
  medium_term:
    - id: academic-standing-improved
      text: 76% of enrolled youth show improved academic standing at end of program year, as measured by school district data.
      assumptions:
        - id: academic-gains-attributable-to-program
          text: Academic improvements observed in program youth are substantially driven by program participation and not solely by concurrent school interventions.
          evidence_ref: "DuBois et al. (2002) controlling for concurrent interventions"
          strength: plausible
      driven_by_outputs:
        - matches-sustained
    - id: social-emotional-skills-increased
      text: 74% of enrolled youth show measurable improvement on the adapted CASEL-aligned social-emotional skills instrument at program year end.
      assumptions:
        - id: sel-instrument-valid
          text: The adapted CASEL instrument measures genuine behavioral competencies, not only self-reported attitudes.
          evidence_ref: null
          strength: unverified
      driven_by_outputs:
        - matches-sustained
        - workshops-attended
  long_term:
    - id: post-secondary-aspiration-and-planning
      text: Youth who complete the full program are more likely to have a concrete post-secondary plan (enrollment, trade program, military pathway) at program exit than at intake.
      assumptions:
        - id: program-shifts-aspiration
          text: Exposure to career exploration content and adult role modeling meaningfully shifts post-secondary aspiration and concrete planning for youth experiencing structural barriers.
          evidence_ref: "MENTOR National longitudinal outcomes study 2014"
          strength: plausible
        - id: aspiration-leads-to-action
          text: Increased post-secondary aspiration, absent removal of financial and systemic barriers, translates into actual enrollment or credentialing activity.
          evidence_ref: null
          strength: unverified
        - id: mentor-network-persists
          text: Mentor relationships persist beyond program close — durable enough to provide ongoing support during post-secondary transitions.
          evidence_ref: null
          strength: unverified
impact:
  - id: economic-opportunity
    text: Youth served by the program achieve improved economic outcomes — higher rates of employment, credential attainment, and income stability — relative to comparable peers without mentoring.
    assumptions:
      - id: program-contribution-isolatable
        text: The program's contribution to improved economic outcomes is meaningful and partially isolatable from other environmental and family factors.
        evidence_ref: "DuBois et al. (2002) meta-analysis effect sizes"
        strength: plausible
theory_of_change_narrative: >-
  Harborline Community Services' Youth Mentoring Initiative is grounded in the
  following theory: young people navigating structural barriers — housing instability,
  foster care involvement, concentrated poverty — can develop the social-emotional
  competencies and career awareness that support post-secondary and workforce success
  when they have access to consistent, skilled adult relationships and structured peer
  learning over a sustained period. This narrative makes every causal claim explicit
  and pairs each with its underlying assumption.

  CLAIM: Enrolling youth with the highest need produces the most meaningful impact.
  ASSUMPTION (enrollment-reaches-priority-youth): Outreach and referral channels
  will successfully reach and enroll youth experiencing housing instability, foster
  care involvement, or poverty — not only youth with motivated guardians. This is
  plausible given the program's referral partnerships with Port Crestwood Unified
  and the Department of Child and Family Services, but remains unverified at
  population scale.

  CLAIM: Weekly one-on-one mentoring sessions over 12 months produce relationship
  depth sufficient for social-emotional influence.
  ASSUMPTION (relationship-depth-from-consistency): Consistent weekly contact of at
  least 1 hour per week, sustained over 12 months, produces the depth of relationship
  necessary for a mentor to function as a trusted adult and social-emotional model.
  This is well-supported by DuBois et al. (2002) and Karcher (2005), both of which
  identify match length and contact frequency as the strongest predictors of positive
  mentoring outcomes.

  CLAIM: Monthly group workshops on financial literacy, career exploration, and
  wellness reinforce and extend the one-on-one mentoring relationship.
  ASSUMPTION (peer-context-reinforces-learning): The peer group context of structured
  workshops amplifies learning beyond what one-on-one mentoring alone produces, because
  adolescents process and internalize norms through peer observation as well as adult
  modeling. This is plausible per CASEL research on peer learning and social-emotional
  development, but the specific interaction effect between individual mentoring and
  group programming is not well-established for this population.

  CLAIM: The direct output of the program — matches sustained through 12 months —
  is the primary driver of both short-term and medium-term outcomes.
  ASSUMPTION (match-persistence-predicts-outcomes): Matches that persist to the 12-month
  mark produce meaningfully stronger outcomes than matches that close early, particularly
  for youth who have experienced prior relationship disruptions (foster care, housing
  instability). This is well-supported by MENTOR National's match-length data.

  CLAIM: Youth will identify their mentor as a trusted adult at 6-month check-in.
  ASSUMPTION (relationship-quality-measurable): The program's relationship quality
  instrument captures genuine trust rather than social desirability effects in youth
  self-report. This is plausible based on MENTOR National's instrument validation
  work, though response bias remains a concern for younger participants.

  CLAIM: The relationship and academic engagement outputs produce improved academic
  standing over the program year.
  ASSUMPTION (academic-gains-attributable-to-program): Academic improvements observed
  in program youth are substantially driven by program participation rather than by
  concurrent school interventions or selection effects. This is plausible — DuBois
  et al. (2002) controlled for selection bias in their meta-analysis — but causal
  attribution at the individual program level requires a comparison group, which
  Harborline does not currently maintain. This represents a monitoring gap.

  CLAIM: Workshop attendance produces measurable improvement in social-emotional
  skills as captured by the adapted CASEL instrument.
  ASSUMPTION (sel-instrument-valid): The adapted CASEL-aligned instrument measures
  genuine behavioral competencies, not only favorable self-reported attitudes in a
  program context. This assumption is currently unverified — the instrument has not
  been independently validated for this specific population and age range.
  HITL NOTE: This unverified assumption requires explicit program lead acceptance
  before this logic model is used in a proposal to a funder requiring measurement
  validity documentation.

  CLAIM: Youth who complete the full program show increased post-secondary aspiration
  and concrete planning at exit.
  ASSUMPTION (program-shifts-aspiration): Exposure to career exploration and adult
  role modeling meaningfully shifts post-secondary aspiration for youth experiencing
  structural barriers. This is plausible per MENTOR National's 2014 longitudinal
  outcomes study. However, aspiration alone is insufficient without removal of
  financial and structural barriers.
  ASSUMPTION (aspiration-leads-to-action): Increased aspiration translates into
  actual enrollment or credentialing activity only when financial access, family
  stability, and systemic support are present. This assumption is unverified at
  Harborline's program level and represents the highest-risk link in the long-term
  causal chain.

  At the impact level, the program contributes to improved economic outcomes for
  youth served. ASSUMPTION (program-contribution-isolatable): The program's contribution
  is meaningful and partially isolatable from other environmental factors. This is
  plausible given DuBois et al. (2002) effect sizes for mentoring programs serving
  similar populations, but cannot be confirmed without longitudinal tracking of program
  alumni, which the program does not currently conduct.

  EXTERNAL FACTORS not controlled by the program: local labor market conditions,
  post-secondary financial aid availability, housing stability of enrolled youth
  during the program year, and school district counseling infrastructure. These factors
  moderate the translation of program outcomes into long-term impact and should be
  tracked as part of the program's environmental monitoring protocol.
external_factors:
  - "Local labor market conditions and entry-level employment opportunities"
  - "Post-secondary financial aid availability and affordability in Port Crestwood"
  - "Housing stability of enrolled youth during the program year"
  - "School district counseling and college access infrastructure"
  - "Family economic stability and guardian availability for engagement"
---

# Theory of Change: Youth Mentoring Initiative

**Program:** Youth Mentoring Initiative
**Organization:** Harborline Community Services (FICTIONAL)
**Form:** Theory-of-Change Narrative (paragraph prose, not table)
**Version:** 0.1.0 | **Created:** April 2026

> Note: All data, names, and outcomes figures in this document are fictional and created for demonstration purposes only. This narrative form accompanies — and does not replace — the tabular logic model in `examples/logic-model-workforce.md`.

---

## What This Document Is

A theory of change (ToC) narrative differs from a logic model table in that it tells the causal story in prose, making the reasoning behind each column transition explicit. Where a logic model table shows what the program does and what results, a ToC narrative asks and answers: *why* should each activity produce that output, and *why* should that output produce that outcome? The answer to each "why" is a named, evidence-rated assumption.

This narrative follows the Prosper Strategies / La Piana convention: a ToC sits alongside the logic model and explains the mechanism, it does not replace the structured five-column format. Every causal arrow in the narrative below is paired with a named assumption drawn from the YAML frontmatter above.

---

## The Core Theory

Harborline Community Services' Youth Mentoring Initiative rests on a theory of bounded but meaningful adult influence: that young people navigating structural barriers — housing instability, foster care involvement, concentrated poverty — are not defined by those barriers, and that consistent access to a skilled, caring adult mentor, combined with structured peer learning, produces changes in social-emotional competency and academic engagement that compound over time into improved post-secondary and workforce outcomes.

The theory is bounded: it does not claim that mentoring alone closes opportunity gaps produced by structural inequality. It does claim that mentoring is a necessary (though not sufficient) input into a pathway toward economic opportunity, and that the program's design — 12-month minimum match length, structured curriculum, family engagement, and rigorous data collection — is calibrated to maximize that contribution given the program's capacity level.

---

## From Inputs to Activities: The Recruitment and Training Logic

The program's most fundamental input is the mentor themselves. CLAIM: Mentors who commit to a 12-month engagement will follow through and maintain consistent contact. ASSUMPTION (mentor-commitment-honored): This assumption is well-supported by Harborline's own retention data — 84% of mentors in 2024 reached the 12-month mark — and by the MENTOR National evidence base on structured training and ongoing coaching as retention drivers.

A second foundational input assumption concerns who gets enrolled. CLAIM: The program will enroll youth with the greatest need, not only those with motivated guardians. ASSUMPTION (enrollment-reaches-priority-youth): This is plausible given referral channels through Port Crestwood Unified School District and the Department of Child and Family Services, but it has not been independently verified. A systematic comparison of enrolled youth demographics against the eligible population would strengthen this assumption.

---

## From Activities to Outputs: The Relationship and Learning Logic

CLAIM: Weekly one-on-one sessions produce match persistence and relationship depth sufficient for social-emotional influence. ASSUMPTION (relationship-depth-from-consistency): Consistent weekly contact, at a minimum of 1 hour per week over 12 months, produces the relational depth necessary for a mentor to function as a trusted adult. This is the most robustly supported assumption in the model: DuBois et al. (2002) and Karcher (2005) both identify match length and contact frequency as the strongest predictors of positive mentoring outcomes across population types and geographies.

CLAIM: Monthly group workshops reinforce and extend individual mentoring. ASSUMPTION (peer-context-reinforces-learning): Adolescents process and internalize norms through peer observation as well as adult modeling; structured peer learning therefore amplifies individual mentoring. This is plausible per CASEL research, but the specific interaction effect for this population has not been measured at Harborline.

CLAIM: Family engagement events increase skill retention at home. ASSUMPTION (home-environment-affects-outcomes): Guardian support and home-environment reinforcement meaningfully moderates youth skill retention. This is plausible per CASEL's family engagement research base, but guardian attendance at quarterly events — the program's family engagement output — is tracked but not yet systematically linked to outcome data. This is a monitoring gap.

---

## From Outputs to Short-term Outcomes: The Trust and Engagement Logic

CLAIM: Matches sustained through 12 months produce the output — youth identifying a trusted adult — that drives short-term outcomes. ASSUMPTION (match-persistence-predicts-outcomes): This is well-supported by MENTOR National's match-length outcome correlation data, which demonstrates that premature match closure is associated with worse outcomes than no mentoring, particularly for youth with prior relationship disruptions.

CLAIM: The relationship-quality instrument captures genuine trust. ASSUMPTION (relationship-quality-measurable): The instrument captures real trust rather than social desirability bias. This is plausible based on MENTOR National's validation work, though response bias among younger participants (ages 10–12) is a known risk and the program should monitor response patterns by age group.

CLAIM: Adult accountability and encouragement from the mentor relationship shifts academic engagement behaviors within one semester. ASSUMPTION (mentoring-shifts-academic-engagement): This is well-supported by DuBois et al. (2002) short-term effects evidence. The mechanism is motivation and accountability, not academic content — mentors are not tutors, but their presence and interest increases the youth's investment in school.

---

## From Outputs to Medium-term Outcomes: The Academic and Social-Emotional Logic

CLAIM: 76% of enrolled youth will show improved academic standing at the end of the program year. ASSUMPTION (academic-gains-attributable-to-program): Improvements are substantially driven by program participation rather than concurrent school interventions or selection effects. This is plausible — DuBois et al. controlled for selection bias — but Harborline does not maintain a comparison group. Without one, causal attribution is an inference from the broader evidence base, not a direct program-level finding. This is a known limitation that funders requiring rigorous evaluation design will flag.

CLAIM: Workshop attendance drives measurable improvement in social-emotional skills on the adapted CASEL instrument. ASSUMPTION (sel-instrument-valid): The adapted instrument measures genuine behavioral competencies. This assumption is currently unverified. The instrument has not been independently validated for the specific age range and population served by Harborline. Program leads must explicitly accept this assumption before the logic model is used in proposals to funders requiring measurement validity documentation. This is the highest-stakes unverified assumption in the medium-term tier.

---

## From Medium-term Outcomes to Long-term Outcomes: The Aspiration and Planning Logic

CLAIM: Youth completing the full program show increased post-secondary aspiration and concrete planning at exit. ASSUMPTION (program-shifts-aspiration): Structured career exploration and adult role modeling shifts aspiration for youth experiencing structural barriers. This is plausible per MENTOR National's 2014 longitudinal outcomes study and consistent with the workforce-readiness pipeline model. However, the 2014 study reflects a different era and demographic context than Port Crestwood 2026 — extrapolation requires caution.

CLAIM: Increased aspiration translates into actual enrollment or credentialing. ASSUMPTION (aspiration-leads-to-action): This is the highest-risk assumption in the long-term tier, and it is currently unverified at Harborline's level. Aspiration without access to financial aid, family stability, and systemic support does not reliably translate into post-secondary action. The program currently has no longitudinal tracking of alumni outcomes beyond the program year, which means this causal link is asserted rather than observed. Addressing this gap — even through a light-touch alumni survey — would substantially strengthen the theory.

---

## Impact Assumptions and Boundaries

CLAIM: Program participants achieve improved economic outcomes relative to comparable peers without mentoring. ASSUMPTION (program-contribution-isolatable): The program's contribution is meaningful and partially isolatable from environmental factors. This is plausible given DuBois et al. effect sizes for similar programs, but cannot be confirmed without longitudinal outcome tracking and a comparison group.

The theory does not claim that mentoring alone closes the opportunity gap. It claims that mentoring is a necessary, meaningful contribution to a multi-factor pathway — and that the program is designed and staffed well enough to deliver that contribution reliably at its current scale.

---

## Unverified Assumptions Requiring Program Lead Acceptance

The following assumptions have strength `unverified` and require explicit acceptance by program leadership before this logic model is used in grant proposals:

1. **sel-instrument-valid** — The adapted CASEL instrument has not been independently validated for Harborline's specific population. Accept or commission validation study.
2. **aspiration-leads-to-action** — Long-term post-secondary translation is unverified without alumni tracking. Accept with note or implement alumni survey.
3. **mentor-network-persists** — Whether mentor relationships persist beyond program close is untracked. Accept or add 18-month follow-up check-in.

These acceptances should be recorded in the program's HITL gate log before downstream use in `proposal-drafting` or `outcome-framework-design`.
