---
funder_id: ford-foundation
version: 0.1.0
created_at: "2026-04-01T00:00:00Z"
vocabulary:
  preferred:
    - structural inequality
    - power-building
    - civic agency
    - equity-centered
    - systems change
    - community agency
    - just and fair societies
    - economic justice
    - racial equity
    - accountability
  avoided:
    - at-risk
    - disadvantaged
    - needy
    - underserved population
    - deficient
    - beneficiaries
    - recipients
    - charity
thematic_priorities:
  - Reducing inequality and exclusion in all its forms
  - Economic justice and worker power
  - Civic engagement and government accountability
  - Gender, racial, and ethnic justice
  - Technology and society
register: formal
sentence_length_target:
  min_words: 8
  max_words: 35
  mean_words: 20
evidence_style: mixed
ethical_line: >-
  Do not claim that Harborline is a policy-advocacy or systems-change organization
  if its core programs remain direct service. Ford values both direct service and
  systems change, but it is a misrepresentation to imply advocacy infrastructure
  that Harborline does not operate. Adopting vocabulary such as 'power-building'
  is acceptable when programs involve community organizing elements; it is not
  acceptable when the program is a one-to-one mentoring model with no organizing
  component. Preserve all numeric outcome claims verbatim from the approved draft.
intensity: medium
corpus_sources:
  - type: published_priorities
    path_or_url: https://www.fordfoundation.org/work/our-grants/how-to-apply/
    retrieved_at: "2026-03-15T00:00:00Z"
  - type: annual_report
    path_or_url: funders/corpus/ford-annual-report-2024-fictional.md
    retrieved_at: "2026-03-20T00:00:00Z"
---

# Voice Brief: Ford Foundation

> **FICTIONAL DATA NOTICE**: This voice brief is illustrative. The Ford Foundation
> is a real funder; all corpus analysis, award data, and language pattern claims
> below are invented for demonstration purposes and do not reflect actual Ford
> Foundation communications or grant priorities.

## Purpose

This voice brief guides tone adaptation of Harborline Community Services proposal
drafts submitted to the Ford Foundation. It documents the linguistic register,
thematic vocabulary, evidence preferences, and ethical boundaries that should
govern any adapted draft.

Load this file when executing `/grantwriter:adapt` for a Ford Foundation opportunity.

---

## Vocabulary Field Rationale

### Preferred Terms

Ford Foundation's published priorities and grant-making language consistently
foreground structural causation over individual pathology. The phrase
"structural inequality" appears in virtually every grant announcement and is the
conceptual lens through which program officers evaluate proposals. Harborline's
housing navigation work addresses structural barriers to housing access; framing
it in structural terms is accurate and resonant.

"Power-building" signals that the funder expects grantees to invest in community
agency beyond service delivery. Where Harborline's housing navigation program
includes community advisory structures or resident leadership development, this
term is accurate. Where the program is purely case-management, use "community
agency" instead of "power-building."

"Equity-centered" is Ford's shorthand for intentional design that accounts for
race, gender, and other structural identities. Harborline already uses this term
in its own mission language, making it an authentic bridge rather than borrowed
language.

### Avoided Terms

"At-risk" and "disadvantaged" locate the problem in the individual or community
rather than in structures. Ford's program officers recognize these phrases as
deficit framing and score them down. "Beneficiaries" and "recipients" imply a
passive relationship that contradicts Ford's community-agency framework.
Substitute with "community members," "residents," "participants," or — where
the program involves genuine co-design — "partners."

---

## Thematic Priorities Rationale

Ford's current grantmaking is organized around five pillars. The two most relevant
to Harborline's programs are "Reducing inequality and exclusion" (housing navigation
directly addresses exclusion from safe housing) and "Gender, racial, and ethnic
justice" (Harborline's demographic data shows that 78 percent of housing navigation
clients identify as people of color — a figure that should appear in adapted drafts
when accurate and OKB-cited).

Economic justice is relevant if Harborline's housing work connects to tenant
organizing, wage access, or anti-displacement campaigns. If those elements are
not present in the current program, do not import this priority — it would
misrepresent the program scope.

---

## Register Rationale

Ford Foundation communications are formal but not academic. Program officers hold
advanced degrees and expect analytical rigor; they do not expect sociological
jargon. The target register is the level of an informed policy brief: clear
argumentation, evidence marshaled in service of a claim, no hedging. Sentence
lengths should average around 20 words. Complex sentences (up to 35 words) are
acceptable for causal claims; short sentences (8–12 words) work well for
impact statements.

---

## Evidence Style Rationale

Ford responds to mixed evidence: quantitative data anchors credibility
(numbers served, outcomes rates, demographic breakdowns), while narrative
illustrates mechanism (how and why the program achieves change). The ratio
should lean slightly toward narrative in needs statements and program descriptions,
and toward statistics in evaluation and organizational capacity sections.
Do not open a section with a statistic; open with a structural claim, then
support it with data.

---

## Intensity Setting Rationale

Medium intensity is appropriate for Harborline's Ford applications because:

1. Harborline's own language already aligns with Ford's register on equity
   and structural framing — the gap is primarily vocabulary precision and
   thematic emphasis, not a full register shift.
2. High intensity would risk importing language about policy advocacy or
   movement building that Harborline does not practice, crossing the ethical
   line described below.
3. Low intensity would miss the opportunity to sharpen the structural-inequality
   framing that Ford explicitly rewards.

---

## Ethical Line

The critical boundary for Ford adaptation is the gap between Harborline's
direct-service identity and Ford's preference for systems-change grantees.
Ford funds both, but it allocates higher grant amounts and longer project
periods to organizations with demonstrated advocacy or organizing components.

Acceptable adaptations:
- Framing housing instability as a structural outcome of housing market
  inequity (accurate and resonant with Ford).
- Describing community advisory board meetings as a form of civic
  participation and accountability (accurate if those structures exist).
- Using "community members navigating housing insecurity" instead of
  "homeless clients" (vocabulary adoption, not misrepresentation).

Unacceptable adaptations:
- Implying that Harborline runs tenant organizing campaigns if it does not.
- Describing the program as "movement infrastructure" when it is
  case-management.
- Claiming systems-change outcomes (policy change, sector-level shifts) if
  the program logic model does not trace to those outcomes.

Before submitting an adapted draft, the Executive Director must review the
framing claims in the needs statement and program description against the
actual program model on file in the OKB.

---

## Preserve-Claims Discipline

Every numeric and factual claim in the pre-adaptation draft must survive
verbatim in the adapted draft. Run `tone_shift_diff.py --strict-claims`
before replacing the draft. Common claims that must not be altered:

- Total participants served (e.g., "served 1,200 families in 2024")
- Outcome rates (e.g., "74 percent of housing navigation clients achieved
  stable housing within 90 days")
- Geographic service area (Port Crestwood and surrounding zip codes)
- Staff credentials cited in organizational capacity sections

If the tone adaptation drops a claim, return to `proposal-drafting` to
regenerate the section with the claim explicitly anchored.
