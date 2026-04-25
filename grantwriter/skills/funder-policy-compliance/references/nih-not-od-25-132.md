# NIH NOT-OD-25-132: Generative AI in Grant Applications and Progress Reports

**Source**: https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html
**Effective date**: September 25, 2025
**Applies to**: All NIH grant applications, progress reports, and related submissions

---

## Overview

NIH NOT-OD-25-132 is the definitive federal notice governing how applicants may use generative artificial intelligence in the preparation of NIH grant applications and progress reports. It supersedes prior informal guidance and establishes explicit consequences for non-compliance. The notice reflects NIH's concern that widespread AI use in proposal preparation undermines the integrity of the peer-review system and devalues the intellectual contribution of individual investigators.

The practical effect for nonprofits and research organizations: any AI tool that produces substantive scientific or programmatic content in a NIH application is prohibited. This includes Claude, ChatGPT, Gemini, and any other large-language-model-based system when used to generate, draft, or significantly revise the core intellectual content of the application.

---

## Prohibited Actions

NOT-OD-25-132 prohibits the submission of applications whose **substantive content** was developed using generative AI. NIH defines "substantive content" to include:

- **Specific Aims**: The intellectual framing of the research problem, the proposed objectives, and the expected outcomes.
- **Research Strategy**: The significance, innovation, and approach sections. This is the heart of the application; AI-generated text in these sections constitutes a prohibited use regardless of subsequent human editing.
- **Biographical Sketches**: Descriptions of investigators' qualifications, contributions, and role on the project.
- **Human Subjects and Vertebrate Animals sections**: Descriptions of participant protections, risks, and justifications.
- **Facilities and Other Resources**: Descriptions of the applicant's capabilities.
- **Progress Reports**: Scientific progress updates in non-competing renewals; AI-drafted progress descriptions are prohibited on the same terms as original applications.

The word "substantive" is key. NIH has not defined a precise threshold, but the agency has indicated that content that could not have been produced without AI assistance — content that reflects AI generation rather than AI editing — is prohibited.

---

## Permitted Uses

NOT-OD-25-132 does not prohibit all AI use. The following uses remain permitted:

- **Grammar and spell checking**: Running a draft through grammar tools (Grammarly, word processor built-ins) does not constitute AI use for purposes of this notice.
- **Literature search and summarization**: Using AI to identify relevant publications or to generate summaries of prior literature for the investigator's review and synthesis. The investigator must synthesize; AI may assist in retrieval and initial summary.
- **Administrative and formatting tasks**: Generating cover pages, form fields, compliance checklists, and formatting assistance.
- **Budget arithmetic verification**: Using a computational tool to verify budget line items.
- **Editing and readability improvement on human-written drafts**: If the investigator writes a draft and uses AI to improve sentence clarity, reduce jargon, or adjust length — without AI altering the substantive claims — this is a gray area but likely permitted under a strict reading of the notice. Applicants in doubt should err on the side of not using AI for this purpose.

The principle: **AI may support throughput and mechanics; humans must own the intellectual substance**.

---

## The Detection Regime

NIH has explicitly stated that it uses AI detection software on submitted applications. The agency does not disclose which detection tools it uses or the threshold at which an application is flagged. This creates significant uncertainty for applicants who have used AI for permitted purposes (editing, formatting) but whose applications may nonetheless produce a high detection score due to the writing style of the investigator.

Practical implications:

1. **Do not rely on editing to "pass" a detection threshold**. If AI wrote the first substantive draft and a human edited it, NIH detection may flag the application, and the editorial layer does not constitute a defense.
2. **Document permitted AI use**. If AI was used for literature summarization or formatting, maintain an internal log. While there is currently no mandatory disclosure mechanism in NIH applications for permitted AI uses, documentation protects the applicant if a compliance question arises.
3. **Do not use AI in Specific Aims even for permitted editing**. The Specific Aims page is NIH's primary screening document. Any AI involvement in this section — even light editing — creates risk that is not worth the productivity benefit.

---

## Consequences of Non-Compliance

NOT-OD-25-132 specifies the following consequences for applications found to contain substantively AI-generated content:

- **Applications will not be funded**. An application found to have been substantially developed by AI is ineligible for award regardless of its score.
- **Misconduct referral**: Post-award detection — which NIH has indicated it will perform for highly-scored applications — can result in a referral to the Office of Research Integrity for research misconduct investigation.
- **Cost disallowances**: Funds already disbursed on an awarded application found to have violated this policy may be subject to disallowance, requiring return of funds.
- **Grant suspension or termination**: Active awards may be suspended or terminated.
- **Impact on future applications**: A misconduct finding affects the PI's ability to receive future federal funding.

---

## The 6-Application Cap

Separate from but related to NOT-OD-25-132, NIH implemented a 6-application-per-PI-per-year cap effective January 1, 2026. This cap was explicitly motivated by the agency's observation that AI tools had enabled some investigators to submit 40 or more applications per cycle, overwhelming the peer-review system. The cap is not itself an AI policy, but it reflects NIH's broader concern about AI-driven volume increases in application submissions.

For nonprofits, the cap is rarely a binding constraint (most nonprofit applicants submit far fewer than 6 per year per PI), but it is evidence of NIH's posture toward AI use: proactive restriction rather than disclosure-based permissiveness.

---

## What "Substantially Developed by AI" Means in Practice

The key ambiguity in NOT-OD-25-132 is the word "substantially." NIH has not published a precise definition, but the following interpretive framework is consistent with the notice text and with agency communications:

**Substantially AI-developed content** (prohibited):
- AI produced a first draft of a specific aims page from a topic description or abstract.
- AI wrote the significance or innovation section from a bulleted list of talking points.
- AI generated the research strategy approach section from the logic model or protocol outline.
- AI produced a biographical sketch from a CV or publication list.

**Not substantially AI-developed** (generally permitted):
- The investigator wrote a full draft; AI was used to improve sentence structure or reduce jargon.
- AI was used to identify 20 relevant citations; the investigator read them and wrote the literature review.
- AI was used to generate an outline; the investigator wrote all section content independently.
- AI was used to verify that word counts and formatting requirements were met.

**Gray area** (caution advised):
- The investigator wrote a rough draft; AI expanded each bullet point into paragraphs; the investigator revised the AI output. Whether this constitutes "substantial" AI development depends on how much of the final text is attributable to AI generation versus investigator revision. When in doubt, treat this as prohibited.

---

## Interaction with the Peer Review Confidentiality Rule (NOT-OD-23-149)

NOT-OD-23-149 is a separate but related notice prohibiting peer reviewers from using AI on applications they are reviewing. See `references/nih-not-od-23-149.md` for the full treatment. The two notices together create a comprehensive AI-use prohibition across the NIH application lifecycle: applicants may not use AI to develop applications, and reviewers may not use AI to evaluate them.

---

## Implications for the grantwriter Plugin

The `funder-policy-compliance` skill assigns NIH a `policy_profile` of `nih_style`. All `draft` actions are prohibited for `nih_style` funders. The skill REFUSES the `draft` action with exit code 2 and a message citing NOT-OD-25-132.

Permitted actions for NIH applications in the grantwriter plugin:
- `summary`: Summarizing the NOFO or related materials.
- `extract`: Extracting requirements, evaluation criteria, and compliance checklists from the NOFO.
- `review`: Running a peer-review simulation against a human-written draft.
- `validate`: Running compliance and formatting checks.
- `report`: Generating a disclosure log or compliance summary.
- `tone_adapt`: Light editing assistance on a human-written draft for readability (use with extreme caution; see gray-area discussion above).

The disclosure log for NIH applications should document every AI tool use, including permitted uses, to support the applicant's ability to respond to any post-submission compliance inquiry.

---

## Recommended Organizational Policy Language

Organizations working on NIH applications should adopt an internal policy consistent with NOT-OD-25-132. Suggested policy language:

> "For all applications submitted to the National Institutes of Health (NIH), staff and contractors may not use generative AI tools — including but not limited to Claude, ChatGPT, Gemini, Copilot, or similar systems — to draft, generate, or substantially revise the following sections: Specific Aims, Research Strategy (Significance, Innovation, Approach), Biographical Sketches, Human Subjects or Vertebrate Animals sections, Facilities and Other Resources, or any progress report narrative. AI may be used for literature search assistance, grammar checking, formatting, and administrative tasks. All AI use on NIH applications must be logged in the disclosure log per the funder-policy-compliance skill. Any question about whether a specific use is permissible must be directed to the designated compliance officer before submission."

---

## Key Dates and References

| Item | Detail |
|------|--------|
| Notice number | NOT-OD-25-132 |
| Effective date | September 25, 2025 |
| Applies to | All NIH applications and progress reports submitted on or after September 25, 2025 |
| Primary URL | https://grants.nih.gov/grants/guide/notice-files/NOT-OD-25-132.html |
| Related notice | NOT-OD-23-149 (peer review confidentiality) |
| 6-app cap effective | January 1, 2026 |
| Detection tool disclosure | Not disclosed by NIH |
| Policy profile in plugin | `nih_style` |
| Prohibited action in plugin | `draft` |
