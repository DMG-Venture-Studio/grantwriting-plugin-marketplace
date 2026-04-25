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

## DOE Office Differences: Office of Science vs. EERE vs. National Labs

Not all DOE funding programs operate under identical AI-use expectations. Three major funding arms deserve distinct treatment:

**Office of Science (SC)**: The Office of Science funds basic and fundamental energy research through programs like Basic Energy Sciences, Biological and Environmental Research, and Advanced Scientific Computing Research. These programs fund academic researchers and national laboratory scientists. The Office of Science applies the full DOE AI disclosure and attribution policy with heightened sensitivity to intellectual integrity: peer-reviewed scientific communities place high value on the authentic origin of research ideas, and attribution of AI-generated research approaches is particularly important in this context. Applications to SC programs should include granular attribution when AI contributed to the scientific approach.

**Office of Energy Efficiency and Renewable Energy (EERE)**: EERE funds applied energy technology development, clean energy workforce programs, and community energy resilience initiatives. EERE grants are often awarded to nonprofits, community development organizations, and small businesses. The AI disclosure and attribution requirements apply fully, but the practical context differs: EERE applications typically involve project descriptions of programmatic work (workforce training, community outreach, building retrofits) rather than fundamental scientific hypotheses. AI use in drafting programmatic narratives requires disclosure and verification of factual claims, but the "attribution of AI-generated ideas" requirement is less frequently triggered because EERE proposals describe activities rather than novel research concepts.

**National Laboratory Programs**: Some DOE funding flows through national laboratory-managed programs, including user facility access grants and laboratory-directed research. National laboratory staff and affiliated researchers working on DOE networks are subject to the DOE network AI policy (requiring business justification for external AI tools) in addition to the proposal-level disclosure requirement. Nonprofit applicants collaborating with national laboratories should confirm with their laboratory partner which AI tools are approved for use within the collaboration.

---

## Classified Information Adjacency

DOE funds some research in areas that are adjacent to classified or controlled unclassified information (CUI). Nonprofits are rarely direct recipients of classified DOE funding, but some programmatic areas — nuclear security, critical infrastructure protection, certain advanced energy technology programs — may involve CUI. Key considerations:

- **Never input CUI into an AI system**: AI systems that process CUI without appropriate authorization and data security controls violate DOE and federal security requirements. This applies regardless of whether the CUI is in the proposal or in supporting documentation.
- **Proposal content should be unclassified**: A grant application should not contain classified information. If a proposal touches on work that could be classified-adjacent, consult with the DOE program officer and your organization's security officer before using AI tools on any materials related to that project.
- **Third-party AI providers**: Most consumer and enterprise AI systems (including Claude, ChatGPT, Gemini) are not authorized to process CUI. Using these systems on any document that contains CUI, even inadvertently, is a compliance violation.

For most nonprofits applying to community-facing DOE programs (weatherization, clean energy workforce, community resilience), classified adjacency is not a concern. But organizations that have DOE contracts or partnerships in national security-adjacent areas must be alert to this risk.

---

## Merit Review Criteria and AI Impact

DOE merit review evaluates proposals against criteria that include scientific and technical merit, appropriateness of the proposed method or approach, competency of the applicant's personnel and adequacy of proposed resources, and reasonableness of the proposed budget. AI assistance most directly affects the evaluation of two criteria:

**Scientific and technical merit (approach)**: If AI was used to generate or refine the proposed technical approach, the attribution requirement ensures reviewers know this. A proposal where AI suggested the core technical strategy but this is not attributed may appear to reviewers to reflect a level of technical expertise the investigator does not actually possess. Reviewers evaluating technical merit rely on the authentic demonstration of expertise; undisclosed AI contributions undermine this.

**Competency of applicant's personnel**: AI-assisted drafting of biographical sketches and personnel qualifications raises the question of authenticity. AI cannot fabricate credentials (names, institutions, degrees), but it may describe qualifications in ways that overstate their relevance or significance. All personnel qualification claims must reflect actual documented qualifications.

---

## Data Management Plans and AI Use

DOE requires data management plans (DMPs) for funded research. If AI tools are used to draft the DMP, the standard attribution and verification requirements apply. Additionally:

- **AI-generated DMPs must reflect actual practice**: A DMP describes how research data will be collected, stored, documented, and shared. An AI-generated DMP that describes data management practices the applicant does not actually intend to follow is a false statement in the application. AI may draft template language that is technically correct but does not match the applicant's actual research infrastructure or data-sharing capacity.
- **Repository and format claims**: AI may populate a DMP with specific repository names, data formats, or metadata standards that are plausible but not what the applicant is actually using. Verify every specific technical claim in the DMP.
- **Post-award DMP compliance**: The DMP becomes a compliance document after award. If AI helped draft a DMP that does not reflect the applicant's actual plans, the applicant may find themselves unable to comply with their own DMP commitments. This is a post-award risk, not just an application risk.

---

## Penalties for Omitted Disclosure

DOE's AI disclosure requirement is backed by the general framework of federal grant fraud and misrepresentation law. Specific consequences for failing to disclose AI use when required include:

- **Administrative remedies**: DOE program officers may require revisions to the application, request additional documentation, or refer the matter to the DOE Office of Inspector General.
- **Recovery of funds**: If a false statement in the application (including an undisclosed AI-generated technical approach that the applicant did not have capacity to execute) contributed to an award that would not otherwise have been made, DOE may seek recovery of awarded funds.
- **Debarment**: In serious cases involving deliberate misrepresentation, the organization and its key personnel may be subject to debarment from federal contracting and grant-making.
- **False Claims Act exposure**: If the undisclosed AI use constitutes a false statement in a federal funding application, False Claims Act liability may arise. This is a high threshold that requires deliberate misrepresentation, but organizations should be aware that federal grant applications are federal documents and accuracy requirements are legally enforceable.

The practical message is not that AI use triggers penalties — disclosed AI use is permitted. The risk arises from using AI and failing to disclose it, or from including AI-generated content that is factually inaccurate without verification.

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
| Office differences | SC (basic research): highest attribution scrutiny; EERE (applied/programmatic): standard disclosure; National Labs: additional network policy |
| Classified adjacency | Never input CUI into AI tools; most nonprofit applicants are not affected |
| Penalty for non-disclosure | Administrative remedy, fund recovery, potential debarment; False Claims Act in extreme cases |
