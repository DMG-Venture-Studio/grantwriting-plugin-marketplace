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

## Horizon Europe Pillar Structure and Restriction Levels

Horizon Europe is organised into three Pillars, and AI-use sensitivity varies by Pillar:

**Pillar I — Excellent Science**: Funds frontier research through the European Research Council (ERC) and Marie Skłodowska-Curie Actions (MSCA), as well as research infrastructure. ERC grants in particular fund investigator-initiated frontier research where intellectual originality is central to the evaluation. ERC evaluation criteria explicitly assess the originality and significance of the research vision. AI-generated scientific framing that is not disclosed carries the highest integrity risk under Pillar I: ERC reviewers are senior researchers who are attuned to authentic intellectual contributions and may identify AI-characteristic generic language in the state-of-the-art or scientific approach sections.

**Pillar II — Global Challenges and European Industrial Competitiveness**: Funds research and innovation in thematic clusters (Health; Culture, Creativity and Inclusive Society; Civil Security; Digital Industry Space and Defence; Climate Energy Mobility; Food Bioeconomy Natural Resources Agriculture). These cluster-based calls often involve consortium proposals describing research programs with multiple work packages. AI use in drafting work package descriptions, deliverable lists, and dissemination plans is common and carries moderate risk. Verification of all technical claims and timeline projections is required.

**Pillar III — Innovative Europe**: Funds innovation through the European Innovation Council (EIC) and European Innovation Ecosystems. EIC proposals (especially EIC Pathfinder and EIC Transition) describe technology development trajectories. AI use in drafting technology readiness assessments and market opportunity descriptions requires careful verification: AI may generate overoptimistic or technically imprecise technology descriptions.

**Most-restrictive context**: ERC grants under Pillar I are the most restrictive in practice because ERC evaluation depends entirely on the perceived intellectual originality of the principal investigator. Any AI-assisted content that is not disclosed and that a reviewer attributes to the PI creates a credibility risk that could sink an otherwise strong application.

---

## Marie Skłodowska-Curie Actions (MSCA) Specifics

MSCA funds researcher mobility and training programs. MSCA proposals (Doctoral Networks, Postdoctoral Fellowships, Staff Exchanges) have a distinctive structure that affects AI-use considerations:

- **Individual fellowships (Postdoctoral Fellowships)**: The applicant researcher writes the fellowship proposal with the host supervisor. AI use in drafting the scientific proposal section and the career development plan is subject to the standard Horizon Europe disclosure requirement. However, MSCA evaluators specifically assess the researcher's individual scientific maturity and career development vision. AI-generated career narrative that does not reflect the researcher's genuine career goals and self-assessment will not survive in-depth evaluation and may be apparent to experienced MSCA evaluators.
- **Doctoral Networks**: These proposals are submitted by academic/research consortia and describe multi-beneficiary training networks. The "Excellence" criterion evaluates the quality of the research and training programme. AI use in drafting the training programme description, research objectives, and work packages requires disclosure. The consortium coordinator is responsible for ensuring that all beneficiary organisations' AI use is disclosed in the consolidated application.
- **Supervision and mentoring statements**: Some MSCA applications include statements from supervisors or mentors. These should not be AI-generated without disclosure and without the signatory's review and endorsement of the content.

---

## European AI Act Intersection

The EU AI Act (Regulation 2024/1689, in force August 2024, phased implementation through 2026) intersects with Horizon Europe AI-use policy in several ways:

- **Prohibited AI practices (Article 5)**: The Act prohibits AI systems that use subliminal, manipulative, or deceptive techniques to influence behaviour in ways that harm individuals. An AI tool used to generate deliberately misleading grant application language — overstating impact, fabricating evidence, or creating false impressions of capabilities — could fall under this prohibition if the AI system itself is designed to produce such outputs. For standard writing-assistance AI tools used in good faith, this is not a concern; the prohibition targets the AI system's design, not incidental misuse.
- **High-risk AI systems (Annex III)**: AI systems used in educational and vocational training contexts (including decisions affecting access to education) are classified as high-risk. Grant review processes for research fellowships could be analogous to educational access decisions. This classification primarily obligates the developers of AI review-support tools, not applicants using AI for proposal preparation.
- **AI research under Horizon Europe**: Proposals that themselves involve AI research or AI system development are subject to the EU AI Act's requirements for the systems being developed. If your Horizon Europe proposal describes building or deploying an AI system, the AI Act's risk classification and conformity requirements for that system are part of your project's legal compliance landscape, separate from the AI-use-in-proposal-preparation rules.
- **General-purpose AI models (Title VIII)**: Large language models and similar GPAI models used for proposal preparation have transparency and documentation obligations under the Act. These obligations fall primarily on the model providers (Anthropic, OpenAI, etc.), not on the applicants using the models.

---

## Consortium Coordinator Responsibilities

In multi-partner Horizon Europe applications, the consortium coordinator bears primary responsibility for the application's accuracy and compliance. Regarding AI disclosure:

- **Collecting partner disclosures**: The coordinator must collect information from all consortium partners about their AI tool use in preparing their sections of the application. This should be done via a coordinated process — for example, a standardised disclosure questionnaire sent to all partners before the application is finalised.
- **Consolidated disclosure on the form**: The application form's AI disclosure question must reflect AI use across all partners, not just the coordinator's own use. The coordinator is responsible for the accuracy of this consolidated disclosure.
- **Grant Agreement obligations**: Once funded, the consortium agreement and grant agreement between the European Commission and the coordinator create legal obligations. Inaccurate disclosures in the application can affect the validity of the grant agreement and trigger recovery procedures under Article 28 of the Horizon Europe model grant agreement.
- **Third-party subcontractors**: If consortium partners subcontract work to third parties, and those third parties use AI in preparing deliverables or reports, the disclosure and accuracy obligations extend to those contributions. The coordinator should include AI-use provisions in subcontracting agreements.

---

## FAQ: Third-Country Participants

**Q: Our organisation is based in the US (a third country). Do Horizon Europe AI-use rules apply to us?**

Yes. Third-country participants in Horizon Europe consortia sign the grant agreement and are bound by its terms, including any disclosure and accuracy requirements. The EU AI Act applies to AI systems deployed in the EU market, but for proposal-preparation purposes, the relevant obligations are those in the Horizon Europe grant agreement, which apply to all signatories regardless of their country.

**Q: We are a US nonprofit joining a Horizon Europe consortium. Who handles the AI disclosure on the application form?**

The EU coordinator handles the formal disclosure on the application form and is the primary contact with the European Commission. However, you must provide your coordinator with accurate information about your own AI tool use so they can complete the form correctly. Document your AI use internally and share it with the coordinator as part of the application preparation process.

**Q: Does GDPR apply to our AI use if we are based in the US?**

If you use AI to process personal data of EU or UK individuals (e.g., biographical information about EU-based collaborators, or data about EU research participants), EU GDPR rules on transfers to third countries apply. Most major AI providers offer GDPR-compliant data processing agreements for enterprise customers. US nonprofits using consumer-tier AI access may lack these agreements. Consult with your organisation's data protection advisor before using AI to process any EU personal data.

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
| Most-restrictive pillar | Pillar I (ERC) — intellectual originality most heavily evaluated |
| MSCA specifics | Individual career narrative authenticity is central to MSCA evaluation |
| EU AI Act | Prohibited practices (Art. 5) and GPAI transparency obligations (Title VIII) most relevant |
| Third-country participants | Bound by grant agreement terms; coordinator handles form disclosure |
