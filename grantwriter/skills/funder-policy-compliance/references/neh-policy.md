# NEH Policy on AI Use in Grant Applications

**Source**: National Endowment for the Humanities — Guidelines for Using AI in NEH Grant Applications
**URL**: https://www.neh.gov/grants/manage/guidelines-using-ai-neh-grant-applications
**Policy profile**: `disclosure_required`

---

## Overview

The National Endowment for the Humanities permits applicants to use AI tools in the preparation of grant applications, subject to an acknowledgment requirement and a strict responsibility rule: the applicant is accountable for the accuracy of all submitted content, including content generated or assisted by AI. NEH's posture is one of qualified permission — use AI if it helps, but own everything you submit.

NEH serves a diverse applicant community that includes academic institutions, archives and libraries, cultural organizations, public humanities programs, and nonprofit organizations. AI's role in this community ranges from minor editing assistance to more substantial drafting, and NEH's policy accommodates this range by requiring disclosure rather than imposing categorical prohibitions.

---

## The Acknowledgment Requirement

NEH requires applicants to acknowledge AI tool use in their applications when AI contributed to the content of the submission. The acknowledgment must appear in the application and should:

1. **Identify that AI tools were used**: A statement that AI was used is sufficient; applicants do not need to provide exhaustive technical detail about which model or version.
2. **Describe the nature of the AI use**: What tasks did AI assist with? NEH distinguishes between editing and grammar assistance (lower significance) and substantive drafting or content generation (higher significance requiring fuller acknowledgment).
3. **Affirm the applicant's responsibility for accuracy**: The acknowledgment must include a statement that the applicant has reviewed all AI-assisted content for accuracy and takes responsibility for the factual integrity of the submission.

NEH has not mandated a specific location for the acknowledgment within the application, though many applicants include it in the project narrative or as a brief statement in the work plan section.

---

## The Accuracy and Fact-Based Requirement

NEH's guidance explicitly requires that proposals be "fact-based." This means that:

- Historical claims must be accurate and verifiable.
- Claims about an organization's programs, outcomes, and capacity must reflect reality.
- Descriptions of NEH-funded prior projects must accurately represent what was accomplished.
- Interpretive claims in humanities scholarship proposals must represent the genuine intellectual position of the applicant scholars.

AI tools that generate plausible but inaccurate historical claims, fabricate citations, or produce scholarly-sounding content that does not reflect the applicant's actual intellectual position represent a compliance risk under NEH's accuracy requirement. The fact that an AI produced the error is not a mitigating factor; the applicant is responsible.

---

## Public Humanities Organizations: Special Considerations

Many NEH applicants are public humanities organizations (museums, libraries, public broadcasting entities, community archives) rather than academic researchers. For these organizations, AI use in grant preparation typically involves:

- **Program description drafting**: Describing planned public programs, exhibitions, or educational activities. AI-assisted drafting of these sections is permitted with acknowledgment.
- **Organizational capacity statements**: Describing the organization's track record, staff qualifications, and community partnerships. AI may assist with drafting; all factual claims must be verified.
- **Evaluation plan development**: Describing how the organization will measure program success. AI-assisted drafting is permitted; the evaluation methodology must reflect the organization's actual capacity and planned activities.

For public humanities organizations, the humanities scholarship integrity concern (cited above for research proposals) is less directly relevant, but the accuracy requirement applies with full force to all programmatic and organizational claims.

---

## What AI May and May Not Do Under NEH Policy

**Permitted**:
- Drafting narrative sections of the project description
- Editing and improving clarity of human-written text
- Generating outlines for the work plan and timeline
- Summarizing the organization's prior NEH projects for reference
- Checking formatting compliance with NEH guidelines
- Drafting the acknowledgment statement itself

**Requires caution**:
- Generating descriptions of specific archival or cultural materials (AI may fabricate details about collections, artworks, or historical records)
- Describing specific community partnerships (all partnership descriptions must be verified with the partners)
- Making claims about audience size, program outcomes, or community impact (must be grounded in documented data)

**Not recommended**:
- Generating scholarly argument or intellectual framing that is not consistent with the applicant scholars' actual intellectual positions
- Producing citations or references without independent verification
- Generating budget justifications without reference to actual cost data

---

## Comparison with NIH and NSF

| Dimension | NEH | NSF | NIH |
|-----------|-----|-----|-----|
| Drafting permitted | Yes | Yes | No (substantive) |
| Disclosure required | Yes (acknowledgment) | Encouraged | N/A (use prohibited) |
| Accuracy responsibility | Applicant | Applicant | Applicant |
| Reviewer AI use | Not addressed in published guidance | Prohibited (non-approved tools) | Prohibited |
| Penalty for non-compliance | Reputational; potential compliance review | Integrity concern | Misconduct referral; no funding |

---

## Implications for the grantwriter Plugin

For NEH applications:

1. All grantwriter tool actions are permitted, including `draft`.
2. The disclosure log must be maintained, capturing all AI tool-use events.
3. A disclosure acknowledgment paragraph must be included in the application before submission.
4. Use `disclosure_paragraph.py --funder neh --action draft` to generate the acknowledgment paragraph.
5. The NEH disclosure template includes `[DESCRIBE_USES]` which must be replaced with specific descriptions.
6. The `validate` action should confirm that all factual claims in the draft have been flagged for human verification.

---

## NEH Grant Categories Where AI Use Is Most Likely

Not all NEH grant programs carry equal AI-use risk. Two categories deserve special attention because of the nature of the work they fund:

**Public Humanities Projects**: These grants support public-facing humanities programming — exhibitions, documentary media, public lectures, community reading programs, digital humanities resources. AI tools are most likely to be used in drafting narrative descriptions of project activities, writing lay-accessible explanations of humanities themes, and summarizing prior research for general audiences. The core compliance concern is that AI may produce culturally or historically inaccurate content that sounds authoritative. Applicants in this category must be particularly vigilant about verifying any historical, cultural, or interpretive claims AI generates.

**Sustaining Cultural Heritage Collections**: These grants support the preservation, cataloguing, and digitization of cultural heritage materials — archival collections, museum collections, indigenous cultural artifacts, and related holdings. AI use here typically involves generating descriptions of collections or items, drafting finding aids, or summarizing collection significance. The specific risk is that AI may fabricate details about individual items or collections — inventing accession numbers, attributing works to incorrect creators, or generating plausible-sounding but fictitious provenance. For these applications, every AI-assisted item-level description must be verified against the actual physical or digital record.

---

## Acknowledged-Use vs. Unacknowledged-Use

NEH's guidance draws a meaningful distinction between acknowledged use (where the applicant discloses AI contributions) and unacknowledged use (where AI contributions occur but are not disclosed). These carry different risk profiles:

**Acknowledged use**: When an applicant discloses AI tool use in the application, NEH reviewers can evaluate the AI contributions in context. The acknowledgment demonstrates intellectual transparency, and any errors in AI-assisted content are treated as honest mistakes subject to the normal accuracy requirements. The applicant is still responsible for accuracy, but the relationship between applicant and agency is one of good faith.

**Unacknowledged use**: When an applicant uses AI to generate substantive content and does not disclose this, NEH treats the omission as an integrity issue — not merely a procedural gap. If unacknowledged use is later discovered (for example, because AI-generated text is identifiable through its characteristic patterns, or because a reviewer flags it), the consequence is reputational damage and potential referral for a compliance review. NEH has not published a specific enforcement mechanism for discovered unacknowledged AI use, but the agency's accuracy and integrity requirements provide the basis for adverse action.

The practical rule: if you used AI for anything beyond minor spelling and grammar correction, acknowledge it.

---

## Reviewer Panel Composition and Acknowledgment

NEH convenes reviewer panels for competitive grant programs. Panels typically include academic scholars in the relevant humanities fields, public humanities practitioners, and sometimes community representatives. How does AI acknowledgment affect the review?

**Reviewers who see an acknowledgment**: Reviewers are instructed to evaluate the intellectual merit and program quality of the proposal, not to penalize AI use per se. An acknowledgment that clearly describes AI's limited editorial role and affirms the applicant's responsibility for all substantive content is unlikely to affect scoring negatively. Reviewers may actually view transparent acknowledgment favorably as evidence of the applicant's integrity and self-awareness.

**Reviewers who detect unacknowledged AI content**: If a reviewer believes that significant application content was AI-generated but not disclosed, they may note this in their written comments or flag it for program staff. NEH program officers can then initiate a follow-up inquiry. This scenario is reputationally riskier than simply acknowledging use in the first instance.

**Panel composition implication**: Because NEH panels include humanities scholars who are sensitive to the intellectual authenticity of scholarly claims, proposals that use AI to generate the interpretive intellectual framing of a humanities research project — without acknowledging this — carry particular risk. Scholars are often well positioned to identify AI-characteristic language in scholarly contexts.

---

## Frequently Asked Questions

**Q: Can we use AI to draft a translation of our narrative into another language?**

The answer is probably no, or at minimum use with great caution. NEH's policy permits AI use in application preparation with acknowledgment, but translation poses a compound risk. First, AI translation of humanities content may produce translations that are technically fluent but intellectually imprecise — missing nuances of scholarly language or cultural concepts. Second, if the translated text becomes part of the application, any errors in the translation are attributed to the applicant. Third, for grants involving indigenous languages or minority languages with limited AI training data, translation quality is particularly unreliable. Applicants who need translated application materials should use professional human translators and use AI only for a first-pass rough draft that a human translator then reviews and substantially revises.

**Q: Can we use AI to summarize archival materials for the needs statement?**

Yes, if disclosed and verified. AI summarization of archival materials is a legitimate use case — an applicant may have a large collection that is difficult to describe comprehensively, and AI can help generate a coherent summary from finding aids, item lists, or descriptions. The key requirements are: (1) disclose the AI-assisted summarization in the acknowledgment; (2) verify every factual claim the AI generates against the actual collection records before including it in the application. AI may produce plausible-sounding but inaccurate claims about the age, provenance, or significance of collection items. Every claim that can be verified should be verified before submission.

---

## Key References

| Item | Detail |
|------|--------|
| Policy profile | `disclosure_required` |
| Primary document | NEH Guidelines for Using AI in NEH Grant Applications |
| URL | https://www.neh.gov/grants/manage/guidelines-using-ai-neh-grant-applications |
| Acknowledgment requirement | Required when AI contributed to application content |
| Accuracy requirement | All content must be fact-based; applicant responsible for errors |
| Penalties | Reputational risk; potential compliance review for material inaccuracies |
| Plugin `draft` action | Permitted |
| High-risk grant categories | Public Humanities Projects; Sustaining Cultural Heritage Collections |
| Acknowledged vs. unacknowledged | Acknowledged use is treated as good faith; unacknowledged use is an integrity issue |
