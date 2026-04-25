# Private Foundation AI Policy Patterns

**Scope**: Major US private foundations — Ford, Robert Wood Johnson, Hewlett, Open Society, Kresge, MacArthur, Mellon, Knight, Lumina, Gates
**Policy profile for default**: `permissive`
**Snapshot date**: April 2026

---

## Overview

As of April 2026, most major US private foundations had not published formal, explicit AI-use policies for grant applications. The landscape is characterized by:

- **Informal guidance** from program officers in response to direct questions from applicants
- **Reference to sector-wide norms** (citing federal agency policies or sector convening statements) rather than original funder-specific policies
- **Internal review processes** that are beginning to address AI-generated content but have not yet produced public policy documents
- **A small number of foundation initiatives** on AI governance in the philanthropic sector that touch on grantee AI use but focus primarily on funder-side AI use in grantmaking decisions

The default policy profile for private foundations in the grantwriter plugin is therefore `permissive` — AI use in proposal preparation is generally allowed, disclosure is generally not required, and no actions are prohibited. However, the specific funder profile in the Organizational Knowledge Base (OKB) should be checked before submission, and applicants should contact program officers when in doubt.

---

## Ford Foundation

Ford Foundation had not published a formal AI policy for grant applications as of April 2026. Ford has been active in funding research on AI governance and the social impacts of AI, and has internal discussions about AI's role in grantmaking decisions (e.g., use of UpMetrics for grantee outcome aggregation). However, those internal grantmaking-side AI discussions have not produced a public applicant-side AI policy.

**Practical guidance**: No disclosure is required by Ford's published policies. Applicants should maintain internal logs for audit purposes. If using AI for substantial drafting of letters of inquiry or proposal narratives, a brief informal note to the program officer is advisable given Ford's sophistication in this space.

**Informal patterns**: Ford's program staff have informally indicated interest in proposals that reflect genuine organizational voice and specific program knowledge — which AI-generated generic content often fails to demonstrate. This is a quality concern more than a policy concern.

---

## Robert Wood Johnson Foundation (RWJF)

RWJF focuses on health equity and the social determinants of health. As of April 2026, RWJF had not published a formal AI policy for applicants. RWJF's calls for proposals typically include detailed specific questions that require organization-specific answers, which limits the utility of generic AI drafting.

**Practical guidance**: Permissive. No formal disclosure required. RWJF's application process often involves calls for letters of inquiry and invited proposals; the personal relationship with program officers is a more significant factor than AI policy in most cases.

---

## William and Flora Hewlett Foundation

Hewlett has been a leading funder of research on AI governance, technology policy, and information integrity. Hewlett Foundation does not have a published applicant-side AI policy as of April 2026, but its program staff in the Technology and Society program are among the most knowledgeable in philanthropy about AI risks and capabilities.

**Practical guidance**: Permissive for most program areas. For Hewlett's Technology and Society program, applicants proposing AI-related work should be prepared to discuss their organizational AI use practices in depth; program officers may ask directly about AI use in the proposal process as part of due diligence.

---

## Open Society Foundations (OSF)

OSF operates across a wide range of geographies and program areas. OSF had not published a formal applicant-side AI policy as of April 2026. OSF's decentralized structure means that AI policy expectations may vary by regional office and program area.

**Practical guidance**: Permissive at the policy level. OSF's emphasis on human rights and democratic values means that program staff may have strong opinions about the use of AI-generated content in proposals from civil society organizations; maintaining organizational voice is important. Contact the relevant program officer for guidance in regions where OSF has issued local guidance.

---

## Kresge Foundation

Kresge focuses on community development, education, arts and culture, environment, and health. Kresge had not published a formal AI policy as of April 2026. Kresge typically works through invited proposals and a collaborative design process with prospective grantees, which reduces the role of AI-generated boilerplate.

**Practical guidance**: Permissive. Kresge's collaborative process means the proposal is often a co-developed document; AI use in the drafting phases of that collaboration is generally acceptable provided the organization's genuine program vision is accurately represented.

---

## MacArthur Foundation

MacArthur supports research, policy, and programs across a wide range of issue areas. MacArthur had not published a formal applicant-side AI policy as of April 2026. MacArthur is a major funder of journalism, criminal justice reform, and climate change work; program staff in these areas are familiar with AI's role in those sectors and may have informal expectations about AI use in proposals.

**Practical guidance**: Permissive. MacArthur's competitive grant processes often involve detailed programmatic questions requiring specific organizational knowledge; AI is most useful for editing and formatting rather than substantive drafting.

---

## Mellon Foundation

Mellon focuses on arts and culture, higher education, and public institutions. Mellon had not published a formal applicant-side AI policy as of April 2026. Mellon has been active in discussions about AI's impact on cultural institutions and higher education, including funding work on generative AI in the humanities.

**Practical guidance**: Permissive for most program areas. For proposals from humanities scholars, Mellon's emphasis on humanistic inquiry means that AI-generated intellectual content would be a significant concern even in the absence of a formal policy. Proposals in this area should reflect genuine scholarly voice; AI may assist with editing and structural organization.

---

## Knight Foundation

Knight focuses on informed and engaged communities, journalism, and arts. Knight had not published a formal applicant-side AI policy as of April 2026. Knight has funded significant work on AI and information integrity, including journalism-related AI tools and AI's impact on local news ecosystems.

**Practical guidance**: Permissive at the policy level. Given Knight's investment in AI and journalism work, program staff are likely to have strong opinions about AI use and may appreciate transparency even when not required. A brief note about AI tool use in the cover letter or narrative is advisable for journalism-adjacent proposals.

---

## Lumina Foundation

Lumina focuses on post-secondary education and workforce development. Lumina had not published a formal applicant-side AI policy as of April 2026. Lumina's work increasingly addresses AI's impact on the workforce and on higher education credentials, which means program staff are engaged with AI issues in a programmatic context.

**Practical guidance**: Permissive. Lumina's application process typically involves detailed specific questions about program design and organizational capacity; AI assistance with editing and formatting is appropriate. Substantive program design should reflect genuine organizational expertise.

---

## Bill and Melinda Gates Foundation

Gates Foundation has extensive internal AI governance work and is a significant funder of AI-related research in global health and education. Gates had not published a formal applicant-side AI policy for external grantees as of April 2026.

**Practical guidance**: Permissive at the policy level. Gates' large program staff and detailed due diligence processes mean that AI-generated generic content is unlikely to perform well even absent a formal AI policy. Strong proposals to Gates reflect specific programmatic expertise and evidence of community engagement that AI cannot fabricate credibly.

---

## General Patterns Across Private Foundations

Several patterns emerge across major private foundations as of April 2026:

1. **No formal policies, but informal expectations**: Program officers at major foundations have informed views about AI use in proposals. Many prefer proposals that demonstrate genuine organizational voice and specific community knowledge over polished but generic AI-generated text.

2. **LOI processes limit AI utility**: Foundation grant processes that begin with letters of inquiry (LOIs) before invited proposals tend to be personal and relationship-driven. AI-generated LOIs that feel formulaic are likely to be filtered out before the invited stage.

3. **Invited proposal processes**: Many foundations move to invited proposals after initial screening, which means the relationship between program officer and applicant is already established. AI-generated content in invited proposals is particularly risky because program officers know the organization and will notice if the proposal voice does not match prior communications.

4. **Internal AI governance discussions**: Several foundations are actively discussing whether to issue formal applicant-side AI policies. The landscape may change significantly in 2026-2027. The `policy_refresh.py` script should be run against updated foundation guidance when it becomes available.

---

## Implications for the grantwriter Plugin

For private foundation applications with no funder-specific OKB profile:

1. Apply the `private-foundation-default` profile: `permissive`, all actions permitted, disclosure not required.
2. Maintain the disclosure log for internal audit purposes even when disclosure is not required externally.
3. Check the OKB for any funder-specific profile before submission; the default profile may be overridden.
4. Use `disclosure_paragraph.py --funder private-foundation-default --action draft` to confirm the permissive determination; the command exits 0 with a note to stderr that disclosure is not required.
5. For any foundation program that touches on AI governance, information integrity, or technology policy, add a note to the funder's OKB profile and consider voluntary disclosure.
6. Review this reference file and the policy snapshot annually; the private foundation AI policy landscape is rapidly evolving.
