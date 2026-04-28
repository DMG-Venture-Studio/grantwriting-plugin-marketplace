# Tonal Inconsistency Patterns

*For: Development Directors, Grant Writers*
*Applies to: Multi-application portfolio review*
*Version: 0.1*

---

## Purpose

This reference documents the tonal inconsistency patterns that a portfolio of simultaneous grant applications can exhibit. The consistency-check skill detects one of these patterns automatically (register drift) and flags it in the `tonal_inconsistencies` array of the `ConsistencyReport`. The remaining patterns must be identified by the Development Director during manual review, using this document as a guide.

Tonal inconsistency is a softer risk than numerical contradiction, but it is real. Funders collaborate. Program officers from a community foundation and a city grants office may sit on the same affinity group, attend the same professional development conferences, or simply talk over coffee. When an organization submits applications to both that tell a fundamentally different story about who the organization is — one data-driven and outcome-focused, the other narrative-rich and relationship-centered — the inconsistency raises questions that neither application answers on its own.

The goal is not uniformity. Different funders have different preferences, and adapting tone and emphasis to audience is appropriate and recommended (see `funder-tone-adaptation` skill). The goal is **coherence**: a portfolio of applications from the same organization should feel like they come from the same organization, even when they are calibrated for different audiences.

---

## Pattern 1: Register Drift

### What it is

Register drift occurs when the reading level or formality of prose differs substantially across applications. The consistency-check skill measures this using the Flesch-Kincaid Grade Level formula and flags a `register_drift` tonal inconsistency when any two applications differ by more than 4 grade levels.

Examples of register drift:

- A community foundation letter of inquiry at FK grade 7 (accessible, warm, conversational) alongside a federal NOFO application at FK grade 14 (highly technical, nominalized, passive-voice-heavy).
- A youth-serving organization's application to a local community trust at FK grade 8 alongside an application to a national foundation at FK grade 13, when both applications describe the same youth programming.

### When it is acceptable

A 4-grade gap between a community foundation proposal and a federal grant application is usually appropriate. Federal NOFOs, particularly NIH, NSF, and SAMHSA, have reviewer panels with doctoral-level subject-matter experts who expect technical language, citations, and formal academic register. Community funders often have volunteer board members reviewing proposals and prefer accessible language.

Register drift at this scale is appropriate when:

- The audiences have genuinely different literacy expectations (federal reviewer vs. community board member)
- The subject matter itself demands different registers (a clinical mental health program for a federal funder vs. a community wellness initiative for a local foundation)
- The organization has intentionally calibrated the register for each audience and can articulate why

### When it is a red flag

Register drift is a red flag when:

- The two applications describe the same program to funders with similar audiences (e.g., two community foundations, or two city government offices)
- The register shift appears to be accidental — one application was written by a program director who tends toward jargon; the other was polished by an outside consultant
- The same concrete claims appear in both applications but are expressed at very different levels of precision (one says "approximately 1,200 families"; the other says "1,247 unduplicated households per unit of service per program year")
- The FK grade difference exceeds 6 within a single-audience category (e.g., two private foundations)

### Remedy

Run the `reading_level_check.py` script from `proposal-drafting/scripts` on each application to identify which specific sections are driving the grade-level difference. Typical culprits are the evaluation plan (often written by M&E staff in academic register) and the needs statement (often written by the Development Director in accessible register). Bring the outlier sections closer to the target grade, which for most mixed-audience portfolios is FK grade 10–12.

---

## Pattern 2: Evidence-Style Flip

### What it is

Evidence-style flip occurs when the dominant evidentiary mode shifts across applications: one application leads with statistics and cites outcome data throughout, while another leads with narrative client vignettes and cites statistics rarely or not at all. The same program, the same outcomes, the same organization — but the evidence presented to funders tells completely different stories about what kind of organization this is and how it knows it is working.

Examples of evidence-style flip:

- Application A to a data-focused foundation: "84% of participants achieved stable housing within six months of program exit, compared to a 61% rate in the county general population (Source: County Housing Authority FY2024 Annual Report)."
- Application B to a community trust: "Maria came to our program after three years of housing instability. Today, she has her own apartment and has enrolled her two children in the neighborhood school. Stories like hers remind us why this work matters."

Both pieces of evidence are valid. The statistics establish generalizability; the vignette establishes humanity. The problem arises when the portfolio presents only one mode per application in a way that a cross-reading funder would notice.

### When it is acceptable

Evidence-style calibration is appropriate and recommended in these cases:

- The funder's RFP or guidelines explicitly request one mode over the other ("please limit data citations to no more than three; prioritize narrative descriptions of impact")
- The funder has a known preference based on the `funder-tone-adaptation` skill's analysis of the `FunderProfile.tone_notes`
- The application type genuinely calls for a different mode (a letter of inquiry is almost always narrative; a federal evaluation report is almost always statistical)

### When it is a red flag

Evidence-style flip is a red flag when:

- No funder guidance explains the difference and the funder audiences are comparable
- The organization is applying to multiple funders simultaneously and a cross-reading would reveal that the organization's outcome claims are entirely anecdotal in one application and entirely statistical in another, suggesting the data may not actually support the narrative (or vice versa)
- The statistical application cites outcomes not mentioned at all in the narrative application, or the narrative application describes a program model not mentioned in the statistical application
- Staff who wrote the two applications were unaware of each other's approach, suggesting a coordination failure in the development office

### Remedy

Review both applications for the full set of evidence deployed. Create a joint evidence inventory: all statistics, all vignettes, all citations. Then determine which pieces of evidence belong in which application based on funder guidance and audience. The goal is not to make both applications identical in style, but to ensure both applications draw from the same underlying evidence base, just presented differently. Confirm that every statistic in the statistical application has a corresponding primary source record in the OKB `OutcomesData` entity.

---

## Pattern 3: Persona Drift

### What it is

Persona drift occurs when the organizational voice — the way the organization describes itself in relation to the community it serves — shifts across applications. The most common form is a shift between first-person plural identification ("we serve", "our team", "our community") and third-person institutional distancing ("Harborline serves", "the organization provides", "the program delivers"). A subtler form is a shift in how the organization positions itself relative to the community it serves: in one application as a partner ("alongside community members"), in another as a service provider ("delivering services to"), in another as an advocate ("fighting for").

Examples of persona drift:

- Application A: "We partner with youth and families to build stable, connected lives in the Harborline corridor. Our team is rooted in this community — more than 60% of our staff grew up here or have lived here for more than a decade."
- Application B: "Harborline Youth Center provides a comprehensive array of services to low-income youth and families in the target service area. The organization employs credentialed professionals with expertise in housing, workforce development, and youth programming."

Both are accurate. The first is relationship-centered and place-based; the second is service-delivery-focused and credentials-forward. But they present the organization's identity differently in a way a cross-reading funder might find jarring.

### When it is acceptable

Persona calibration is appropriate when:

- The funder has a stated preference for one voice (some foundations explicitly prefer first-person; government funders often require third-person in formal sections)
- The application type calls for a different register (a cover letter to a foundation program officer vs. a formal federal narrative)
- The program context differs genuinely (one application describes deep-relationship youth development; another describes a one-time skills training curriculum)

### When it is a red flag

Persona drift is a red flag when:

- The two applications represent the same program to funders with similar audiences
- The voice shift reflects different staff members writing different applications without coordination, rather than intentional audience calibration
- The positioning shifts in a way that makes conflicting implicit claims about what the organization actually is — for example, calling itself a "community-led organization" in one application and a "professional service delivery organization" in another when these are substantively different organizational identities
- The shift in how the community is described (partners vs. recipients vs. beneficiaries) reflects inconsistent application of the organization's own equity or community engagement values

### Remedy

Establish an organizational voice guide as part of the OKB `Organization` entity. The guide should specify: (1) the preferred pronoun convention (first-person plural for most applications; third-person for federal formal sections); (2) how the organization describes its relationship to the community it serves; (3) which staff credentials are cited and in what format; (4) how the organization's founding story is told when relevant. With a voice guide in the OKB, the `proposal-drafting` skill can load it via `[OKB-CITED: Organization.voice_guide]` and maintain consistent persona across applications.

---

## Pattern 4: Deficit-Framing Shift

### What it is

Deficit-framing shift occurs when one application describes the community the organization serves in asset-based language (emphasizing strengths, resilience, community assets) and another describes the same community in deficit language (emphasizing needs, gaps, problems, vulnerabilities). The `proposal-drafting` skill's `self_score.py` includes a deficit-framing avoidance check, but this check is applied per-application. The cross-application pattern must be caught here.

Examples:

- Application A: "Harborline is a community of remarkable resilience. Despite systemic disinvestment, residents have built strong mutual aid networks, a vibrant small-business district, and one of the county's most active neighborhood associations."
- Application B: "Harborline's zip code 94607 is among the ten most distressed in the county. Median household income is $38,400, 44% below the county average. Youth unemployment exceeds 30%. Forty-two percent of households are housing-cost-burdened."

Both are factually accurate. Both are common in grant writing. The first is appropriate for funders who explicitly request asset-based framing (many equity-focused foundations have moved in this direction). The second is appropriate for funders who require demographic and need data (government grant programs often require this in the needs statement).

The pattern becomes a problem when the shift is driven by what the writer thought the funder wanted to hear rather than a coherent organizational stance on how to describe the community, especially when a cross-reading funder notices that the organization describes its constituents as vulnerable and in need to some funders and as strong and capable to others.

### When it is acceptable

Framing calibration is appropriate when:

- The funder's guidelines explicitly request one frame or the other
- The section of the application drives the framing (a needs statement legitimately cites need data; a sustainability section legitimately highlights community assets)
- The organization has a documented dual-framing strategy: lead with assets in relationship-building contexts, cite need data in compliance contexts

### When it is a red flag

Deficit-framing drift is a red flag when:

- No section or audience logic explains the shift
- The deficit description in one application uses language the organization has explicitly agreed to avoid in its equity commitments (e.g., "at-risk youth" when the organization has internally committed to "youth who have experienced adversity")
- The shift reflects different staff members applying different personal writing conventions rather than organizational alignment
- Both applications are going to funders who have equity-focused values and would notice the inconsistency

### Remedy

Review the organization's equity commitments, strategic plan language, and the OKB `Organization.community_description` field for the authorized community description. Align all in-flight applications to use consistent language when describing the community. For need statements that legitimately require data, cite data without deficit framing: "Our community faces systemic barriers" rather than "our community is plagued by problems." For more guidance on specific phrase substitutions, see the deficit-framing avoidance table in `proposal-drafting/references/deficit-framing-avoidance.md`.

---

## Running a Tonal Review

The consistency-check skill flags `register_drift` automatically. Patterns 2, 3, and 4 require manual review. A tonal review process:

1. Print or open all in-flight applications side by side.
2. Read the first two pages of each application without looking at which funder it targets.
3. Ask: if a stranger read all of these, would they conclude they came from the same organization? Would the organization's voice, values, and self-presentation be recognizable across all of them?
4. Flag any application that feels like it could have been written by a different organization.
5. For each flagged application, identify which of the four patterns applies.
6. Document the finding in the `ConsistencyReport` by adding an entry to `tonal_inconsistencies` with the appropriate `pattern` value, the two `application_id` values, and a `note` explaining what was observed.
7. Resolve by bringing the outlier application into alignment with the organization's voice guide before submission.

Tonal review is best done by someone other than the writer. The Development Director reviewing a grant writer's applications — or two grant writers reviewing each other's work — surfaces patterns that the writer is too close to see.
