# Plain Writing Act Reference

## Statutory Basis

The Plain Writing Act of 2010 (Pub. L. 111-274, codified at 5 U.S.C. 301 note) requires federal agencies to use plain language in every covered document that:

- Is necessary for obtaining any federal government benefit or service; or
- Provides information about any federal government benefit or service; or
- Explains to the public how to comply with a requirement that the federal government administers or enforces.

The Act applies to federal agency documents, not directly to grantee compliance reports. However, the practical effect for nonprofit grant recipients is significant: HRSA, SAMHSA, NIH, NSF, and other agencies communicate their expectations in plain language, and program officers reading grantee reports apply the same readability expectations they use for their own documents. Reports that are difficult to parse create additional work for program officers and are associated with lower performance ratings in discretionary renewal decisions.

Additionally, federal reports that are published (or may be made available under FOIA requests) must be accessible to members of the public, which incorporates both plain language and Section 508 accessibility requirements.

## Reading Level Expectations

The federal plain language standard does not specify a single Flesch-Kincaid grade-level threshold, but the Plain Language Guidelines published by the Plain Language Action and Information Network (PLAIN) — which advises the implementation of the Act — provide clear direction:

- **General public documents**: Target grade level 6–8.
- **Specialized technical or scientific documents**: Grade level 10–12 is acceptable when technical terminology is unavoidable and the audience has domain expertise.
- **Grant compliance reports**: Grade level 10–12 is the appropriate target. These documents are read by program officers with sector expertise but should not require a graduate degree in linguistics to parse.

The `section_508_lint.py` script in this skill computes the Flesch-Kincaid grade level on extracted document text and flags documents where FK grade > 14 as a Plain Writing Act proxy violation. A grade level above 14 corresponds roughly to advanced graduate-level writing and is a clear signal that sentence structure is unnecessarily complex for a compliance report audience.

## Flesch-Kincaid Grade Level Formula

The Flesch-Kincaid Grade Level (FKGL) formula:

```
FKGL = 0.39 × (words / sentences) + 11.8 × (syllables / words) − 15.59
```

The two drivers of FKGL are:

1. **Average words per sentence**: Long sentences increase the grade level. The federal plain language guidance recommends an average of 20 words per sentence or fewer for public-facing documents; 25–30 words is acceptable for technical reporting contexts.

2. **Average syllables per word**: Polysyllabic jargon inflates the grade level. Where a simpler synonym exists, use it.

## Jargon Avoidance Patterns

Compliance reports in the nonprofit and government sector are prone to several jargon patterns that the `compliance-reporting` skill should avoid or flag for human review:

### Pattern 1: Bureaucratic Nominalization

Nominalizations turn verbs into nouns, creating longer, harder-to-read sentences. Common examples in grant reporting:

| Nominalization (avoid) | Verb form (prefer) |
|---|---|
| "We conducted the implementation of the program" | "We implemented the program" |
| "Facilitation of training sessions was completed" | "We facilitated training sessions" |
| "Achievement of the performance target was accomplished" | "We achieved the performance target" |
| "Utilization of community resources was maximized" | "We used community resources fully" |

### Pattern 2: Passive Voice Overuse

Passive voice hides agency (who did what) and creates longer sentences. In compliance reports, passive voice is sometimes used to obscure accountability for missed targets:

| Passive (avoid) | Active (prefer) |
|---|---|
| "The target was not met due to enrollment challenges" | "Enrollment fell short of the target because..." |
| "Services were provided to participants" | "Staff provided services to 72 participants" |
| "Documentation was completed" | "The program director completed documentation" |

HRSA and SAMHSA program officers read hundreds of reports; passive constructions that obscure causality are noticed and associated with evasiveness.

### Pattern 3: Acronym Overload

Grant reports commonly use acronyms that are familiar to the author but opaque to a reviewer:

- Define every acronym at first use: "Youth Mentoring Initiative (YMI)" — then use "YMI" thereafter.
- Avoid creating new acronyms for program names that will appear only a few times in the report.
- Federal agency program acronyms (HRSA, SAMHSA, NCCPR, SF-425) can be used without definition in reports to those agencies; define them in foundation reports where the program officer may not have the same federal context.

### Pattern 4: Vague Outcome Language

Outcome statements that don't anchor to specific data are a readability problem and a credibility problem:

| Vague (avoid) | Specific (prefer) |
|---|---|
| "Participants showed improvement" | "38 of 40 participants (95%) scored higher at program exit than at enrollment on the SEL survey" |
| "The program had positive impacts" | "Pre-post data showed a 24-point increase in school belonging scores" |
| "Many youth were served" | "The program served 72 youth during the period, of whom 61 (85%) completed the full curriculum" |

### Pattern 5: Deficit Framing

The playbook §4.1 documents this extensively. Plain language and asset-based framing overlap: describing communities in terms of their challenges, pathologies, and deficits is both an equity failure and a readability problem. Active, specific language about what people did and achieved is clearer and more respectful.

## Sentence Structure Guidance

**Recommendation 1: Lead with the subject and verb.**
"The program served 72 youth" is clearer than "As a result of program activities designed to reach the target population identified in the approved project plan, a total of 72 youth received services."

**Recommendation 2: One idea per sentence.**
Compliance reports often chain multiple clauses with semicolons or em-dashes. Break complex sentences at the conjunction.

**Recommendation 3: Use parallel structure in lists.**
When reporting multiple outcomes, use consistent grammatical structure across all items:
- Enrolled 43 youth (not "43 youth were enrolled").
- Held 22 family engagement sessions (not "22 family engagement sessions were facilitated").
- Trained 18 mentors (not "mentor training was provided for 18 individuals").

**Recommendation 4: Anchor numbers to context.**
"72 youth" is less informative than "72 of 100 targeted youth (72% of goal)." The percentage and target context appear automatically in variance explanation output from `variance_explainer.py`.

## Additional Plain Language Guidance for Compliance Reports

### Framing Challenges Without Deficit Language

Grant compliance reports often need to explain why targets were missed. The plain language principle of active, specific writing intersects here with the equity principle of asset-based framing. Both principles push toward the same practice: describe what happened, who did what, and what changed — rather than characterizing the community or population as the source of the problem.

**Deficit framing (avoid)**: "The target-population's challenges with transportation barriers led to reduced attendance."
**Asset-based, specific framing (prefer)**: "48 of the 72 enrolled youth live more than two miles from the program site; Harborline added a weekly shuttle route in March 2026, and attendance improved by 14 percentage points in Q2."

The second formulation is not only more equitable — it is also more informative to a program officer who wants to know what was done about the attendance gap.

### Signature of Human Voice

Federal program officers reading compliance reports develop pattern recognition for AI-assisted writing that has not been edited: uniformly balanced sentence lengths, consistent use of passive constructions in the challenges sections, and absence of organizational specifics. The plain language principle of concrete and specific language is also the remedy for AI homogenization.

Before submission, a program staff member who knows the program should read the narrative aloud. Any sentence that sounds like it could describe any nonprofit's program — rather than this organization's specific program — is a candidate for rewrite. The AI provides structure and compliant language patterns; the human provides the texture.

### Federal Agency Plain Language Review

HRSA and SAMHSA program officers who review compliance reports are themselves trained in plain language principles through OMB-mandated agency programs. Reports that use inflated vocabulary, run-on sentences, or heavy nominalization signal to reviewers that the report was written under time pressure without editorial review. This does not affect the technical compliance of the report, but it does affect readability scores in post-award monitoring systems and the subjective confidence a program officer develops in the reporting organization's management capacity.

## Integration with This Plugin

The `section_508_lint.py` script implements a proxy check for Plain Writing Act compliance: it computes Flesch-Kincaid grade level on the extracted document body text and emits `FAIL: Plain Writing Act proxy: Flesch-Kincaid grade level is X` if grade > 14.

This is a proxy, not a complete assessment. A grade level below 14 does not guarantee plain language; a grade level above 14 is a reliable signal that the document needs editing. Human review against the patterns above is required before submission.

For federal compliance reports (HRSA NCCPR, SAMHSA block grant, SF-425 attachments), set `compliance_flags.plain_writing_act: true` only after the document has passed the `section_508_lint.py` check AND a human reviewer has confirmed the document is free of the jargon patterns above.

## Reference Links

- Plain Language Action and Information Network (PLAIN): https://www.plainlanguage.gov
- Federal Plain Language Guidelines (full document): https://www.plainlanguage.gov/guidelines/
- Plain Writing Act of 2010 (full text): https://www.govinfo.gov/content/pkg/PLAW-111publ274/html/PLAW-111publ274.htm
- Flesch-Kincaid readability tests: https://en.wikipedia.org/wiki/Flesch%E2%80%93Kincaid_readability_tests
- HRSA Plain Language resources: https://www.hrsa.gov/about/news/writing-tips
