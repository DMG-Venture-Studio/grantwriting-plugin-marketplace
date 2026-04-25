# NSF Policy on Generative AI in Grant Proposals

**Source**: NSF Proposal and Award Policies and Procedures Guide (PAPPG 24-1), Chapter II.D.5
**Also**: NSF Dear Colleague Letter NSF 24-084 (Merit Review)
**Primary URL**: https://new.nsf.gov/policies/pappg/24-1/ch-2-preparing-proposal#2D5
**Policy profile**: `disclosure_required`

---

## Overview

The National Science Foundation takes a disclosure-based approach to AI use in grant proposals, in contrast to NIH's substantive-drafting prohibition. NSF encourages proposers to disclose AI use in the project description and holds proposers responsible for the accuracy of all submitted content regardless of the tools used. Reviewers are separately prohibited from using non-NSF-approved AI tools during merit review.

NSF's posture reflects the agency's view that AI tools are legitimate research productivity aids, provided applicants maintain intellectual ownership of the proposed work and do not mislead reviewers about the origin of the scientific content.

---

## The Disclosure Framework

NSF's PAPPG 24-1 includes a new section (II.D.5) addressing AI use. The key provision states that proposers "are encouraged to indicate in the project description the extent to which, if any, generative AI technology was used in the preparation of the proposal." This language is permissive and encouraging, not mandatory — but NSF has communicated through Dear Colleague Letter guidance that failure to disclose substantial AI use when it occurred is a potential integrity issue.

The practical interpretation: disclosure is technically optional but strongly advisable. An applicant who used AI to draft significant portions of the project description and does not disclose this runs a reputational risk if the use becomes apparent to reviewers or to NSF staff.

---

## What Must Be Disclosed

When disclosing AI use in the project description, the disclosure should address:

1. **What AI tools were used**: Name the specific tools (e.g., "Claude 3.5 Sonnet for literature synthesis and narrative drafting").
2. **For what purposes**: Be specific about whether AI was used for drafting, editing, literature summarization, translation, formatting, or other purposes.
3. **What human oversight was applied**: Describe how investigators reviewed and verified AI-generated content.
4. **The applicant's attestation of accuracy**: State that all content has been reviewed and that the applicant takes responsibility for its accuracy.

The disclosure may be placed at the end of the Project Description or in a separate statement. NSF does not mandate a specific format.

---

## Reviewer Prohibitions

NSF Dear Colleague Letter NSF 24-084 establishes that reviewers performing merit review must not use "non-NSF-approved AI tools" to assist in the review process. The rationale parallels NIH's peer review confidentiality concern: reviewer use of external AI tools risks exposing confidential proposal content to third-party systems.

NSF has not published a list of "NSF-approved" AI tools, which creates some ambiguity. The safe interpretation is that reviewers should not use any externally-hosted AI tool (including Claude, ChatGPT, Gemini) to assist in drafting review summaries or scoring justifications for proposals under review.

---

## Accuracy and Responsibility

NSF's PAPPG has always required proposers to attest to the accuracy of submitted information. Under the AI use guidance, this responsibility is amplified: if AI generated content that turns out to be factually incorrect, the proposer is responsible for that error, not the AI tool. NSF has explicitly stated that it does not treat AI hallucinations as a mitigating factor in compliance cases.

Practical implications:
- Never allow AI to generate specific quantitative claims (preliminary results, expected effect sizes, participant numbers) without independent verification.
- All citations must be verified against primary sources.
- All descriptions of equipment, facilities, or collaborator capabilities must be verified with the relevant parties.

---

## Dual-Use Concern: Human Reviewers and AI-Assisted Proposals

NSF program officers have informally noted that proposals where AI involvement is substantial but not disclosed are identifiable through tone inconsistencies, unusually generic methodology sections, and citation clusters that do not reflect the investigator's actual research area. The concern is not that AI was used but that AI was used to make a proposal appear more polished than the underlying science warrants, misleading the review process.

NSF's disclosure-based approach is designed to address this concern by making AI use visible and allowing reviewers to evaluate it appropriately.

---

## Interaction with Other Federal AI Policies

NSF's permissive-with-disclosure posture contrasts sharply with NIH's substantive-drafting prohibition. Organizations that submit to both agencies must maintain clear separation in their internal workflows:

- For NSF proposals: AI-assisted drafting is permitted with disclosure.
- For NIH proposals: AI-generated substantive content is prohibited regardless of disclosure.

The grantwriter plugin enforces this distinction through the `policy_profile` field. NSF is `disclosure_required`; NIH is `nih_style` (which prohibits `draft` actions).

---

## Implications for the grantwriter Plugin

For NSF-funded applications:

1. The `draft` action is permitted. The plugin may generate draft text for project descriptions, broader impact statements, and other NSF proposal sections.
2. The disclosure log must be maintained, and a disclosure paragraph must be included in the project description before submission.
3. Use `disclosure_paragraph.py --funder nsf --action draft` to generate the disclosure paragraph.
4. The NSF disclosure paragraph template includes a `[DESCRIBE_USES]` placeholder that must be filled in with a specific description of how AI was used in the preparation of that proposal.
5. Before submission, the `validate` action should confirm that the disclosure is present and that the disclosure log covers all tool-use events.

---

## Recommended Disclosure Paragraph Structure

A compliant NSF AI-use disclosure paragraph includes:

1. A statement that AI tools were used
2. Specific identification of which tools and for which purposes
3. A statement that all content has been reviewed for accuracy by the investigators
4. An attestation that the proposers take responsibility for the accuracy and integrity of all submitted content

Example structure:

> "Generative AI tools were used in the preparation of this proposal for the following purposes: [list specific uses]. All AI-generated content has been reviewed and verified by the named investigators. The proposing team takes full responsibility for the accuracy and integrity of all information contained herein."

---

## PAPPG References: Current Revision and Key AI Sections

The NSF Proposal and Award Policies and Procedures Guide (PAPPG) is updated on a regular cycle. The current revision governing AI use in proposals is **PAPPG 24-1**, effective for proposals submitted on or after January 25, 2024. Key sections relevant to AI use:

- **Chapter II.D.5 — Use of Generative AI**: The dedicated AI section added in PAPPG 24-1. States that proposers "are encouraged to indicate in the project description the extent to which, if any, generative AI technology was used in the preparation of the proposal." This is the operative disclosure provision.
- **Chapter II.C.1.d — Project Description**: The broader proposal preparation requirements that the AI disclosure section supplements. All project description content must reflect the genuine scientific contributions of the listed investigators.
- **Chapter II.E — Certifications**: The proposal certifications that the Authorized Organizational Representative signs include attestations to the accuracy of all information. An undisclosed material AI contribution could render this certification misleading.
- **Chapter XI — Significant Changes and Reporting**: Post-award reporting requirements. NSF has not issued specific guidance on AI disclosure in progress reports, but the accuracy and integrity requirements of the PAPPG extend to all representations to NSF, including post-award reports.

When PAPPG is updated (NSF updates it approximately annually), organizations should review the AI use section for any new provisions. The grantwriter plugin's policy snapshot should be updated whenever PAPPG revision-level changes affect AI policy.

---

## Reviewer-Side AI Policy

NSF Dear Colleague Letter NSF 24-084 establishes a prohibition on reviewer use of non-NSF-approved AI tools. The rationale is peer-review confidentiality: proposals contain unpublished science, preliminary data, and organizational information that are confidential to the applicant. Uploading this information to an external AI system would expose confidential proposal content to a third-party provider.

Key aspects of the reviewer prohibition:

- **What is prohibited**: Using any externally-hosted AI tool (Claude, ChatGPT, Gemini, Copilot, or similar) to process, summarize, critique, or score any application under review.
- **What is not prohibited**: Using AI tools for general scientific literature review that does not involve application content; using NSF-approved internal tools (if NSF ever designates such tools); using AI for administrative tasks unrelated to the specific application.
- **"NSF-approved" ambiguity**: NSF has not published a list of approved AI tools. The safe interpretation is that no externally-hosted AI tool is currently approved. Reviewers should treat all external AI as prohibited during active panel assignments.
- **Organizational implication**: Nonprofit staff who serve as NSF reviewers must understand that the reviewer prohibition is separate from the applicant permission. The same staff member may use AI to prepare their organization's own NSF proposal (with disclosure) but may not use AI to review another organization's NSF proposal when serving as a panelist.

---

## Intellectual Merit and Broader Impacts: AI Implications

NSF's two primary review criteria are Intellectual Merit and Broader Impacts. AI use in preparing proposals interacts with both criteria in specific ways:

**Intellectual Merit**: This criterion evaluates the potential of the proposed activity to advance knowledge. It includes the qualifications of the investigator, the quality of the approach, and the adequacy of the resources. AI use that generates a sophisticated-sounding research approach without reflecting the investigator's genuine expertise creates an authenticity problem under this criterion. An investigator who uses AI to draft a methods section that describes techniques they are not actually qualified to execute is misrepresenting their intellectual merit. Reviewers evaluating intellectual merit are assessing the investigators as much as the proposal text; AI-assisted inflation of apparent expertise is an integrity concern.

**Broader Impacts**: This criterion evaluates the potential to benefit society and contribute to desired societal outcomes. Broader impacts sections often describe community partnerships, educational activities, and dissemination plans. AI use in drafting broader impacts is generally lower-risk than AI use in drafting technical methods, because broader impacts descriptions are less likely to contain technical claims requiring specialized expertise. However, AI may generate generic, template-sounding broader impacts content that experienced reviewers recognize as unsubstantiated. Specific, evidence-based broader impacts statements that reflect the organization's actual community relationships and track record will outperform AI-generated generic language regardless of disclosure.

---

## Data Management Plans and AI Considerations

NSF requires a Data Management Plan (DMP) as a supplementary document for most proposals. If AI is used to draft the DMP:

- **Disclosure scope**: The AI disclosure in the project description should note if AI was also used to draft the DMP. The PAPPG AI section addresses the project description specifically, but the general accuracy obligation covers all proposal documents.
- **Repository and format specificity**: AI may generate DMP language referencing specific NSF-preferred repositories (NSF Public Access Repository, subject-area repositories) and metadata standards. Verify that the specific repositories and standards named are ones the investigator will actually use.
- **DMP as a compliance commitment**: The DMP becomes a post-award compliance document. NSF program officers may ask for DMP updates during the award period. An AI-generated DMP that includes commitments the investigator cannot fulfill creates post-award compliance risk.

---

## Senior Personnel Disclosure Forms

NSF proposals include biographical sketches and Current and Pending Support documents for senior personnel. These are not narrative documents where AI drafting is common, but questions arise:

**Biographical sketches**: NSF biographical sketches follow a specific format (NSF-approved SciENcv format is required for most programs). AI may assist in drafting the narrative sections (research contributions, broadening participation activities) but may not generate false credentials, fabricated publications, or inaccurate position histories. Every specific factual claim in a biographical sketch must be accurate and verifiable.

**Current and Pending Support**: This document lists all ongoing and pending funding for each senior person. AI is unlikely to be used in generating this document because it must reflect documented reality. However, if AI is used to help format or describe projects on a current and pending support form, the accuracy requirement applies strictly: incorrect disclosure of funding can constitute a false statement.

**FAQ — Do I need to disclose AI use in the biographical sketch on the AI use statement?** Technically, the PAPPG 24-1 AI disclosure section addresses the project description specifically. However, to be consistent with the spirit of NSF's disclosure policy and to avoid any appearance of incomplete transparency, organizations should include biographical sketch AI assistance in the general disclosure statement.

---

## Key References

| Item | Detail |
|------|--------|
| Policy profile | `disclosure_required` |
| Primary document | PAPPG 24-1, Section II.D.5 |
| Reviewer guidance | Dear Colleague Letter NSF 24-084 |
| Disclosure requirement | Encouraged in project description; responsible attestation required |
| Prohibited for reviewers | Non-NSF-approved AI tools during merit review |
| Consequences of non-disclosure | Reputational risk; potential integrity concern |
| Plugin `draft` action | Permitted |
| Plugin action requiring disclosure | All AI-assisted actions; disclosure paragraph generated by `disclosure_paragraph.py` |
| PAPPG revision | 24-1 (effective January 25, 2024); check for updates annually |
| Intellectual Merit implication | AI-generated methods without genuine investigator expertise is an integrity concern |
| Broader Impacts implication | AI-generic language underperforms specific evidence-based content |
