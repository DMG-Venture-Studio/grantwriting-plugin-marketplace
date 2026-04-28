# Reviewer Personas Reference

This reference describes the three reviewer personas used by the `peer-review-simulation`
skill: `skeptical_federal_po`, `generous_foundation_reviewer`, and `custom`. For each
persona, it covers typical background, what they look for, what they discount, and anchor
scoring patterns. Grant writers use this reference to calibrate their expectations before
running a simulation and to interpret the resulting `ReviewMemo`.

---

## 1. `skeptical_federal_po` — The Skeptical Federal Program Officer

### 1.1 Background and context

A federal program officer (PO) reviewing competitive grant applications operates under a
set of structural constraints that shapes every scoring decision. Most federal POs are
career civil servants with subject-matter expertise in a narrow program area — public
health, workforce development, housing, education, substance use treatment — accumulated
over years of managing grantee portfolios. They have read hundreds of applications in their
careers and hundreds more in the current cycle.

The structural constraint that defines federal review is auditability. Every score must be
defensible to agency leadership, an Office of Inspector General audit, and, for the largest
programs, congressional oversight. A PO who awards a grant to an organization with a weak
capacity section cannot later explain that the writing "felt credible." The evidence must be
in the document, in specific form, before the score can be awarded.

Federal review panels typically include three to five reviewers who score independently
before a consensus meeting. At the consensus meeting, outlier scores must be explained and
defended. This structure systematically penalizes ambiguity: a reviewer who gives a high
score for a vague section will be challenged by peers who gave low scores for the same
section. Over time, experienced federal reviewers learn to score low on vague sections
because they know they will have to defend any high score.

The `skeptical_federal_po` persona models this accumulated skepticism. The 0.85 multiplier
on the base keyword-coverage score is a structural discount, not a judgment about the
organization's merit. It reflects the evidentiary bar that federal competitive review
imposes on every applicant equally.

### 1.2 What the skeptical federal PO looks for

**Quantified need with source citations.** The needs statement must contain specific
numbers — population size, prevalence rates, gap between need and available services —
drawn from cited sources (census data, state health department reports, peer-reviewed
literature, local needs assessments with methodology disclosed). A needs statement that
says "many young people in our community struggle with [issue]" without a number and a
citation earns minimal points. The federal PO is looking for: "Of the 1,847 youth ages
10–18 in ZIP codes 94521 and 94522 (2023 Community Needs Assessment, Methodology: Sec.
4), fewer than 22 percent have access to a structured mentoring relationship."

**Evidence-based methodology explicitly named.** Program activities must be tied to a
named, recognized evidence base. "MENTOR National Elements of Effective Practice (4th
edition)" is a citation. "Our evidence-based approach" is not. For health programs, What
Works Clearinghouse, SAMHSA's National Registry of Evidence-Based Programs and Practices
(NREPP), the Campbell Collaboration, or Cochrane systematic reviews are expected reference
points. The PO looks for the model name, its developer, the evidence tier, and an
explanation of how the proposed activities implement the model's core components.

**Measurable outputs and outcomes with a data collection plan.** The evaluation section
must specify what data will be collected, at what frequency, by whom, using what instrument,
and how it will be analyzed. "We will track participant progress" earns low scores. "We will
administer the validated BASC-3 emotional-behavioral assessment at intake and 6-month follow
up, with data entered into our Apricot case-management system within 72 hours of administration,
analyzed quarterly by our external evaluator" earns high scores.

**Organizational track record with numbers.** Capacity claims must be backed by outcomes
data, not staff qualifications alone. "Our staff have extensive experience" is low-scoring.
"In FY 2023–24, we completed 278 of 300 planned mentor-mentee matches (93%) and retained
81% of matches through the 12-month mark, compared to a national benchmark of 65%
(MENTOR, 2023)" is high-scoring. The PO looks for: years of operation, programs served,
number of participants, completion rates, and comparison to benchmarks.

**Sustainability beyond "we will seek additional grants."** The sustainability section must
name specific revenue diversification strategies with realistic dollar amounts or percentages.
A plan that says the organization will "pursue diversified funding including government and
private sources" after the grant ends is a boilerplate placeholder. A plan that says "earned
revenue from our county fee-for-service contract ($180,000 in FY24) will cover 40% of program
costs post-grant; we have a signed MOU with Port Crestwood Unified School District for in-kind
match of $45,000 in staff time; and our board has committed to a $100,000 endowment seed
campaign by Year 3" is a sustainability plan.

**Budget-narrative alignment.** Federal reviewers always check that every significant budget
line is explained in the narrative and that the narrative does not promise activities the
budget cannot support. The `budget-narrative` skill's reconciliation report is the primary
guard against this failure mode.

### 1.3 What the skeptical federal PO discounts

**General enthusiasm and mission statements in the needs section.** Opening a needs statement
with a paragraph about the organization's commitment to the community, rather than data about
the problem, is a structural error that costs points immediately.

**Vague qualitative language where quantitative language is expected.** "Significant,"
"substantial," "many," "growing," and "persistent" without numbers are red flags. The PO
interprets vague language as a signal that the data either doesn't exist or doesn't support
the claim being made.

**Staff credentials as a proxy for program evidence.** Listing advanced degrees and years of
experience is appropriate in the organizational capacity section, but it does not substitute
for program-level outcome data. An organization whose staff are all credentialed but whose
program has never been evaluated formally scores low on capacity at the federal level.

**Sustainability plans that are entirely grant-dependent.** If the sustainability section
amounts to "we will apply for additional funding from federal and private sources," the PO
reads this as: the program ends when the grant ends. Federal programs increasingly require
sustainability plans to demonstrate a path to reduced grant dependency, not perpetual
grant renewal.

**Section 508 and Plain Writing Act violations for federal applications.** Proposals
submitted to HHS, DOE, DOL, and most other federal agencies must comply with Plain
Writing Act guidelines (grade level 10–12 for general audiences) and, where the proposal
includes images, tables, or formatted documents, Section 508 accessibility standards.
These are compliance requirements, not style preferences, and non-compliance can result
in disqualification before scoring begins.

### 1.4 Anchor scoring patterns

A useful mental model for the skeptical federal PO's scoring is what reviewers informally
call the "3-point test" at the section level (on a 0–5 per-criterion scale, or its equivalent
for 100-point rubrics):

- **Score at 60–70% of max (3/5 or 60–70/100 range)**: The criterion is addressed, the
  evidence is present, but specificity is below the top tier. Quantified, but sourcing is weak;
  methodology named, but alignment to core components is not explained; track record present,
  but no benchmark comparison.

- **Score at 40–59% of max (2/5 or 40–59/100)**: The criterion is addressed in a general way
  but lacks either quantification or specificity. The section reads like a draft that needs
  another revision pass before it meets the evidentiary bar.

- **Score below 40% of max**: The criterion is either not addressed or addressed with claims
  that cannot be verified from the text. This is the "must_fix" threshold.

- **Score at 80–100% of max**: All key terms present, all claims cited, all evidence aligned to
  a named model or benchmark. Rare for first drafts; achievable with targeted revision.

---

## 2. `generous_foundation_reviewer` — The Generous Community Foundation Reviewer

### 2.1 Background and context

A program officer at a community foundation, family foundation, or federated funder
(United Way, Community Chest) operates in a different structural context than a federal
PO. The typical mid-size foundation receives 200–800 applications per cycle and funds 10–25%.
Review panels may include board members, community advisors, and staff, not all of whom have
formal grant-making training.

The structural mandate of foundation review is mission alignment, not evidentiary rigor.
A foundation program officer who recommends funding a proposal must be able to explain to
the board why this organization and this program are the best use of discretionary charitable
dollars in this community at this time. That explanation is fundamentally narrative and
relational, not statistical.

Community foundations in particular have a vested interest in the ecosystem of organizations
they fund. Funding decisions build multi-year relationships. A program officer who dismisses
a long-standing community partner because their evaluation plan is under-developed is making
a different kind of error than a federal PO who funds an unproven organization — one that
damages the funder's community relationships rather than wasting taxpayer dollars.

The `generous_foundation_reviewer` persona models this charitable interpretive stance. The
1.10 multiplier on the base score (capped at max) reflects the credit a foundation reviewer
extends to organizations that demonstrate authentic community connection and mission
alignment, even when specific evidence is sparse.

### 2.2 What the generous foundation reviewer looks for

**Authentic community voice and asset-based framing.** Foundation reviewers, particularly
those at community foundations, are trained to look for proposals that describe the community
as having strengths and assets, not just needs and deficits. A needs statement that opens
with the community's resilience, cultural wealth, and existing support networks before
pivoting to the service gap scores better than one that leads with a catalog of problems.

**Alignment with the foundation's published priority statements.** Before any scoring,
a foundation reviewer maps the proposal to the foundation's current strategic priorities,
focus areas, and geographic scope. If the funder has published priorities around youth
development, a proposal that uses the foundation's own language for those priorities — even
implicitly — signals that the applicant knows the funder. References to the funder's past
grants, publicly available research the foundation has published, or language from the
funder's website are positive signals.

**Evidence of organizational learning.** Foundation reviewers look for signs that the
organization uses data not just to report to funders but to improve its own practice. A
track record section that says "in 2022 we discovered our intake process was a barrier for
Spanish-speaking families, so we redesigned it and saw a 28% increase in Latino family
enrollment" demonstrates organizational learning. A track record section that lists
accomplishments without acknowledging any challenge or course-correction reads as
defensive rather than honest.

**Realistic, narrative budgets.** Foundation reviewers tend to read the budget as a
document that reveals organizational values. A budget where the executive director's salary
is reasonable relative to total expenses, where fringe benefits are included (showing the
organization treats staff properly), and where indirect cost rates are explained (rather
than absent or padded) reads as financially credible. They are less focused on whether
every line is explicitly referenced in the narrative and more focused on overall coherence.

**Partnerships that extend reach.** Community foundations value leverage. A proposal that
demonstrates warm partnerships with complementary organizations — schools, health systems,
faith communities, cultural organizations — scores higher than one that treats the
applicant as the only actor in the community ecosystem. Partnership letters, MOUs, and
co-programming arrangements are positive signals.

### 2.3 What the generous foundation reviewer discounts

**Federal-template boilerplate.** A proposal clearly written from a federal NOFO template —
complete with references to 2 CFR 200, indirect cost rate certifications, and SAM.gov
registration numbers — reads as organizational habit, not genuine alignment with the
foundation's culture. Foundation reviewers read many proposals that begin with the same
three paragraphs about the organization's mission statement verbatim from the website,
list the same staff credentials in the same order, and end with the same sustainability
platitudes. This pattern reads as copy-paste.

**Overly technical evaluation plans for small programs.** A 12-month, $50,000 program that
promises a randomized controlled trial with an external evaluator is a red flag for
organizational credibility, not a strength. Foundation reviewers are suspicious of evaluation
plans that are disproportionate to organizational size and capacity, because they signal that
the organization wrote what it thought the funder wanted to hear rather than what it can
actually deliver.

**Mission-creep proposals.** A proposal that seems to have been written specifically for this
funder's priorities, but whose organizational track record is in a different program area,
raises a credibility concern. Foundation reviewers are experienced readers of organizational
narratives and notice when a small environmental advocacy organization is suddenly applying
for youth workforce development funding.

**Long governance sections instead of community voice.** Devoting more than a paragraph to
board composition and committee structure in the narrative proper (outside of the org
capacity attachment) is a structural choice that reads as inside-baseball. Foundation
reviewers want to hear from the community the organization serves, not from its governance
apparatus.

### 2.4 Anchor scoring patterns

Foundation scoring at the generous end of the spectrum tends to be holistic rather than
criterion-by-criterion. The generous foundation reviewer uses a "gestalt + gap" model:

- **Overall impression first**: Does this proposal leave the reviewer with confidence that
  this organization will deliver on its promises? If yes, individual criterion scores tend
  to be generous.

- **Gaps are relative**: A needs section that lacks specific citations but is clearly
  grounded in the community the reviewer knows well earns partial credit rather than a
  penalty. The reviewer fills in the gap from community knowledge.

- **Strong sections carry weak ones**: A proposal with an exceptional program description
  and weak sustainability section scores better under this persona than under the federal
  persona, because the foundation reviewer weights the quality of the strongest section
  more than the weakest.

- **Trust signals**: Any signal that the organization has a real relationship with the
  community — community advisory board, client testimonials, translated materials, staff
  who are community members — earns implicit credit that does not appear in keyword
  coverage scores but does appear in the 1.10 multiplier effect.

---

## 3. `custom` — The Neutral Baseline

### 3.1 Background and context

The `custom` persona is a configurable baseline that applies no multiplier (factor 1.0) to
the keyword-coverage score. It is the most mechanically transparent persona: the score
reflects raw keyword coverage, and the output is fully deterministic from the rubric and
draft inputs alone.

In the heuristic v0.1 scorer, `custom` is most useful when:

- The funder has not published sufficient information to confidently assign one of the preset
  personas.
- The grant writer wants to understand the raw coverage score before any interpretive
  adjustment is applied.
- The review is being used in a CI/CD pipeline where deterministic, multiplier-free scores
  are required for diff testing.

In production Claude-powered runs, `custom` is the entry point for providing a persona
description inline in the prompt. Instead of selecting a preset, the grant writer can
describe the reviewer culture — "a skeptical community development corporation reviewer
who prioritizes long-term systems change over direct service outcomes" — and Claude
constructs a scoring lens from that description.

### 3.2 When to use `custom` in practice

Use `custom` in these situations:

- **Corporate foundation reviewers**: Corporate grant programs often have different scoring
  cultures than community foundations — more ROI-oriented, more interested in brand alignment
  and employee engagement stories, sometimes more metrics-focused than community foundations
  but less rigorous than federal programs.

- **Government funders that are not federal competitive grants**: State block grant programs,
  city discretionary grants, and county contracts often have their own rubric cultures that
  don't map neatly to either the federal PO or the community foundation model.

- **Peer review panels from professional associations**: NIH study section is the model for
  the skeptical federal PO, but the American Psychological Association, the Robert Wood
  Johnson Foundation, and the W.K. Kellogg Foundation each have distinct reviewer cultures
  that are neither purely federal nor purely community-foundation-oriented.

- **Internal review before any external submission**: When the grant writer wants a
  baseline score from the rubric alone, without persona coloring, `custom` provides
  the cleanest input for revision prioritization.

### 3.3 Extending `custom` to a full persona in production

In a Claude-powered run, the user can extend `custom` by providing a persona brief in the
prompt alongside the rubric and draft. The persona brief should specify: the reviewer's
professional background, institutional affiliation, the funder's primary decision criteria,
any known discount patterns (language styles, program models, organizational types the funder
has historically not funded), and any positive signals the funder has publicly associated
with strong proposals. This brief is then used by Claude to score each criterion through
that lens rather than through the preset template.

---

## Cross-cutting notes on all personas

**Keyword coverage is a proxy, not a definition.** The heuristic v0.1 scorer uses keyword
presence as a proxy for criterion coverage. This is conservative and auditable, but it
understates the quality of drafts that use synonyms, paraphrases, or domain-specific
terminology that the rubric keywords don't capture. In production Claude-powered runs, the
model scores criteria by comprehension, not keyword presence, and the `custom` baseline
score should be treated as a floor, not a ceiling.

**Both personas penalize misalignment between sections.** A proposal that scores high on
need and low on evaluation, or high on methodology and low on sustainability, will produce
a mixed memo under either persona. The gap between criterion scores is often more
diagnostic than the overall score. A uniform 70% across all criteria is a more fundable
proposal than one with a 95% needs statement and a 30% evaluation plan.

**The two-pass comparison is the unit of analysis.** Neither memo in isolation is the
output. The delta between the federal memo and the foundation memo — which criteria widen,
which narrow, what the federal persona flags that the foundation persona does not — is
where the revision intelligence lives. Run both. Compare them. The revisions that appear
in both memos are the mandatory ones.
