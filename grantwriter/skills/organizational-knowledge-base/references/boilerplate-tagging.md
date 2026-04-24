# Boilerplate Tag Taxonomy

BoilerplateBlock entities use a controlled tag vocabulary. Each block must carry
at least one tag from the list below. Tags drive retrieval: `okb_retrieve.py
--type BoilerplateBlock --tag mission` returns all blocks tagged `mission`.

Assign the most specific tag(s) that apply. A block may carry multiple tags
when it genuinely serves more than one purpose (e.g., a paragraph that covers
both organizational capacity and past performance). Avoid tagging blocks with
every tag — over-tagging defeats retrieval precision.

---

## Tag: `mission`

**Definition**: Describes the organization's legal identity, founding date, mission
statement, and high-level program summary. Appropriate for "who are you?" questions
in grant applications and cover letters.

**When to apply**: The block's primary content is the organization name, mission
statement, year founded, budget size, geography served, and/or a brief one-sentence
description of each core program area.

**When NOT to apply**: Do not tag `mission` to a block that only discusses a specific
program (use no tag or a program-specific label). Do not tag `mission` to a block
whose primary purpose is outcomes data or financial health.

**Example blocks**:

1. "Harborline Community Services is a 501(c)(3) nonprofit founded in 2009 serving
Port Crestwood, California. Our mission is to strengthen families and individuals
through mentorship, food security, and housing navigation services. In FY2024,
Harborline served more than 900 community members across three core programs with
a staff of 22 and a $2.1 million operating budget."

2. "Founded in 2014, Riverbend Youth Alliance is a community-based organization
dedicated to expanding economic opportunity for young adults ages 16–24 in the
greater Riverbend metro area. We achieve this through workforce training, financial
coaching, and peer mentorship, reaching 350 participants annually."

3. "Eastside Wellness Collective is a 501(c)(3) public charity headquartered in
Springfield, with a mission to advance health equity through community-led primary
care access, behavioral health integration, and food as medicine programming for
uninsured and underinsured residents."

---

## Tag: `capacity`

**Definition**: Describes the organization's operational and administrative
infrastructure — staffing levels, credentials, governance, financial management
systems, audit history, SAM.gov/federal compliance posture, and track record of
managing grants.

**When to apply**: The block's primary content demonstrates organizational
readiness to receive and manage grant funds, including staffing, board governance,
financial controls, and compliance infrastructure.

**When NOT to apply**: Do not tag `capacity` to blocks that describe program
content or outcomes. Do not tag `capacity` to mission-only blocks. If the block
covers both capacity and financial health (they often overlap), use both tags.

**Example blocks**:

1. "ClearPath Services employs 31 full-time staff across four program departments,
including five directors with MSW, MPH, or MBA credentials. Our board Finance and
Audit Committee oversees quarterly budget reviews and an annual independent audit;
our FY2023 audit received an unmodified opinion with no material weaknesses. We
hold an active SAM.gov registration and a negotiated indirect cost rate of 14%."

2. "Valley Bridge Nonprofit has managed federal and state grants ranging from
$75,000 to $500,000 for eight consecutive years, consistently meeting all reporting
deadlines and compliance requirements under 2 CFR 200. Our grants management system
tracks each restricted award in a separate account with monthly budget-to-actual
reports reviewed by the Executive Director and CFO."

3. "Our leadership team brings 85 combined years of direct service, program
management, and nonprofit administration experience. Three of our five program
directors are bilingual and hold licenses or certifications in their respective
fields. Volunteer management is supported by a dedicated coordinator overseeing
60+ active volunteers."

---

## Tag: `dei`

**Definition**: States the organization's commitment to diversity, equity,
inclusion, and belonging — including staff and board demographic composition,
equity-centered program design practices, anti-racist frameworks, and the
relationship between DEI and the communities served.

**When to apply**: The block's primary content is an explicit DEI or DEIB
statement, community representation data, equity-centered practice description,
or anti-racist organizational commitment.

**When NOT to apply**: Do not tag `dei` to a block that mentions demographics
in passing as part of a program description (that belongs in the program-specific
content, not a boilerplate block). Do not tag `dei` to financial health or
capacity blocks unless they explicitly discuss equitable pay or DEI infrastructure.

**Example blocks**:

1. "Northside Family Hub is committed to building an organization that reflects
the communities we serve. Sixty percent of our staff and 43% of our board
identify as people of color; 55% of our staff are bilingual. We center equity
in hiring, program design, and evaluation, and we invest in staff training in
trauma-informed, anti-racist, and culturally affirming practices."

2. "Greenview Community Center acknowledges that the health disparities and
economic inequities our programs address are rooted in structural racism,
historical disinvestment, and policy failures. Our program model is co-designed
with community members through a resident advisory council that includes
individuals with lived experience of housing instability and food insecurity."

3. "At Lakeshore Youth Network, DEI is not a program add-on — it is embedded
in every staffing decision, curriculum review, and funder relationship. We
conduct an annual equity audit of our hiring and promotion practices and share
the results with our board and community partners."

---

## Tag: `financial_health`

**Definition**: Describes the organization's financial stability, sustainability
indicators, funding mix, reserves, audit outcomes, and budget trends.

**When to apply**: The block's primary content is financial data — revenue
growth, diversification of funding sources, operating reserve levels, audit
opinion, current ratio, or debt position.

**When NOT to apply**: Do not tag `financial_health` to general capacity blocks
(which cover staffing and governance, not financial data). Do not tag `financial_health`
to program budget descriptions embedded in program narratives.

**Example blocks**:

1. "Sunrise Community Partners maintains a 90-day operating reserve and has
received unmodified audit opinions for six consecutive years. Our FY2024 revenue
of $1.8 million represents 22% growth over three years, drawn from a diversified
portfolio: 35% government contracts, 40% foundation grants, 15% individual donors,
and 10% earned revenue."

2. "Our FY2023 audit, conducted by Johnson & Wells LLP, confirmed a current ratio
of 2.8 with no outstanding long-term debt and no material weaknesses or significant
deficiencies in internal controls. The audit report is available upon request."

---

## Tag: `past_performance`

**Definition**: Documents the organization's track record of program delivery,
grant compliance, and outcomes attainment in prior funded periods.

**When to apply**: The block's primary content is evidence of past results —
grant compliance outcomes, program participant numbers vs. targets, specific
outcome percentages from prior years, or on-time reporting records.

**When NOT to apply**: Do not tag `past_performance` to forward-looking program
descriptions or projections. Do not use for organizational history that does not
include concrete performance data.

**Example blocks**:

1. "In FY2024, Harborline Community Services served 134 youth in the mentoring
program (exceeding our 120-participant target by 12%), distributed food to
437 households per month (exceeding our 400-household goal), and successfully
diverted 86% of referred households from eviction — above our 80% target and
the HUD benchmark of 75%."

2. "Over the past three grant cycles, Eastbay Skills Center has submitted every
required progress report on time, met or exceeded all participant enrollment
targets in seven of nine metrics tracked, and received no corrective action
requests from funders. Our most recent CDBG compliance review was completed
without findings."

---

## Tag: `letter_intro`

**Definition**: A cover letter opening paragraph suitable for direct use or
light adaptation at the start of a grant application cover letter. Typically
introduces the organization, the funding opportunity being sought, and the
proposed project in 2–4 sentences.

**When to apply**: The block is explicitly designed as a cover letter opening —
typically containing bracketed placeholders for funder name, program name, and
requested amount that are filled in at submission.

**When NOT to apply**: Do not tag `letter_intro` to full mission statements,
capacity paragraphs, or program descriptions that were not written as letter
introductions.

**Example blocks**:

1. "On behalf of [ORGANIZATION], I am pleased to submit this proposal in response
to [FUNDER]'s [PROGRAM] funding opportunity. We request $[AMOUNT] to [BRIEF
PROJECT DESCRIPTION], directly advancing [FUNDER]'s priorities around [PRIORITY].
We are confident this investment will [SHORT IMPACT STATEMENT]."

2. "Thank you for the opportunity to apply to [FUNDER]'s [PROGRAM] initiative.
[ORGANIZATION] is a [YEAR]-founded nonprofit serving [GEOGRAPHY] with [PROGRAMS].
This proposal requests $[AMOUNT] to expand [PROGRAM], reaching [N] additional
[POPULATION] in [TIMEFRAME]."

---

## Tag: `logic_model`

**Definition**: Describes the inputs, activities, outputs, outcomes, and
assumptions that constitute the organization's program logic — suitable for
use in the "logic model narrative" or "theory of change" sections of a proposal.

**When to apply**: The block explicitly describes the causal chain from inputs
to outcomes, names assumptions, or summarizes the logic model in prose form.

**When NOT to apply**: Do not tag `logic_model` to general capacity descriptions
that mention staffing as "inputs" without articulating the full causal chain.
Do not use for outcome data blocks (that is `past_performance` or the OutcomesData
entity, not a boilerplate block).

**Example blocks**:

1. "Harborline's logic model holds that when young people have consistent adult
mentors and families have reliable food access and safe housing, they can invest
energy in education and civic participation. Each of Harborline's three programs
addresses a different barrier to this investment — social isolation, food
insecurity, and housing instability — with an evidence-informed intervention and
measurable 12-month outcomes."

2. "Our inputs — credentialed staff, trained volunteers, community partnerships,
and multi-year grant funding — enable the core activities described in this
proposal. Those activities produce measurable outputs (participants served,
services delivered, referrals completed) that, in turn, drive our intermediate
outcomes (skill attainment, employment placement, food security) and our
long-term outcomes (economic mobility, family stability, community health)."

---

## Tag: `evaluation_capacity`

**Definition**: Describes the organization's data collection systems, evaluation
methods, outcome measurement instruments, and data use practices.

**When to apply**: The block's primary content is how the organization collects,
analyzes, and uses outcome data — including specific instruments, data systems,
verification protocols, and learning culture.

**When NOT to apply**: Do not tag `evaluation_capacity` to blocks that report
past outcomes without describing the collection system. Do not use for general
capacity blocks that mention evaluation only in passing.

**Example blocks**:

1. "Harborline uses a mixed-methods evaluation approach: pre/post surveys aligned
with the CASEL social-emotional learning framework for youth programs, the USDA
6-item food security module for food access, and 30-90-180-day housing stability
check-ins for housing navigation clients. All outcome data is reviewed quarterly
by program directors and presented to the board annually. No beneficiary-identified
data is used in external reports."

2. "Our program database tracks enrollment, service delivery, and outcomes at the
individual level, with aggregate reports generated quarterly. We have a formal
data-sharing agreement with the school district for academic outcome data,
reviewed annually by our IRB-equivalent community data governance committee."

3. "OutcomePoint Analytics conducts an annual independent evaluation of our
flagship workforce training program using a quasi-experimental comparison group
methodology. Results are reported to funders within 60 days of fiscal year close."

---

## Multi-Tag Guidance

Apply multiple tags only when the block genuinely serves both purposes and would
be retrieved under either tag. Common valid combinations:

- `capacity` + `financial_health` — block discusses both staffing/governance and financial stability.
- `past_performance` + `capacity` — block describes both track record and current operational infrastructure.
- `logic_model` + `evaluation_capacity` — block describes both the theory of change and the measurement framework.

Do not combine `mission` with any other tag. Mission blocks should be purpose-built
for the organization overview section and retrieved standalone.

Do not combine `letter_intro` with any other tag. Letter intro blocks are
structural and should not be used as narrative content.
