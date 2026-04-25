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
