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

*Reference: NTEN Generative AI Use Policy Template, available at https://www.nten.org/learn/resource-hubs/artificial-intelligence. NTEN is the leading nonprofit technology membership organization; their AI policy resources, including a six-month Nonprofit Tech Readiness cohort co-sponsored by Anthropic, are freely available to nonprofit practitioners.*
