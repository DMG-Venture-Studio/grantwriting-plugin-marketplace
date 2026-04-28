---
name: outcome-framework-design
description: This skill should be used when the user says "M&E plan", "outcome framework", "measurement plan", "IRIS+ indicators", "HUD performance measures", or "URS". Proposes indicators, data-collection instruments, cadence, and disaggregation fields against a named indicator library, with capacity-level tuning and feasibility discipline.
version: 0.1.0
---

# outcome-framework-design

## Overview

This skill produces a `MeasurementPlan` resource conforming to
`schemas/measurement_plan.schema.json`. The plan specifies indicators, their
operational definitions, data collection instruments, collection cadence,
disaggregation requirements, feasibility ratings, and a data collection and
analysis plan — all grounded in the organization's logic model and capacity level.

**Produces:**
- `MeasurementPlan` — YAML frontmatter in a `.md` file that validates against
  `schemas/measurement_plan.schema.json`. The frontmatter carries all structured
  fields; the body contains human-readable explanation and HITL notes.

**Consumed by:**
- `compliance-reporting` — the `data_collection_plan.start_date` and
  `analysis_plan.analysis_cadence` determine when report periods begin and what
  data windows each report covers.
- `proposal-drafting` — the evaluation plan section type in a SectionDraft is
  grounded in the MeasurementPlan's indicators, instruments, and capacity framing.

**Depends on:**
- `logic-model-toc` — for the outcomes columns (short_term, medium_term,
  long_term) and the `program_ref` that every indicator ties back to. The
  `tied_to_logic_model_outcome` field in each indicator must reference an
  outcome id from an accepted LogicModel.
- `organizational-knowledge-base` — for the OKB program record (capacity level,
  existing data infrastructure, current staff roles) and the `program_ref` id.
- `xlsx` (upstream) — for the pre/post survey template and any outcomes data
  workbooks. Delegate xlsx file I/O to the upstream `xlsx` skill; do not
  reimplement openpyxl workflows here.

---

## When to Invoke

Invoke this skill when the user says any of the following:
- "M&E plan"
- "measurement plan"
- "outcome framework"
- "IRIS+ indicators"
- "HUD performance measures"
- "URS" or "Uniform Reporting System"
- "design the evaluation plan"
- "what indicators should we track"
- "pre/post survey design"
- "disaggregation requirements"
- "what data should we collect for this program"
- "outcome indicators for [program name]"
- "feasibility check for our indicators"

---

## Library Enum

Set `library_ref` in the MeasurementPlan frontmatter to one of the five values
below. The library choice determines which reference document to consult and
which `library_ref_id` naming convention applies.

**IRIS+** — Impact Reporting and Investment Standards, maintained by the Global
Impact Investing Network (GIIN). Use for programs reporting to impact investors,
program-related investment funders, or funders that require GIIN-aligned impact
metrics. Organized by Thematic Taxonomy (Housing, Food, Education, Financial
Services, etc.) with Core Metrics Sets per subtheme. See `references/iris-plus.md`
for indicator codes (PI, CI, OI categories), when to use IRIS+ vs. other
libraries, and common mistakes.

**HUD_performance** — U.S. Department of Housing and Urban Development CoC and
ESG Performance Measures. The natural framework for housing navigation, rapid
re-housing, eviction diversion, and homeless services programs. Measures are
HMIS-embedded, making data collection feasible for mid-capacity organizations
already using HMIS. Key measures: exits to permanent housing, returns to
homelessness, length of homeless episode. See `references/hud-performance-measures.md`
for full measure definitions, HMIS data element mapping, and permanent housing
destination codes.

**SAMHSA_URS** — Substance Abuse and Mental Health Services Administration
Uniform Reporting System. Required for programs receiving SAMHSA block grant
or discretionary grant funding (MHBG, SABG) and for sub-grantees under state
behavioral health agency contracts. Organized by URS table (mental health,
substance use, prevention). See `references/samhsa-urs.md` for table structure,
key indicators by domain, and validated screener options (PHQ-9, GAD-7, AUDIT-C,
BASIS-32, ASI).

**United_Way_PM** — United Way Performance Measurement framework. Required for
United Way chapter grantees reporting common indicators under United Way's three
focus areas: Education, Financial Stability, Health. The framework emphasizes
logic model alignment and an "Achieved / Not Achieved" annual target structure.
See `references/united-way-pm.md` for common indicator shapes, target-setting
guidance, and the United Way program year reporting cycle.

**custom** — For programs where no published library fits the theory of change,
where the funder has provided their own indicator list, or where the program is
sufficiently novel that standard frameworks do not apply. Document operational
definitions thoroughly: include data source, calculation formula, and explicit
rationale for not using a standard library code. Custom indicators carry more
documentation burden in grant applications because reviewers cannot assume shared
understanding of the indicator definition.

---

## Capacity-Level Tuning

Every MeasurementPlan specifies a `capacity_level` — one of `small`, `mid`, or
`large`. This is not a description of the funder's expectations; it is a description
of the organization's actual data infrastructure, evaluation staff, and system
access at the time of plan creation. Library selection guides what is culturally
normative for the program type; capacity level guides what is actually collectable.

**Small capacity** (typically < $500K budget, 1–5 staff, no dedicated evaluation
staff): Restrict indicators to instruments in the `small` tier of the feasibility
matrix. Acceptable instruments: attendance logs, sign-in sheets, intake forms,
case notes, service logs, referral tracking records, program participation data.
Output counts are typically all that is reliably collectible. Pre/post surveys
are a stretch; validated screeners are over-reach. Focus on 2–3 indicators with
high data quality over a larger set with unreliable collection.

**Mid capacity** (typically $500K–$5M, 5–50 staff, part-time or shared evaluation
capacity): The most common tier. Can support pre/post surveys, validated screeners
(with training), administrative data pulls, and phone/email follow-up protocols.
Should aim for 4–6 indicators with systematic collection. Stretch indicators
(those requiring new workflows) are acceptable if the HITL gate confirms a named
protocol.

**Large capacity** ($5M+, 50+ staff, dedicated evaluation staff or contracted
evaluator): Can support longitudinal follow-up designs, external data matching,
quasi-experimental designs. May include comparison group designs and validated
composite scales requiring trained administration. Not advised to attempt
randomized controlled trials unless the program has a dedicated research team
and ethics/IRB infrastructure.

---

## Feasibility Discipline

This is the most important operational principle in this skill. As described in
playbook §2.7: "AI will routinely propose indicators your program can't actually
collect at your capacity level."

The feasibility matrix in `scripts/_outcome_utils.py` maps each instrument to
the minimum capacity tier required for a `feasible` rating. Instruments at
exactly one tier above the organization's capacity are rated `stretch`; two or
more tiers above are rated `over_reach`. Run `scripts/indicator_feasibility_check.py`
before presenting the MeasurementPlan at the HITL gate.

**Feasibility ratings in the MeasurementPlan schema:**
- `feasible` — collectable with existing infrastructure and no new workflow.
- `stretch` — collectable but requires a new protocol, additional training, or
  a workflow change that must be confirmed before the plan is accepted.
- `over_reach` — exceeds current organizational capacity. Do not include
  `over_reach` indicators in a plan that will be submitted to a funder unless
  the organization has explicit plans to build the required capacity (documented
  in a capacity-building narrative, not assumed).

**HITL gate behavior:** For any indicator rated `stretch`, explicitly name the
protocol required at the HITL gate. For `over_reach`, flag for removal or deferral.
Exit 1 from `indicator_feasibility_check.py` means over-reach indicators exist —
resolve before proceeding.

The `feasibility_rating` field in a `MeasurementPlan` may be manually escalated above the script's computed value (e.g., a `pre_post_survey` at `mid` capacity that the script flags as `feasible` may be set to `stretch` in the plan if the instrument requires a new protocol, additional training, or workflow integration the org has not previously executed). The script's computed rating is the structural floor; the human editorial override may raise but never lower it. Downstream skills (`proposal-drafting`, `compliance-reporting`) should treat the `feasibility_rating` in the plan as authoritative, but flag any case where the schema-stored rating is BELOW the script-computed rating as a possible underestimation.

---

## Disaggregation Defaults

Disaggregate every indicator by the following fields at minimum:
- `race_ethnicity` — using OMB Statistical Policy Directive 15 (2024 revision) categories.
- `age_band` — standard bands: 0–11, 12–17, 18–24, 25–34, 35–44, 45–54, 55–64, 65+.
- `gender` — including non-binary per SAMHSA 2024 data standards.
- `zip3` (first three digits of ZIP code) — as the minimum geographic unit for
  external reports.

These four fields are the equity-baseline minimum. Program-specific disaggregation
fields (household type for housing programs, school grade band for youth programs,
veteran status for veterans' services) are added on top.

**PII implications (playbook §4.5):** Geographic data at ZIP-5 level is PII in
many contexts; always report externally at ZIP-3 or county. Date of birth is PII;
collect age-at-survey-administration instead, then compute age bands at analysis.
Cells with n < 10 must be suppressed in external reports. Internal dashboards
may display unsuppressed counts for program management but must not be shared
without aggregation. Route any beneficiary-level data through the
`pii-deidentification` skill before it reaches any drafting tool.

---

## Hand-off

**To `compliance-reporting`:** Pass the accepted MeasurementPlan YAML. The
compliance-reporting skill reads `data_collection_plan.start_date` to determine
the first data collection date, `analysis_plan.analysis_cadence` to calculate
report period boundaries, and the `indicators` array to populate the performance
target sections of each report template.

**To `proposal-drafting`:** Pass the MeasurementPlan YAML to populate the
`evaluation_plan` section type in a SectionDraft. The proposal-drafting skill
uses the indicators array (ids, names, definitions, instruments, cadence) to
draft evaluation narrative grounded in the actual plan — not invented indicators.
The `capacity_level` field anchors the feasibility language in the narrative.

Both hand-offs require the MeasurementPlan to have passed schema validation
(validate against `schemas/measurement_plan.schema.json`) and
`scripts/indicator_feasibility_check.py` with exit 0 (no over-reach indicators).

---

## Bundled Resources

References (load on demand):
- `references/iris-plus.md` — IRIS+ system structure, PI/CI/OI indicator codes,
  Core Metrics Sets, when to use IRIS+ vs. other libraries, common mistakes.
- `references/hud-performance-measures.md` — HUD CoC and ESG performance measure
  definitions, HMIS data elements, permanent housing destination codes, pitfalls.
- `references/samhsa-urs.md` — SAMHSA URS table structure, MHBG/SABG indicators,
  validated screeners (PHQ-9, GAD-7, AUDIT-C, SDQ, ASI, BASIS-32).
- `references/united-way-pm.md` — United Way PM framework, three focus area
  indicator shapes, common indicator definitions, target-setting guidance.
- `references/survey-instrument-patterns.md` — Pre/post design principles,
  validated screener administration, Likert calibration, disaggregation-aligned
  instrument design, common administration failures.

Examples (load as reference when building):
- `examples/measurement-plan-housing.md` — Harborline's housing-navigation program.
  YAML frontmatter validates against schema. `library_ref: HUD_performance`.
  5 indicators, capacity `mid`. Includes stretch indicator confirmation protocol.
- `examples/measurement-plan-workforce.md` — Harborline's youth-mentoring program
  framed as workforce-readiness. `library_ref: United_Way_PM`. 5 indicators,
  capacity `mid`. Includes SDQ and pre/post survey stretch indicator guidance.
- `examples/pre-post-survey-template.xlsx` — Deterministic openpyxl-built
  template. Sheets: Pre-Survey, Post-Survey, Codebook. Generated by
  `scripts/_build_examples.py`. Delegate xlsx file I/O to the upstream `xlsx`
  skill when creating new survey workbooks.

Scripts (run as part of the workflow):
- `scripts/indicator_feasibility_check.py` — CLI tool. Given `--capacity` and
  `--indicators` (JSON, YAML, or Markdown with YAML frontmatter), rates each
  indicator's instrument against the feasibility matrix and exits 1 if any
  indicator is over_reach.
- `scripts/_build_examples.py` — Regenerates `examples/pre-post-survey-template.xlsx`
  deterministically. Run when the survey template structure changes; do not run
  on every build.

---

## HITL Gate

The HITL gate for this skill has three required steps, per handoff §5.9:

**Step 1: Schema validation.** Validate the MeasurementPlan frontmatter against
`schemas/measurement_plan.schema.json` using `jsonschema` or equivalent. Fix all
schema errors before presenting to the user. All required fields must be present;
`additionalProperties: false` is enforced at every nested object level.

**Step 2: Feasibility check.** Run `scripts/indicator_feasibility_check.py
--capacity <level> --indicators <plan-file>`. Exit 1 means over-reach indicators
exist. Remove or replace over-reach indicators before HITL presentation.
For stretch indicators, name the specific protocol required.

**Step 3: Evaluation lead approval.** Present the validated, feasibility-checked
plan to the evaluation lead (or program director if no evaluation lead role exists).
Confirm:
- All feasible indicators are collectible from existing infrastructure.
- Each stretch indicator has a named protocol and a responsible staff role.
- Disaggregation fields are confirmed as present on existing intake/enrollment forms.
- The `data_collection_plan.responsible_role` is a named staff role that exists
  in the current org chart.

Do not advance the MeasurementPlan to `proposal-drafting` or `compliance-reporting`
until evaluation lead approval is on record.
