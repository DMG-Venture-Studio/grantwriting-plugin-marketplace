# Deficit Framing Avoidance

*Reference for the `proposal-drafting` skill. Loaded on demand when Claude detects or anticipates community-description language. The substitution table below is parsed by `scripts/self_score.py` — do not change column headers or pipe structure without updating the parser.*

---

## What Deficit Framing Is

Deficit framing describes communities, populations, or individuals primarily through what they
lack — income, safety, educational attainment, stable housing, employment — rather than through
the structural conditions that produce those gaps or the strengths, assets, and agency that
community members bring. Grant narrative that relies on deficit framing does two kinds of harm:

**Ethical harm:** It reproduces a pathologizing picture of the people the organization serves.
When a proposal describes a neighborhood as "plagued by poverty" or a family as "broken," it
assigns fault to individuals rather than to the policies, disinvestment patterns, and historical
decisions that shaped their circumstances. Community members who read these proposals —
and some do — experience them as dehumanizing and as evidence that the organization sees
them as objects of charity rather than as partners.

**Strategic harm:** Increasingly, sophisticated foundation program officers and federal
reviewers are trained to detect deficit framing and treat it as a signal that the organization
has not done the relational, asset-mapping work needed for effective community-centered
programming. A proposal that leads with deficits often loses points on the "community
engagement" and "equity-centered approach" rubric criteria that now appear in most competitive
grant processes.

---

## The Savior Narrative Problem

Deficit framing is the logical precursor to the savior narrative: if the community is framed
as broken and passive, the organization is implicitly framed as the rescuer. This dynamic:

- Abstracts agency away from the people most affected by the conditions being addressed.
- Positions the nonprofit as the central actor rather than the community as the central
  protagonist.
- Misrepresents the actual relational and co-design work that distinguishes effective
  community-based programs from top-down service delivery.

**The corrective:** Center community voice, community-identified priorities, and the specific
structural conditions (policy, funding history, infrastructure disinvestment) that produce the
gaps your program addresses. The organization is a partner and capacity-builder, not a savior.

---

## When Deficit Language Is Unavoidable

There are legitimate contexts in which deficit-framing terms appear in grant applications and
should not be automatically replaced:

**Regulatory definitions.** Federal programs use specific defined terms that grantees must
mirror to establish eligibility. Examples:
- HUD Continuum of Care regulations use "at-risk of homelessness" as a defined eligibility
  category (24 CFR 578.3). Using an alternative phrase could disqualify an application.
- SAMHSA block grant reporting uses "serious mental illness" as a defined category.
- USDA's Child and Adult Care Food Program uses "at-risk afterschool care" as a program-type
  designator.

**Funder vocabulary adoption.** Some funders use deficit terms in their own RFP language.
When a funder asks applicants to "describe services to low-income families," the application
should use the funder's language in the section header or eligibility summary — and then
immediately shift to asset-based language in the program narrative itself.

**Rule of practice:** When a regulatory or funder-required term appears, flag it in the draft
with a note (e.g., `[REGULATORY TERM: HUD CFR 578.3]`) and add context in the surrounding
sentences that reframes the person, not the definition. Do not simply suppress the term;
contextualize it.

---

## Substitution Table

The following table is parsed by `scripts/self_score.py`. Column headers must be exactly
"Avoid" and "Use instead". Lines must use pipe-delimited Markdown table format.

| Avoid | Use instead |
|---|---|
| at-risk youth | youth navigating structural barriers |
| underserved community | systematically underfunded community |
| low-income family | family experiencing financial precarity |
| disadvantaged | facing structural disadvantage |
| broken family | family of a specific composition |
| the achievement gap | the opportunity gap created by specific causes |
| dropouts | students whose schools did not retain them |
| vulnerable population | population currently denied resources |
| at-risk | navigating elevated structural risk |
| the poor | people experiencing poverty |
| homeless individuals | individuals experiencing homelessness |
| the disabled | people with disabilities |
| minority community | community of color or specific demographic |
| underprivileged | denied structural privilege |
| troubled youth | youth navigating adversity |
| needy families | families with unmet resource needs |
| the underserved | those systematically excluded from adequate services |
| poverty-stricken | living under conditions of economic scarcity |
| high-crime neighborhood | neighborhood subject to over-policing |
| failing schools | schools denied adequate public investment |

---

## Structural Reframing Techniques

Beyond single-word substitutions, several structural techniques reduce deficit orientation
across a full proposal section.

**Name the system, not the person.** Instead of "youth who lack stable housing," write
"youth whose families have been displaced by rising rents and insufficient affordable-housing
stock." The gap is in the housing market, not in the family.

**Lead with aspiration and capacity.** "Port Crestwood residents have organized five
tenant associations, a community land trust, and a youth-led civic engagement coalition —
and they are doing this while navigating a housing market that has lost 40 percent of its
affordable units since 2015." The organization's intervention amplifies existing community
power; it does not create agency from scratch.

**Use data to name the disparity, not to pathologize.** "38 percent of families in ZIP 94521
earn below 200 percent of the federal poverty level" is a structural fact; "families are
mired in poverty" is a characterization. Present the data; let reviewers draw inferences.

**Acknowledge intersectionality without essentialism.** "65 percent of youth enrolled in
the mentoring program identify as young people of color" is a demographic fact relevant to
equity analysis. "youth of color face worse outcomes" assigns causation to race rather than
to the racialized distribution of resources and opportunities.

---

## Application to Different Section Types

**Needs Statement.** This is where deficit framing is most likely to appear. The structural
reframing imperative is strongest here. Lead with community assets, name structural barriers,
cite evidence without pathologizing.

**Program Description.** Use person-first, agency-affirming language when describing
participants: "participants identify their own goals" rather than "participants are assessed
for deficits." Describe what participants gain and build, not what they currently lack.

**Evaluation Plan.** Frame outcome indicators as gains and achievements: "increase in
social-emotional competency scores" rather than "reduction in social-emotional deficits."
Where the funder's rubric requires measuring problem reduction (e.g., "decrease in
substance use"), use the funder's language while contextualizing the measurement in a
strengths framework.

**DEI Statement.** The DEI section is especially vulnerable to performative deficit
language — acknowledging that communities face disparities without naming what the
organization is actually doing differently. Anchor every claim to a concrete practice,
not a value statement.

**Sustainability.** Asset-map the community partnerships, earned revenue streams, and
organizational infrastructure as evidence of sustainability — not as proof that the
organization "overcomes" a challenged environment.

---

## Why AI Systems Reproduce Deficit Framing

Understanding why LLMs default to deficit framing helps calibrate the review process.
Large language models trained on general internet text learn associations between
low-income communities and vocabulary derived from news coverage, government reports,
academic literature, and advocacy documents — all of which, for decades, have used
deficit-oriented framing as their primary descriptive register.

When a model is asked to write about a community "facing poverty," it draws on the
statistical association between that phrase and the broader vocabulary of deficits:
"plagued by," "struggling with," "at-risk," "disadvantaged," "vulnerable." These
associations are not neutral; they encode a specific ideological relationship between
the author (expert, outsider, funder, institution) and the subject (passive, deficient,
in need of rescue).

The practical consequence: without explicit anti-deficit-framing instructions in the
prompt and without a post-draft review against the substitution table, AI-generated grant
narrative will reliably reproduce this framing. The `scripts/self_score.py` detection
pass is a necessary correction, not an optional quality improvement.

**The deeper problem:** Deficit framing is not simply a word-choice issue. It is an
architectural assumption about who has agency in the story being told. A proposal that
swaps "at-risk youth" for "youth navigating structural barriers" but still positions
the nonprofit organization as the primary agent solving a passive community's problems
has made a cosmetic improvement, not a structural one. The review process must check
both the vocabulary and the narrative architecture.

---

## Common AI Failure Patterns to Watch For

**The statistics-as-pathology pattern.** AI drafts frequently open needs statements
with a cascade of statistics that describe the community entirely through deficits —
unemployment rates, poverty rates, graduation rates — without any structural
contextualization. The correction: name the structural conditions that produce those
statistics before citing the statistics themselves.

**The passive beneficiary pattern.** AI drafts commonly place community members in
the passive voice — "families are served," "youth are matched," "participants receive."
This is grammatically and ideologically connected to deficit framing. Active-voice
alternatives ("families engage," "youth build relationships with mentors," "participants
develop skills") restore grammatical and narrative agency.

**The "despite" construction.** Phrases like "despite facing significant challenges"
and "even though many come from difficult backgrounds" are common AI constructions
that foreground deficit before acknowledging strength. Rewrite: lead with the strength
or capacity, then name the structural context, without framing the person as having
overcome their community rather than been shaped by structural conditions.

**The rescue arc.** AI drafts frequently construct a narrative arc in which the
organization appears as a turning point in otherwise declining trajectories. The
corrective: describe the program as amplifying existing community momentum and
strengthening existing protective factors, not as interrupting an otherwise inevitable
decline.

---

## Parsing Contract for `scripts/self_score.py`

The script reads this file and identifies the substitution table by locating the first
Markdown table whose header row contains both "Avoid" (first column) and "Use instead"
(second column, case-insensitive). It then reads all data rows (non-separator rows where
both cells are non-empty) as (avoid_phrase, replacement_phrase) pairs.

Requirements for machine parseability:
- The table must use standard Markdown pipe syntax.
- Column headers must appear exactly as: `Avoid` and `Use instead` (case-insensitive match).
- Separator rows (containing only `-`, `:`, and `|`) are skipped.
- Each data row must have at least two non-empty pipe-delimited cells.
- The table ends at the first blank line or non-pipe line after it begins.

If this file is edited and the table format changes, update `_load_avoidance_table()` in
`scripts/self_score.py` accordingly.
