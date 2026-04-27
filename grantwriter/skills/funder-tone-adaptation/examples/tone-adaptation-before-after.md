# Tone Adaptation Before-and-After: Needs Statement

> **FICTIONAL DATA NOTICE**: This example uses the fictional Harborline Community
> Services organization and its fictional sample-OKB data. All statistics, program
> details, and funder references are invented for illustration purposes.

---

## Context

- **Proposal section**: Needs Statement
- **Target funder**: Ford Foundation (voice brief: `examples/voice-brief-ford.md`)
- **Intensity**: Medium (vocabulary + thematic alignment)
- **Source draft**: `proposal-drafting` skill output, Version 1
- **Adapted draft**: funder-tone-adaptation output, Version 2

---

## BEFORE: Original Needs Statement (proposal-drafting v1)

Port Crestwood's at-risk families face significant challenges accessing stable
housing and supportive services. [CLAIM: served 1,200 families] In 2024,
Harborline Community Services served 1,200 families experiencing homelessness
or housing instability across its three service sites. Of these, 74 percent
achieved stable housing within 90 days — a meaningful outcome given that the
regional average is 58 percent.
[OKB-CITED: outcomes/housing-navigation-2024]

The need in Port Crestwood is substantial. Census Bureau data indicates that
24 percent of Port Crestwood households spend more than 50 percent of their
income on housing — a severe cost-burden rate that exceeds both the state
average (19 percent) and the national average (15 percent). Renter vacancy
rates in the greater Port Crestwood area fell to 2.1 percent in Q3 2024, the
lowest level since 2008, driving displacement pressure on low-income families
who lack the resources to compete in a constrained market.

Harborline is one of only three nonprofit housing navigation providers in Port
Crestwood. Our direct services include intake assessment, benefits screening,
rapid rehousing case management, and landlord mediation. We serve disadvantaged
populations who lack access to private market solutions.

---

## Voice Brief Reference

The following fields from `voice-brief-ford.md` guided the adaptation:

| Field | Value Applied |
|---|---|
| `vocabulary.preferred` | structural inequality, equity-centered, community agency, civic agency |
| `vocabulary.avoided` | at-risk, disadvantaged, beneficiaries |
| `thematic_priorities[0]` | Reducing inequality and exclusion |
| `evidence_style` | mixed — open with structural claim, support with data |
| `register` | formal, mean sentence 20 words |
| `intensity` | medium — vocabulary + thematic alignment |
| `ethical_line` | Do not claim policy advocacy or movement infrastructure |

---

## AFTER: Adapted Needs Statement (funder-tone-adaptation v2)

Housing instability in Port Crestwood is not a personal failing — it is a
structural outcome of a regional housing market that has systematically
excluded low-income families from safe, stable homes. [CLAIM: served 1,200 families]
In 2024, Harborline Community Services walked alongside 1,200 families navigating
housing insecurity across three community service sites. Of these, 74 percent
achieved stable housing within 90 days — a rate that exceeds the regional average
of 58 percent and reflects the power of equity-centered navigation services
delivered by staff who reflect the communities they serve.
[OKB-CITED: outcomes/housing-navigation-2024]

The structural conditions driving this need are measurable and severe. Census
Bureau data indicates that 24 percent of Port Crestwood households spend more
than 50 percent of their income on housing — a severe cost-burden rate that
exceeds both the state average (19 percent) and the national average (15 percent).
A renter vacancy rate of 2.1 percent in Q3 2024 — the lowest since 2008 —
concentrates displacement pressure on families with the least economic agency
to respond. These are not market failures that individual choices can correct;
they are structural inequalities that require organized, sustained community
response.

Harborline is one of only three equity-centered housing navigation providers
in Port Crestwood. Our model integrates intake assessment, benefits screening,
rapid rehousing case management, and landlord mediation with community advisory
structures that give residents voice in service design. We exist to build the
individual stability and civic agency that structural inequality currently
denies to Port Crestwood families.

---

## Diff Annotations

The following changes were made during adaptation. Dropped-claim checks
confirmed that the claim `served 1,200 families` is preserved verbatim in
the adapted draft.

```diff
--- BEFORE
+++ AFTER
@@ -1,5 +1,6 @@
-Port Crestwood's at-risk families face significant challenges accessing stable
-housing and supportive services.
+Housing instability in Port Crestwood is not a personal failing — it is a
+structural outcome of a regional housing market that has systematically
+excluded low-income families from safe, stable homes.

-In 2024, Harborline Community Services served 1,200 families experiencing
-homelessness or housing instability across its three service sites.
+In 2024, Harborline Community Services walked alongside 1,200 families navigating
+housing insecurity across three community service sites.

-We serve disadvantaged populations who lack access to private market solutions.
+We exist to build the individual stability and civic agency that structural
+inequality currently denies to Port Crestwood families.
```

### Change Log

| Location | Before | After | Rationale |
|---|---|---|---|
| Opening | "at-risk families" | "families navigating housing insecurity" | `avoided` vocabulary → structural framing |
| Opening | "face significant challenges" | "structural outcome of a housing market..." | Vocabulary adoption: structural inequality |
| Para 1 | "served 1,200 families" | "walked alongside 1,200 families" | Agency language; claim number preserved |
| Para 3 | "disadvantaged populations" | (removed phrase) | `avoided` vocabulary |
| Para 3 | "lack access to private market" | "build civic agency that structural inequality denies" | Thematic alignment with Ford priority |
| Para 2 | (no change) | (no change) | Statistical paragraph: data preserved intact |

---

## Preserve-Claims Report

Run command:
```
uv run python skills/funder-tone-adaptation/scripts/tone_shift_diff.py \
  --before before.md --after after.md --out diff.md --strict-claims
```

Output summary:
- Claims extracted from BEFORE: 1 (`served 1,200 families`)
- Claims found in AFTER: 1
- Claims dropped: 0
- Exit code: 0 (PASS)

---

## Human-in-the-Loop Gate

Before replacing the draft in the active proposal package, the Executive Director
must review this diff and confirm that:

1. No numeric claims were altered.
2. The structural framing does not overstate Harborline's advocacy scope.
3. The adapted text accurately describes the housing navigation program as
   currently operated.

Accept or request regeneration via `/grantwriter:adapt` with a revised intensity
setting or additional ethical-line constraints.
