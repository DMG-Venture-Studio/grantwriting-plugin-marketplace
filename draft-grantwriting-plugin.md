# AI for Nonprofit Grant Writing & Narrative: A Practitioner's Playbook and Plugin Architecture Spec

*Prepared April 2026 — for nonprofit EDs, development staff, and the technical teams building MCP-based plugins for them*

---

## Executive Summary

Grant writing is the single most labor-intensive, burnout-prone, and revenue-critical function in most U.S. nonprofits. Between federal and private grant makers, roughly **$1.5 trillion flows through grants annually** ([Stanford Social Innovation Review](https://ssir.org/articles/entry/grant-writing-infrastructure)), yet the national success rate on proposals hovers around **10%**, foundation grants typically require **15–20 hours** to draft, and federal grants can exceed **100 hours** ([FreeWill](https://www.nonprofits.freewill.com/resources/blog/nonprofit-grant-writing)). Against this backdrop, **92% of nonprofits now use some form of AI** and roughly **25% specifically use it for grant writing** ([TechSoup](https://blog.techsoup.org/posts/what-ai-means-for-nonprofits-in-2025-insights-from-the-ai-benchmark-report); [NonProfit PRO](https://www.nonprofitpro.com/article/nonprofit-ai-adoption-hits-92-but-only-7-see-major-impact/)) — but only **7% report "major" impact**, and **76% still lack an AI strategy** ([TechSoup](https://blog.techsoup.org/posts/what-ai-means-for-nonprofits-in-2025-insights-from-the-ai-benchmark-report)).

This report maps the authoring side of the grant lifecycle — drafting, logic modeling, budget narratives, funder tone adaptation, compliance reports, outcome frameworks, boilerplate management, peer-review simulation, multi-funder consistency — and translates each into a concrete 90-day-implementable workflow, a risk model, and a plugin/agent architecture for an MCP marketplace. It deliberately **excludes grant discovery, prospecting, and analytics**; the focus is on what happens after the RFP hits your desk.

The headline for EDs: AI will not write winning grants for you, but an organized AI-assisted workflow can **cut drafting time 30–70%**, turn boilerplate into a managed asset instead of a file-drawer mess, and let a 1-person shop punch at the weight of a 3-person development team — *provided* you install the right guardrails around disclosure, bias, PII, and funder policy compliance, especially for federal applications.

The headline for plugin builders: the marketplace opportunity is not another monolithic "AI grant writer" (Grantable, Grant Assistant, Grantboost, Fundwriter.ai already occupy that space). It is a **composable suite of MCP skills** — `extract_rfp_requirements`, `generate_logic_model`, `score_draft_against_criteria`, `adapt_tone_to_funder`, `generate_compliance_report` — that plug into the nonprofit's existing CRM, grants management system, accounting system, and document stores, with a shared **Organizational Knowledge Base (OKB)** data model that every plugin reads from and writes to.

---

## 1. Current State: How Nonprofits Write Grants Today

### 1.1 The three scale tiers

**Small nonprofits (<$500K budget, 1–5 staff).** Grant writing is almost always done by the Executive Director, sometimes a part-time development consultant, occasionally a program manager double-hatted into fundraising. There is rarely a dedicated CRM; proposals live in Google Docs or Word, tracked on a spreadsheet. Boilerplate is whatever was written last time, copy-pasted and lightly edited. The ED writes the needs statement, program description, logic model, and budget narrative in one frantic weekend before the deadline. Development staff turnover at small nonprofits averages **16–18 months**, so institutional memory evaporates regularly ([SSIR](https://ssir.org/articles/entry/grant-writing-infrastructure)).

**Mid-size nonprofits ($500K–$5M, 5–50 staff).** These organizations typically have a Development Director or a single dedicated Grant Writer, often sharing time with event fundraising and individual donor work. They use lightweight grant management software — **GrantHub, Foundant GLM, Instrumentl** — alongside a primary CRM (Bloomerang, Little Green Light, DonorPerfect, or a pared-down Salesforce Nonprofit Cloud instance). They maintain a shared-drive "grant readiness folder" with 501(c)(3) letter, audited financials, board list, and some boilerplate. Program and finance staff contribute piecemeal and are often pulled in at the last minute rather than as strategy coauthors ([SSIR](https://ssir.org/articles/entry/grant-writing-infrastructure)).

**Large nonprofits ($5M+, 50+ staff).** Dedicated grants teams of 2–10 people, often with subject-matter specialists, a grants accountant, and external consultants retained for federal proposals. They use enterprise platforms — **Fluxx, Submittable, SurveyMonkey Apply, Foundant GLM** — integrated with Salesforce Nonprofit Cloud or NetSuite, and they typically run a proposal calendar tied to a strategic funding plan. They have real logic models, theories of change, formal M&E frameworks, and outcomes dashboards (sometimes on Tableau, Power BI, or specialty tools like UpMetrics, the same platform Ford Foundation uses to track grantee outcomes ([Inside Philanthropy](https://www.insidephilanthropy.com/home/2021-12-1-fords-using-ai-powered-software-to-evaluate-impact-what-do-such-tech-tools-mean-for-grantees))).

### 1.2 The typical workflow, RFP to submission

A mid-size nonprofit's workflow looks like this in practice:

1. **RFP/NOFO received** (often 30–60 days before deadline).
2. **Go/no-go decision** — usually informal, based on ED gut + program fit.
3. **Requirements extraction** — manually reading 20–90 pages, making a checklist.
4. **Kickoff meeting** with program staff to draft concept.
5. **Narrative drafting** — multiple sections (need statement, program description, logic model, evaluation plan, sustainability, org capacity).
6. **Budget construction** — finance pulls a spreadsheet; program staff allocate; budget narrative is often written last and rushed.
7. **Internal review** — ED, sometimes board chair.
8. **Compliance check** — formatting, word limits, attachments, SAM.gov registration, UEI number.
9. **Submission** (Submittable, Grants.gov, funder portal).
10. **Post-award compliance** — quarterly/semi-annual progress reports, Federal Financial Report (SF-425), final report.

### 1.3 Common failure modes

- **Missed deadlines** when a staff member with the portal password is unreachable ([SSIR](https://ssir.org/articles/entry/grant-writing-infrastructure) documents exactly this scenario).
- **Boilerplate fatigue** — mission and org-description paragraphs that haven't been refreshed in three years and no longer match the strategic plan.
- **Inconsistent organizational narratives** across simultaneous applications — the "we served 3,200 people" paragraph in one proposal quietly becomes "over 3,500 families" in another.
- **Outcomes-data gaps** — program staff track attendance but not outcomes; grant writers invent plausible "90% of participants improved" claims under deadline pressure.
- **Budget-narrative misalignment** — the budget lists $40,000 for "program supplies" but the narrative talks about staff training; reviewers notice.
- **Federal-application inexperience** — SSIR reports advisors being asked to help with federal grants "written by individuals with no experience in federal grants — and due in two days' time" ([SSIR](https://ssir.org/articles/entry/grant-writing-infrastructure)).

### 1.4 The grant consultant market

Freelance grant writers typically charge **$75–$150/hour** or **$1,500–$10,000 per proposal**, with federal proposal specialists commanding **$10,000–$50,000**. The market is fragmented, with no national competency standard; the Grant Professionals Association offers retrospective credentialing based on prior wins ([SSIR](https://ssir.org/articles/entry/grant-writing-infrastructure)). Consultants solve the capacity problem but introduce their own: they rotate through many clients, so organizational voice gets homogenized; they rarely stay for post-award compliance; and their deliverables usually don't feed back into the nonprofit's reusable knowledge base.

### 1.5 Current tools and their gaps

| Tool | Category | What it does well | What it doesn't |
|---|---|---|---|
| Word / Google Docs | Drafting | Universal, collaborative | No structured boilerplate, no version control of "canonical" paragraphs |
| Submittable / Fluxx | Application portals | Funder-required submission | One-way; text typed here is lost to the org |
| GrantHub / Foundant GLM | Grant lifecycle management | Tracks deadlines, documents | Weak on AI drafting; doesn't touch narrative quality |
| Instrumentl | Discovery + some writing | Funder database, "Apply" module | Discovery-first product; writing is secondary |
| CRMs (Salesforce NPC, Bloomerang, LGL) | Relationship data | Donor/funder history | Rarely integrated with narrative tools |

The structural gap: **none of these tools own the authoring knowledge base**. Every proposal recreates context from scratch.

---

## 2. AI Opportunity Map

For each capability below, I specify the **input → AI task → output → human checkpoint**. All are implementable in 90 days with generally available LLMs (Claude, GPT-4 class, Gemini) plus a retrieval layer.

### 2.1 RFP / NOFO analysis and requirements extraction

**Input**: Full RFP or NOFO PDF (often 20–90 pages), plus the nonprofit's eligibility data (EIN, state, service area, budget size, 501(c)(3) status).

**AI task**: Parse the document; extract (a) eligibility criteria, (b) required sections with word/page limits, (c) evaluation criteria with point weights, (d) compliance requirements (SAM.gov, UEI, audit, indirect cost rate, Section 508, Plain Writing Act compliance for federal), (e) deadlines and milestones, (f) attachments required, (g) unusual or high-risk clauses.

**Output**: A structured JSON + Markdown "requirements map" — a checklist, a reverse-chronological timeline, a word-budget per section, and a scoring rubric mirror.

**Human checkpoint**: Grant writer reviews and confirms the eligibility summary and flags anything ambiguous. This takes 15 minutes instead of 3 hours.

**Scale applicability**: All three tiers. Highest ROI for small nonprofits, because the ED's read-and-summarize time is the binding constraint.

### 2.2 Proposal narrative drafting

**Input**: RFP requirements map + the Organizational Knowledge Base (mission, theory of change, program descriptions, past outcomes, staff bios, financial data, boilerplate) + the specific program being pitched + any prior successful proposal to this funder.

**AI task**: Generate first drafts section by section, calibrated to word limits, using organizational context rather than generic language. Multiple tools now do this: **Grantable** advertises an "AI coworker that already knows your org, your past proposals, and what the funder is looking for"; **Grant Assistant** (FreeWill) is trained on over 7,000 successful proposals and claims up to **70% reduction in writing time**; **Grantboost** processes over 3.5M words monthly for 5,000+ grant writing teams ([Grantable](https://grantable.co/); [Grant Assistant](https://www.grantassistant.ai/); [Grantboost](https://www.grantboost.io/blog/Best-AI-Tools/)). Pets for Patriots, using Grant Assistant, reported an **80–90% reduction** in proposal time and won a $30,000 grant in their first month ([FreeWill](https://www.nonprofits.freewill.com/resources/blog/ai-grant-writing-tools)).

**Output**: Section-by-section drafts in the funder's requested format.

**Human checkpoint**: Section-level editor review — the hardest-to-automate sections (needs statement, story/impact section) always require human voice infusion. Read every paragraph aloud; as one practitioner guide puts it, this is the fastest way to identify where voice shifts from yours to an AI's ([The Science Talk](https://thesciencetalk.com/news/ai-grant-writing-european-funders-risks-disclosure/)).

### 2.3 Logic model and theory of change generation

A **logic model** maps inputs → activities → outputs → outcomes → impact for a specific program; a **theory of change** is the broader causal narrative explaining *why* those activities should produce that change ([Prosper Strategies](https://prosper-strategies.com/difference-between-a-nonprofit-theory-of-change-and-a-logic-model/); [La Piana Consulting](https://www.lapiana.org/theory-of-change-or-a-logic-model/)). Most nonprofits conflate the two, and most produce logic models that get filed after award and never revisited ([Sopact](https://www.sopact.com/guides/nonprofit-logic-model)).

**Input**: Program description (2–4 paragraphs), target population, evidence base if any, desired long-term outcome.

**AI task**: Generate a five-column logic model draft and a parallel theory-of-change narrative with named assumptions at each causal link. Sopact's framing is apt: "AI-native tools have collapsed the cost of framework extraction ... from months to seconds; the bottleneck has moved from building the framework to collecting the right data" ([Sopact](https://www.sopact.com/use-case/theory-of-change)).

**Output**: (a) a logic model table/diagram, (b) a ToC narrative with explicit assumptions, (c) a draft measurement plan with outcome indicators.

**Human checkpoint**: Program staff must validate the assumptions — this is where AI will hallucinate "evidence-based" links that don't apply to your population. A good pattern from Synaptic Labs' workflow: have the AI brainstorm inputs → activities → outputs, then critique whether each outcome truly flows from the stated activities ([Synaptic Labs](https://blog.synapticlabs.ai/supercharge-your-nonprofits-logic-model-creation-with-chatgpt/nonprofits)).

### 2.4 Budget narrative writing

**Input**: Line-item budget spreadsheet + program narrative + funder's cost principles (e.g., 2 CFR 200 for federal) + organization's federally negotiated indirect cost rate if applicable.

**AI task**: Generate the prose justification linking each line item to a program activity, flagging unallowable costs, checking indirect-cost calculations, and ensuring the math reconciles.

**Output**: A budget narrative with every line item justified and cross-referenced to the program narrative.

**Human checkpoint**: Finance officer reviews reconciliation. This is the place where "budget-narrative misalignment" errors get caught. The AI is good at prose; it is genuinely bad at arithmetic — always have it show work and verify.

### 2.5 Funder tone/style adaptation

**Input**: Target funder's published priorities, past award announcements, annual report language, program officer communications, and any available past winning proposals to that funder.

**AI task**: Extract linguistic and thematic patterns — does the funder talk about "systems change" or "direct service"? "Beneficiaries" or "community members"? "Evidence-based" or "culturally responsive"? Then rewrite existing draft in that register.

**Output**: A tone-matched draft and a "voice brief" documenting the patterns for future applications.

**Human checkpoint**: The ED or development director checks that tone-matching hasn't crossed into misrepresentation. There is an ethical line between adopting a funder's vocabulary and implying values the organization doesn't hold.

### 2.6 Compliance narrative for grant reporting

This is a severely underserved AI application. Federal reporting requirements are structured and repetitive: HRSA requires an annual SF-425 Federal Financial Report, plus Noncompeting Continuation Progress Reports (NCCPR) covering "performance reporting, measurements of success and challenges, budget information, and evidence of compliance with Notice of Award terms and conditions" ([HRSA](https://www.hrsa.gov/grants/manage-your-grant/reporting-requirements)). SAMHSA block-grant recipients must report whether each annual performance target was "Achieved" or "Not Achieved" with detailed remediation narrative if not ([SAMHSA](https://www.samhsa.gov/sites/default/files/grants/fy22-23-mhbg-report.pdf)).

**Input**: Program data (attendance, outcomes, demographic breakdowns, expenditures), the original Notice of Award terms, the logic model, and the prior period's report.

**AI task**: Generate the required narrative sections — implementation report, progress toward goals, challenges, expenditure explanation — mapped to the funder's exact report template. For federal grants, enforce Plain Writing Act compliance and Section 508 accessibility.

**Output**: A draft compliance report ready for program director review.

**Human checkpoint**: Program director verifies every number; finance verifies expenditure figures against the general ledger. *Never* let AI write outcome numbers; always let it write around numbers you supply.

### 2.7 Outcome measurement framework design

**Input**: Program theory of change + funder's required outcome indicators (if specified) + relevant indicator libraries (IRIS+, HUD performance measures, SAMHSA URS, United Way performance measures).

**AI task**: Propose a measurement plan — baseline, interim, and endline indicators; data collection instruments (pre/post surveys, attendance sheets, case notes); data collection cadence; disaggregation requirements.

**Output**: An M&E plan, draft survey instruments, and a data-dictionary mapping each indicator to a collection method.

**Human checkpoint**: Evaluation lead or program director confirms feasibility — AI will routinely propose indicators your program can't actually collect at your capacity level.

### 2.8 Boilerplate management and versioning

**Input**: All past proposals, marketing materials, annual reports, audit reports, strategic plan, staff bios, board list.

**AI task**: Extract "canonical" paragraphs for each standard need (organizational description, capacity statement, DEI statement, financial health narrative, past performance narrative), store them in a versioned library, and when a new proposal drafts, pull and **adapt** — not just paste — the right block to fit the funder's word limit and priorities.

**Output**: A boilerplate library with metadata: date last updated, source proposal, word count, funder-type tags, DEI/compliance tags.

**Human checkpoint**: Quarterly review to retire stale blocks; annual alignment with strategic-plan language.

This capability alone delivers the single highest ROI for mid-size organizations because it removes the "copy from last year's proposal" failure mode.

### 2.9 Peer review simulation

**Input**: Full draft proposal + the funder's published evaluation criteria (scoring rubric).

**AI task**: Play a skeptical reviewer. Score the draft against each criterion, flag weak sentences, identify missing evidence, note internal inconsistencies, and rank-order revisions by impact on score.

**Output**: A reviewer-simulation memo — section scores, specific quotes with critiques, prioritized revision list.

**Human checkpoint**: This is pure augmentation — no approval needed, just act on the recommendations you agree with. Best practice is to run this simulation twice: once with a "generous reviewer" persona, once with a "skeptical program officer" persona.

### 2.10 Multi-funder narrative consistency

**Input**: All in-flight and recently-submitted proposals (last 12 months).

**AI task**: Cross-reference factual claims — numbers served, outcomes rates, budget figures, staff credentials — and flag contradictions. Also check whether tone across simultaneous applications tells a coherent story (e.g., one proposal emphasizes direct service, another emphasizes advocacy, but both should be consistent with the strategic plan).

**Output**: A consistency report highlighting discrepancies for resolution.

**Human checkpoint**: Development director reconciles to the "canonical" numbers in the OKB.

This is largely absent from current commercial tools and is a natural fit for an MCP plugin that reads from all connected systems.

---

## 3. Implementation Playbook

### 3.1 A 90-day adoption roadmap by tier

**Small nonprofits (Days 1–90):**
- **Week 1–2**: Pick one tool. The realistic choice is **ChatGPT Team or Claude Pro ($20–25/user/mo)** plus a custom GPT / Project with your organization's context. Alternative: a specialized entry-tier tool (Grantable nonprofit plan is $25/mo for orgs under $500K budget; Grantboost Pro is $19.99/mo) ([Grantable](https://grantable.co/); [Instrumentl](https://www.instrumentl.com/blog/best-ai-for-grant-writing)).
- **Week 3–4**: Build your OKB v0 — one Google Doc or Notion page with mission, three program descriptions, two years of outcomes, board list, staff bios, 501(c)(3) letter, latest audit, and your best five boilerplate paragraphs.
- **Week 5–8**: Apply AI to one live proposal end-to-end. Time yourself. Compare to your historical baseline.
- **Week 9–12**: Use AI on the next compliance report due. Build the "funder profile" document (tone notes, past submissions, program officer) for your top three funders.

**Mid-size nonprofits (Days 1–90):**
- **Weeks 1–3**: Board-approved AI use policy (use NTEN's Generative AI Use Policy Template as a starting point ([NTEN](https://www.nten.org/learn/resource-hubs/artificial-intelligence))). Identify 1 AI champion on development staff.
- **Weeks 4–6**: Select a specialized platform (Grantable, Grant Assistant, Grantboost, or Fundwriter.ai) OR a general-purpose workspace (Claude Projects, ChatGPT Enterprise) + a structured prompt library. Budget: **$300–$1,200/year** for specialized tools; **$600–$3,000/year** for enterprise general-purpose.
- **Weeks 7–10**: Migrate boilerplate into the platform's "content library" (Grantable's Smart Content Library, Grant Assistant's suggestion engine, or your own Notion/SharePoint). Catalog past 5 years of proposals.
- **Weeks 11–13**: Integrate with existing grants-management tool (GrantHub, Foundant, Instrumentl) where APIs exist. Train all development and program staff on what AI can and cannot be used for, and the mandatory disclosure rules for any federal applications.

**Large nonprofits (Days 1–90):**
- **Weeks 1–4**: Form an AI governance committee (development, program, finance, IT, compliance, legal). Inventory all systems that touch grant writing. Sign enterprise agreements with an AI vendor that commits to not training on your data (Grant Assistant explicitly advertises this; Claude for Work and ChatGPT Enterprise both offer it).
- **Weeks 5–8**: Build a proper OKB — typically a retrieval-augmented layer over SharePoint/Google Drive + Salesforce NPC + financial system. Integrate with Fluxx or Submittable via API.
- **Weeks 9–13**: Pilot on one program team or one federal opportunity. Define KPIs. Establish audit logging for every AI-assisted federal proposal — under NIH's NOT-OD-25-132 policy, **substantially AI-developed applications "will not be considered original ideas of applicants and will not be funded"**, and NIH uses AI detection software, with post-award detection potentially triggering misconduct referrals ([NIH](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html); [Utah.edu](https://ai.utah.edu/blog/posts/2025/nih-ai-grant-proposals.php)).

### 3.2 Prompt patterns that work

Three patterns separate serviceable from excellent output:

**Pattern 1: The grounded requirements map.**
```
Role: You are a federal grants compliance specialist.
Input: [attached: NOFO PDF]
Task: Produce (1) an eligibility checklist with yes/no/unclear for each criterion, given our org profile below; (2) a required-sections table with word limits, evaluation criteria, and point weights; (3) a reverse-chronological milestone timeline anchored to the submission deadline; (4) a flagged-risks list (unusual clauses, match requirements, pre-award civil rights assurances).
Org profile: [pasted from OKB]
Constraints: Cite page numbers for every extracted requirement. Mark anything ambiguous.
```

**Pattern 2: The persona-plus-rubric draft.**
```
Role: You are drafting a [specific funder] proposal section for [organization].
Context: [paste 2-3 past winning proposals OR funder's published priorities].
Voice brief: Avoid deficit framing of the community we serve. Present strengths alongside needs. Funder has historically responded to [pattern].
Task: Draft the [Needs Statement / Program Description / Evaluation Plan] in [N] words.
Rubric: [paste funder's scoring criteria].
Output: Produce the draft, then self-score against each rubric criterion on 1-5.
```

The "self-score" step is critical — it forces the model to surface its own weak spots.

**Pattern 3: The two-persona adversarial review.**
```
Role 1: Skeptical federal program officer who has read 200 proposals this cycle.
Role 2: Generous community foundation reviewer looking for mission alignment.
Task: Each reviewer writes a 300-word critique of the attached draft, assigns a score out of 100, and lists the top three revisions that would most raise the score.
```

### 3.3 Building the Organizational Knowledge Base (OKB)

At minimum, the OKB contains:

| Artifact | Source | Update cadence |
|---|---|---|
| Mission + theory of change | Strategic plan | Annual |
| Program descriptions (1-pager each) | Program staff | Annual |
| Outcomes data (last 3 years) | M&E system or spreadsheets | Quarterly |
| Financial health narrative | Audit + 990 | Annual |
| Organizational capacity statement | HR + history | Annual |
| Board list + bios | Board secretary | Semi-annual |
| Staff bios (key personnel) | HR | Semi-annual |
| DEI statement | Board/ED | Annual |
| Past proposals (indexed) | Development | Per submission |
| Funder profiles | Development | Per cultivation |
| 501(c)(3) letter, UEI, SAM.gov | Compliance | As changes occur |
| Boilerplate library (tagged) | Development | Quarterly |

Structure it for both human browsing and machine retrieval — Markdown files with YAML frontmatter, or a Notion/Airtable database with explicit fields, or for large orgs, a vector store indexed by section type.

### 3.4 Change management

The predictable objections from EDs and senior grant writers:

- *"AI writing sounds generic."* True of unedited first-draft output. Counter with: the baseline is not "artisanal prose"; it's "the rushed draft written the night before the deadline." AI floors raise, they don't cap ceilings.
- *"Funders will detect it."* Some will, some won't, some don't care. **NIH actively uses AI detection and will disqualify substantially AI-developed applications** ([NIH](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html)). Most private foundations are permissive or indifferent; Candid's survey found only **1%** of foundations said they had received AI-generated applications, **57%** didn't know, and **10%** said they would accept AI-generated content ([Candid](https://blog.candid.org/post/funders-insights-on-ai-generated-grant-application-proposals/)). Funder policies vary enormously; check each one.
- *"We'll lose institutional voice."* Real risk. Mitigation: AI drafts structure and first pass; humans own the opening hook, the story/case, and the final edit pass.
- *"Data privacy of our beneficiaries."* The serious one. See §4.5.

### 3.5 Training requirements

- **Small (1–5 staff)**: 4 hours asynchronous training for the ED and one backup staffer; NTEN's free resources plus an afternoon with the chosen tool.
- **Mid-size (5–50 staff)**: 8–16 hours cohort training for development staff; 2 hours for program staff (they need to supply data, not draft); mandatory AI-policy briefing for all.
- **Large (50+ staff)**: Structured onboarding curriculum, tool-specific certifications, quarterly refreshers, and a documented "AI playbook" inside the grants department SOPs. Consider NTEN's six-month Nonprofit Tech Readiness cohort sponsored by Anthropic ([NTEN](https://www.nten.org/learn/nonprofit-tech-readiness/ai-for-nonprofits)).

---

## 4. Risk and Ethical Considerations

### 4.1 Bias: deficit framing, savior narratives, and stereotyping

LLMs trained on general internet text reliably reproduce deficit framing of low-income, immigrant, disabled, and BIPOC communities — "plagued by," "at-risk," "suffering from," "vulnerable." NonProfitPRO's legal analysis notes that **"AI-generated reports may emphasize favorable data points while downplaying complex or long-term impacts that better reflect the nonprofit's mission,"** and that biases "are especially problematic in areas like education, health services or criminal justice-related programming, where systemic inequities are often embedded in the very data being analyzed" ([NonProfitPRO](https://www.nonprofitpro.com/post/the-legal-and-ethical-risks-of-using-ai-in-nonprofit-grant-reporting/)). Fidelity Charitable warns that **"AI-driven tools might unintentionally favor organizations with more publicly available data, reinforcing systemic inequities"** ([Fidelity Charitable](https://www.fidelitycharitable.org/articles/reducing-ai-bias.html)). Candid explicitly flags that grant auto-coding can harm population groups if miscoded ([Candid](https://candid.org/blogs/ai-tools-for-good-navigating-ethical-considerations-social-sector/)).

**Mitigation:** Bake anti-deficit language into every prompt ("present strengths alongside challenges, avoid deficit framing, use asset-based terminology"). Review every AI draft specifically for savior narrative and stereotyping. Have community members or those-with-lived-experience read drafts when possible.

### 4.2 Fabrication of statistics and outcomes

LLMs hallucinate numbers confidently. Wellcome Trust's policy explicitly flags this: "Hallucinations are outputs which may initially appear to be believable but are in fact highly inaccurate or fabricated including, but not limited to, references that sound plausible but don't exist" ([Wellcome](https://wellcome.org/research-funding/guidance/policies-grant-conditions/use-of-generative-ai)). Grant writing practitioners warn that a fabricated reference "can sink an otherwise strong proposal, and it can damage your reputation with a funder for future cycles" ([The Science Talk](https://thesciencetalk.com/news/ai-grant-writing-european-funders-risks-disclosure/)).

**Mitigation:** Never ask AI to produce statistics; only ask it to write *around* statistics you provide. Independently verify every citation before submission. Build citation-verification as a required step in the workflow.

### 4.3 Legal exposure from federal AI disclosure

The federal landscape in April 2026 is a patchwork:

- **NIH (NOT-OD-25-132, effective Sept 25, 2025)**: Applications "substantially developed by AI" will not be funded; NIH uses AI detection software; post-award detection can result in misconduct referrals, cost disallowances, grant suspension, or termination. NIH also capped submissions at **6 applications per PI per year** starting Jan 1, 2026, partly in response to applicants using AI to submit 40+ applications per cycle ([NIH](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html); [Gordostuff](https://www.gordostuff.com/2026/02/federal-agencies-are-not-on-same-page.html)).
- **NIH peer review (NOT-OD-23-149)**: Uploading application content to online AI tools **violates peer-review confidentiality** — relevant for any sub-grantee or collaborator who reviews others' proposals ([NIH](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-23-149.html)).
- **NSF**: Permissive with disclosure — proposers "are encouraged to indicate in the project description. The extent to which, if any, generative AI technology was used"; reviewers prohibited from using non-approved AI ([TAMUK](https://www.tamuk.edu/aiacademiccouncil/informative/grantsAI.html)).
- **DOE**: Requires attribution of AI-generated ideas; requires business justification to access ChatGPT from DOE systems ([Gordostuff](https://www.gordostuff.com/2026/02/federal-agencies-are-not-on-same-page.html)).
- **NEH**: Permits AI use with acknowledgment; applicants responsible for accuracy and for ensuring proposals are "fact-based" ([TAMUK](https://www.tamuk.edu/aiacademiccouncil/informative/grantsAI.html)).
- **Horizon Europe and Wellcome** require explicit disclosure of AI tool use on the application form ([The Science Talk](https://thesciencetalk.com/news/ai-grant-writing-european-funders-risks-disclosure/); [Wellcome](https://wellcome.org/research-funding/guidance/policies-grant-conditions/use-of-generative-ai)).

The practical rule: **check each funder's current policy before every submission**, maintain a log of AI use per application, and never submit to NIH a proposal whose substantive content was AI-drafted.

### 4.4 Reputational risk

Beyond formal policies, program officers at foundations and federal agencies are quietly flagging submissions that feel "generic, overly uniform in tone, or strangely vague in their program specifics" ([Professional Grant Writer](https://www.professionalgrantwriter.org/ai-in-grant-writing-what-funders-know-and-how-to-keep-your-proposal-human)). The reputational risk is not "you used AI" — it's "your proposal sounds like you used AI and didn't edit."

### 4.5 Data privacy for beneficiary information

Grant applications and reports often include sensitive PII: beneficiary health records, immigration status, housing data, minor/youth data, domestic-violence program data, substance use records. NonProfitPRO explicitly advises: **"policies should require that sensitive information, such as personally identifiable details, be anonymized before being entered into any third-party platform"** ([NonProfitPRO](https://www.nonprofitpro.com/post/the-legal-and-ethical-risks-of-using-ai-in-nonprofit-grant-reporting/)).

**The guardrails every nonprofit needs:**

1. **Policy-level**: Explicit list of data categories never to paste into any AI tool — names, addresses, DOBs, SSNs, A-numbers (immigration), Medicaid IDs, diagnoses tied to individuals, minors' identities. NTEN's template policy provides a starting point ([NTEN](https://www.nten.org/learn/resource-hubs/artificial-intelligence)).
2. **Vendor-level**: Use only AI tools with contractual commitments not to train on your data (Claude for Work, ChatGPT Enterprise/Team, Grant Assistant explicitly states "your organization's data is never used to train our AI models, and we operate in a fully secure environment" ([Grant Assistant](https://www.grantassistant.ai/))).
3. **Data-flow level**: Pre-process all beneficiary data with de-identification before it reaches the model — aggregate to ≥10 individuals, strip direct identifiers, generalize geographies to ZIP-3 or county, shift dates. This is the same approach UpMetrics uses when Ford Foundation aggregates grantee data: "data visualizations shared outside ... only show aggregated metrics and are restricted from filtering" ([Inside Philanthropy](https://www.insidephilanthropy.com/home/2021-12-1-fords-using-ai-powered-software-to-evaluate-impact-what-do-such-tech-tools-mean-for-grantees)).
4. **Special sensitive categories**: For FAFSA-derived data, IRS-origin tax data, HIPAA-covered health data, and data under Federal Tax Information rules, **no generally-available commercial AI tool is compliant** ([ED.gov](https://fsapartners.ed.gov/knowledge-center/library/electronic-announcements/2024-11-07/guidance-state-grant-agencies-and-institutions-higher-education-access-disclosure-and-use-fafsa-data-application-award-and-administration-student-aid-programs-updated-sept-30-2025)). Use only approved, contracted environments or human-only workflows.

### 4.6 Where is the line between AI-assisted and AI-generated?

A pragmatic definition for nonprofit grant work, synthesized from funder guidance:

- **Acceptable ("AI-assisted")**: Using AI for RFP summarization, outline generation, grammar and tone editing, boilerplate adaptation, budget-narrative drafting from human-supplied numbers, draft critique and reviewer simulation, translation, and accessibility reformatting.
- **Risky ("AI-generated")**: Using AI to produce the core needs statement, theory-of-change narrative, or case for support from a one-sentence prompt without substantive organizational input; submitting unedited output.
- **Prohibited by most federal funders (and many private)**: Submitting substantially AI-developed content as "original ideas of the applicant"; letting AI invent statistics, citations, or outcomes; using AI in peer review of others' proposals.

The line is: **AI handles throughput and structure; humans own scientific/programmatic substance and narrative voice** ([The Science Talk](https://thesciencetalk.com/news/ai-grant-writing-european-funders-risks-disclosure/)).

---

## 5. Metrics

### 5.1 KPIs for grant-writing AI adoption

| Metric | Definition | Baseline (pre-AI, typical) | Target (90-day post-AI) |
|---|---|---|---|
| Hours per foundation proposal | Total staff hours from kickoff to submit | 15–20 | 6–10 |
| Hours per federal proposal | Total staff hours | 80–120 | 40–70 |
| Proposals submitted per quarter | Count, one tier | Small: 1–2; Mid: 3–8; Large: 10–30 | +30–50% |
| Win rate | % submissions funded | ~10% sector avg | +2–5 pts (not overnight) |
| Cost per proposal | Staff + tool cost ÷ submissions | Varies | Target -30% |
| Days from RFP to first full draft | Elapsed days | 10–20 | 3–7 |
| Compliance report turnaround | Days from data-available to submission | 10–14 | 2–5 |
| Boilerplate freshness | % of in-use paragraphs updated in last 12 months | 20–40% | 80%+ |

### 5.2 Quality metrics beyond win rate

- **Consistency score**: Pct. of simultaneous proposals with no factual contradictions (target: 100%).
- **Reviewer simulation delta**: Avg. improvement in AI-reviewer score between v1 and final draft.
- **Budget-narrative alignment**: Pct. of budget line items referenced in the narrative.
- **Readability**: Flesch-Kincaid grade level appropriate to funder (federal: 10–12; private foundation: 11–14).
- **Disclosure compliance**: Pct. of federal applications with proper AI-use disclosure logged.

### 5.3 Time-to-value by tier

- **Small**: Measurable time savings within first proposal (week 1–4). Win-rate improvement takes 4–6 cycles (12–18 months) because sample size is small.
- **Mid-size**: Time savings within first month; quality uplift (fewer "boilerplate fatigue" errors) within one quarter; win-rate signal by month 9–12.
- **Large**: Efficiency gains are immediate but diluted by governance overhead; real transformation is at month 6–12 when the OKB, boilerplate library, and disclosure logging become embedded in SOPs.

NonProfitPRO's 2026 AI adoption report found nearly four in five nonprofits reported "small to moderate improvements" — faster drafts, quicker research, improved content quality — with only **7% reporting "major" impact**, mostly organizations that paired AI with workflow redesign rather than treating it as a one-person ChatGPT productivity tool ([NonProfit PRO](https://www.nonprofitpro.com/article/nonprofit-ai-adoption-hits-92-but-only-7-see-major-impact/)).

---

## 6. Plugin / Agent Architecture for an MCP Marketplace

This section is the product spec. It assumes familiarity with the [Model Context Protocol specification](https://modelcontextprotocol.io/specification/2025-11-25), which uses JSON-RPC 2.0 messages between **hosts** (the AI application), **clients** (session managers inside the host), and **servers** (domain-specific capability providers exposing **tools**, **resources**, and **prompts**). MCP is intentionally stateful at the session level, supports OAuth 2.1 for extensible auth, and is transport-agnostic (stdio, SSE, or streamable HTTP) ([MCP](https://modelcontextprotocol.io/specification/2025-11-25); [OpenAI Developers](https://developers.openai.com/apps-sdk/concepts/mcp-server); [Elastic](https://www.elastic.co/what-is/mcp)).

### 6.1 Discrete MCP tools (skills)

Each tool below is a JSON-RPC-invocable function with a JSON Schema input and output contract. I specify inputs, outputs, parameters, and the human-in-the-loop (HITL) checkpoint.

#### `extract_rfp_requirements`
- **Input**: `rfp_document` (PDF/DOCX URI), `org_profile_ref` (pointer to OKB resource).
- **Output**: Structured `RequirementsMap` — `eligibility[]`, `required_sections[]` (with word limits), `evaluation_criteria[]` (with weights), `compliance_requirements[]`, `timeline[]`, `attachments[]`, `risks[]`. Every item includes a `source_citation` (page + paragraph).
- **Parameters**: `language`, `federal_flag` (triggers enhanced compliance parsing).
- **HITL**: Client surfaces the eligibility verdict and flagged ambiguities for user confirmation before downstream tools can consume.

#### `generate_logic_model`
- **Input**: `program_description`, `target_population`, `duration`, `outcomes_goal`, `evidence_references[]`.
- **Output**: `LogicModel` with `inputs[]`, `activities[]`, `outputs[]`, `short_term_outcomes[]`, `medium_term_outcomes[]`, `long_term_impact`, plus `assumptions[]` attached to each causal link.
- **Parameters**: `framework` (`kellogg` | `wk_kellogg` | `layered` | `custom`), `include_theory_of_change` (bool).
- **HITL**: Program lead must approve assumptions before logic model flows into narrative drafts.

#### `draft_proposal_section`
- **Input**: `section_type` (enum: `needs_statement`, `program_description`, `evaluation_plan`, `sustainability`, `org_capacity`, etc.), `word_limit`, `okb_ref`, `funder_profile_ref`, `requirements_ref`, `tone_brief`.
- **Output**: `SectionDraft` (markdown) + `self_score` against provided rubric + `sources_used[]` (OKB resource URIs) + `claims_needing_verification[]`.
- **Parameters**: `reading_level`, `plain_language_mode` (bool, for federal), `avoid_deficit_framing` (bool, default true).
- **HITL**: Every section draft shows as a "draft card" with source provenance and a required Accept/Revise action.

#### `generate_budget_narrative`
- **Input**: `budget_spreadsheet` (CSV/XLSX URI), `program_narrative_ref`, `indirect_cost_rate`, `funder_cost_principles` (enum: `2cfr200_federal` | `foundation_standard` | `custom`).
- **Output**: `BudgetNarrative` (markdown) + `reconciliation_report` (flags any line items not referenced in narrative or math discrepancies).
- **Parameters**: `include_cost_share` (bool), `flag_unallowables` (bool, default true).
- **HITL**: Finance officer signs off on reconciliation before narrative is accepted.

#### `adapt_tone_to_funder`
- **Input**: `draft_text`, `funder_profile_ref` (contains past-award language, priority statements), `preserve_claims` (bool, default true).
- **Output**: `AdaptedDraft` + `diff` (original vs. adapted) + `tone_shifts[]` (explicit list of word/phrase substitutions with justifications).
- **Parameters**: `intensity` (low/medium/high).
- **HITL**: ED review of diff before replacing draft.

#### `score_draft_against_criteria`
- **Input**: `draft_ref`, `evaluation_criteria[]` (extracted or manually supplied), `reviewer_persona` (enum: `skeptical_federal_po`, `generous_foundation_reviewer`, `custom`).
- **Output**: `ReviewMemo` — per-criterion score, quoted weak passages, prioritized revision list ranked by score-impact.
- **Parameters**: `strictness`, `include_suggested_edits` (bool).
- **HITL**: Informational; no approval gate.

#### `generate_compliance_report`
- **Input**: `award_ref` (pointer to Notice of Award + approved budget), `program_data_ref` (outcomes data), `reporting_period`, `report_template` (e.g., `HRSA_NCCPR`, `SAMHSA_block_grant`, `custom_foundation`).
- **Output**: `ComplianceReport` (report-template-formatted document) + `data_sources_log[]` + `variance_explanations[]`.
- **Parameters**: `plain_writing_act_mode` (bool), `section_508_formatting` (bool).
- **HITL**: Program director + finance director joint sign-off before submission.

#### `design_outcome_framework`
- **Input**: `program_theory_of_change_ref`, `required_indicators[]`, `indicator_library` (e.g., `IRIS+`, `HUD_performance`, `URS`, `custom`), `org_capacity_level` (small/mid/large).
- **Output**: `MeasurementPlan` — indicators with operational definitions, data collection instruments (survey drafts), collection cadence, disaggregation fields, data pipeline sketch.
- **Parameters**: `baseline_required` (bool), `longitudinal_followup_days[]`.
- **HITL**: Evaluation lead approves feasibility.

#### `manage_boilerplate`
- **Input**: Request type (`extract`, `retrieve`, `update`, `version`) + `document_corpus_ref` or `boilerplate_block_id`.
- **Output**: For extract: `BoilerplateBlock[]` (canonical text, tags, word count, last-updated). For retrieve: best-match block(s) adapted to requested word count.
- **Parameters**: `tags[]` (e.g., `mission`, `capacity`, `dei`, `financial_health`), `version_strategy`.
- **HITL**: Quarterly review UI surfaces stale blocks.

#### `check_multi_funder_consistency`
- **Input**: `proposal_refs[]` (list of in-flight and submitted proposals, last N months).
- **Output**: `ConsistencyReport` — numeric contradictions, tonal inconsistencies, conflicting claims.
- **Parameters**: `window_months`, `strictness`.
- **HITL**: Development director resolves each flag.

#### `deidentify_beneficiary_data`
- **Input**: Raw data (CSV or text blob) with potential PII.
- **Output**: De-identified version + `deidentification_log`.
- **Parameters**: `min_aggregate_size` (default 10), `date_shifting` (bool), `geographic_generalization_level` (ZIP3/county/state).
- **HITL**: Mandatory; this tool is a **gate** before any raw beneficiary data can flow to drafting tools. The agent's planner must route beneficiary data through this tool first.

#### `log_ai_disclosure`
- **Input**: `application_ref`, `ai_actions[]` (which tools were used, which sections, by whom, when), `funder_policy_ref`.
- **Output**: A disclosure log appropriate to the funder's policy (e.g., NIH, NSF, NEH, Horizon Europe, Wellcome format) + a human-readable disclosure paragraph if the funder requests one.
- **Parameters**: `funder` (enum).
- **HITL**: Required co-signature by ED / authorizing official before application submit.

### 6.2 Agents

Agents orchestrate the tools above via a planning loop.

#### "Grant Drafting Agent"
- **Goal**: From an RFP + org context, produce a full submission-ready draft package (narrative + budget narrative + logic model + attachments checklist).
- **Planning loop**:
  1. Call `extract_rfp_requirements` → get `RequirementsMap`.
  2. If federal, call `log_ai_disclosure` start-session.
  3. For each required section: call `draft_proposal_section` with relevant OKB refs, then `score_draft_against_criteria`.
  4. Call `generate_logic_model` and `design_outcome_framework`.
  5. Call `generate_budget_narrative`.
  6. Call `adapt_tone_to_funder` on each draft section.
  7. Call `check_multi_funder_consistency`.
  8. Present full package to user with tool-by-tool provenance.
- **Handoffs**: Pauses at each HITL checkpoint (eligibility confirm, logic model assumptions, finance reconciliation, ED tone adaptation sign-off, final disclosure authorization).

#### "Compliance Reporting Agent"
- **Goal**: From an approved award + end-of-period program data, produce the required progress/final report.
- **Planning loop**: Pull award terms → identify reporting template → call `deidentify_beneficiary_data` → call `generate_compliance_report` → self-check variance explanations → queue for program director review.
- **Triggers**: See §6.3 lifecycle hooks.

#### "Boilerplate Curator Agent"
- **Goal**: Maintain a healthy boilerplate library.
- **Planning loop**: Monthly scheduled run. Scans recent proposals for new canonical text; flags stale blocks; proposes updates; reports diffs to development director.

### 6.3 Hooks and lifecycle events

| Event | Trigger | Agent/tool fired |
|---|---|---|
| `rfp.imported` | New NOFO uploaded or scraped from a tracked funder portal | `extract_rfp_requirements` + push notification |
| `go_no_go.approved` | User clicks "pursue" on an opportunity | Grant Drafting Agent kickoff |
| `deadline.minus_30d` | 30 days before submission | Drafting Agent checks in; warns if no draft exists |
| `deadline.minus_7d` | 7 days before | Peer review simulation auto-runs |
| `deadline.minus_24h` | 24 hours before | Compliance check + disclosure log finalize |
| `award.received` | Notice of Award parsed | Builds reporting calendar; creates report stubs |
| `report.due_minus_30d` | 30 days before due | Compliance Reporting Agent kickoff |
| `program_data.updated` | New M&E data lands | Incremental update to draft reports |
| `boilerplate.stale` | Block unused for 6 months or contradicts newer data | Curator Agent flags |
| `funder_policy.changed` | Monitored policy page updates | Notify grants team; re-audit in-flight applications |

### 6.4 User-facing commands

A consistent command surface, usable in any MCP-aware client (Claude Desktop, ChatGPT, Cursor, etc.):

- `/grant new --rfp <uri> [--funder <name>]` — initialize an opportunity.
- `/grant extract --rfp <uri>` — requirements map only.
- `/grant draft --opportunity <id> --section <type>` — single-section draft.
- `/grant draft --opportunity <id> --all` — full Drafting Agent run.
- `/grant review --opportunity <id> [--persona skeptical|generous]` — peer review simulation.
- `/grant logic-model --program <id>` — generate logic model.
- `/grant budget-narrative --opportunity <id> --budget <uri>`.
- `/grant adapt --opportunity <id> --funder <name> [--intensity med]`.
- `/grant consistency --window 12m` — multi-funder consistency report.
- `/grant boilerplate --action extract|retrieve|update`.
- `/grant disclosure --opportunity <id> --funder <name>`.
- `/grant report --award <id> --period <q1|q2|annual|final>`.
- `/grant deidentify --file <uri>`.

### 6.5 Marketplace conventions

**Plugin metadata schema** (proposed, extending MCP server manifest):

```yaml
name: grant-drafter-pro
version: 1.4.0
mcp_version: "2025-11-25"
category: grant_writing
subcategory: [drafting, budget_narrative]
declares:
  tools: [draft_proposal_section, generate_budget_narrative, score_draft_against_criteria]
  resources: [funder_profile/*, okb/past_proposals/*]
  prompts: [federal_draft_template, foundation_draft_template]
requires:
  okb:
    kind: organizational_knowledge_base
    min_schema_version: "1.0"
  optional:
    - outcomes_data_source
    - crm_salesforce_npc
pii_handling:
  accepts_raw_pii: false
  requires_deidentification: true
data_residency: [us, eu]
funder_policy_compliance: [nsf_permissive, neh_permissive, horizon_europe_disclosure, wellcome_disclosure]
not_compliant_with: [nih_substantive_drafting]
training_on_your_data: false
audit_log_emitted: true
pricing_model: subscription_tier
```

**Versioning**: Semantic versioning required. Major-version bumps require funder-policy-compliance re-review.

**Discovery**: Marketplace search faceted by (a) category, (b) required org systems, (c) funder compliance, (d) scale tier, (e) language support, (f) price.

**Composition**: Plugins declare a `compose_with` compatibility list; OKB-producing plugins and OKB-consuming plugins must agree on schema version.

**Rating and review**: Verified-purchase reviews; separate axes for "time saved," "output quality," "funder win rate change," "ease of setup." Aggregate trust score weighted toward verified-nonprofit reviewers.

**Safety label**: Every plugin must display: (a) does-it-use-your-data-for-training, (b) PII handling level, (c) funder-policy compliance map, (d) data residency, (e) last security audit date. Similar to nutrition labels.

### 6.6 Integration points

The plugin suite should ship with first-class connectors to:

- **CRMs**: Salesforce Nonprofit Cloud (NPSP/NPC), Bloomerang, Little Green Light, DonorPerfect, Virtuous, Neon.
- **Grants management**: Fluxx (grantee-side), Submittable, GrantHub, Foundant GLM, SurveyMonkey Apply, Instrumentl.
- **Accounting**: QuickBooks Online, Sage Intacct, NetSuite, Xero.
- **Productivity**: Google Workspace (Drive, Docs, Sheets), Microsoft 365 (SharePoint, Word, Excel), Notion, Airtable.
- **M&E**: Sopact Sense, UpMetrics, Salesforce NPC Outcomes Management, Apricot by Bonterra, custom SQL.
- **Federal systems**: SAM.gov (for UEI validation), Grants.gov (for submission package construction), Payment Management System (for SF-425 FFR — reference-only; no credentials passed through AI tools).
- **Document stores**: Box, Dropbox, OneDrive, S3-compatible.

Every integration is a separate MCP server exposing read-only (or explicitly scoped write) access; the Grant Drafting Agent discovers them at runtime.

### 6.7 The Organizational Knowledge Base data model

The OKB is the shared schema every grant-writing plugin reads from and writes to. Proposed core entities:

```
Organization
  ├─ identity (legal_name, EIN, UEI, SAM_status, 501c3_date)
  ├─ mission, vision, values
  ├─ theory_of_change (narrative + diagram ref)
  ├─ strategic_plan (ref + key_goals[])
  ├─ financial_profile (last_3_audits, indirect_cost_rate, form_990_links)
  ├─ dei_statement
  └─ capacity_statement

Program[]
  ├─ name, description, launch_date
  ├─ logic_model
  ├─ target_population (demographics, geography)
  ├─ activities[]
  ├─ outcomes_indicators[] ← links to outcomes_data
  └─ evidence_base[]

Staff[] (each with bio, credentials, role, FTE-on-grants)
Board[] (each with bio, affiliation, term)

BoilerplateBlock[]
  ├─ id, title, content, word_count
  ├─ tags[], last_updated, source_proposal_ref
  └─ version_history[]

FunderProfile[]
  ├─ name, type (foundation/federal/corporate), contact
  ├─ priorities[], past_awards_to_us[], past_declines[]
  ├─ tone_brief, language_patterns[]
  ├─ ai_policy (permissive/disclosure_required/restrictive/nih_style)
  └─ notes[]

Proposal[]
  ├─ opportunity_ref, submit_date, status, amount_requested, amount_awarded
  ├─ sections[] (each = section_type, content, author, ai_usage_log)
  ├─ budget, budget_narrative
  └─ post_award (notice_of_award, reports[])

OutcomesData[] (de-identified, aggregate)
  ├─ program_ref, period, indicator, value, n, disaggregation_fields
  └─ collection_method, verification_status
```

This is deliberately structured for both retrieval-augmented generation (vector embeddings on text fields) and structured querying (for consistency checks).

---

## 7. Synthesis

### 7.1 Prioritization: the one capability to adopt first

- **Small nonprofit**: **RFP requirements extraction + boilerplate retrieval.** These two together turn a 12-hour "Saturday with the RFP" into a 90-minute structured session. Implementation cost: $25–$50/mo. No dependencies on other systems. The multiplier on ED time is enormous.

- **Mid-size nonprofit**: **Proposal narrative drafting with a living Organizational Knowledge Base.** This is the capability that separates "we use ChatGPT sometimes" from "AI is in our operating model." The OKB asset compounds — every proposal improves the next. Investment: $1K–$5K year-one including tool + knowledge-base buildout labor.

- **Large nonprofit**: **Compliance reporting automation** — the boring one, but it's where large orgs waste the most time and face the most risk. Federal reporting is structured, repetitive, and has the highest penalty for error. Automating SF-425 narratives, HRSA NCCPRs, SAMHSA block-grant reports, and foundation final reports delivers outsized ROI and builds the infrastructure (outcomes data pipeline, de-identification gate, audit logging) that every other AI capability depends on.

### 7.2 The grant-writing AI maturity model

| Level | Name | What it looks like |
|---|---|---|
| 0 | **AI-curious** | ED has tried ChatGPT once. No policy. No workflow. |
| 1 | **AI-assisted writing** | Staff use ChatGPT/Claude ad-hoc for prose polish. No shared prompts, no OKB. |
| 2 | **AI-structured workflow** | Documented prompt library, a basic OKB in Google Docs/Notion, one specialized tool (Grantable, Grant Assistant). AI use policy exists. |
| 3 | **AI-integrated operations** | OKB is structured; AI tools integrate with CRM and grants management system; compliance reports are auto-drafted; disclosure is logged per funder. Boilerplate is versioned. |
| 4 | **AI-native grant operations** | Agent-driven workflow triggered by lifecycle events; multi-funder consistency checks are continuous; outcomes data flows automatically into both live proposals and compliance reports; org maintains its own funder-specific tone models. |

GivingTuesday's AI Readiness research found the best predictor of AI readiness was not budget but **the size at which an organization hires its first technical or MERL person — typically around 15 staff** ([GivingTuesday](https://ai.givingtuesday.org/ai-readiness-report-2024/)). Levels 3 and 4 are essentially out of reach without that role.

### 7.3 Competitive landscape

The existing AI grant-writing tool market segments roughly as:

- **End-to-end platforms**: Grantable, Grant Assistant (FreeWill), Grantboost, Fundwriter.ai, Instrumentl Apply, Granted AI. All combine some mix of content library + AI drafting + (in some cases) discovery. Pricing ranges from **free/Grantboost Pro at $19.99/mo** up to **enterprise-tier Grant Assistant** contracts; Grantable's nonprofit plan is **$25/mo for orgs under $500K budget** ([Grantable](https://grantable.co/); [Grantboost](https://www.grantboost.io/blog/Best-AI-Tools/); [Instrumentl](https://www.instrumentl.com/blog/best-ai-for-grant-writing)).
- **General-purpose LLMs with custom GPTs/Projects**: ChatGPT (custom GPTs), Claude (Projects), Gemini (Gems). The "DIY" layer. Low cost, flexible, but no nonprofit-specific training and no integration with org systems.
- **Management-layer products adding AI**: Foundant, Submittable, Fluxx are bolting AI features onto their existing grants-lifecycle platforms.
- **Specialized slices**: Sopact Sense (logic models, theory of change, M&E), Apricot (outcomes), HyperWrite Grant Proposal Generator (narrative only).

**How an MCP-based plugin approach differentiates**:

1. **Composability over monolith**. A nonprofit picks best-of-breed (e.g., Sopact for M&E, a boilerplate plugin from vendor X, a federal-compliance plugin from vendor Y) rather than committing to a single walled garden.
2. **Works inside existing AI clients**. The grant writer stays in Claude/ChatGPT/etc. and calls plugins via commands, rather than switching to yet another SaaS tab.
3. **Deep integration with existing nonprofit systems**. MCP's transport-agnostic, OAuth 2.1-capable architecture is well-suited to wrapping Salesforce, QuickBooks, Submittable, etc. as resources alongside the AI tools ([MCP](https://modelcontextprotocol.io/specification/2025-11-25)).
4. **Portability of the OKB**. Because the OKB schema is open, an org that switches drafting tools keeps its knowledge base.
5. **Better audit/disclosure posture**. Tool-level logging makes per-funder AI-disclosure compliance mechanical rather than manual — important under NIH's detection-and-disqualification regime ([NIH](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html)).

### 7.4 Revenue model considerations

For a marketplace of grant-writing plugins, viable models include:

- **Freemium core + paid specialized skills**. `extract_rfp_requirements` and basic drafting free; federal-compliance modules, multi-funder consistency, compliance-reporting automation as paid tiers. Mirrors Grantable's free tier + paid funder intelligence approach.
- **Subscription by org size**. A $25/mo tier for <$500K budget, $75/mo for <$2M, $300/mo for <$10M, enterprise custom. This matches how the grant-writing AI market already prices and aligns with nonprofit willingness-to-pay data from TechSoup ([TechSoup](https://blog.techsoup.org/posts/what-ai-means-for-nonprofits-in-2025-insights-from-the-ai-benchmark-report)).
- **Per-proposal pricing**. Useful for small orgs doing 1–2 proposals/year; unattractive for mid-size that would rather predict costs.
- **Outcome-linked (revenue share)**. A percentage of awarded grant dollars; legally complex in many states, ethically fraught (Grant Professionals Association has traditionally disfavored contingency fees), and breaks trust with funders who see it as a conflict. **Not recommended**.
- **Foundation-sponsored / funder-pays**. The model used by Microsoft-sponsored NTEN AI governance work and Anthropic-sponsored NTEN tech readiness cohorts ([NTEN](https://www.nten.org/)); also partly how UpMetrics reaches nonprofits, with anonymous-donor sponsorships covering ~50% of its nonprofit customers ([Inside Philanthropy](https://www.insidephilanthropy.com/home/2021-12-1-fords-using-ai-powered-software-to-evaluate-impact-what-do-such-tech-tools-mean-for-grantees)). High strategic upside for plugin vendors willing to partner with foundations, especially the Humanity AI coalition members (MacArthur, Ford, Mozilla, Omidyar, Packard, Mellon, Kapor, Duke, Lumina, Siegel), which committed $500M over 5 years to people-centered AI in late 2025 ([MacArthur](https://www.macfound.org/press/press-releases/humanity-ai-commits-500-million-to-build-a-people-centered-future-for-ai)).
- **Marketplace take rate**. Platform takes 15–30% of plugin subscription revenue, mirroring app-store economics; plugin developers keep the rest. Works if the marketplace drives meaningful discovery volume.

The most defensible play is a **freemium + subscription + marketplace take-rate hybrid**, with a separate funder-sponsored channel that underwrites access for sub-$500K nonprofits. This aligns incentives across vendors, buyers, and the philanthropic infrastructure increasingly willing to fund "AI for social good" pipes ([Ford Foundation](https://www.fordfoundation.org/news-and-stories/news-and-press/news/philanthropies-launch-new-initiative-to-ensure-ai-advances-the-public-interest/)).

---

## Closing Note

Grant writing is the bridge between vision and resources. It is also, stubbornly, the single place where nonprofits underinvest in infrastructure — because grant writing itself is treated as "overhead" by the very funders it serves ([SSIR](https://ssir.org/articles/entry/grant-writing-infrastructure)). AI doesn't resolve that paradox, but it does lower the cost of the bridge enough that a small nonprofit can realistically compete in a funding landscape that, under federal retrenchment and tightening foundation policy, is asking more of applicants than ever.

The organizations that will benefit most are not the ones that buy the flashiest tool. They are the ones that (a) build a disciplined Organizational Knowledge Base, (b) install clear guardrails around PII and funder-specific disclosure, (c) treat AI as augmentation that requires editorial judgment, and (d) use the efficiency gains to pursue *better-fit* funding, not just *more* funding. For plugin builders, the opportunity is a composable, OKB-centric architecture that lets the nonprofit sector escape walled-garden point solutions and stitch together its own best-of-breed grant operations — with the portability, auditability, and policy compliance that general-purpose LLM wrappers have so far failed to deliver.

---

*Research drawn from NIH (NOT-OD-25-132, NOT-OD-23-149), Wellcome Trust, Candid, NTEN, TechSoup, GivingTuesday, Center for Effective Philanthropy, Stanford Social Innovation Review, NonProfitPRO, BDO, Fidelity Charitable, Ford and MacArthur foundations, HRSA, SAMHSA, Grants.gov, the Model Context Protocol specification, and documentation from Grantable, Grant Assistant, Grantboost, Fundwriter.ai, Instrumentl, Foundant, Fluxx, Sopact, UpMetrics, and others cited inline.*