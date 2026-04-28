# Boilerplate Tagging Schema

The boilerplate-management skill uses a controlled vocabulary of eight tags to
classify canonical blocks. Tags drive retrieval, staleness priority, and
funder-specific adaptation. Every block must carry at least one tag; a block may
carry multiple tags when its content genuinely spans categories.

---

## Tag Reference

### 1. `mission`

**Definition.** Content that describes the organization's core purpose, founding
story, service area, target population, and high-level program portfolio. This tag
marks text a reader could use to answer "Who is this organization and why does it
exist?"

**Example phrasing.** "Harborline Community Services is a 501(c)(3) nonprofit
founded in 2009 and headquartered in Port Crestwood, California. Our mission is to
strengthen families and individuals in greater Port Crestwood by providing
mentorship, food security, and housing navigation services that build lasting
self-sufficiency and community connection."

**When to apply.** Apply when the paragraph leads with the organization's name,
founding year, geographic anchor, mission statement, or a bird's-eye summary of
programs served population. Applies to cover letter openers, executive summary
paragraphs, and any text a program officer would read first to orient themselves to
the organization.

**When NOT to apply.** Do not apply when the paragraph is primarily about
organizational track record, financial position, or evaluation systems, even if it
also mentions the mission briefly. Those paragraphs belong to `capacity`,
`financial_health`, or `evaluation_capacity`. Do not apply to a program-specific
paragraph that describes only one program in detail; that content belongs inside a
proposal narrative, not in the boilerplate library.

---

### 2. `capacity`

**Definition.** Content that demonstrates the organization's operational ability to
execute a grant: staffing structure, credential levels, governance, indirect cost
rate, SAM.gov registration, 2 CFR 200 compliance, volunteer infrastructure, and
multi-funder grant management experience.

**Example phrasing.** "Harborline maintains active SAM.gov registration (UEI:
HCS7XK2NQ4PL), a negotiated indirect cost rate of 12%, and compliance with 2 CFR
200 for all federally funded programs. Our program staff includes 5 directors with
master's-level credentials in social work, public health, and counseling, supported
by 13 front-line staff."

**When to apply.** Apply when the paragraph is primarily answering a funder's
implicit question: "Can this organization actually deliver?" Includes staff bios used
as collective capacity statements, board committee descriptions that demonstrate
governance oversight, and multi-year grant management records. Federal funders
scrutinize capacity heavily; this tag signals blocks that belong near the
organizational capacity or project management sections of a federal application.

**When NOT to apply.** Do not apply to a financial-health paragraph (balance sheet,
audit opinion, revenue diversification) — that belongs to `financial_health`. Do not
apply to a DEI statement that happens to mention staffing demographics — that belongs
to `dei`. Capacity is about operational machinery, not demographic composition.

---

### 3. `dei`

**Definition.** Content addressing diversity, equity, and inclusion: demographic
composition of the population served, staff and board representation, equity-
centered program design, anti-racist training and hiring practices, trauma-informed
approaches, and community co-creation.

**Example phrasing.** "Sixty-five percent of the youth enrolled in our mentoring
program identify as youth of color; our food pantry serves a majority-Latino client
base; and more than 70% of households in our housing navigation program earn below
50% of the area median income. Our board, leadership team, and front-line staff
include people with lived experience of food insecurity, housing instability, and
involvement in child welfare systems."

**When to apply.** Apply when the paragraph's primary purpose is to establish the
organization's equity values, the demographic characteristics of the people served,
or the systems the org uses to center equity in program design. Most private
foundations — especially those with equity-focused priorities — now expect a DEI
statement in every proposal. Tag this content so it can be retrieved and adapted for
those funders.

**When NOT to apply.** Do not apply to a paragraph that merely mentions that the
organization serves a low-income population as context. DEI blocks should make
explicit claims about representation, structural analysis, or intentional equity
practices. A one-sentence descriptor ("we serve low-income families") belongs in
`mission`, not `dei`.

---

### 4. `financial_health`

**Definition.** Content that establishes the organization's fiscal soundness: revenue
growth, funding mix and diversification, operating reserves, current ratio, audit
opinions, outstanding debt, and multi-year financial trajectory.

**Example phrasing.** "Our FY2024 operating budget of $2.1 million reflects a 17%
revenue growth over three years. Our funding mix is intentionally diversified:
approximately 38% from federal and state government contracts, 34% from private
foundation grants, 18% from individual donors, and 10% from earned revenue and
in-kind contributions. We maintain a 90-day operating reserve, and our FY2023 audit
confirmed a current ratio of 2.4 with no outstanding debt."

**When to apply.** Apply when the paragraph makes claims about the organization's
revenue trajectory, its ability to sustain itself beyond the grant period, or its
audit health. Funders — especially federal agencies and larger foundations — use
financial health statements to assess organizational risk. Apply also to paragraphs
that discuss the org's 501(c)(3) status in the context of financial compliance (e.g.,
"we have held 501(c)(3) status for 14 years and received unmodified audit opinions
for seven consecutive years").

**When NOT to apply.** Do not apply to a budget justification paragraph (that belongs
in the proposal narrative, not the boilerplate library). Do not apply to a paragraph
about indirect cost rates unless the paragraph's primary framing is financial health;
if it's primarily about operational capacity, use `capacity`.

---

### 5. `past_performance`

**Definition.** Content documenting concrete outcomes achieved in prior grant periods:
participant numbers against targets, compliance record, on-time reporting, and
benchmark comparisons. This tag marks text that answers: "What have you actually
delivered?"

**Example phrasing.** "In FY2024, Harborline submitted eight grant reports on time
to six funders with no compliance findings. Our FY2024 mentoring program served 134
youth — exceeding its 120-participant target by 12% — and our food access program
served 437 households per month against a 400-household goal. Our housing navigation
program achieved an 82% housing stability rate at 6 months, exceeding the HUD
benchmark of 75%."

**When to apply.** Apply when the paragraph leads with specific, time-bounded outcome
claims ("in FY2024," "last program year") and compares them to targets or benchmarks.
This is the highest-value tag for federal funders evaluating past performance as a
competitive criterion. It is also the most staleness-sensitive: these blocks become
outdated the moment a new program year closes.

**When NOT to apply.** Do not apply to a paragraph about the organization's
evaluation system design (that belongs to `evaluation_capacity`). Past performance
is about results achieved, not about how results are measured. Do not apply to
forward-looking projections.

---

### 6. `letter_intro`

**Definition.** Content designed to open a cover letter or proposal letter of
inquiry: formal salutation and opener, who the org is (one sentence), what is being
requested (amount and project), and how the request aligns with the funder's stated
priorities.

**Example phrasing.** "On behalf of Harborline Community Services, I am pleased to
submit this proposal in response to [FUNDER NAME]'s [PROGRAM NAME] funding
opportunity. Harborline is a Port Crestwood-based 501(c)(3) nonprofit with 15 years
of experience delivering mentorship, food security, and housing navigation services
to low-income families and youth."

**When to apply.** Apply only to templated letter openers that are designed for
rapid customization (with placeholder tokens for funder name, amount, and project
description). Do not tag full cover letters as `letter_intro`; the tag belongs to
the opening paragraph only.

**When NOT to apply.** Do not apply to a narrative section that opens a proposal
body (needs statement opener, program description opener). Those are proposal-drafting
skill artifacts, not boilerplate library entries. Letter-intro blocks almost always
contain placeholder tokens like [FUNDER NAME] or [AMOUNT]; absence of placeholders
is a signal you may be tagging the wrong type of content.

---

### 7. `logic_model`

**Definition.** Content that describes the organization's inputs, activities, outputs,
or theory-of-change framing in a way designed to appear in a proposal's logic model
narrative section. Typically bridges organizational capacity to program outcomes,
names evidence-based frameworks, and asserts causal logic.

**Example phrasing.** "Harborline brings to this work a set of organizational inputs
that underpin program fidelity and outcomes quality: 22 trained staff, a 7-member
board with expertise in public health, finance, law, and community development, three
program sites, and a volunteer corps contributing over 4,200 hours annually. Our logic
model is grounded in evidence-based frameworks (MENTOR's Elements of Effective
Practice, USDA food security measurement, and HUD rapid re-housing guidelines) and
is reviewed annually with program staff against outcome data."

**When to apply.** Apply when the paragraph's primary function is to narrate the
organization's contribution to a logic model — specifically the inputs-to-activities
segment. This tag is used more narrowly than `capacity`: a capacity statement answers
"can you do this?"; a logic-model block answers "here is the causal structure of how
our inputs produce outcomes."

**When NOT to apply.** Do not apply to a paragraph that only lists outcomes without
explaining the causal pathway. Do not apply to a table-format logic model (those are
proposal examples, not boilerplate blocks). Logic model blocks should always name at
least one evidence-based framework or causal assumption.

---

### 8. `evaluation_capacity`

**Definition.** Content describing the organization's measurement systems, data
infrastructure, indicator tracking, data-sharing agreements, and the standards (AEA,
CASEL, USDA, HUD) against which it evaluates program outcomes. This tag marks text
that answers: "How do you know your program works?"

**Example phrasing.** "Harborline uses a mixed-methods evaluation approach informed
by the American Evaluation Association's Program Evaluation Standards. Each program
maintains a theory of change with defined outcome indicators tracked in our program
database. Housing outcomes are tracked at 30-, 90-, and 180-day intervals. Harborline
does not use beneficiary-identified data in external reporting; all outcomes data is
de-identified in aggregate before use in grants or publications."

**When to apply.** Apply when the paragraph establishes evaluation rigor: named
standards bodies (AEA, CASEL, USDA), specific instruments (pre/post surveys, 6-item
food security module), data review cadence (quarterly board review), and data
protection commitments (de-identification before reporting). Evaluation-capacity
blocks are high-value for foundation funders who want to see M&E competence, and for
federal funders who require an evaluation plan.

**When NOT to apply.** Do not apply to a paragraph that merely reports outcomes
achieved (that belongs to `past_performance`). Evaluation capacity is about systems
and instruments; past performance is about results. Do not apply to a pure data
governance or PII policy statement unless the paragraph also describes the
organization's active measurement practices.

---

## Multi-Tagging Rules

A block may carry multiple tags when the content genuinely serves more than one
retrieval purpose. Common multi-tag combinations:

- `capacity` + `past_performance`: A block that describes both grant management
  infrastructure and concrete prior results.
- `mission` + `dei`: An organizational overview that prominently centers equity as
  a core mission driver.
- `financial_health` + `capacity`: A block that combines audit history with SAM.gov
  registration and indirect cost compliance.

Avoid tagging a block with more than three tags. Over-tagging reduces retrieval
precision because the block will compete with more narrowly scoped blocks for the
same query. If a block genuinely warrants four or more tags, consider whether it
should be split into two focused blocks.

---

## Staleness Sensitivity by Tag

| Tag | Staleness Risk | Notes |
|---|---|---|
| `past_performance` | Very high | Numbers change every fiscal year. Set aggressive staleness threshold. |
| `financial_health` | High | Audit opinions and budget figures change annually. |
| `capacity` | Medium | Staff counts and credentials shift; verify after major hiring changes. |
| `dei` | Medium | Update after major strategic plan revisions. |
| `mission` | Low-medium | Mission changes infrequently but must align with current strategic plan. |
| `evaluation_capacity` | Low | Systems are stable; update when instruments or data agreements change. |
| `logic_model` | Low | Update when program model changes substantively. |
| `letter_intro` | Low | Template language; update when org name, address, or founding year is cited. |

The `staleness_scanner.py` does not differentiate threshold by tag in v0.1; apply
the 6-month default uniformly and use this table to prioritize manual review of
flagged blocks.
