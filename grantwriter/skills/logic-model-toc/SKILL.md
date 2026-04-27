---
name: logic-model-toc
description: This skill should be used when the user mentions "logic model", "theory of change", "ToC", "inputs activities outputs outcomes", or "causal chain". Generates a five-column logic model and an aligned theory-of-change narrative with named assumptions per causal link.
version: 0.1.0
---

# logic-model-toc

## Overview

This skill produces two outputs: a `LogicModel` resource and a `TheoryOfChange` narrative. The LogicModel is a structured five-column document (inputs, activities, outputs, outcomes, impact) grounded in a specific OKB program record. The TheoryOfChange is a paragraph-prose narrative that explains the causal mechanism connecting each column transition, with every causal arrow paired with a named assumption and a strength rating.

**Produces:**
- `LogicModel` — structured data conforming to `schemas/logic_model.schema.json`. Stored as YAML frontmatter in a `.md` file so that both the validator and a human reader can consume it.
- `TheoryOfChange` — paragraph-prose narrative embedded in the same `.md` file as the body section following the frontmatter.

**Consumed by:**
- `proposal-drafting` — reads the `theory_of_change_narrative` field from the LogicModel schema to populate the `logic_model_narrative` section type in a SectionDraft.
- `outcome-framework-design` — reads the outcomes columns (short_term, medium_term, long_term) to select and align measurement indicators.

**Depends on:**
- `organizational-knowledge-base` — for the OKB program record (activities, evidence base, outcomes indicators, target population) that grounds the logic model in the organization's actual work.

---

## When to Invoke

Invoke this skill when the user says any of the following:
- "logic model"
- "theory of change"
- "ToC"
- "inputs activities outputs outcomes"
- "causal chain"
- "generate a logic model for [program name]"
- "build our theory of change"
- "draft the logic model section"
- "what are our program assumptions"
- "map inputs to impact"

---

## Logic Model vs. Theory of Change

A logic model and a theory of change are related but distinct. Conflating them produces weaker documents. The Prosper Strategies / La Piana framing:

**Logic model:** What the program does and what it expects to produce — structured in five columns, primarily a management and communication tool. The five-column Kellogg template is the format used here.

**Theory of change:** Why those activities should produce those outcomes — the causal mechanism, stated in prose, with every "if this, then that" claim paired with a named assumption. A ToC narrative sits alongside the logic model; it does not replace it.

Build the logic model first. Then derive the ToC narrative from the model's column structure, naming the assumption at every column transition. See `references/theory-of-change-patterns.md` for the full distinction and three ToC pattern types (causal-chain, ecosystem, power-shift). For most direct service proposals, use the causal-chain pattern.

---

## Framework Enum

The `framework` field in the LogicModel schema accepts four values:

- **kellogg** — Standard W.K. Kellogg Foundation five-column template. Use for most direct service programs and federal grant proposals.
- **wk_kellogg** — Explicit W.K. Kellogg Foundation attribution, equivalent to `kellogg` but used when the funder requires the Kellogg branding in the logic model header.
- **layered** — Stacked logic models for programs that intervene at multiple levels (individual, organizational, community). Use when the funder's evaluation framework requires outcomes across more than one level, or for collective impact proposals.
- **custom** — Modified framework for advocacy, systems-change, or power-shift programs where the standard five-column structure does not capture the causal theory. Document the modification in the `theory_of_change_narrative` field.

Default to `kellogg` unless the program type or funder explicitly requires a different framework.

---

## Five-Column Structure

### Inputs

Inputs are the resources the program needs to operate: staff (quantified by FTE and training level), funds (quantified by dollar amount and restrictions), partnerships, facilities, technology systems. List inputs that are material to the program's ability to execute its activities — do not list every operational detail, only the inputs that, if unavailable, would prevent an activity from running.

**Common mistake:** Listing target population characteristics as inputs. "Youth experiencing housing instability" is the target population, not an input. The input is "40 trained adult volunteer mentors."

**What to ask about inputs:** Is this resource actually available? Is the quantity sufficient for the claimed activity volume? Does each input item have at least one named assumption covering its availability and fitness for purpose?

### Activities

Activities are what the program does with its inputs. Write activities as action phrases with a verb, object, and dose specification (frequency, duration, intensity): "Conduct intake and housing needs assessment within 48 hours of referral." Activities are the only column entirely within the program's operational control.

**Common mistake:** Activities stated without dose. "Provide mentoring" is not an activity — "facilitate weekly one-on-one mentoring sessions of at least 1 hour per week" is. Dose specification is what reviewers check when evaluating whether the program theory is plausible.

**What to ask about activities:** Is the dose sufficient to produce the claimed output? Is there evidence that this approach works with this population? Does each activity item have at least one named assumption covering the effectiveness of the approach?

### Outputs

Outputs are the direct, countable products of activities: the number of households assessed, sessions held, workshops delivered, participants placed. Outputs are not outcomes. The test: can this item be counted from program records without measuring a change in the participant? If yes, it is an output.

**Common mistake:** "134 youth participated in 12 workshops" belongs in outputs. "74% of youth showed increased social-emotional skills" belongs in outcomes. Reviewers who see outcomes in the outputs column will flag the logic model.

**What to ask about outputs:** Can each output be reliably counted? Does each output item name the activities that produce it (the `produced_by_activities` cross-link)? Does each output item have at least one named assumption covering why the output follows from the activity?

### Outcomes (Short, Medium, Long)

Outcomes are changes in knowledge, skills, attitudes, behaviors, or conditions in participants or communities. The schema divides outcomes into three horizons:

- **short_term:** Changes measurable during or immediately after program participation (within 1–2 years). Typically knowledge, skills, and attitudes. Measured through pre/post surveys, academic data, observation.
- **medium_term:** Changes in behavior, practice, and conditions that follow from short-term changes (3–5 years). Require follow-up data collection beyond the active service period.
- **long_term:** Durable life-course or community-level changes (5–10 years). Too distal to attribute to the program alone without a comparison design. Frame as contributions, not sole causes.

**Common mistake:** Long-term community-level outcomes in the short-term column. A 12-month program that claims to "end homelessness in Port Crestwood" as a short-term outcome will be marked down by every experienced reviewer.

**What to ask about outcomes:** Is each outcome actually a change in the participant or community (not an activity or output)? Are the time horizons realistic given the program's dose and evidence base? Does each outcome item have at least one named assumption covering why the preceding output or earlier outcome drives this change?

### Impact

Impact is the broad, long-horizon community or systemic change the program contributes to. Frame impact as contribution, not sole causation. Impact is typically not measurable at the program level without population-level data; it aligns with the funder's statutory purpose or field-level theory.

**What to ask about impact:** Does the impact claim follow plausibly from the long-term outcomes? Is the program framed as a contributor rather than a sole cause? Does the impact align with the funder's published priorities?

---

## Assumption-Naming Discipline

Every causal arrow — every column transition — requires a named assumption with a strength rating. This is not optional and it is not stylistic. Peer reviewers look for it; missing assumptions signal a naive theory of change.

The naming pattern (from `references/assumption-naming-guide.md`):
- **id:** kebab-case, referenceable across documents: `landlords-prefer-mediation`
- **text:** Full declarative sentence: "Landlords will prefer mediated agreements over the cost and delay of formal eviction proceedings."
- **strength:** One of `well-supported` (multiple peer-reviewed studies or strong multi-year program data), `plausible` (practitioner consensus or single study), `unverified` (logically necessary but no empirical grounding).
- **evidence_ref:** Citation or OKB reference; null if unverified.

Run `scripts/assumption_extractor.py <file> --strict` after generating the logic model. Exit 1 means either (a) a column item has an empty assumptions array — name the assumption before proceeding — or (b) an unverified assumption exists and `--strict` mode is active.

**HITL gate for unverified assumptions:** Every assumption with strength `unverified` requires explicit program lead acceptance before the logic model is used downstream. Surface each unverified assumption at the HITL gate with the following prompt:

> "The logic model contains an unverified assumption: [assumption-id]: [text]. Accept this assumption as-is, edit it, or provide evidence that would upgrade it to plausible?"

Do not advance to `proposal-drafting` or `outcome-framework-design` until every unverified assumption has been accepted or edited.

---

## Reviewer-Simulation Critique Step

After generating the logic model and ToC narrative, invoke `peer-review-simulation` with `persona=skeptical_federal_po` for an adversarial pass. The reviewer persona will probe:
- Are assumptions named and rated for every column transition?
- Are outcome time horizons realistic?
- Is impact framed as contribution rather than sole causation?
- Are outputs and outcomes clearly distinguished?
- Are external factors documented?

Address every critique before presenting the logic model at the HITL gate. A logic model that does not survive adversarial peer review will not survive a federal program officer's evaluation panel.

---

## Hand-off

**To `outcome-framework-design`:** Pass the accepted LogicModel YAML. The outcome-framework-design skill reads the `outcomes` object (all three subtypes) and the `program_ref` to align measurement indicators with each outcome item.

**To `proposal-drafting`:** Pass the `theory_of_change_narrative` field and the full LogicModel YAML. The proposal-drafting skill uses the narrative as source material for the `logic_model_narrative` section type, grounded in the structured model data.

Both hand-offs require the logic model to have passed `scripts/logic_model_validator.py` with exit 0 and all unverified assumptions to have been accepted at the HITL gate.

---

## Bundled Resources

References (load on demand):
- `references/kellogg-framework.md` — W.K. Kellogg Foundation five-column template, when to use Kellogg vs. layered frameworks, common mistakes, worked-out example.
- `references/theory-of-change-patterns.md` — Logic model vs. ToC distinction, backwards mapping, causal-chain / ecosystem / power-shift pattern types.
- `references/assumption-naming-guide.md` — Why named assumptions matter, strength rating criteria, strong vs. weak phrasing examples, evidence-grading Q&A.

Examples (load as reference when building):
- `examples/logic-model-housing.md` — Harborline's housing-navigation program. YAML frontmatter carries the structured LogicModel; body renders the five-column view and assumption risk register.
- `examples/logic-model-workforce.md` — Harborline's youth-mentoring program mapped as a workforce-readiness pipeline. Demonstrates long-term economic-mobility framing.
- `examples/toc-narrative-youth-mentoring.md` — Theory-of-change narrative form (paragraph prose, not table). Every causal arrow paired with its named assumption; HITL notes for unverified assumptions.

Scripts (run after generating the logic model):
- `scripts/logic_model_validator.py` — Schema validation + cross-link integrity. Exit 0 = clean; exit 1 = findings printed as `FAIL: <path>: <reason>`.
- `scripts/assumption_extractor.py` — Assumption audit. Flags items with empty assumptions arrays (exit 1). Use `--json` for machine-readable output with strength distribution. Use `--strict` to also fail on unverified assumptions.

---

## HITL Gate

The HITL gate for this skill has two required steps:

**Step 1: Logic model validation.** Run `scripts/logic_model_validator.py <file>`. Exit 0 required. If any schema or cross-link findings exist, fix them before presenting to the user.

**Step 2: Unverified assumption acceptance.** Run `scripts/assumption_extractor.py <file> --json`. For every assumption with `strength: unverified`, present it to the program lead with: "Accept as-is, edit the text, or provide evidence?" Record each accept/edit decision. Do not advance to downstream skills until every unverified assumption has been explicitly addressed.

The program lead's acceptance decisions should be logged — the HITL gate is a per-assumption record, not a single yes/no for the whole model. In practice, this means keeping a brief log of which assumptions were accepted, which were edited, and what evidence (if any) was provided.

This constraint is architectural: the `outcome-framework-design` and `proposal-drafting` skills depend on the assumptions being explicitly stated and accepted, because they will be surfaced in evaluation plans and proposal narrative. A logic model with hidden unverified assumptions will produce evaluation plans that cannot be executed and proposal narratives that do not survive peer review.
