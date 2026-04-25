# Wellcome Trust: AI Policy for Grant Applications

**Source**: Wellcome — Use of generative AI in grant applications
**URL**: https://wellcome.org/research-funding/guidance/policies-grant-conditions/use-of-generative-ai
**Policy profile**: `disclosure_required`

---

## Overview

Wellcome Trust — one of the world's largest independent charitable funders of health research — has published explicit guidance on the use of generative AI in grant applications. Wellcome's approach is permissive with disclosure and strong accountability: applicants may use AI tools, but they must disclose that use on the application form, and they are held fully accountable for the accuracy and integrity of all submitted content.

Wellcome's policy is notable for its explicit acknowledgment of the hallucination risk. The policy states that AI can produce "outputs which may initially appear to be believable but are in fact highly inaccurate or fabricated including, but not limited to, references that sound plausible but don't exist." This is the only major funder policy reviewed for this reference set that explicitly names and defines hallucination as a compliance concern.

---

## Disclosure on the Application Form

Wellcome requires applicants to disclose AI use directly on the application form. This is a form-level requirement, not merely a suggested narrative addition. Applicants must:

1. **Indicate whether AI tools were used** in the preparation of the application.
2. **Describe the nature and extent of the AI use**: What tools? For what purposes? In which sections of the application?
3. **Attest to human review**: Confirm that all AI-assisted content has been reviewed by the responsible researchers and that all factual claims have been verified.

Failure to disclose AI use when it occurred is treated as a failure of the applicant's integrity obligations, not merely a procedural omission.

---

## The Hallucination Risk: Wellcome's Explicit Treatment

Wellcome's policy is the most explicit of any funder reviewed here in addressing the hallucination risk. The policy identifies as problematic:

- **Fabricated references**: Citations to publications, datasets, or reports that do not exist, or that exist but do not contain the cited information.
- **Inaccurate descriptive claims**: Descriptions of scientific fields, methodologies, or prior research that are plausible-sounding but factually incorrect.
- **Fabricated preliminary results**: Descriptions of experiments or studies that were not actually conducted.
- **Incorrect organizational information**: Descriptions of the applicant organization's facilities, capabilities, or track record that do not reflect reality.

Wellcome's practical guidance is that applicants must independently verify every factual claim in the application, treating AI-generated text as a draft that requires complete fact-checking rather than as a reliable source.

---

## Accountability Framework

Wellcome holds applicants "fully accountable for the accuracy and integrity of all submitted content." This means:

- If AI generated a hallucinated reference, the applicant is responsible for having submitted a false citation.
- If AI described a methodology in technically incorrect terms, the applicant is responsible for the error.
- If AI made a claim about the applicant organization's capacity that turns out to be inaccurate, the applicant is responsible.

The fact that an AI system produced the error is explicitly not a mitigating factor under Wellcome's policy. This accountability framework is identical in concept to the accountability frameworks at NIH, NSF, NEH, and DOE, but Wellcome is the clearest in articulating it.

---

## Permitted AI Uses

Wellcome permits AI use for:

- **Drafting and editing narrative sections**: Including the lay summary, research plan, case for support, and team expertise sections.
- **Literature summarization**: Generating summaries of prior research to support the scientific rationale.
- **Translation**: For applicants whose primary language is not English, AI-assisted translation is permitted subject to verification.
- **Formatting and structure**: Ensuring the application meets Wellcome's format requirements.

---

## Interaction with Wellcome's Grant Conditions

Wellcome's grant conditions require grantees to report any significant changes to the research plan or team after award. An AI-related change (e.g., a researcher departing whose contributions had been paraphrased by AI without adequate oversight) does not itself trigger a reporting obligation, but material changes to the research plan remain reportable. Wellcome has not issued specific guidance on AI use in post-award reporting, but the same disclosure and accountability principles that apply to applications are understood to extend to progress reports by analogy with other major funders.

---

## The Disclosure Paragraph in Practice

The `disclosure_paragraph.py` script generates the Wellcome disclosure paragraph from the template in the policy snapshot. The template reads:

> "This application was prepared with the assistance of generative AI tools. AI was used for the following purposes: [DESCRIBE_USES]. The applicant confirms that all content has been critically reviewed by the responsible researchers, that all factual claims have been independently verified, and that the intellectual substance of the proposed research reflects the original thinking of the named investigators. Wellcome's policy on the use of generative AI in grant applications has been followed throughout this process. The applicant takes full accountability for the accuracy and integrity of all submitted content."

Before submission, replace `[DESCRIBE_USES]` with a specific description drawn from the disclosure log. The `examples/wellcome-disclosure-paragraph.md` file shows how a completed paragraph looks for a sample application.

---

## Comparison with Other Major Funders

| Dimension | Wellcome | NIH | NSF | NEH | DOE |
|-----------|---------|-----|-----|-----|-----|
| Drafting permitted | Yes | No (substantive) | Yes | Yes | Yes |
| Form-level disclosure | Yes | N/A | No | No | No |
| Hallucination risk named | Yes (explicit) | Implicit | Implicit | Implicit | Implicit |
| Attribution of ideas | No | N/A | No | No | Yes |
| Reviewer restrictions | Not published | Yes | Yes | Not published | Not published |
| Post-award disclosure | By analogy | Yes | Not explicit | Not explicit | Yes |

---

## Implications for the grantwriter Plugin

For Wellcome applications:

1. All grantwriter tool actions are permitted, including `draft`.
2. The disclosure log must capture all tool-use events with timestamps and action types.
3. A disclosure statement must appear on the Wellcome application form — not merely in the narrative.
4. Use `disclosure_paragraph.py --funder wellcome --action draft` to generate the disclosure paragraph text for inclusion on the form and/or in the narrative.
5. The `validate` action should include a specific check that the `[DESCRIBE_USES]` placeholder has been replaced with specific language.
6. All AI-generated factual claims must be flagged for human verification before submission; this is the highest-stakes accuracy obligation of any funder in this skill's scope.
7. See `examples/wellcome-disclosure-paragraph.md` for a sample rendered paragraph.

---

## Wellcome's Two-Pillar Funding Model: Discovery vs. Translation

Wellcome organises its research funding around two broad strategic pillars. Understanding which pillar a grant falls under helps calibrate AI-use risk:

**Discovery Research**: This pillar funds fundamental biomedical, health, and humanities research aimed at generating new knowledge. Grant schemes in this pillar include Wellcome Discovery Awards (formerly Senior Research Fellowships), Early Career Awards, and Collaborative Awards. Proposals in this pillar contain substantial scientific hypothesis-setting, experimental design, and theoretical framing. AI use in drafting the scientific rationale or experimental approach carries the highest integrity risk because reviewers are assessing the intellectual originality of the proposed science. Attribution of AI-generated ideas — even though Wellcome does not mandate attribution at the level DOE does — is good practice here, because reviewers evaluating Discovery proposals are scientists who will scrutinize whether the intellectual content reflects the investigators' genuine expertise.

**Translation and Societal Impact**: This pillar funds research translation activities — clinical trials, implementation science, policy engagement, and health equity programs. Grant schemes here include Wellcome Leap programs, Translation Awards, and various global health initiatives. Proposals in this pillar describe programmatic activities, clinical protocols, and dissemination plans. AI use in drafting these sections is generally lower-risk for the intellectual authenticity concern, but clinical protocol language requires particularly careful verification: AI may generate clinically plausible but technically incorrect trial design descriptions.

---

## Clinical Research Adjacency Rules

Many Wellcome-funded projects involve clinical research or research with human participants. AI use in preparing proposals that involve clinical research requires additional care:

- **Clinical trial protocols**: Wellcome proposals for clinical trials must describe the trial design, patient population, endpoints, and safety monitoring. AI-generated clinical protocol language may use correct terminology but describe inappropriate designs (e.g., wrong comparator, inadequate sample size rationale, missing safety board structure). Every clinical design element must be reviewed by a qualified clinical researcher before submission.
- **Human subjects descriptions**: Proposals involving research with human participants must accurately describe consent procedures, participant protections, and data governance. AI may generate generic language that does not reflect the applicant's specific IRB/ethics committee approvals or planned procedures. Inaccurate descriptions of participant protections are a serious integrity concern that could affect Wellcome's ethics review of the application.
- **Regulatory compliance statements**: Some Wellcome-funded clinical research involves EU or UK regulatory frameworks (MHRA, EMA). AI may generate compliance statements that reference the wrong regulatory body or describe requirements inaccurately. Regulatory compliance language must be verified by someone with appropriate regulatory expertise.

---

## Wellcome Grant Application (WGA) Workflow Stages

The Wellcome Grant Application process proceeds through defined stages, and AI disclosure obligations apply at each relevant stage:

1. **Expression of Interest (EoI)**: Some Wellcome schemes begin with an EoI. AI use in preparing the EoI narrative is subject to the same disclosure requirement as the full application. If AI was used in the EoI, this should be noted; the disclosure does not carry forward automatically to the full application — applicants must disclose again at each stage.
2. **Full Application**: The primary stage where the complete scientific case, team details, budget, and lay summary are submitted. This is the main stage governed by Wellcome's AI policy. The application form includes the AI disclosure question.
3. **Interview / Panel Presentation**: For schemes that proceed to interview, the presenting team speaks to the application content. If AI was used substantively in preparing the written application, the interviewers' ability to discuss the content fluently and accurately will be critical. Reviewers may probe deeply into AI-assisted sections; investigators must be fully conversant with all content regardless of how it was drafted.
4. **Post-Award Reporting**: Wellcome's grant conditions require periodic progress reports. The same disclosure and verification principles that apply to the application extend to progress reports by analogy with other major funders.

---

## Rebuttal Process and AI-Disclosure Impact

Some Wellcome grant schemes include a rebuttal stage, where applicants can respond to reviewer comments before a final funding decision. How does AI disclosure affect the rebuttal?

- **Rebuttals are statements by the investigators**: The rebuttal is typically a brief document (1-2 pages) in which the applicant responds to specific reviewer concerns. This document should represent the investigators' genuine thinking and not be substantially AI-generated. Using AI to draft a rebuttal that then presents positions the investigators cannot defend in interview is a high-risk strategy.
- **Disclosure in rebuttals**: Wellcome has not published specific guidance on AI use in rebuttal documents. By analogy with the application policy, if AI is used to draft the rebuttal, this should be disclosed. However, given the short length and the directly responsive nature of rebuttal documents, AI use should be limited to editing for clarity rather than substantive drafting.
- **Consistency between application and rebuttal**: If the original application disclosed AI use and the rebuttal addresses reviewer comments about, for example, the experimental design, the rebuttal should reflect the investigators' own understanding of the design — not AI-generated alternative explanations. Inconsistency between application-stage AI-assisted content and interview-stage investigator responses can undermine the application's credibility.

---

## Cross-Jurisdiction Considerations for Non-UK Organizations

Wellcome funds research internationally. Non-UK organizations (including US nonprofits) may apply to certain Wellcome schemes directly or as consortium partners. Cross-jurisdiction considerations include:

- **Governing law**: Wellcome grant agreements are governed by English law. Disputes and compliance matters are handled under UK legal frameworks. Non-UK applicants should be aware that their contractual obligations to Wellcome are governed by English law, not US law.
- **GDPR applicability**: Wellcome is a UK entity subject to the UK GDPR (which mirrors EU GDPR). If a non-UK applicant uses AI to process personal data of UK or EU individuals (e.g., biographical information about UK-based collaborators), UK GDPR rules on data processing apply. This is analogous to the GDPR consideration in Horizon Europe applications.
- **Indirect cost rules**: Wellcome has its own indirect cost rules that differ from US federal indirect cost (F&A) frameworks. AI-generated budget narratives that use US federal framing (e.g., references to MTDC bases or federal negotiated rate agreements) will be incorrect for Wellcome applications. Budget sections must be drafted with Wellcome-specific rules in mind.
- **Currency**: Wellcome awards are typically denominated in GBP. AI-generated budget projections may default to USD. Verify all currency references in any AI-assisted budget narrative.

---

## Key References

| Item | Detail |
|------|--------|
| Policy profile | `disclosure_required` |
| URL | https://wellcome.org/research-funding/guidance/policies-grant-conditions/use-of-generative-ai |
| Disclosure location | Application form (required) + narrative (recommended) |
| Hallucination risk | Explicitly named and defined in policy text |
| Accountability | Applicant is fully accountable for all AI-assisted content |
| Plugin `draft` action | Permitted |
| Sample disclosure | `examples/wellcome-disclosure-paragraph.md` |
| Funding pillars | Discovery Research (highest intellectual authenticity risk); Translation and Societal Impact |
| Clinical adjacency | Clinical protocol and human-subjects language requires qualified human review |
| WGA stages | EoI → Full Application → Interview → Post-Award; disclose at each stage separately |
| Non-UK applicants | English law governs; UK GDPR applies; budget uses Wellcome-specific indirect cost rules |
