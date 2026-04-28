---
persona: skeptical_federal_po
funder_ref: hrsa-maternal-child-health-2026
rubric_ref: tests/fixtures/proposal_drafting/rubric.json
version: 0.1.0
created_at: "2026-04-28T11:50:50Z"
draft_ref: tests/fixtures/proposal_drafting/sample_draft.md
per_criterion_scores:
  - criterion: Need
    score: 10
    max: 25
    quoted_passages:
      - "Port Crestwood faces a pronounced disparity in educational attainment and social
        connection among young people in ZIP codes 94521 and 94522."
    assessment: "Strong evidence of need, disparity; weaker on barrier, underserved-by-system."
  - criterion: Approach
    score: 29
    max: 35
    quoted_passages:
      - "Without evidence-based intervention at the mentor-relationship level, research shows
        that these disparities compound across generations."
    assessment: "All key terms present (activities, methodology, evidence-based); criterion well-addressed."
  - criterion: Capacity
    score: 17
    max: 20
    quoted_passages:
      - "Harborline employs 18 full-time and 4 part-time staff with deep experience in
        mentoring program design and evaluation."
    assessment: "All key terms present (staff, experience, track record); criterion well-addressed."
  - criterion: Sustainability
    score: 12
    max: 20
    quoted_passages:
      - "Long-term sustainability of the Youth Mentoring Initiative rests on three pillars:
        earned revenue from fee-for-service contracts with the County Department of Education,
        diversification of our funder base across government and foundation sources, and a
        strong partnership network."
    assessment: "Strong evidence of sustainability, diversification; weaker on earned revenue."
overall_score: 68
overall_max: 100
prioritized_revisions:
  - priority: should_fix
    criterion: Need
    revision: "Strengthen the 'Need' section by explicitly addressing: barrier, underserved-by-system.
      Add quantified evidence or cite specific program data for each missing term."
    expected_score_lift: 5.0
tone_summary: "This proposal demonstrates some relevant experience but falls short of the
  evidentiary standard expected at the federal level; several criteria lack the specific,
  measurable data points that program officers require to defend a funding decision to agency
  leadership. Substantive revisions addressing the gaps identified below — particularly around
  quantified need and rigorous methodology — would materially strengthen the application's
  competitive position."
---

# Review Memo — Federal Program Officer Persona

**Draft**: Harborline Community Services Youth Mentoring Initiative — Needs Statement
**Funder**: HRSA Maternal and Child Health competitive program (2026 cycle)
**Persona**: `skeptical_federal_po`
**Overall score**: 68 / 100
**Date**: 2026-04-28

---

## Criterion-by-Criterion Scores

### Need — 10 / 25 (40%)

**Quoted passage that anchored this score:**

> Port Crestwood faces a pronounced disparity in educational attainment and social connection
> among young people in ZIP codes 94521 and 94522.

**Assessment**: The draft establishes need and disparity with some ZIP-code specificity and
quotes a plausible community needs assessment. However, the keywords `barrier` and
`underserved-by-system` are absent. A federal HRSA program officer reviewing this section
expects an explicit catalog of the structural barriers preventing access to mentoring —
not only the demographic gap between need and supply, but the root causes: transportation
barriers, language barriers, documentation status, school-based gatekeeping, and the
ways the service system itself has historically excluded families in these ZIP codes.
"Structural disinvestment" is evocative but not a citable barrier. The section would
benefit from one sentence naming each specific barrier category with a data source.

**Priority on 5-point scale**: 2.5 / 5 — Needs substantial revision before federal submission.

---

### Approach — 29 / 35 (83%)

**Quoted passages that anchored this score:**

> Without evidence-based intervention at the mentor-relationship level, research shows that
> these disparities compound across generations.

> Harborline's evidence-based mentoring methodology follows the MENTOR National Elements of
> Effective Practice (4th edition), which establishes standards for mentor recruitment,
> screening, training, matching, and ongoing support.

**Assessment**: This is the strongest section in the draft. The explicit citation of MENTOR
NEEP (4th edition) with its five component stages named satisfies the federal requirement for
a named, recognized evidence base. The activities are listed with specificity (weekly sessions,
monthly workshops with topic areas named, 12-hour initial training, quarterly coaching). All
key terms — activities, methodology, evidence-based, stages — are present with substantive
content behind them.

The small deduction reflects the absence of fidelity monitoring language — a federal HRSA
reviewer will ask: how does the organization ensure the MENTOR NEEP components are being
implemented with fidelity? Quarterly coaching is mentioned, but a fidelity checklist,
supervisor observation protocol, or external technical assistance relationship would add
the missing 6 points.

**Priority on 5-point scale**: 4.1 / 5 — Competitive; targeted strengthening would reach 5.0.

---

### Capacity — 17 / 20 (85%)

**Quoted passage that anchored this score:**

> Harborline employs 18 full-time and 4 part-time staff with deep experience in mentoring
> program design and evaluation.

**Assessment**: The capacity section performs well under federal scrutiny. Staff count (22
FTE/PTE), track record (operating since 2010), outcome data (340 active matches, 81%
12-month retention), and financial infrastructure (five consecutive unmodified audits) are
all present. The comparison to a national benchmark ("nationally, [65%] of matches") is
exactly the kind of citation federal reviewers look for when evaluating organizational
performance claims.

The small deduction is for infrastructure specificity: "a case-management platform" is
mentioned without naming it (Salesforce, Apricot, ClientTrack?). Federal reviewers read
vague technology references as a signal that the infrastructure either does not exist or
was added to the proposal to satisfy a requirement. Naming the platform adds credibility.

**Priority on 5-point scale**: 4.25 / 5 — Strong; one sentence of clarification would close the gap.

---

### Sustainability — 12 / 20 (60%)

**Quoted passage that anchored this score:**

> Long-term sustainability of the Youth Mentoring Initiative rests on three pillars: earned
> revenue from fee-for-service contracts with the County Department of Education, diversification
> of our funder base across government and foundation sources, and a strong partnership network
> with Port Crestwood Unified School District, Harbor Regional Medical Center, and six
> faith-community organizations that provide volunteer pipelines and in-kind support.

**Assessment**: The three-pillar structure is promising and the named partners are credible.
The critical gap is dollar amounts. "Earned revenue from fee-for-service contracts" is a
sustainability plan only if those contracts are active, quantified, and projected to cover
a specific percentage of post-grant costs. "Diversification of our funder base" is a hope,
not a plan. A federal HRSA reviewer needs to see: the dollar value of the current county
fee-for-service contract, the percentage of total program costs it covers, which government
funders are currently supporting the program (not "will seek"), and the timeline for reducing
grant dependency.

The draft's final paragraph — "Since 2018, we have grown the Youth Mentoring Initiative from
120 active matches to 340, representing a 183 percent increase" — is a strong capacity claim
that belongs in the sustainability section as evidence of earned community trust, but does
not substitute for financial sustainability specifics.

**Priority on 5-point scale**: 3.0 / 5 — At the competitive threshold; upgrade to at least 3.5 before submission.

---

## Prioritized Revisions

### Priority 1 — should_fix: Need

**Revision recommendation**: Strengthen the 'Need' section by explicitly addressing
structural barriers to access (`barrier`) and framing the population as underserved by the
current system (`underserved-by-system`) rather than simply underrepresented in outcome
data. Specific additions:
- Name 2–3 specific access barriers (e.g., language access for Spanish-speaking families,
  transportation to mentoring sites, documented immigration status and program eligibility
  concerns) with a citation for each.
- Add a sentence connecting the gap between need (1,400 unmatched youth) and available
  service slots to the structural reasons the gap persists.

**Expected score lift**: +5 points on the Need criterion.

---

## Tone Summary

This proposal demonstrates some relevant experience but falls short of the evidentiary
standard expected at the federal level; several criteria lack the specific, measurable data
points that program officers require to defend a funding decision to agency leadership.
Substantive revisions addressing the gaps identified below — particularly around quantified
need and rigorous methodology — would materially strengthen the application's competitive
position.

---

## Comparison note

This memo should be read alongside `foundation-review-memo.md`, which scores the same
draft under the `generous_foundation_reviewer` persona (overall: 84/100). The 16-point
gap between personas (68 federal vs. 84 foundation) is primarily driven by:

1. The Need criterion (10 vs. 13 points) — the federal persona penalizes missing barrier
   language more heavily.
2. The Sustainability criterion (12 vs. 16 points) — the foundation persona accepts
   narrative partnership description where the federal persona requires dollar amounts.
3. The Approach and Capacity criteria (29 vs. 35, 17 vs. 20) — persona multiplier effect
   (0.85 vs. 1.10) with strong keyword coverage.

For federal submission, target at minimum: Need above 15/25, Sustainability above 15/20.
Both are achievable with one targeted revision pass.
