# Horizon Europe: AI Use in Grant Proposals

**Source**: Horizon Europe Guidance: Use of AI Tools in Grant Proposals; REA Guidance Note
**Primary URL**: https://ec.europa.eu/research/participants/docs/h2020-funding-guide/other/ai-tools-in-proposals.htm
**Secondary URL**: https://rea.ec.europa.eu/news/horizon-europe-guidance-use-ai-tools-proposals-2024-01-15_en
**Policy profile**: `disclosure_required`

---

## Overview

Horizon Europe — the European Union's flagship research and innovation funding programme administered through the European Commission, the Research Executive Agency (REA), and other funding bodies — requires explicit disclosure of AI tool use in grant applications. The disclosure must appear on the application form, and applicants must confirm compliance with GDPR, the EU AI Act (where applicable), and intellectual property regulations.

Horizon Europe's approach is the most legally complex of any funder reviewed in this reference set, because it sits at the intersection of research funding policy, the General Data Protection Regulation, and the EU AI Act's risk classification framework. For US nonprofit organizations applying to Horizon Europe (typically through collaborative international research programs), navigating this complexity requires attention to both the research funding rules and the underlying EU legal framework.

---

## Disclosure Requirements

Horizon Europe requires applicants to disclose AI tool use on the application form. The disclosure must address:

1. **Whether AI tools were used**: A yes/no declaration is required.
2. **What tools were used**: The specific AI systems (identified by name or type).
3. **For what purposes**: Draft generation, translation, literature synthesis, formatting, editing, or other purposes.
4. **Compliance attestation**: A confirmation that the AI tool use complied with applicable GDPR obligations, intellectual property rules, and the EU AI Act where applicable.
5. **Responsibility statement**: A confirmation that the applicant takes full responsibility for the content of the application.

Non-disclosure of AI use when it occurred may be treated as an irregularity under Horizon Europe grant agreement terms, which can affect disbursement of funds and potentially trigger a recovery of amounts already paid.

---

## GDPR Considerations

Using AI tools in the preparation of a Horizon Europe application raises GDPR considerations when the application contains personal data about researchers, participants, or beneficiaries. Key points:

- **Researcher biographical information**: Biographical sketches and CVs submitted as part of the application contain personal data (names, affiliations, career histories). If this data is input into an AI system, GDPR rules on data transfers (including cross-border transfers to non-EU AI providers) apply.
- **Research participant data**: If the application describes research involving human participants and includes any participant-identifiable information (even de-identified descriptions of a small population), GDPR transfer rules are relevant.
- **Processor agreements**: Under GDPR, using a third-party AI system to process personal data requires a data processing agreement. Most major AI providers (Anthropic, OpenAI, Google) offer such agreements for enterprise customers; individual researchers using consumer-tier access may not have them.

For US nonprofits applying through EU consortium partners, the GDPR obligations typically fall on the EU lead partner, but the US partner must ensure that any AI tool use involving EU personal data occurs under appropriate safeguards.

---

## EU AI Act Considerations

The EU AI Act, which entered into force in 2024 and is being phased in through 2026, introduces risk-based obligations for AI systems. For grant application preparation, the most relevant provisions are:

- **Prohibited AI practices**: The Act prohibits manipulative, deceptive, or subliminal AI practices that could influence evaluators. An AI system used to generate deliberately manipulative application language would fall under this prohibition.
- **High-risk AI systems**: AI systems used in recruitment and personnel decisions are classified as high-risk under the Act. Grant review processes may be analogous to personnel decisions in some contexts, though the specific applicability to grant AI review is not yet settled law.
- **Transparency obligations**: AI systems that interact with natural persons (such as conversational AI) have transparency obligations. These do not directly constrain application preparation but are relevant context.

For most nonprofit applicants using standard AI writing tools (Claude, ChatGPT, Gemini) to assist with proposal preparation, the AI Act's prohibited practices provision is the primary concern: ensure that AI-generated text does not include misleading claims, fabricated references, or manipulative framing.

---

## Intellectual Property Rules

Horizon Europe grant agreements include provisions on intellectual property (IP) generated during funded projects. The question of whether AI-generated content in a proposal constitutes IP owned by the AI provider, the applicant, or the EU is not fully resolved under current law. Applicants should:

- Use AI tools under terms that clearly establish that output belongs to the user (most enterprise AI agreements do this explicitly).
- Not include confidential information belonging to third parties in AI prompts.
- Not rely on AI to generate content that incorporates third-party IP without authorization.

The disclosure requirement for Horizon Europe includes a confirmation of IP compliance, so applicants must be able to affirm that their AI tool use did not create IP issues before submitting the declaration.

---

## Consortium Applications

Horizon Europe applications are typically submitted by international consortia. AI policy compliance obligations apply to each member of the consortium for the portions of the application they prepared. In practice, this means:

- The lead applicant must ensure that all consortium partners have disclosed their AI tool use as part of preparing their sections.
- The disclosure on the application form should reflect AI use across all partners, not just the lead.
- The lead partner's responsibility for the accuracy of the full application extends to AI-assisted content prepared by consortium partners.

For US nonprofits participating as consortium partners, the lead EU partner typically handles the formal disclosure, but the US partner must provide accurate information about their own AI use for the lead to incorporate.

---

## Implications for the grantwriter Plugin

For Horizon Europe applications:

1. All grantwriter tool actions are permitted, including `draft`.
2. The disclosure log must capture all tool-use events, including timestamp, action type, and a brief description of the output.
3. A disclosure statement must appear on the Horizon Europe application form — this is mandatory, not optional.
4. Use `disclosure_paragraph.py --funder horizon-europe --action draft` to generate the disclosure paragraph for inclusion on the form and in the narrative.
5. The `validate` action should confirm: (a) GDPR compliance for any personal data processed by AI; (b) that the `[DESCRIBE_USES]` placeholder has been replaced; (c) that IP compliance can be affirmed.
6. For consortium applications, coordinate with the EU lead partner to ensure the form-level disclosure covers all partners' AI use.

---

## Key References

| Item | Detail |
|------|--------|
| Policy profile | `disclosure_required` |
| Primary guidance | Horizon Europe Guidance: Use of AI Tools in Grant Proposals |
| Form-level disclosure | Required (not just narrative) |
| GDPR | Applies when personal data is processed by AI |
| EU AI Act | Prohibited practices and transparency obligations relevant |
| IP compliance | Must be affirmable before submitting declaration |
| Consortium applications | All partners' AI use must be disclosed by lead applicant |
| Plugin `draft` action | Permitted |
| Disclosure generated by | `disclosure_paragraph.py --funder horizon-europe --action draft` |
