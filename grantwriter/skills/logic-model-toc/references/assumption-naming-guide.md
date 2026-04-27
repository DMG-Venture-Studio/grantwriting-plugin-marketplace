# Assumption Naming Guide

## Why Named Assumptions Matter

Grant reviewers look for named assumptions. This is not a stylistic preference — it is a signal of program theory rigor. A logic model that presents column transitions as inevitable ("if we deliver services, participants will change") reveals to experienced reviewers that the program team has not stress-tested their theory. Named assumptions are the program's acknowledgment that every causal claim rests on conditions that may or may not hold, and that the program has thought carefully about which conditions are well-established and which are speculative.

The practical stakes are high. Federal program officers at HRSA, SAMHSA, NIH, and NSF are trained to look for the reasoning behind outcome claims. Foundation evaluators at Ford, MacArthur, and Robert Wood Johnson explicitly ask grantees to identify their key assumptions as part of the grant agreement. In competitive grant processes, proposals that name and rate their assumptions score higher on "logic and rationale" criteria than proposals that do not, because they demonstrate program maturity.

There is a second, equally important practical reason: unnamed assumptions are unmonitored assumptions. Programs that do not name their assumptions cannot know when an assumption has failed — which means they cannot detect the early warning signs that their program theory is not working before outcome data shows the damage. A program that names "affordable units available for rapid re-housing placement" as an unverified assumption will monitor rental market vacancy rates. A program that does not name this assumption will be surprised when placement rates drop in a tight rental market.

Sopact's framing is apt: "AI-native tools have collapsed the cost of framework extraction from months to seconds; the bottleneck has moved from building the framework to collecting the right data." Named assumptions define exactly what data the program needs to collect.

---

## Pattern: Every Causal Arrow Gets a Named Assumption

The naming discipline is simple: every column transition in the logic model is a causal arrow, and every causal arrow gets a named assumption. Concretely:

- Every **activity-to-output** transition: what must be true for this activity to reliably produce this output?
- Every **output-to-outcome** transition: what must be true for this output to produce this outcome?
- Every **outcome-to-outcome** transition (short to medium to long): what must be true for this earlier outcome to reliably precede this later outcome?
- Every **outcome-to-impact** transition: what must be true for these outcomes, at scale, to contribute to this impact?

Each named assumption gets three components:
1. **id** — A kebab-case identifier that makes the assumption referenceable across documents: `landlords-prefer-mediation`, `skills-transfer-to-daily-life`, `income-stabilizes-post-placement`.
2. **text** — A full declarative sentence stating what must be true: "Landlords will prefer mediated agreements over the cost and delay of formal eviction proceedings."
3. **strength rating** — One of three values from the schema enum: `well-supported`, `plausible`, or `unverified`.

An optional fourth component:
4. **evidence_ref** — A citation or OKB reference supporting the assumption. Null if unverified.

---

## Strength Rating: How to Decide

### well-supported

An assumption is `well-supported` when the program can point to multiple peer-reviewed studies, a well-established evidence base, or strong and consistent program-level data across multiple implementation years.

Criteria:
- Multiple replicated studies (meta-analyses preferred) with consistent findings.
- OR: strong, multi-year program data from the implementing organization that aligns with the broader evidence base.
- The finding holds across population types similar to the program's target population.

Examples of well-supported assumptions:
- "Consistent weekly contact of at least 1 hour per week over 12 months produces the relationship depth necessary for social-emotional influence." (DuBois et al. (2002) meta-analysis; Karcher (2005) — both identify match length and contact frequency as strongest predictors of mentoring outcomes.)
- "Landlords will prefer mediated agreements over formal eviction proceedings." (National Apartment Association cost-of-eviction data consistently shows eviction costs exceeding mediated resolution costs by 3:1 or more.)
- "Case managers who remain employed throughout the program year provide more consistent client outcomes than programs with high staff turnover." (Consistent finding across social work workforce research literature.)

### plausible

An assumption is `plausible` when it is supported by practitioner consensus, a single study, or indirect evidence — the assumption is reasonable and the field believes it, but it has not been definitively established through replicated research.

Criteria:
- One or two studies support the claim but they have not been replicated at scale or in the specific population.
- OR: strong practitioner consensus from a credible professional body (e.g., MENTOR National, NAEH, SAMHSA's evidence-based practices registry).
- OR: logical consistency with the broader evidence base, but no direct citation available.

Examples of plausible assumptions:
- "The peer group context of group workshops reinforces individual skill acquisition from mentoring." (CASEL research on peer learning supports this, but the specific interaction effect between one-on-one mentoring and group programming is not well-established.)
- "Households who receive emergency rental assistance will use funds to resolve the housing threat rather than other needs." (Consistent with practitioner experience; limited direct research on cash disbursement use in eviction prevention contexts.)
- "A caseload of 40–50 active households per case manager is manageable without service quality degradation." (Consistent with NAEH caseload guidance; specific threshold varies by program model and client complexity.)

When writing a plausible assumption, cite the evidence that makes it plausible (one source is better than none), and note the gap: what would make it well-supported?

### unverified

An assumption is `unverified` when it is logically necessary for the program theory but lacks empirical grounding — it may be reasonable or optimistic, but no evidence base supports it for this population and context.

Criteria:
- The assumption is logical but neither the implementing organization nor the broader field has tested it.
- OR: the assumption is context-specific and the implementing organization has no data on it.
- OR: the assumption depends on external conditions (policy, market, third parties) that cannot be empirically verified in advance.

Examples of unverified assumptions:
- "Federal and state housing assistance programs will remain funded throughout the program period." (Policy risk — no empirical basis for predicting political or budget decisions.)
- "Affordable units will be available for rapid re-housing placement in Port Crestwood." (Rental market conditions are inherently unpredictable; local vacancy rates fluctuate.)
- "The adapted CASEL instrument captures genuine behavioral competencies rather than favorable self-report bias." (The instrument has not been independently validated for the specific population and age range.)

**HITL requirement for unverified assumptions:** Every assumption with strength `unverified` requires explicit user acceptance before the logic model is used in downstream proposal drafting or outcome framework design. This is enforced by the `assumption_extractor.py --strict` flag and the HITL gate defined in SKILL.md.

When writing an unverified assumption:
- Be honest: do not rate an assumption `plausible` to avoid the HITL gate if the evidence is not there.
- Identify what the program would need to do to test or strengthen the assumption.
- Note it in the external factors list if it depends on conditions outside program control.

---

## Examples of Strong vs. Weak Assumption Phrasing

### Weak Phrasing (Avoid)

- "The program will be effective." — Not an assumption, not testable, circular.
- "Youth will benefit from mentoring." — Overclaims; does not name the mechanism.
- "Participants will apply what they learn." — Vague; does not specify what is learned, how it is applied, or under what conditions.
- "The community will be better off." — Impact claim, not an assumption.

### Strong Phrasing (Use)

- "Youth who complete at least 8 of 12 monthly workshops acquire financial literacy knowledge at a sufficient level to make informed post-secondary financial aid decisions." — Specific, testable, names the mechanism (knowledge acquisition) and the application (financial aid decisions).
- "Landlords who have completed mediation training through the program will maintain cooperative relationships with case managers when contacted about future clients." — Specific to the program's model, names the enabling condition (training), testable through landlord relationship surveys.
- "Households placed in rapid re-housing will stabilize income within 6 months sufficiently to sustain rent obligations without emergency assistance." — Specific outcome (income stabilization), timeline (6 months), measurable threshold (sustain rent without assistance).

The test for strong assumption phrasing: can you write a measurement question directly from the assumption text? If yes, the phrasing is sufficiently specific.

---

## The Q&A: How Do You Know an Assumption Is Well-Supported vs. Plausible?

**Q: Our program staff believes strongly in a particular assumption. Does that make it well-supported?**

A: No. Staff belief, however strongly held, is practitioner consensus, which is at best plausible. Well-supported requires external evidence — peer-reviewed research or multi-year program data from the organization's own measurement system. The distinction matters because grant reviewers will ask "how do you know?" and "our team believes" is not a sufficient answer.

**Q: We have one study supporting our assumption. Well-supported or plausible?**

A: Plausible, unless the study is a well-designed meta-analysis covering a population similar to yours. A single RCT or quasi-experimental study is strong evidence but not definitive — file it under plausible and cite it. If the study is from a population significantly different from yours (different age range, geography, income level, cultural context), note the limitation in the evidence_ref field.

**Q: An assumption depends on a third party (landlords, school district, government agency) behaving as expected. How do we rate it?**

A: Rate it based on available evidence about that third party's actual behavior. If the program has 3 years of data showing that partner landlords cooperate with case managers 91% of the time, that assumption can be rated well-supported. If the assumption depends on a new partnership with an untested funder or agency, rate it unverified or plausible depending on what parallel evidence exists.

**Q: What if an assumption is well-supported in research but we have no program-level data?**

A: Rate it by the research evidence. If DuBois et al. (2002) demonstrates in a meta-analysis that match length strongly predicts mentoring outcomes, that is well-supported evidence even if the implementing organization has not yet measured match-length outcomes internally. Note the evidence reference and plan to collect program-level data to confirm or disconfirm.

**Q: How many unverified assumptions can a logic model have before it becomes a liability?**

A: There is no fixed rule, but more than three or four unverified assumptions in a single program model suggests the theory has not been adequately stress-tested. When a logic model has many unverified assumptions, prioritize them: which unverified assumptions, if wrong, would most damage the program's ability to achieve its outcomes? Focus the program's learning agenda on testing those first.

---

## Using the assumption_extractor.py Script

The `scripts/assumption_extractor.py` script automates assumption auditing. It:

1. Loads a logic model YAML or JSON file.
2. Walks every column item (inputs, activities, outputs, outcomes.short_term, outcomes.medium_term, outcomes.long_term, impact).
3. Flags any item with an empty assumptions array as `UNNAMED_ASSUMPTION` — these represent causal claims without any named rationale.
4. Reports the distribution of assumption strengths across the model.
5. Exits 1 if any item has an empty assumptions array; exits 0 if every item has at least one assumption.

Run with `--strict` to also exit 1 if any assumption has strength `unverified`. This is the pre-flight check before passing a logic model to `proposal-drafting` or `outcome-framework-design`.

The exit-1-on-empty-assumptions behavior is intentional: an item in the logic model with no named assumptions represents an unarticulated causal claim. The program team must either name the assumption or remove the item from the model before the logic model is used in a grant proposal.

---

## Connecting Named Assumptions to the Theory of Change Narrative

The ToC narrative (see `references/theory-of-change-patterns.md`) is where named assumptions come to life as prose. Every causal arrow in the narrative should be paired with its named assumption from the logic model YAML. The pattern:

CLAIM: [activity] produces [output / outcome].
ASSUMPTION ([assumption-id]): [assumption text]. [evidence_ref or "currently unverified."]

This pattern is visible throughout `examples/toc-narrative-youth-mentoring.md`. The effect is that a grant reviewer can trace any causal claim in the narrative directly to a specific named assumption in the structured logic model data, which in turn has a strength rating and an evidence reference. This traceability is what separates a sophisticated grant proposal from a narrative that simply asserts good intentions.

For federal proposals, this level of explicitness also satisfies the "evidence-based practice" requirement in many NOFO evaluation criteria sections. When a program can demonstrate that its activities are grounded in specific, named, evidence-supported assumptions, it is substantially stronger on the evidence-based practice dimension than a program that cites a general evidence base without connecting it to specific causal links.

---

## References

- DuBois, D.L., Holloway, B.E., Valentine, J.C., & Cooper, H. (2002). Effectiveness of mentoring programs for youth: A meta-analytic review. *American Journal of Community Psychology, 30*(2), 157–197.
- Karcher, M.J. (2005). The effects of school-based developmental mentoring and mentoring attendance on mentees' connectedness to school and teachers. *Journal of Community Psychology, 33*(1), 65–95.
- MENTOR National. *Elements of Effective Practice for Mentoring* (4th ed., 2015). Boston: MENTOR.
- Synaptic Labs. "Supercharge Your Nonprofit's Logic Model Creation with ChatGPT" (2025). Notes on AI-assisted assumption brainstorming.
- Sopact. "Theory of Change." Available at: https://www.sopact.com/use-case/theory-of-change
- National Alliance to End Homelessness. *Rapid Re-Housing Performance Benchmarks and Program Assessment Tool* (2016).
- W.K. Kellogg Foundation. *Logic Model Development Guide* (2004). Chapters 3–4 on testing assumptions.
