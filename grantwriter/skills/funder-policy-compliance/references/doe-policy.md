# DOE Policy on AI Use in Grant Proposals and Project Descriptions

**Source**: Department of Energy Artificial Intelligence Use Policy; DOE Office of Science Grant Proposal AI Guidance
**Primary URL**: https://www.energy.gov/cio/articles/department-energy-artificial-intelligence-use-policy
**Policy profile**: `disclosure_required`

---

## Overview

The Department of Energy requires applicants to disclose AI use in grant proposals and project descriptions, with particular emphasis on attribution of AI-generated ideas. DOE's posture is disclosure-first: AI tools may be used in proposal preparation, but the origin of ideas must be transparent, and all AI-generated content must be verified by the responsible investigators. DOE's policy also addresses the use of AI tools on DOE networks, which has implications for organizations that receive DOE funds and use DOE computing infrastructure.

---

## Attribution of AI-Generated Ideas

DOE's most distinctive policy element is the requirement for attribution of AI-generated ideas in project descriptions. This goes beyond general acknowledgment and requires that when an AI system contributed a conceptual element — a proposed research approach, a methodological innovation, a specific technical solution — that contribution be identified as AI-generated in the project description.

The rationale for attribution is intellectual integrity: DOE wants to know whether the intellectual substance of a proposal reflects investigator expertise or AI output. Attribution-based disclosure also helps program officers evaluate whether the proposed research plan is grounded in the investigator's genuine expertise or in AI-generated content that the investigator may not fully understand.

In practice, this means:

- If AI suggested a specific experimental design and the investigator adopted it, the project description should note that the design was AI-suggested and describe how the investigator evaluated and validated it.
- If AI generated a list of potential methodological approaches and the investigator selected one, the disclosure should describe the AI's role in generating the candidate list.
- If AI was used only for editing and formatting, attribution of ideas is not required — only general AI-use acknowledgment.

---

## DOE Network and Systems Policy

DOE has issued guidance requiring a business justification to access externally-hosted AI tools (such as ChatGPT) from DOE networks. This is primarily relevant to DOE employees and contractors using DOE computing infrastructure, not to nonprofit grantees using their own systems. However, organizations that have embedded DOE staff or that operate on DOE premises may be subject to this restriction.

For nonprofits working independently of DOE networks, this requirement does not apply. The relevant policy for nonprofits is the proposal-level disclosure and attribution requirement.

---

## Verification Requirement

DOE requires that all AI-generated content be reviewed and verified by the responsible investigators before submission. This applies to:

- All technical and scientific claims in the project description
- All descriptions of proposed methodologies and experimental designs
- All descriptions of facilities, equipment, and capabilities
- All quantitative projections (expected performance, projected outcomes, timeline estimates)

DOE has noted that AI systems may produce technically plausible but scientifically incorrect content in specialized domains, and that investigators bear full responsibility for identifying and correcting such errors before submission.

---

## Progress Reports and Post-Award Compliance

DOE's AI disclosure policy extends to progress reports and final reports submitted after award. If AI tools are used in preparing these reports, the same attribution and verification requirements apply. Progress reports that contain AI-generated descriptions of research results are subject to the same scrutiny as original proposals.

This is particularly relevant for nonprofit organizations that receive DOE grants for applied energy technology, community energy programs, or environmental cleanup work: the compliance monitoring team must ensure that AI-assisted progress reporting includes appropriate disclosure.

---

## Comparison with NIH and NSF

DOE occupies a middle position in the federal AI policy landscape:

| Dimension | DOE | NSF | NIH |
|-----------|-----|-----|-----|
| Drafting permitted | Yes | Yes | No (substantive) |
| Disclosure required | Yes + attribution of ideas | Encouraged | N/A |
| Network restrictions | DOE networks only | None | None |
| Post-award applicability | Yes (progress reports) | Not explicitly | Yes (progress reports) |
| Verification requirement | Explicit | Implied | N/A (use prohibited) |

---

## Implications for the grantwriter Plugin

For DOE applications:

1. All grantwriter tool actions are permitted, including `draft`.
2. The disclosure log must capture all AI tool-use events, including the `action_type` for each event.
3. The `draft` action log entries should be used to generate the attribution disclosure: what ideas were AI-generated and in what sections.
4. Use `disclosure_paragraph.py --funder doe --action draft` to generate the disclosure paragraph.
5. The disclosure paragraph template includes `[DESCRIBE_USES]` which must be replaced with a specific description of AI use, including identification of any AI-generated ideas adopted in the project description.
6. Before submission, the `validate` action should confirm that the disclosure is present and that all technical claims have been flagged for investigator verification.

---

## Practical Guidance for Nonprofit DOE Applicants

Nonprofits that apply for DOE funding (Community Development and Resilience, Building Technologies, Clean Energy Workforce Development, Weatherization Assistance Program, etc.) should establish the following internal practices:

1. **Maintain the disclosure log from the start of proposal preparation**: Log every AI tool-use event with a description of what the AI produced.
2. **Flag AI-generated ideas in draft text**: Use comments or tracked changes to mark sections where AI contributed ideas, not just editing.
3. **Conduct a verification review before finalization**: The responsible project director should review every technical claim and every AI-generated idea flag before the disclosure paragraph is finalized.
4. **Include the disclosure paragraph in the project narrative**: The standard DOE disclosure paragraph generated by the plugin is a starting point; customize the `[DESCRIBE_USES]` section to reflect the specific proposal.

---

## Key References

| Item | Detail |
|------|--------|
| Policy profile | `disclosure_required` |
| Primary URL | https://www.energy.gov/cio/articles/department-energy-artificial-intelligence-use-policy |
| Key distinguishing feature | Attribution of AI-generated ideas required (not just general acknowledgment) |
| Network restriction | DOE-network access to external AI requires business justification |
| Post-award application | Yes — progress reports and final reports |
| Plugin `draft` action | Permitted |
| Disclosure generated by | `disclosure_paragraph.py --funder doe --action draft` |
