---
funder_id: hrsa-maternal-child-health
version: 0.1.0
created_at: "2026-04-01T00:00:00Z"
vocabulary:
  preferred:
    - evidence-based and evidence-informed
    - culturally and linguistically appropriate
    - underserved populations
    - social determinants of health
    - performance period
    - project period
    - measurable objectives
    - logic model
    - data collection
    - technical assistance
    - community-based organization
    - health equity
  avoided:
    - innovative
    - transformative
    - game-changing
    - paradigm shift
    - at no cost to
    - as previously mentioned
    - it goes without saying
thematic_priorities:
  - Maternal and child health outcomes
  - Healthy Start community-based programs
  - Adolescent health and positive youth development
  - Social determinants affecting children and families
  - Rural and underserved community health access
register: formal
sentence_length_target:
  min_words: 8
  max_words: 30
  mean_words: 18
evidence_style: stat_forward
ethical_line: >-
  Do not soften or omit specific performance targets from the NOFO evaluation
  criteria; federal reviewers penalize vague objectives. Do not claim evidence-based
  status for program models that have not been evaluated in peer-reviewed literature
  or validated through a recognized clearinghouse (e.g., SAMHSA NREPP, HHS Teen
  Pregnancy Prevention). Preserve all numeric outcome claims verbatim from the
  approved draft — federal reviewers cross-reference claims across sections.
  Do not import foundation-sector vocabulary (e.g., 'power-building', 'systems
  change') into a federal NOFO application; it signals unfamiliarity with
  federal grant conventions.
intensity: low
corpus_sources:
  - type: published_priorities
    path_or_url: https://mchb.hrsa.gov/grants
    retrieved_at: "2026-03-15T00:00:00Z"
  - type: annual_report
    path_or_url: funders/corpus/hrsa-mch-bureau-priorities-2025-fictional.md
    retrieved_at: "2026-03-20T00:00:00Z"
---

# Voice Brief: HRSA — Maternal and Child Health Bureau

> **FICTIONAL DATA NOTICE**: This voice brief is illustrative. HRSA is a real
> federal agency; all corpus analysis and language pattern claims below are
> invented for demonstration purposes and do not reflect actual HRSA NOFO language
> or award priorities beyond what is publicly stated on hrsa.gov.

## Purpose

This voice brief guides tone adaptation of Harborline Community Services proposal
drafts submitted to the HRSA Maternal and Child Health Bureau, including Healthy
Start and related MCH competitive grants. Federal NOFO applications require a
fundamentally different register than foundation proposals — precision over
resonance, compliance over inspiration.

Load this file when executing `/grantwriter:adapt` for an HRSA MCH opportunity.

---

## Why Intensity Is Set to Low

HRSA federal applications require low-intensity tone adaptation because:

1. Federal reviewers evaluate proposals against a fixed scoring rubric with
   point weights for each section. Radical register shifts risk disturbing
   the precise language that earns points.
2. NOFO-specific terminology must appear verbatim in the proposal; adapting
   away from it signals that the applicant did not read the NOFO carefully.
3. The primary adaptation goal for federal applications is vocabulary precision —
   ensuring Harborline uses HRSA's own terminology for populations, activities,
   and outcomes — not a stylistic overhaul.

For HRSA applications, "tone adaptation" means primarily: (a) replacing
Harborline's internal terminology with the NOFO's exact language, (b) ensuring
every objective is measurable and time-bound, and (c) confirming that evidence
citations follow federal conventions (page-numbered NOFO references, peer-reviewed
literature for evidence-based claims).

---

## Vocabulary Field Rationale

### Preferred Terms

"Evidence-based and evidence-informed" is the HRSA standard distinction: programs
with randomized controlled trial support are evidence-based; programs with
descriptive or quasi-experimental support are evidence-informed. Using only
"evidence-based" for a program with weaker evidence violates this distinction
and risks reviewer critique. Use both when Harborline's program draws on a mix
of evidence levels.

"Culturally and linguistically appropriate" (CLA) is required language in all
HRSA MCH Bureau applications per the National Standards for Culturally and
Linguistically Appropriate Services (CLAS). It must appear in the program
description section.

"Performance period" and "project period" are the HRSA-standard terms for grant
timeline. Do not substitute "grant year," "program year," or "award period" in
sections that the NOFO labels with these terms.

"Social determinants of health" (SDOH) is explicitly used in HRSA MCH priority
language and should appear in needs statements addressing housing, food security,
and economic stability — all of which apply to Harborline's programs.

### Avoided Terms

Words like "innovative," "transformative," and "paradigm shift" read as marketing
language in federal reviews. Federal program officers have scored hundreds of
proposals and flag this vocabulary as evidence of a proposal that is long on
aspiration and short on implementation detail. Replace with specific descriptions
of what is new or different about the approach and why that difference matters.

"At no cost to" is a compliance flag — HRSA applications often have match or
cost-sharing requirements; this phrase implies no match, which may contradict
the budget. Avoid unless explicitly discussing the free nature of a service to
participants.

---

## Evidence Style Rationale

HRSA reviewers are stat-forward. Every claim in a needs statement must be
supported by a citation to the NOFO, peer-reviewed literature, or federal
data sources (CDC, Census, HRSA Data Warehouse). The ratio of data to narrative
is approximately 70/30 in well-scored HRSA needs statements. Open each needs
statement paragraph with a data point; follow with a brief interpretive sentence;
close with a connection to the proposed program activity.

Story-forward elements (participant narratives, illustrative vignettes) are
appropriate only in the organizational capacity section where they demonstrate
operational experience. They are inappropriate in the needs statement or
evaluation plan.

---

## Register Rationale

Federal register is formal and precise. Average sentence length of 18 words
reflects the need for clarity without the complexity that triggers Plain Writing
Act flags. HRSA NOFOs themselves are written at an 8th-to-10th-grade Flesch-Kincaid
level; proposals should target the same range. This is lower than the 12th-grade
level appropriate for Ford Foundation proposals.

Passive voice is permissible and common in federal technical writing when the
actor is the program rather than the organization ("data will be collected," not
"we will collect data" — though the active form is preferable when the sentence
is otherwise clear).

---

## Thematic Priorities Rationale

Healthy Start programs must address the five MCH Bureau priority areas as defined
in the current NOFO cycle: maternal health, child health, adolescent health, SDOH,
and rural/underserved access. Harborline's youth mentoring and housing navigation
programs connect most naturally to adolescent health and SDOH. The adapted draft
must make these connections explicit rather than assuming reviewers will infer them.

---

## Ethical Line

The primary ethical risk in HRSA adaptation is evidence-base inflation — implying
that a program model is evidence-based when it meets only the evidence-informed
standard, or importing the terminology of a validated model (e.g., Nurse-Family
Partnership, Healthy Families America) without implementing that model with fidelity.
HRSA auditors verify evidence-base claims post-award. Misrepresentation can trigger
grant conditions, clawback, or suspension.

A secondary risk is compliance-language omission: federal applications must include
certain statutory language (Section 508 accessibility, civil rights assurances,
data privacy protections). Tone adaptation must not soften or remove this language.
Before submitting, run the compliance checklist in `rfp-analysis` against the
adapted draft.

---

## Preserve-Claims Discipline

Federal reviewers cross-reference claims across all sections of a proposal.
A claim that 850 individuals were served in the needs statement must align with
the logic model output numbers, the evaluation plan targets, and the budget
justification. Run `tone_shift_diff.py --strict-claims` before replacing any
section draft. Pay particular attention to:

- Unduplicated client counts
- Outcome targets (percent achieving X within Y days)
- Geographic service area definitions and zip code lists
- Staff FTE allocations cited in budget narratives
