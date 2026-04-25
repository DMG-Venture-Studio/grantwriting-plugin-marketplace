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
