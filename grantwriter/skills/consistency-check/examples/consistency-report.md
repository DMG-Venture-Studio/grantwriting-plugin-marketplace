---
report_type: ConsistencyReport
schema: consistency_report.schema.json
organization: Harborline Youth Center
generated_at: "2025-03-14T09:22:00Z"
window_months: 12
version: "0.1.0"
applications_scanned:
  - application_id: "HYC-2025-HHSF"
    funder_ref: "harborline-housing-stability-fund"
    submitted_at: "2025-02-01T00:00:00Z"
    path: "applications/2025/HYC-2025-HHSF"
  - application_id: "HYC-2025-CITYGRANTS"
    funder_ref: "city-youth-development-office"
    submitted_at: "2025-03-20T00:00:00Z"
    path: "applications/2025/HYC-2025-CITYGRANTS"
contradictions_count: 2
tonal_inconsistencies_count: 1
okb_updates_proposed: 1
---

# ConsistencyReport — Harborline Youth Center

**Report date:** March 14, 2025
**Window:** Last 12 months
**Applications in window:** 2
**Contradictions found:** 2 (1 high, 1 medium)
**Tonal inconsistencies:** 1
**OKB updates proposed:** 1
**Status:** Pending development director review

---

## Applications Scanned

Two applications fall within the 12-month lookback window:

**HYC-2025-HHSF** — Submitted February 1, 2025 to the Harborline Housing Stability Fund. A $75,000 request for the Family Stabilization Program, a 24-month intensive case management service for families facing eviction or housing instability.

**HYC-2025-CITYGRANTS** — In-flight (target submission March 20, 2025) to the City Youth Development Office. A $48,000 request for the After-School Futures program, covering after-school tutoring, mentorship, and workforce readiness programming for youth ages 14–24.

Note: although these two applications describe different programs (Family Stabilization vs. After-School Futures), both draw on the organization's overall participant count for organizational capacity claims. This is where the contradiction arises.

---

## Contradictions

### Contradiction 1 — SEVERITY: HIGH

**Type:** `numeric_disagreement`

**Claim A (HYC-2025-HHSF):**
> "Harborline Youth Center served over 800 youth and families in fiscal year 2024 through our integrated housing stability, workforce, and afterschool programs."

**Claim B (HYC-2025-CITYGRANTS):**
> "Last year, Harborline reached more than 1,800 unduplicated youth and families across all program lines."

**Discrepancy:** 800 vs. 1,800 — a 125% difference. This exceeds the 50% threshold for high severity.

**Analysis:** Both claims purport to describe the same metric (total unduplicated participants across all programs, fiscal year 2024), but the numbers differ by a factor of more than two. This is not a rounding difference or a scope-of-program difference. Either 800 is an undercounting of the true figure (perhaps one draft only counted the Family Stabilization program, not the full organization), or 1,800 is an overcounting (perhaps it double-counts individuals who participated in multiple programs).

**Proposed resolution:** Resolve via OKB FunderProfile.past_awards or OutcomesData entity. The Development Director should query the M&E system or grants management database for total unduplicated participants in FY2024 across all programs. Once confirmed, record the verified figure in `OutcomesData.people_served` with a qualifier of "unduplicated, all programs, FY2024." Update both applications to cite this OKB entry with an `[OKB-CITED: OutcomesData.FY2024.all_programs.unduplicated]` annotation. The City Youth Development Office application (HYC-2025-CITYGRANTS) is still in-flight and must be corrected before submission.

**Proposed OKB canonical update:**
- Field: `OutcomesData.people_served`
- Current OKB value: (not recorded)
- Proposed value: 1,800 (as the more recent, more specific draft — pending verification)
- Confirmed by user: false

---

### Contradiction 2 — SEVERITY: MEDIUM

**Type:** `numeric_disagreement`

**Claim A (HYC-2025-HHSF):**
> "Our Family Stabilization Program has maintained a housing retention rate of 72% over the past three program years."

**Claim B (HYC-2025-CITYGRANTS):**
> "Across our programs, 85% of participants who set a housing stability goal achieved it within six months of program exit."

**Discrepancy:** 72% vs. 85% — an 18% relative difference. This falls in the medium-severity range (10–50%).

**Analysis:** These two claims may be measuring different things. "Housing retention rate" (72%) likely measures whether participants remained housed at a follow-up point, while "achieved a housing stability goal" (85%) may measure a broader or differently-defined outcome. The programs being described are different (Family Stabilization vs. After-School Futures/overall org). However, both claims appear in applications where a cross-reading funder might compare them, and the different numbers without explanation could suggest the organization's housing outcomes are inconsistent or poorly defined.

**Proposed resolution:** Clarify the measurement definitions in the OKB `OutcomesData` entity. Record `OutcomesData.family_stabilization.housing_retention_rate_3yr = 72%` with definition "remained housed at 12-month follow-up, FY2022–FY2024 cohorts." Record `OutcomesData.all_programs.housing_goal_achievement = 85%` with definition "achieved self-defined housing stability goal within 6 months of exit, FY2024 cohort." Ensure each application cites only the measure appropriate to the program being described. If HYC-2025-CITYGRANTS is citing organization-wide outcomes, it should not cite a metric derived only from the Family Stabilization Program.

---

## Tonal Inconsistencies

### Tonal Finding 1 — Register Drift

**Pattern:** `register_drift`
**Application A:** HYC-2025-HHSF (FK grade level: 8.4)
**Application B:** HYC-2025-CITYGRANTS (FK grade level: 13.2)
**Grade-level delta:** 4.8

**Note:** The Flesch-Kincaid grade level differs by 4.8 grades between these two applications. HYC-2025-HHSF reads at an eighth-grade level, which is accessible and conversational — appropriate for the Harborline Housing Stability Fund, a community foundation. HYC-2025-CITYGRANTS reads at a thirteenth-grade level (college-plus), which is dense with professional jargon and passive constructions — a style more common in government grant applications.

The gap is at the margin of the 4-grade threshold and may be intentional: city government grant reviewers are often professional staff with relevant domain expertise, and a more technical register may be appropriate. However, the Development Director should confirm this is intentional calibration rather than a draft that has not been polished to the foundation's preferred register. In particular, the evaluation plan section of HYC-2025-CITYGRANTS is driving the high grade level and may benefit from a plain-language pass before submission to verify the register matches the City Youth Development Office's reviewer profile.

---

## OKB Canonical Updates Proposed

| # | Field path | Current value | Proposed value | Confirmed |
|---|---|---|---|---|
| 1 | `OutcomesData.people_served` | (not set) | 1,800 | No |

The Development Director should verify this figure against the primary data source (M&E system, attendance log, or grant report) before confirming. Once confirmed, update the OKB record and annotate all in-flight drafts with `[OKB-CITED: OutcomesData.people_served]`.

---

## Resolution Checklist

- [ ] Query M&E system or grants management database for total unduplicated participants, FY2024, all programs
- [ ] Record verified figure in OKB `OutcomesData.people_served` with period and method qualifier
- [ ] Update HYC-2025-HHSF draft Section 2 (Organizational Capacity) with OKB-cited figure
- [ ] Update HYC-2025-CITYGRANTS draft Section 2 with OKB-cited figure (before March 20 submission)
- [ ] Clarify measurement definition for housing outcome rates; update OKB with two separate metrics
- [ ] Review register of HYC-2025-CITYGRANTS evaluation plan; confirm 13.2 FK grade is appropriate for City Youth Development Office reviewer profile
- [ ] Set `confirmed_by_user: true` on OKB update entry once figure is verified
- [ ] Re-run consistency-check after updates; confirm `contradictions` array is empty before submission

---

## Notes for the Development Director

The participant count discrepancy (800 vs. 1,800) is the most urgent finding. The HYC-2025-CITYGRANTS application is scheduled for submission in six days. If the correct figure differs substantially from 1,800, the narrative around organizational capacity may need revision as well — many funders use per-participant cost calculations to evaluate value, and the per-participant cost figure implied by 1,800 participants and an $800,000 total budget is very different from the figure implied by 800 participants.

Do not submit HYC-2025-CITYGRANTS before this contradiction is resolved. A high-severity numerical contradiction between two applications to funders in the same community is a material risk: both the Harborline Housing Stability Fund and the City Youth Development Office fund in the same geographic area, and program officers from both offices participate in the Harborline Funders Collaborative quarterly meetings.
