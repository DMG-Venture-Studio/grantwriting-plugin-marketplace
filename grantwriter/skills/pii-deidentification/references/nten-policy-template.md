# NTEN-Referenced Generative AI Use Policy Template

This is a one-page sample organizational policy for nonprofit use of generative AI, drawing on NTEN's Generative AI Use Policy Template as a reference framework. NTEN (formerly Nonprofit Technology Enterprise Network) is the leading nonprofit technology membership organization; their AI policy resources are freely available at https://www.nten.org/learn/resource-hubs/artificial-intelligence.

Adapt this template to your organization. Remove placeholder text in brackets. Have the document reviewed by your attorney and approved by your board or executive leadership before adoption.

---

## [ORGANIZATION NAME] Generative AI Use Policy

**Version**: 1.0
**Effective date**: [DATE]
**Approved by**: [BOARD / EXECUTIVE DIRECTOR]
**Review cycle**: Annual

---

### 1. Purpose

This policy establishes guidelines for the responsible use of generative artificial intelligence (AI) tools by [Organization Name] staff, contractors, and volunteers. It protects beneficiary privacy, preserves organizational voice and accuracy, and ensures compliance with applicable legal and funder requirements.

---

### 2. Scope

This policy applies to all staff, volunteers, contractors, and board members who use generative AI tools in connection with [Organization Name] work, including grant writing, communications, program design, reporting, and internal operations.

---

### 3. Approved Tools

The following generative AI tools are approved for use under this policy:

| Tool | Approved uses | Data restrictions |
|---|---|---|
| [Tool A, e.g., Claude for Work] | Grant drafting, editing, research summaries | No PII; no beneficiary data |
| [Tool B, e.g., ChatGPT Team] | Communications drafting, translation | No PII; no beneficiary data |

Tools not on this list require written approval from [Designated Approver / IT Lead] before use with any organizational data.

All approved tools must have contractual commitments that they will not train on [Organization Name] data. Verify this commitment before renewing any subscription.

---

### 4. Permitted Uses

Generative AI may be used for:

- Drafting and editing grant narratives, reports, and communications (subject to Section 6 review requirements).
- Summarizing long documents, RFPs, or research literature.
- Generating outlines, brainstorming frameworks, and structural suggestions.
- Translating materials into other languages (subject to human review for accuracy).
- Creating templates and boilerplate language for organizational documents.
- Budget narrative drafting from human-supplied figures.

---

### 5. Prohibited Uses

Generative AI may NOT be used for:

- **Any processing of individual beneficiary PII**, including names, contact information, identification numbers, health records, immigration status, income data, or any other individually identifiable information about the people we serve.
- Generating statistics, outcome data, or citations from AI output — all statistical claims must be verified against primary sources before use in any document.
- Any task involving Federal Tax Information (FTI), HIPAA-covered protected health information, FAFSA-derived data, FERPA-protected student records, or biometric data.
- Federal grant applications where the funder has prohibited AI-generated substantive content (e.g., NIH applications under NOT-OD-25-132).
- Peer review of other organizations' confidential grant applications.
- Generating the core needs statement, theory of change, or case for support from a one-sentence prompt without substantial organizational input and editorial review.
- Making programmatic commitments or representing organizational positions without human review and approval.

---

### 6. Beneficiary Data: The De-identification Requirement

No individually identifiable beneficiary data may be entered into any generative AI tool under any circumstances.

Before any beneficiary-level data is used in connection with AI-assisted grant writing or reporting:

1. The dataset must pass through the organization's approved de-identification process (see the grantwriter `pii-deidentification` skill for technical procedures).
2. A `deidentification_log.json` must be produced and retained alongside the de-identified file.
3. The de-identified dataset must satisfy k-anonymity with k ≥ 10 (no combination of quasi-identifier values appears fewer than 10 times).
4. Direct identifiers (names, emails, phone numbers, addresses, identification numbers) must be removed entirely.
5. Dates must be shifted and geographic data must be generalized to the three-digit ZIP prefix level.
6. Data in any of the prohibited categories (Section 5) must not be processed through automated de-identification — route to human-only workflow instead.

The data team lead is responsible for certifying compliance before de-identified data is released to grant writers.

---

### 7. Accuracy and Verification

Generative AI produces plausible-sounding text that may contain factual errors, fabricated citations, or invented statistics. All AI-generated content must be reviewed by a qualified staff member before use in any external document.

Specific requirements:

- Every statistic in an AI-assisted document must be traced to a verified primary source.
- Every citation must be independently looked up and confirmed to exist.
- Outcome claims must match current data in the organizational outcomes tracking system.
- The ED or Development Director must review all AI-assisted grant narratives before submission.

---

### 8. Funder Disclosure

Staff must check the funder's AI use policy before submitting any AI-assisted application.

- If the funder requires disclosure, use the disclosure log produced by the `funder-policy-compliance` skill to generate the required disclosure statement.
- If the funder prohibits AI-assisted substantive content, write the relevant sections without AI assistance and document this in the disclosure log.
- For NIH applications: do not use generative AI to draft any substantive content. AI may be used for grammar checking and formatting only, with all substantive content human-authored.
- When in doubt: disclose.

---

### 9. AI Use Log

For all federal grant applications and any application where the funder's policy requires disclosure, maintain an AI use log documenting:

- Which AI tools were used.
- Which sections of the application were AI-assisted.
- Who reviewed and approved the AI-assisted content.
- What changes were made during human review.

The log is maintained in [designated location] and retained for five years after the application submission date.

---

### 10. Training and Awareness

All staff using generative AI for organizational work must complete [Organization Name]'s AI awareness training within 30 days of hire and annually thereafter. Training covers:

- Capabilities and limitations of generative AI.
- This policy and its application to common scenarios.
- Beneficiary privacy requirements.
- Funder AI disclosure requirements.
- How to identify and report a potential AI-related data breach.

NTEN's free AI learning resources (https://www.nten.org/learn/resource-hubs/artificial-intelligence) are recommended supplemental resources for all staff.

---

### 11. Incident Response

If staff believes that beneficiary PII, FTI, HIPAA-covered data, or other restricted data may have been entered into a generative AI tool:

1. Stop using the tool immediately and do not enter any additional data.
2. Report the incident to [Designated Privacy Contact] within 24 hours.
3. Document what data was entered, which tool was used, and when.
4. [Designated Privacy Contact] will assess whether the incident triggers mandatory breach notification obligations under applicable law (HIPAA, state breach notification laws) and notify the appropriate parties.

Do not attempt to "undo" the disclosure by deleting the conversation — document first, then consult with [Designated Privacy Contact] about remediation.

---

### 12. Policy Violations

Violations of this policy may result in disciplinary action up to and including termination. Intentional disclosure of beneficiary PII to unauthorized systems may also create personal legal liability under applicable privacy laws.

---

### 13. Policy Review

This policy will be reviewed annually by [Designated Approver] and updated to reflect changes in applicable law, funder requirements, and available AI tools. Staff will be notified of material changes within 30 days of adoption.

---

### 14. Roles and Responsibilities

The following table defines accountability for AI use governance at [Organization Name]. Every role listed is responsible for reading and acknowledging this policy annually.

| Role | Primary Responsibilities |
|---|---|
| **Executive Director (ED)** | Ultimate accountability for policy compliance; approves the policy and all material revisions; escalation point for unresolved incidents; approves any exceptions to Prohibited Uses (Section 5). |
| **Development Director** | Ensures all grant-writing workflows comply with Sections 4–6; reviews and approves AI-assisted grant narratives before submission; maintains the AI use log for federal applications; trains development staff on this policy. |
| **Program Director(s)** | Ensures program staff do not enter beneficiary data into AI tools; works with the data team to produce pre-computed aggregates for grant-writing use; approves case story consent forms. |
| **IT Lead / Data Team Lead** | Administers the approved tool list; evaluates new AI tool requests; operates the de-identification pipeline; certifies that de-identified datasets satisfy k-anonymity before release to grant writers; maintains technical safeguards for restricted data. |
| **All Staff, Contractors, and Volunteers** | Read and acknowledge this policy annually; complete AI awareness training; report suspected data incidents to [Designated Privacy Contact] within 24 hours of discovery; do not use unapproved tools with organizational data. |

---

### 15. Data Classification Taxonomy

[Organization Name] classifies all organizational data into four tiers. AI tool use restrictions apply differently to each tier.

| Classification | Definition | Examples | AI Tool Use |
|---|---|---|---|
| **Public** | Information approved for unrestricted external distribution. | Published annual reports, program brochures, website content, filed 990s. | Approved AI tools may use Public data freely for drafting, editing, and summarization. |
| **Internal** | Information intended for internal use only but not sensitive if disclosed. | Staff directories, internal meeting notes, draft budgets not yet approved, non-sensitive program statistics. | Approved AI tools may use Internal data for drafting and analysis. Do not use unapproved tools. |
| **Confidential** | Sensitive organizational information whose unauthorized disclosure could harm the organization, funders, or partners. | Unannounced grant proposals, personnel records, legal correspondence, funder relationship notes, financial forecasts. | Approved AI tools may be used only when the tool has a contractual no-training commitment and the data does not include PII. Exercise caution; consider whether the task can be accomplished without AI. |
| **Restricted** | Individually identifiable information about beneficiaries, volunteers, or donors; legally regulated data (FTI, HIPAA-covered PHI, FAFSA data, FERPA records, biometric data). | Beneficiary intake records, medical or mental health referral data, income verification data from government systems, immigration status, SSNs. | AI tools are **prohibited** for Restricted data in identifiable form. Only pre-computed aggregates from de-identified datasets (with a valid `deidentification_log.json`) may be used with approved AI tools. |

When in doubt about a dataset's classification, treat it as Restricted and consult the IT Lead before using it with any AI tool.

---

### 16. Incident Response Runbook

This runbook supplements Section 11 (Incident Response) with step-by-step procedures.

#### Step 1 — Contain (0–1 hour)

- Stop using the AI tool immediately. Do not enter any additional data.
- Do not delete the conversation, session, or browser history — preserve evidence.
- Note the time of discovery, the tool used, and what data was entered.

#### Step 2 — Report (within 24 hours)

- The discovering employee contacts [Designated Privacy Contact] by phone or in person (not by email, to avoid creating additional disclosure records before the scope is assessed).
- [Designated Privacy Contact] opens an incident record documenting: date/time of discovery, reporter, tool involved, data classification of the information entered, estimated number of individuals affected (if Restricted data), and initial assessment of whether the tool's terms of service permit data deletion upon request.

#### Step 3 — Assess (24–72 hours)

- [Designated Privacy Contact] and IT Lead review the tool's data retention and processing policies to determine whether the data can be removed.
- Legal counsel is engaged if the data is Restricted (beneficiary PII, FTI, HIPAA-covered PHI, FAFSA data) to assess mandatory breach notification obligations under applicable law:
  - HIPAA: covered entities must notify HHS and affected individuals of breaches of unsecured PHI.
  - State breach notification laws: most states require notification to affected individuals when their personal information is disclosed without authorization.
  - IRC §7213 / Publication 1075: FTI incidents must be reported to the IRS Office of Safeguards within 24 hours of discovery (clock started at Step 1).

#### Step 4 — Notify (as required by law and by assessment)

- [Designated Privacy Contact] coordinates required notifications to regulators (IRS, HHS, state AG) and affected individuals, following the timelines established in applicable law.
- The ED is briefed and approves any external notifications before they are sent.

#### Step 5 — Remediate and Document

- IT Lead implements corrective controls (e.g., access restrictions, tool removal from approved list, additional training).
- A post-incident report is written documenting: root cause, affected data, notifications made, corrective actions taken, and policy changes (if any) resulting from the incident.
- Post-incident report is retained for five years.

---

### 17. Acceptable Use of AI in Grant Writing: Addendum

This addendum provides specific guidance for the development team on what AI-assisted grant writing looks like in practice.

#### Permitted AI-Assisted Tasks

- **Structural drafting**: Using AI to generate section outlines, draft boilerplate language (organization history, theory of change framework), and suggest transitions between sections.
- **Editing and polish**: Using AI to improve clarity, grammar, and tone of human-authored drafts.
- **Research summarization**: Using AI to summarize publicly available research literature, funder priorities, or sector reports — with human verification of all citations.
- **Budget narrative drafting**: Providing AI with human-supplied line-item figures and asking it to draft explanatory budget narrative. The figures must come from the organization's finance system, not from AI generation.
- **Logic model visualization**: Using AI to help structure a logic model from inputs, activities, outputs, and outcomes provided by program staff.

#### What AI Must Never Generate

- **Statistics or outcome data**: All quantitative claims in grant proposals must come from the organization's verified data systems. AI may help format or contextualize statistics, but may never generate, estimate, or extrapolate them.
- **Citations**: All citations must be independently verified. AI-generated citations are frequently hallucinated. Every reference must be looked up before inclusion.
- **Case stories from actual client data**: Composite or illustrative case stories used in grant narratives must be either (a) fully fictional and labeled as illustrative, or (b) based on real client experiences with proper consent and de-identification.
- **Funder-specific commitments**: AI must not be used to write sections that commit the organization to specific program targets, timelines, or budget allocations without human review of organizational capacity.

#### Human Review Requirements

Every section of an AI-assisted grant narrative must be reviewed and edited by a qualified staff member before submission. The Development Director or ED must conduct a final read of the complete proposal. "Reviewed" means reading carefully for accuracy, organizational voice, and factual correctness — not merely spell-checking.

---

### 18. Review Cycle

This policy is on an annual review cycle. The scheduled review date is [DATE — typically one year after the effective date]. The Development Director initiates the review process 60 days before the scheduled review date by circulating the current policy to the ED, Program Director(s), and IT Lead for comment.

Material changes — defined as any change to the Approved Tools list, the Prohibited Uses list, the Data Classification Taxonomy, or the Incident Response Runbook — require ED approval and board notification within 30 days of adoption. Minor edits (clarifying language, updated URLs, correction of typographical errors) may be adopted by the ED without board notification.

All staff are notified of any policy update within 14 days of adoption. Staff must re-acknowledge the updated policy within 30 days of notification.

---

*Reference: NTEN Generative AI Use Policy Template, available at https://www.nten.org/learn/resource-hubs/artificial-intelligence. NTEN is the leading nonprofit technology membership organization; their AI policy resources, including a six-month Nonprofit Tech Readiness cohort co-sponsored by Anthropic, are freely available to nonprofit practitioners.*
