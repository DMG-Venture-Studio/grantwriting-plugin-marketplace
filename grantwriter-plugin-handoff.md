# grantwriter plugin — technical implementation handoff

*Prepared for hand-off to Claude Code in plan mode. Self-contained: do not assume access to the originating chat.*

---

## 0. Why this document exists

Two documents already live in this repo:

- `nonprofit-ai-deep-research-prompt.md` — the research brief that commissioned the playbook.
- `draft-grantwriting-plugin.md` — an AI-for-nonprofit-grant-writing playbook plus, in §6, a **plugin/agent architecture for an MCP marketplace**.

The playbook is strong on domain strategy. The plugin section (§6, especially §6.1) is weak in the way that matters for building a shippable Claude Code plugin: it specifies **interface contracts** (JSON-RPC inputs/outputs/HITL) but does not specify the **procedural knowledge** a sibling Claude instance needs to actually execute grant work well. Interface-only specs produce tools that a model can call but cannot use correctly under pressure (federal RFP with 40-hour turnaround, PII in the data, NIH disclosure regime, etc.).

The target reference model is Anthropic's own `plugin-dev` plugin at `https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev`. That plugin is the canonical demonstration of "comprehensive plugin as a toolkit" — seven skills, each with `SKILL.md` + `references/` + `examples/` + `scripts/`, plus validation agents and a master workflow command. The design principle is **progressive disclosure**: metadata always loaded, `SKILL.md` body loaded on trigger (target 1,500–2,000 words), detailed references and utility scripts loaded only when needed.

This handoff reframes the grantwriter plugin using that same pattern, reuses Anthropic's official `docx` / `xlsx` / `pptx` / `pdf` skills verbatim for document I/O, and leaves plan-mode a concrete directory to build, per-skill scope cards, a script inventory, validation story, and a manifest. The intent: hand plan mode a buildable target, not another research memo.

---

## 1. Gap analysis: current §6.1 vs. plugin-dev style

| Dimension | Current §6.1 of `draft-grantwriting-plugin.md` | plugin-dev model |
|---|---|---|
| Unit of delivery | JSON-RPC tool contracts (12 tools, 3–6 lines each) | Skills as directories: `SKILL.md` + `references/` + `examples/` + `scripts/` |
| Procedural knowledge | None. Inputs and outputs only. | Imperative-form instructions for another Claude instance, with trigger phrases |
| Prior art / references | Cited in prose, not bundled with the skill | `references/` files loaded on demand: 2,000–5,000 words each |
| Executable assets | None | `scripts/` for deterministic ops (validation, parsing, recalculation) |
| Examples | None | `examples/` with complete working artifacts |
| Reuse of doc skills | Not addressed | Composes with upstream skills (here: `docx`, `xlsx`, `pptx`, `pdf`) |
| Validation | HITL per tool in prose | Validation agents (`plugin-validator`, `skill-reviewer`) + manifest schema checks |
| Orchestration | 3 agents named in bullets | Agents defined in `agents/*.md` with frontmatter + system prompt + triggering examples |
| Surface for users | 12 `/grant ...` commands listed | Commands live as `commands/*.md` with YAML frontmatter; one master workflow command |
| Trigger discipline | N/A | Third-person description with specific quoted phrases; imperative-form body; required skill-reviewer pass |
| Governance posture | Described in prose (§4) | Enforced in skill bodies + `pii-deidentification` gate script + `disclosure-log` append-only script |

The weakness is not depth of thought in the playbook — §4 on disclosure and §6.7 on the OKB are solid — it is that none of it lands as procedural knowledge the next Claude can consult while drafting. Plan mode's job is to translate those sections into the skills catalogue below, not to re-derive the domain.

---

## 2. Target plugin: scope and compositional stance

**Plugin name**: `grantwriter`
**One-line**: Grant-writing toolkit for Claude Code — skills, agents, and commands for drafting, budgeting, compliance reporting, boilerplate curation, and funder-policy-aware disclosure. Built on a shared Organizational Knowledge Base (OKB) schema.
**Marketplace**: ship into the user's existing `grantvine` marketplace; `grantwriter` is its flagship plugin.
**Philosophical stance** (inherit from playbook §7.3): composability, OKB portability, best-of-breed reuse over monolith. The plugin does not duplicate Anthropic's `docx` / `xlsx` / `pptx` / `pdf` skills — it *invokes* them.

### 2.1 Skills reused verbatim from `anthropics/skills`

These are installed as a dependency in the marketplace metadata; the `grantwriter` skills reference them by name and compose with them. Do not fork.

| Reused skill | Use inside grantwriter | Where it plugs in |
|---|---|---|
| `docx` | Produce foundation proposals, board memos, compliance-report packages; ingest funder templates; emit tracked-changes for internal review | `proposal-drafting`, `compliance-reporting`, `boilerplate-management` |
| `xlsx` | Read budget spreadsheets; write budget-narrative companion files; emit outcomes-data workbooks; recalculate formulas | `budget-narrative`, `outcome-framework-design`, `compliance-reporting` |
| `pptx` | Board slide decks, funder meeting decks, site-visit decks, final-report briefings | new `board-materials` skill (optional v1.1) |
| `pdf` | Ingest NOFO / RFP PDFs (20–90 pages); fill federal application forms (e.g., SF-424 family); bundle submission packages | `rfp-analysis`, `compliance-reporting` |

Every grantwriter skill that produces a Word, Excel, PowerPoint, or PDF artifact MUST explicitly delegate the file-format step to the corresponding upstream skill; it does not reinvent `openpyxl` / `docx-js` / `pptxgenjs` / `pypdf` workflows. This matters because those skills already bake in non-obvious correctness (e.g., `xlsx` "use formulas, not hardcoded values"; `docx` "never unicode bullets"; `pptx` QA with subagents). Restating that knowledge in grantwriter would be rework that rots.

### 2.2 What `grantwriter` uniquely owns

The domain knowledge that is not in any upstream skill:

1. RFP / NOFO analysis (federal + foundation + state).
2. The Organizational Knowledge Base (OKB) schema, readers, writers, and versioning.
3. Proposal-section drafting with funder-rubric self-scoring and anti-deficit-framing discipline.
4. Logic model and theory-of-change generation with named assumptions.
5. Budget-narrative reconciliation against an `xlsx` budget.
6. Funder tone adaptation and voice-brief extraction.
7. Peer-review simulation with reviewer personas.
8. Compliance reporting for federal forms (SF-425, HRSA NCCPR, SAMHSA block-grant, foundation final reports).
9. Outcome-measurement framework design against published indicator libraries.
10. Boilerplate library curation with versioning and staleness scanning.
11. Multi-funder consistency checking.
12. PII de-identification gate (mandatory before drafting tools can see beneficiary data).
13. Funder-policy compliance and AI-disclosure logging (NIH, NSF, NEH, DOE, Wellcome, Horizon Europe, private-foundation patterns).

These 13 concerns become 13 skills in the plugin. The mapping from §6.1's tool list to this skill taxonomy is 1:1 in most cases, but the unit is now a **skill directory with procedural knowledge**, not a JSON-RPC contract. The JSON-RPC contracts from §6.1 survive as `examples/` or `references/api-reference.md` inside the relevant skill.

---

## 3. Directory layout (target)

This is what plan mode should scaffold. Paths are relative to the plugin root. No file contents yet — scope cards and templates follow.

```
grantwriter/
├── .claude-plugin/
│   └── plugin.json
├── README.md
├── LICENSE
├── agents/
│   ├── grant-drafting-agent.md
│   ├── compliance-reporting-agent.md
│   ├── boilerplate-curator-agent.md
│   ├── proposal-reviewer-agent.md
│   ├── plugin-validator.md        # reused pattern from plugin-dev
│   └── skill-reviewer.md          # reused pattern from plugin-dev
├── commands/
│   ├── grant-new.md
│   ├── grant-extract.md
│   ├── grant-draft.md
│   ├── grant-review.md
│   ├── grant-logic-model.md
│   ├── grant-budget-narrative.md
│   ├── grant-adapt.md
│   ├── grant-consistency.md
│   ├── grant-boilerplate.md
│   ├── grant-disclosure.md
│   ├── grant-report.md
│   ├── grant-deidentify.md
│   └── create-grant.md            # master workflow, mirrors /plugin-dev:create-plugin
├── skills/
│   ├── rfp-analysis/
│   ├── organizational-knowledge-base/
│   ├── proposal-drafting/
│   ├── logic-model-toc/
│   ├── budget-narrative/
│   ├── funder-tone-adaptation/
│   ├── peer-review-simulation/
│   ├── compliance-reporting/
│   ├── outcome-framework-design/
│   ├── boilerplate-management/
│   ├── consistency-check/
│   ├── pii-deidentification/
│   └── funder-policy-compliance/
└── hooks/
    └── hooks.json                 # see §8
```

Each `skills/<name>/` directory has the plugin-dev structure:

```
skills/<name>/
├── SKILL.md                       # 1,500–2,000 word body with YAML frontmatter
├── references/                    # 2,000–5,000 word deep-reference docs, loaded on demand
│   └── *.md
├── examples/                      # complete working artifacts
│   └── *.{md,json,xlsx,docx,csv}
└── scripts/                       # deterministic utilities in Python (preferred) or bash
    └── *.{py,sh}
```

---

## 4. SKILL.md authoring conventions

Inherit verbatim from plugin-dev's `skill-development/SKILL.md` (already fetched and studied):

- **Frontmatter** uses third person and quoted trigger phrases. Example:
  ```yaml
  ---
  name: rfp-analysis
  description: This skill should be used when the user asks to "extract RFP requirements", "parse a NOFO", "build a requirements map", "pull evaluation criteria", or mentions a specific RFP or federal NOFO document. Produces a structured requirements map with eligibility, sections, word limits, evaluation rubric, compliance flags, and a reverse-chronological timeline.
  version: 0.1.0
  ---
  ```
- **Body** uses imperative/infinitive form. "Extract the eligibility criteria first." Never "You should extract..."
- **Length** 1,500–2,000 words. Anything longer moves to `references/`.
- **Every bundled resource** (`references/*.md`, `examples/*`, `scripts/*`) is mentioned by relative path in SKILL.md so the reading Claude knows it exists.
- **Reuse declarations**: if the skill composes with `docx` / `xlsx` / `pptx` / `pdf`, SKILL.md opens with an explicit "Delegate file I/O to …" note and does not reimplement that knowledge.

---

## 5. Per-skill scope cards

These are the specs plan mode will expand into `SKILL.md` + `references/` + `examples/` + `scripts/`. Format per card: **trigger phrases**, **purpose**, **SKILL.md outline**, **references**, **examples**, **scripts**, **depends-on**, **produces**, **HITL gate**. Prior-art citations reference the playbook.

### 5.1 `rfp-analysis`

- **Triggers**: "extract RFP requirements", "parse a NOFO", "build a requirements map", "go/no-go on this RFP", mention of a `.pdf` file whose filename matches `NOFO|RFP|NOA|HHS|HRSA|SAMHSA|NSF|NIH|DOE`.
- **Purpose**: Convert a 20–90 page NOFO or foundation RFP into a structured requirements map (eligibility, sections, word limits, evaluation criteria with weights, compliance flags, attachments, reverse-chronological timeline, risk flags). Playbook §2.1.
- **SKILL.md outline**: overview → when to invoke → federal vs. foundation split → output schema (`RequirementsMap`) → self-check rules (every item has a page-citation) → eligibility verdict rendering → hand-off to `organizational-knowledge-base` for org-profile check.
- **References**:
  - `references/federal-compliance-reference.md` — SAM.gov, UEI, Section 508, Plain Writing Act, 2 CFR 200 flags.
  - `references/evaluation-rubric-patterns.md` — HRSA, SAMHSA, NSF, NIH, NEH, DOE rubric shapes; point-weight extraction patterns.
  - `references/foundation-rfp-patterns.md` — common foundation RFP shapes (LOI → full, rolling, invitation-only).
  - `references/requirements-map-schema.md` — the `RequirementsMap` JSON Schema.
- **Examples**:
  - `examples/sample-hrsa-nofo.pdf` + `examples/sample-hrsa-requirements-map.json` + `.md` paired render.
  - `examples/sample-foundation-rfp.pdf` + paired outputs.
- **Scripts**:
  - `scripts/rfp_extractor.py` — PDF-in, RequirementsMap JSON out, calling the `pdf` skill's primitives.
  - `scripts/sam_gov_checker.py` — queries UEI + SAM exclusion status given EIN.
  - `scripts/requirements_map_validate.py` — JSON Schema validator.
- **Depends-on**: `pdf`, `organizational-knowledge-base`.
- **Produces**: `RequirementsMap` resource.
- **HITL gate**: eligibility verdict + flagged ambiguities require explicit user confirm before downstream skills consume.

### 5.2 `organizational-knowledge-base`

- **Triggers**: "OKB", "organizational knowledge base", "read from our org profile", "update mission statement", "add funder profile", "our boilerplate", "add program", "update 990 link", "new board member".
- **Purpose**: CRUD + retrieval over the OKB schema (Organization, Program[], Staff[], Board[], BoilerplateBlock[], FunderProfile[], Proposal[], OutcomesData[]). Playbook §6.7.
- **SKILL.md outline**: schema overview → storage formats supported (Markdown+YAML on disk, or SQLite, or Notion via MCP) → retrieval patterns (by type, by tag, by funder) → write conventions with version discipline → linking PII-safe outcomes data (must come through `pii-deidentification`).
- **References**:
  - `references/okb-schema.md` — full data model (entities, fields, versioning, cardinalities) drawn from playbook §6.7.
  - `references/storage-adapters.md` — flat-files, SQLite, Notion/Airtable, SharePoint patterns.
  - `references/boilerplate-tagging.md` — tag taxonomy (`mission`, `capacity`, `dei`, `financial_health`, `past_performance`, `letter_intro`, `logic_model`).
- **Examples**:
  - `examples/sample-okb/` — a complete flat-file OKB for a fictional $2M nonprofit: mission, 3 programs, 2 years of outcomes, board list, staff bios, 501(c)(3) letter scan, 8 boilerplate blocks, 4 funder profiles.
- **Scripts**:
  - `scripts/okb_init.py` — scaffolds a new OKB directory.
  - `scripts/okb_validate.py` — schema-checks an OKB.
  - `scripts/okb_version.py` — stamps a version and produces a change report.
  - `scripts/okb_retrieve.py` — CLI retrieval (`okb_retrieve.py funder_profile --name "Ford Foundation"`).
- **Depends-on**: none.
- **Produces**: OKB references consumed by every drafting skill.
- **HITL gate**: writes to the OKB require explicit user accept (it is the organization's canonical record).

### 5.3 `proposal-drafting`

- **Triggers**: "draft the needs statement", "write the program description", "draft the sustainability section", "generate section-by-section draft", "draft this proposal".
- **Purpose**: Produce section-level drafts calibrated to funder word limits and rubric, grounded in OKB, with mandatory self-score and a `claims_needing_verification[]` list. Playbook §2.2.
- **SKILL.md outline**: supported section types enum → two-pattern prompting (grounded requirements map; persona-plus-rubric draft) from playbook §3.2 → anti-deficit framing rules → self-score format → claim-verification extraction → hand-off to `funder-tone-adaptation` and `peer-review-simulation`.
- **References**:
  - `references/section-types.md` — needs_statement, program_description, evaluation_plan, sustainability, org_capacity, logic_model_narrative, dei_statement, past_performance_narrative.
  - `references/voice-briefs.md` — how to write and apply a voice brief.
  - `references/deficit-framing-avoidance.md` — specific word substitutions (e.g., "at-risk" → "navigating structural barriers"), drawn from playbook §4.1.
  - `references/prior-winning-drafts-library.md` — pattern notes on what makes foundation vs. federal winning drafts different.
- **Examples**: `examples/needs-statement-v1.md`, `examples/needs-statement-v2-after-self-score.md`, `examples/program-description-federal.md`, `examples/program-description-foundation.md`.
- **Scripts**:
  - `scripts/self_score.py` — runs a rubric self-score on a draft given the criteria.
  - `scripts/reading_level_check.py` — Flesch-Kincaid + Plain Writing Act heuristics.
  - `scripts/claim_extractor.py` — pulls out numeric and factual claims for verification queue.
- **Depends-on**: `organizational-knowledge-base`, `rfp-analysis`.
- **Produces**: `SectionDraft` resource.
- **HITL gate**: every section draft shows Accept / Revise. No section advances to `funder-tone-adaptation` without Accept.

### 5.4 `logic-model-toc`

- **Triggers**: "logic model", "theory of change", "ToC", "inputs activities outputs outcomes", "causal chain".
- **Purpose**: Generate a five-column logic model and an aligned ToC narrative with named assumptions per causal link. Playbook §2.3.
- **SKILL.md outline**: distinguish logic model vs. ToC (citing Prosper Strategies / La Piana pattern) → framework enum (Kellogg, W.K. Kellogg, layered, custom) → assumption-naming discipline → reviewer-simulation critique step.
- **References**:
  - `references/kellogg-framework.md`.
  - `references/theory-of-change-patterns.md`.
  - `references/assumption-naming-guide.md`.
- **Examples**: `examples/logic-model-housing.md`, `examples/logic-model-workforce.md`, `examples/toc-narrative-youth-mentoring.md`.
- **Scripts**:
  - `scripts/logic_model_validator.py` — schema-checks a 5-column model.
  - `scripts/assumption_extractor.py` — extracts and flags unnamed assumptions.
- **Depends-on**: `organizational-knowledge-base`.
- **Produces**: `LogicModel`, `TheoryOfChange` resources.
- **HITL gate**: program lead accepts assumptions before downstream use.

### 5.5 `budget-narrative`

- **Triggers**: "budget narrative", "budget justification", "write up the budget", "reconcile budget to narrative".
- **Purpose**: Prose justification linking each budget line item to a program activity, flagging unallowable costs (2 CFR 200), verifying indirect-cost arithmetic, cross-referencing program narrative. Playbook §2.4.
- **SKILL.md outline**: declare file-format delegation to `xlsx` → cost-principle enum (2cfr200_federal, foundation_standard, custom) → reconciliation output shape → unallowable-cost flagging → "AI is bad at arithmetic, show work and verify" rule (playbook §2.4).
- **References**:
  - `references/2cfr200-cost-principles.md`.
  - `references/indirect-cost-rates.md`.
  - `references/foundation-budget-conventions.md`.
  - `references/unallowable-costs-checklist.md`.
- **Examples**: `examples/federal-budget.xlsx` + `examples/federal-budget-narrative.md`; `examples/foundation-budget.xlsx` + narrative.
- **Scripts**:
  - `scripts/budget_reconciliation.py` — ingests the `xlsx` and the draft narrative; emits a reconciliation report (line items not referenced, math discrepancies, unallowable-cost hits).
  - `scripts/indirect_cost_check.py` — validates indirect-cost arithmetic against a declared rate.
- **Depends-on**: `xlsx`, `rfp-analysis` (for cost principles), `organizational-knowledge-base` (for indirect rate).
- **Produces**: `BudgetNarrative`, `ReconciliationReport`.
- **HITL gate**: finance officer signs off on reconciliation before narrative finalizes.

### 5.6 `funder-tone-adaptation`

- **Triggers**: "adapt tone to funder", "match the funder's voice", "rewrite for Ford Foundation style".
- **Purpose**: Extract linguistic and thematic patterns from a funder's published priorities, past awards, and (if available) past winning proposals; rewrite an existing draft into that register; produce a diff and a tone-shift log. Playbook §2.5.
- **SKILL.md outline**: what constitutes a voice brief → intensity enum (low/med/high) → the ethical line ("adopting vocabulary" vs. "misrepresenting values") from playbook §2.5 → diff format → preserve_claims discipline.
- **References**:
  - `references/tone-pattern-analysis.md`.
  - `references/ethical-lines.md` — explicit "do not drift from mission" guidance.
  - `references/funder-corpus-sources.md` — how to gather priorities (annual report, 990-PF grants table, program officer talks).
- **Examples**: `examples/voice-brief-ford.md`, `examples/voice-brief-hrsa.md`, `examples/tone-adaptation-before-after.md`.
- **Scripts**:
  - `scripts/funder_corpus_indexer.py` — build a simple retrieval index over a funder corpus.
  - `scripts/tone_shift_diff.py` — render a readable diff with justifications.
- **Depends-on**: `organizational-knowledge-base` (funder profiles).
- **Produces**: `VoiceBrief`, `AdaptedDraft`.
- **HITL gate**: ED review of diff before replacing draft.

### 5.7 `peer-review-simulation`

- **Triggers**: "peer review", "simulate a reviewer", "score this draft", "adversarial review".
- **Purpose**: Two-persona adversarial review against the funder's published rubric. Playbook §2.9 + §3.2 pattern 3.
- **SKILL.md outline**: persona enum (`skeptical_federal_po`, `generous_foundation_reviewer`, `custom`) → memo format (per-criterion score, quoted passages, prioritized revision list) → running twice (once per persona) is default → no approval gate.
- **References**:
  - `references/reviewer-personas.md`.
  - `references/scoring-calibration.md` — how to interpret 1-5 vs. 1-100 scales.
- **Examples**: `examples/federal-review-memo.md`, `examples/foundation-review-memo.md`.
- **Scripts**: `scripts/rubric_score.py`.
- **Depends-on**: `rfp-analysis`.
- **Produces**: `ReviewMemo`.
- **HITL gate**: none; informational.

### 5.8 `compliance-reporting`

- **Triggers**: "SF-425", "NCCPR", "HRSA progress report", "SAMHSA block grant report", "foundation final report", "quarterly grant report", "compliance narrative".
- **Purpose**: Generate the required narrative for federal and foundation reports from program data, Notice of Award, logic model, and prior period's report. Playbook §2.6.
- **SKILL.md outline**: template enum (`HRSA_NCCPR`, `SAMHSA_block_grant`, `SF-425_federal_financial`, `custom_foundation`) → never invent numbers rule → variance-explanation discipline → Plain Writing Act + Section 508 flags for federal.
- **References**:
  - `references/hrsa-nccpr.md` — fields, page limits, common failure modes (playbook §2.6).
  - `references/samhsa-block-grant.md`.
  - `references/sf-425-ffr.md`.
  - `references/foundation-final-report-patterns.md`.
  - `references/plain-writing-act.md`.
  - `references/section-508.md`.
- **Examples**: `examples/hrsa-nccpr-sample.docx`, `examples/samhsa-block-grant-sample.docx`, `examples/foundation-final-report-sample.docx`.
- **Scripts**:
  - `scripts/variance_explainer.py` — given plan vs. actual outcomes, drafts allowed-but-unused variance language.
  - `scripts/section_508_lint.py` — image alt-text, heading structure, table headers.
- **Depends-on**: `docx`, `xlsx` (for embedded tables), `pii-deidentification` (always), `organizational-knowledge-base` (award + prior report), `outcome-framework-design`.
- **Produces**: `ComplianceReport`.
- **HITL gate**: program director and finance director joint sign-off.

### 5.9 `outcome-framework-design`

- **Triggers**: "M&E plan", "outcome framework", "measurement plan", "IRIS+ indicators", "HUD performance measures", "URS".
- **Purpose**: Propose indicators, data-collection instruments, cadence, disaggregation fields against a named indicator library. Playbook §2.7.
- **SKILL.md outline**: library enum (`IRIS+`, `HUD_performance`, `SAMHSA_URS`, `United_Way_PM`, `custom`) → capacity-level tuning (small / mid / large) → feasibility discipline ("will routinely propose indicators your program can't collect").
- **References**: `references/iris-plus.md`, `references/hud-performance-measures.md`, `references/samhsa-urs.md`, `references/united-way-pm.md`, `references/survey-instrument-patterns.md`.
- **Examples**: `examples/measurement-plan-housing.md`, `examples/measurement-plan-workforce.md`, `examples/pre-post-survey-template.xlsx`.
- **Scripts**: `scripts/indicator_feasibility_check.py` — given org capacity level + proposed indicators, flags over-reach.
- **Depends-on**: `logic-model-toc`, `organizational-knowledge-base`, `xlsx`.
- **Produces**: `MeasurementPlan`.
- **HITL gate**: evaluation lead approves feasibility.

### 5.10 `boilerplate-management`

- **Triggers**: "boilerplate", "canonical paragraph", "refresh our mission statement", "extract reusable blocks", "retrieve capacity statement".
- **Purpose**: Extract canonical paragraphs from a corpus, store them versioned in the OKB, retrieve and *adapt* them to a new proposal's word limits and funder priorities. Playbook §2.8.
- **SKILL.md outline**: extract / retrieve / update / version operations → tag schema → retrieve = adapt, not paste → quarterly staleness pass (unused 6+ months flagged).
- **References**:
  - `references/tagging-schema.md`.
  - `references/versioning-strategy.md`.
  - `references/adaptation-patterns.md` — how to compress a 400-word capacity block to 120 words without losing the fundable claims.
- **Examples**: `examples/sample-library/` (8 tagged blocks).
- **Scripts**:
  - `scripts/boilerplate_extractor.py` — scan a corpus, cluster, propose canonical blocks.
  - `scripts/boilerplate_retriever.py` — best-match with word-limit adaptation.
  - `scripts/boilerplate_diff.py` — compare a new version to the canonical.
  - `scripts/staleness_scanner.py` — flags blocks unused 6+ months or contradicting newer data.
- **Depends-on**: `organizational-knowledge-base`.
- **Produces**: `BoilerplateBlock[]`, updates to OKB.
- **HITL gate**: quarterly review UI for stale blocks; user accept on canonical updates.

### 5.11 `consistency-check`

- **Triggers**: "multi-funder consistency", "are our numbers consistent", "check for contradictions across applications", "consistency report".
- **Purpose**: Cross-reference factual claims (numbers served, outcomes rates, staff credentials, budget figures) across in-flight and recently-submitted proposals, flag contradictions and tonal inconsistencies. Playbook §2.10.
- **SKILL.md outline**: window default 12 months → claim types tracked → canonical-numbers SOP (resolve to OKB).
- **References**: `references/canonical-numbers-sop.md`, `references/tonal-inconsistency-patterns.md`.
- **Examples**: `examples/consistency-report.md`.
- **Scripts**:
  - `scripts/claim_extractor.py` — reused from `proposal-drafting` (symlink or shared module).
  - `scripts/contradiction_finder.py`.
- **Depends-on**: `organizational-knowledge-base`.
- **Produces**: `ConsistencyReport`.
- **HITL gate**: development director resolves each flag; resolution updates OKB canonical numbers.

### 5.12 `pii-deidentification`

- **Triggers**: "de-identify", "anonymize", "remove PII", "prepare beneficiary data for AI", any attempt to pass raw beneficiary data into a drafting skill.
- **Purpose**: Mandatory gate. No raw beneficiary data may reach drafting, tone, or review skills without passing through this one. Playbook §4.5.
- **SKILL.md outline**: prohibited-data-categories list → aggregation min size (default 10) → date-shifting → geo-generalization (ZIP3, county, state) → what this skill **will not** handle (HIPAA-covered, FTI, FAFSA, FERPA — those route to human-only workflow).
- **References**:
  - `references/prohibited-data-categories.md`.
  - `references/hipaa-safe-harbor.md`.
  - `references/federal-tax-info-rules.md`.
  - `references/fafsa-data-rules.md`.
  - `references/nten-policy-template.md`.
- **Examples**: `examples/raw-intake.csv` → `examples/deidentified.csv` with a `deidentification_log.json` beside it.
- **Scripts**:
  - `scripts/deidentify.py` — k-anonymity ≥ 10, date-shifting, geo-generalization, direct-identifier strip.
  - `scripts/deidentify_validate.py` — re-checks output satisfies declared k-anonymity.
  - `scripts/prohibited_data_detector.py` — pattern-matches SSN, A-numbers, Medicaid IDs, DOB, refuses processing.
- **Depends-on**: none.
- **Produces**: `DeidentifiedDataset` + `DeidentificationLog`.
- **HITL gate**: mandatory. Hook (see §8) blocks drafting tools from reading any dataset that does not have a paired `deidentification_log.json`.

### 5.13 `funder-policy-compliance`

- **Triggers**: "NIH disclosure", "AI use disclosure", "funder AI policy", "NOT-OD-25-132", "Wellcome AI policy", "Horizon Europe AI", "do we need to disclose AI".
- **Purpose**: Per-funder policy-aware disclosure handling and append-only audit log of AI actions per application. Playbook §4.3, §4.6.
- **SKILL.md outline**: funder policy enum (permissive / disclosure-required / restrictive / nih-style) → per-funder action map → append-only log format → disclosure-paragraph generator → the refusal case (NIH substantive drafting).
- **References**:
  - `references/nih-not-od-25-132.md`.
  - `references/nih-not-od-23-149.md` — peer review confidentiality.
  - `references/nsf-policy.md`.
  - `references/neh-policy.md`.
  - `references/doe-policy.md`.
  - `references/wellcome.md`.
  - `references/horizon-europe.md`.
  - `references/private-foundation-patterns.md`.
- **Examples**: `examples/nih-disclosure-log.jsonl`, `examples/wellcome-disclosure-paragraph.md`.
- **Scripts**:
  - `scripts/disclosure_log.py` — append-only log, one record per tool-use event.
  - `scripts/disclosure_paragraph.py` — emits the funder-specific disclosure paragraph.
  - `scripts/policy_refresh.py` — scheduled check against a monitored set of policy URLs (reports diffs; does not auto-apply).
- **Depends-on**: `organizational-knowledge-base` (funder profiles).
- **Produces**: `DisclosureLog`, `DisclosureParagraph`.
- **HITL gate**: ED / authorizing-official co-signature on the disclosure log before submission.

---

## 6. Agents

Each agent lives in `agents/<name>.md` with plugin-dev-style frontmatter (`name`, `description` with `<example>` blocks, `model`, `color`, `tools`) and a system prompt.

| Agent | Role | Orchestrates |
|---|---|---|
| `grant-drafting-agent` | End-to-end from RFP to submission-ready package | rfp-analysis → funder-policy-compliance (start-session) → organizational-knowledge-base → proposal-drafting (per section) → logic-model-toc → outcome-framework-design → budget-narrative → funder-tone-adaptation → peer-review-simulation → consistency-check → funder-policy-compliance (finalize) |
| `compliance-reporting-agent` | End-of-period reports | pii-deidentification → outcome-framework-design (pull current period) → compliance-reporting → docx (render) |
| `boilerplate-curator-agent` | Monthly scheduled health scan | boilerplate-management (extract + staleness) → organizational-knowledge-base (propose updates) |
| `proposal-reviewer-agent` | Pre-submission gate | peer-review-simulation → consistency-check → funder-policy-compliance (disclosure log complete?) → pii-deidentification-validate (no raw PII shipped?) |
| `plugin-validator` | Ships-clean plugin checks (manifest, trigger quality, references exist, scripts executable) | reused pattern from plugin-dev |
| `skill-reviewer` | Per-skill review for progressive-disclosure discipline | reused pattern from plugin-dev |

Each agent's system prompt must explicitly pause at the HITL gates named in §5.

---

## 7. Commands

One-per-capability, plus a master workflow modeled on `/plugin-dev:create-plugin`:

| Command | One-line |
|---|---|
| `/grantwriter:new` | Initialize a new opportunity from an RFP URI |
| `/grantwriter:extract` | Requirements map only |
| `/grantwriter:draft` | Single section or all sections |
| `/grantwriter:review` | Peer-review simulation (persona flag) |
| `/grantwriter:logic-model` | Generate logic model + ToC |
| `/grantwriter:budget-narrative` | Reconcile + draft |
| `/grantwriter:adapt` | Funder-tone adaptation |
| `/grantwriter:consistency` | Multi-funder consistency report |
| `/grantwriter:boilerplate` | Extract / retrieve / update |
| `/grantwriter:disclosure` | Render disclosure log + paragraph |
| `/grantwriter:report` | Compliance report build |
| `/grantwriter:deidentify` | Run PII gate |
| `/grantwriter:create` | **Master workflow**, 8-phase, mirrors `/plugin-dev:create-plugin`: Discovery → OKB bootstrap → RFP import → Design → Draft → Reconcile/Review → Disclose → Submit-ready package |

Each command file has YAML frontmatter (`description`, `argument-hint`, `allowed-tools`) and a markdown body describing the step-by-step behavior. The master workflow calls the relevant skills and agents, pausing at every HITL gate.

---

## 8. Hooks

`hooks/hooks.json` enforces two invariants:

1. **PII gate** — `PreToolUse` hook on any drafting tool (`proposal-drafting`, `funder-tone-adaptation`, `peer-review-simulation`, `compliance-reporting`) checks that any file path matching `beneficiary|client|patient|case|intake` arrives with a sibling `deidentification_log.json` within the last 24 hours. If not, block with remediation message pointing at `/grantwriter:deidentify`.
2. **Disclosure log append-only** — `PostToolUse` hook on every `grantwriter:*` tool appends one structured event (tool_name, skill, section, user, timestamp, funder_ref) to the active application's disclosure log.

Implementation pattern: prompt-based hooks preferred (from plugin-dev hook-development skill), with command hooks for the deterministic file-existence check.

---

## 9. Manifest (`.claude-plugin/plugin.json`)

Target shape (expand as plan-mode scaffolds). Extends MCP plugin conventions with the grant-specific `safety_label` block from playbook §6.5.

```json
{
  "name": "grantwriter",
  "version": "0.1.0",
  "description": "Grant-writing toolkit for Claude Code — skills, agents, and commands for drafting, budgeting, compliance reporting, boilerplate curation, and funder-policy-aware disclosure.",
  "author": { "name": "grantvine", "email": "<fill>" },
  "category": "grant_writing",
  "subcategories": ["drafting", "budget_narrative", "compliance_reporting", "logic_model", "outcome_measurement", "disclosure"],
  "reuses_skills": ["docx", "xlsx", "pptx", "pdf"],
  "requires": {
    "okb": { "kind": "organizational_knowledge_base", "min_schema_version": "1.0" }
  },
  "safety_label": {
    "pii_handling": { "accepts_raw_pii": false, "requires_deidentification": true },
    "data_residency": ["us", "eu"],
    "training_on_your_data": false,
    "funder_policy_compliance": [
      "nsf_disclosure",
      "neh_acknowledge",
      "horizon_europe_disclosure",
      "wellcome_disclosure"
    ],
    "not_compliant_with": ["nih_substantive_drafting"],
    "audit_log_emitted": true
  }
}
```

`plugin-validator` agent enforces shape + required fields.

---

## 10. Prior art to fold in (do this first in plan mode)

Plan mode should open these tabs before touching `SKILL.md` drafts:

1. `https://github.com/anthropics/claude-plugins-official/tree/main/plugins/plugin-dev` — the structural model. Clone or fetch `plugins/plugin-dev/skills/skill-development/SKILL.md` and use it as the authoring manual.
2. `https://github.com/anthropics/skills/tree/main/skills/docx|xlsx|pptx|pdf` — the reused document skills. Do not fork, just reference by name.
3. Playbook sections to translate into references:
   - §2.1 → `rfp-analysis/references/evaluation-rubric-patterns.md` + `federal-compliance-reference.md`.
   - §2.3 → `logic-model-toc/references/*`.
   - §2.6 → `compliance-reporting/references/hrsa-nccpr.md`, `samhsa-block-grant.md`, `sf-425-ffr.md`.
   - §2.7 → `outcome-framework-design/references/iris-plus.md` and siblings.
   - §3.2 (three prompt patterns) → distribute as `examples/` across `rfp-analysis`, `proposal-drafting`, `peer-review-simulation`.
   - §4.1 → `proposal-drafting/references/deficit-framing-avoidance.md`.
   - §4.3 → `funder-policy-compliance/references/*`.
   - §4.5 → `pii-deidentification/references/*`.
   - §6.7 → `organizational-knowledge-base/references/okb-schema.md`.
4. Candid / TechSoup / GivingTuesday survey data cited in playbook — light-touch references only; do not re-fetch verbatim, link out.

---

## 11. Progressive-disclosure budget per skill

A reminder of the plugin-dev ceilings. Plan mode should enforce per skill:

| Layer | Target size | Always loaded? |
|---|---|---|
| Metadata (frontmatter `name`+`description`) | ~100 words | yes |
| SKILL.md body | 1,500–2,000 words, hard cap 3,000 | on trigger |
| Each `references/*.md` | 2,000–5,000 words, OK to go to 8,000 | on demand |
| `examples/*` | however long the artifact needs | on demand |
| `scripts/*.py` | keep each under ~200 lines; factor larger logic into modules | executed, rarely read |

If a SKILL.md exceeds 3,000 words, that content moves to `references/` before merge.

---

## 12. Acceptance criteria for plan mode

A plan is ready to execute when every item below is specified with file paths and (where applicable) function signatures. No new file content beyond scaffolding — leave the prose to implementation.

1. Every skill in §5 has: `SKILL.md` frontmatter + section headers; `references/*.md` filenames; `examples/*` filenames; `scripts/*.py` signatures with docstrings.
2. Each `scripts/*.py` signature names inputs, outputs, and error modes. Python, Mac-friendly, zsh-runnable, no Windows-isms. CLI entry via `python -m` or direct invocation.
3. Every agent in §6 has frontmatter + at least two `<example>` blocks in the description + a system-prompt outline that names the HITL gates.
4. Every command in §7 has `description`, `argument-hint`, `allowed-tools`, and a 5–10-line behavioral outline.
5. `hooks/hooks.json` validates against the plugin-dev hook-schema validator.
6. `plugin.json` validates against the schema in §9 and includes the `safety_label` block.
7. `plugin-validator` passes.
8. `skill-reviewer` passes on every skill.
9. At least one end-to-end dry-run script in `scripts/e2e-dryrun.sh` that:
   1. Runs `rfp-analysis` on `examples/sample-hrsa-nofo.pdf`.
   2. Passes the output through `organizational-knowledge-base` with the sample OKB.
   3. Drafts one section via `proposal-drafting`.
   4. Reconciles a budget via `budget-narrative`.
   5. Runs `peer-review-simulation`.
   6. Emits a `funder-policy-compliance` disclosure log.
   7. Asserts `plugin-validator` clean.
10. README has a "How this composes with `docx` / `xlsx` / `pptx` / `pdf`" section spelling out the delegation.

---

## 13. Out of scope for v0.1

- Grant discovery and prospecting (explicit non-goal per playbook §0).
- CRM / accounting / grants-management connectors (e.g., Fluxx, Submittable, Salesforce NPC). These are separate MCP servers referenced by the `organizational-knowledge-base/references/storage-adapters.md` file; do not build them in v0.1.
- Live funder-policy scraping. `funder-policy-compliance/scripts/policy_refresh.py` reports diffs only; v0.1 ships with a pinned snapshot.
- An authoring UI. All v0.1 surfaces are CLI commands + Claude Code.
- Public marketplace distribution. v0.1 installs via `cc --plugin-dir ./grantwriter`.

---

## 14. Plan-mode prompt (paste verbatim to Claude Code in plan mode)

> You are designing the implementation plan for a Claude Code plugin named `grantwriter`. The full technical brief lives at `/Users/mattfili/Dev/npo/grantvine_npo/grantwriter-plugin-handoff.md` — open it first and treat it as authoritative. Supporting domain material is in `/Users/mattfili/Dev/npo/grantvine_npo/draft-grantwriting-plugin.md`; the research prompt is in `/Users/mattfili/Dev/npo/grantvine_npo/nonprofit-ai-deep-research-prompt.md`.
>
> The target plugin structure, conventions, per-skill scope cards, agent roster, commands, hooks, and manifest shape are all specified in the handoff doc. Your job is to produce a step-by-step plan that:
>
> 1. Scaffolds the directory layout in §3 exactly.
> 2. Drafts every `SKILL.md` to plugin-dev conventions in §4 (third-person frontmatter with quoted triggers, imperative-form body, 1,500–2,000 words).
> 3. Populates each skill's `references/`, `examples/`, and `scripts/` per the scope cards in §5.
> 4. Implements the six agents in §6 using the frontmatter + system-prompt pattern from plugin-dev. Reuse plugin-dev's `plugin-validator` and `skill-reviewer` patterns (adapt, don't fork).
> 5. Defines the 13 commands in §7.
> 6. Wires the hooks in §8 with prompt-based hooks where possible and command hooks for deterministic checks.
> 7. Writes the manifest in §9 and validates it.
> 8. Produces the end-to-end dry-run script in acceptance criterion §12.9.
>
> Reuse the upstream Anthropic skills `docx`, `xlsx`, `pptx`, and `pdf` (from `https://github.com/anthropics/skills`) verbatim as file-I/O primitives — do not fork them, do not re-derive their knowledge, delegate explicitly.
>
> Constraints:
> - Python + SQL server-side where scripting is needed; Mac-friendly, zsh-runnable; no Windows assumptions.
> - No emojis in any file produced.
> - TypeScript / React output is not expected; if any appears (e.g., a future `pptxgenjs.md` helper), comment inline.
> - Federal-policy handling in `funder-policy-compliance` ships with a pinned snapshot; do not attempt live scraping in v0.1.
> - Do not invent funder names, grant amounts, or outcomes data in `examples/`; either use the sample OKB from `organizational-knowledge-base/examples/sample-okb/` or clearly mark fictional placeholders.
>
> Before you output the plan, verify: directory layout matches §3 file-for-file; every scope card in §5 appears in the plan with references, examples, and scripts enumerated; acceptance criteria in §12 are each explicitly addressed. Output the plan as a numbered list with file paths and brief per-step descriptions. Stop when the plan is complete — do not begin implementing.
