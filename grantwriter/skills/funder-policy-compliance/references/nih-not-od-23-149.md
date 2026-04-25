# NIH NOT-OD-23-149: AI Tools and Peer Review Confidentiality

**Source**: https://grants.nih.gov/grants/guide/notice-files/NOT-OD-23-149.html
**Issued**: 2023
**Applies to**: NIH peer reviewers — including all members of Study Sections, Special Emphasis Panels, and any ad hoc reviewers assigned to evaluate NIH applications

---

## Overview

NOT-OD-23-149 is a reminder notice from NIH addressing the use of AI tools by peer reviewers during the review of grant applications. The notice extends the longstanding prohibition on sharing confidential peer-review information to explicitly cover AI tools, which in practice means that reviewers may not upload, paste, or otherwise share application content with external AI systems in the course of writing their reviews.

This notice is primarily relevant to researchers who both submit NIH applications and serve as peer reviewers — a common situation in the research community. It is also relevant to nonprofit staff at organizations that participate in collaborative research projects involving investigator-initiated research, where staff members may be named as key personnel on a reviewed application or may themselves serve as subject-matter reviewers.

---

## The Peer Review Confidentiality Framework

NIH's peer review process operates under a strict confidentiality obligation. Reviewers receive access to application content — including scientific strategy sections, preliminary data, biographical sketches, and budget details — that is:

- Proprietary to the applicant
- Not publicly disclosed until after award
- Protected by federal law and NIH policy from unauthorized disclosure

The confidentiality obligation has historically prohibited reviewers from:
- Discussing application content with colleagues not assigned to the review
- Retaining copies of application materials beyond the review period
- Using application content in their own research without authorization

NOT-OD-23-149 clarifies that these prohibitions extend to AI tools. When a reviewer uploads application text to an AI system, that text is shared with a third-party system outside the controlled NIH review environment. Even if the reviewer's intent is only to generate an outline or draft a critique, the act of sharing constitutes a breach of peer-review confidentiality.

---

## What the Notice Prohibits

NOT-OD-23-149 prohibits reviewers from:

1. **Uploading application text to AI tools**: This includes the Specific Aims, Research Strategy, Human Subjects section, Biographical Sketches, and any other part of the application document.
2. **Using AI to draft or structure review critiques**: A reviewer may not paste application sections into an AI system and ask it to draft the "Strengths" or "Weaknesses" sections of the review.
3. **Using AI for scoring assistance**: Using an AI system to determine whether an application's approach is sound, or to benchmark it against other proposals, is prohibited because it requires sharing application content.
4. **Using AI to generate preliminary scores or priority score recommendations**: These activities require engagement with the application content and therefore fall under the confidentiality prohibition.

The notice does not prohibit reviewers from using AI for general scientific literature review that does not involve application content, or for administrative tasks unrelated to the specific application under review.

---

## Why This Matters for Nonprofits

Nonprofits that engage in collaborative federal research — particularly those serving as community partners, evaluation partners, or subgrantees on NIH-funded projects — may have staff who are called on to serve as reviewers for related programs. The following scenarios are relevant:

**Scenario 1: The ED as ad hoc reviewer.**
An executive director who is a recognized community expert in, say, substance use disorder treatment may be invited as an ad hoc reviewer for a NIDA or SAMHSA special emphasis panel. If this ED uses AI to help write review critiques, NOT-OD-23-149 applies. The organization's AI policy must address this scenario.

**Scenario 2: The program officer as reviewer.**
A senior program officer at a nonprofit with deep expertise in workforce development may serve on an HRSA study section. Same prohibition applies.

**Scenario 3: The researcher on the other side.**
The research PI whose application is under review has no obligations under NOT-OD-23-149 — that notice governs reviewers, not applicants. However, if the PI later serves on a panel reviewing others' applications, the prohibition applies to their reviewer role.

---

## Consequences of Violation

NIH treats peer review confidentiality violations seriously. Consequences include:

- **Removal from the reviewer pool**: A reviewer found to have shared application content with AI tools may be permanently removed from NIH review panels.
- **Disqualification of the review**: If a reviewer's score is found to have been generated with AI assistance using confidential application content, NIH may disqualify the score and initiate a re-review.
- **Institutional notification**: NIH may notify the reviewer's institution, which could trigger internal research integrity proceedings.
- **Impact on the reviewed application**: An application that was reviewed by a reviewer who violated confidentiality may be subject to re-review, potentially delaying or derailing the funding timeline for the applicant.

---

## The Relationship to NOT-OD-25-132

NOT-OD-23-149 and NOT-OD-25-132 address different actors in the NIH funding process:

| Notice | Who it governs | What it prohibits |
|--------|---------------|-------------------|
| NOT-OD-23-149 | Peer reviewers | Using AI on applications under review |
| NOT-OD-25-132 | Applicants | Using AI to develop applications |

Together, the two notices create a comprehensive restriction on AI use across the full NIH application lifecycle. The intent is to preserve the integrity of the scientific peer review process from both ends: applications must reflect the genuine intellectual contribution of the investigator, and reviews must reflect the genuine scientific judgment of the reviewer.

---

## Implications for the grantwriter Plugin

The `funder-policy-compliance` skill includes this reference as a secondary document for NIH-funder applications. The primary policy implications are:

1. **The disclosure log for NIH applications** must note that the organization has internal controls preventing staff who serve as NIH reviewers from using any grantwriter tools on applications they are reviewing.
2. **The `review` action** in the plugin context refers to internal peer-review simulation — running a simulated reviewer persona against the organization's own draft, which does not involve confidential NIH application content. This is not prohibited by NOT-OD-23-149.
3. **Organizations should include a statement in their AI policy** that any staff or affiliated investigators serving as NIH reviewers must not use grantwriter tools — or any AI tools — on applications assigned to them for review.

---

## Recommended Organizational Policy Language

> "Staff and affiliated investigators who serve as NIH peer reviewers must not use any AI tools — including the grantwriter plugin — on applications assigned to them for review. This prohibition extends to using AI to draft review critiques, structure review memos, assess scientific merit, or generate preliminary scores. The prohibition applies to the full period of the review assignment, from initial assignment to release of scores. Questions about whether a specific activity is covered by this prohibition should be directed to the designated research compliance officer."

---

## Confidentiality Scope: What Reviewers See vs. What They May Share

The NIH peer review confidentiality framework governs all information a reviewer receives in their reviewer role. Understanding the scope of what is protected helps clarify when the AI prohibition applies:

**What reviewers receive and must protect**:
- The full application package: Specific Aims, Research Strategy (Significance, Innovation, Approach), Human Subjects and Inclusion reports, Vertebrate Animals section, Biographical Sketches for all key personnel, Budget and Budget Justification, Letters of Support, and any other attachments.
- Scores assigned by other reviewers during the review process, including preliminary scores before the meeting.
- Comments and critiques written by other assigned reviewers.
- Discussions that occur during the Study Section or Special Emphasis Panel meeting.
- The identity of other reviewers assigned to the same application.

**What reviewers may not share with AI tools**:
All of the above. When a reviewer uploads any portion of an application to an AI system — even a single paragraph from the Specific Aims page — they have shared confidential application content with a third-party system. The scope of the prohibition is not limited to the most sensitive sections; it covers the entire application package and the entire review process communication.

**What is not covered by this confidentiality obligation**:
- Publicly available information about the applicant's prior publications, institution, or research area (though reviewers should not use AI to research applicants in ways that could introduce bias into the review).
- General scientific literature that the reviewer consults independently of the application content.
- The reviewer's own prior knowledge of the scientific field.

---

## Continuous Submission Policy Implications

NIH's Continuous Submission policy allows certain senior investigators (those who have served as reviewers a specified number of times in a defined period) to submit applications outside the standard receipt date windows. This policy intersects with NOT-OD-23-149 in a subtle way:

Investigators who benefit from Continuous Submission eligibility do so because of their service as reviewers. If a reviewer violates NOT-OD-23-149 by using AI on applications they are reviewing, NIH may respond by removing them from the reviewer pool. Loss of reviewer pool membership can affect Continuous Submission eligibility, because eligibility depends on ongoing or recent review service.

For prolific investigators who rely on Continuous Submission for their grant strategy, a NOT-OD-23-149 violation could therefore have downstream effects on their own submission flexibility — in addition to the direct consequences (removal from reviewer pool, possible disqualification of a review). This creates a personal incentive for senior investigators to comply carefully with the reviewer AI prohibition.

---

## Reviewer Roster Transparency

NIH does not publicly disclose the membership of active Study Sections or Special Emphasis Panels during the review period. Reviewer identities are protected to preserve the integrity of the review process and prevent applicants from attempting to contact or influence reviewers. After the review is complete, NIH may make some roster information available, but the timing and completeness vary.

The roster transparency policy is relevant to NOT-OD-23-149 in the following way: if a reviewer uses AI on an application and this is discovered, NIH's investigation will involve identifying who had access to the application — which means the roster record is central to the investigation. Reviewers should assume that their assignment to a review panel is documented and that any breach of confidentiality can be traced.

For applicants: the fact that reviewer identities are not publicly disclosed means that applicants cannot determine who reviewed their application. If an applicant believes their application was subject to a confidentiality breach (for example, they have reason to think a competitor saw their unpublished data through a reviewer), they may contact NIH's Division of Receipt and Referral or the relevant Scientific Review Officer to raise a concern. This is not a formal appeals channel but a reporting mechanism.

---

## Appeals Process

NOT-OD-23-149 itself does not establish an appeals process. The relevant appeals mechanisms are the standard NIH peer review appeal procedures, which apply when an applicant believes their application was not reviewed fairly. If an applicant believes a reviewer used AI in a way that compromised the review:

1. **Contact the Scientific Review Officer (SRO)**: The SRO oversees the review panel. An applicant who has specific evidence of a confidentiality breach (not just suspicion) may bring it to the SRO's attention.
2. **Request a procedural review**: NIH allows applicants to request a review of alleged procedural errors in the review process. A reviewer's use of AI on confidential application content could constitute a procedural error that affected the fairness of the review.
3. **Appeals to the Advisory Council**: For applications that receive scores but are not funded, applicants may appeal to the relevant Institute or Center's Advisory Council under specific circumstances. A demonstrated confidentiality breach by a reviewer could be grounds for such an appeal.
4. **No reconsideration of scientific merit**: NIH's appeals process does not include reconsideration of scientific merit scores by a new panel unless there is a demonstrated procedural error. The mere belief that a reviewer was biased — without evidence of a specific procedural violation — is generally not sufficient grounds for a successful appeal.

For reviewers found to have violated NOT-OD-23-149: there is no formal appeals process described in the notice itself. Reviewers who are removed from the reviewer pool for a violation may be able to make representations to the relevant NIH office, but the notice does not establish a specific appeals right.

---

## FAQ

**Q: I am a reviewer who used AI to summarize an application I was assigned — what do I do now?**

Contact your Scientific Review Officer (SRO) immediately and disclose what occurred. The SRO is the appropriate first point of contact. Be specific: what application did you use AI on, what AI system did you use, what content did you input, and what was the AI's output? Early voluntary disclosure is significantly better than having a breach discovered through other means. NIH's response to a voluntarily disclosed breach by a reviewer who comes forward promptly is likely to be more measured than its response to a breach that is discovered after the fact.

After disclosing to the SRO, your organisation's research integrity officer (or equivalent) should also be notified. Your institution may have independent reporting obligations or response protocols.

You should recuse yourself from the final scoring and discussion of any application you used AI on, if that has not already occurred. Notify the SRO that your score and written critique for that application should be treated as potentially compromised.

Finally, do not use the AI-generated summary or any other AI output from this incident in any further professional activities — delete it if possible, and document that you have done so.

---

## Key References

| Item | Detail |
|------|--------|
| Notice number | NOT-OD-23-149 |
| Primary URL | https://grants.nih.gov/grants/guide/notice-files/NOT-OD-23-149.html |
| Related notice | NOT-OD-25-132 (applicant AI use prohibition) |
| Governed actors | Peer reviewers (Study Section members, Special Emphasis Panel members, ad hoc reviewers) |
| Core prohibition | Uploading application content to AI tools; using AI to draft review critiques |
| Consequence | Removal from reviewer pool; potential disqualification of review |
| Confidentiality scope | Entire application package + scores + reviewer comments + panel discussions |
| Continuous Submission impact | Reviewer pool removal can affect Continuous Submission eligibility |
| Roster transparency | Reviewer identities protected during review; documented for compliance purposes |
| Appeals | Contact SRO; procedural review available for demonstrated breaches |
| Breach response | Disclose to SRO immediately; recuse from affected application; notify institutional RIO |

---

## See Also

- `references/nih-not-od-25-132.md` — the applicant-side AI use prohibition
- `examples/nih-disclosure-log.jsonl` — sample NIH disclosure log entries showing permitted tool-use actions (extract, summary, validate; no draft)
