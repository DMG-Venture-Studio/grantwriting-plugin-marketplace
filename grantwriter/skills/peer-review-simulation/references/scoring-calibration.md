# Scoring Calibration Reference

This reference explains how to interpret rubric scores produced by the
`peer-review-simulation` skill, with special attention to scale differences (1-5 vs. 1-100),
inter-rater consistency, the structural meaning of the 60% threshold, and translation of
rubric percentages to letter grades for reviewer panels that use them.

---

## 1. Scale conventions: 1-5 vs. 1-100

Grant funders use two predominant scoring scales. Understanding the structural equivalences
between them is essential for calibrating expectations from the `ReviewMemo`.

### 1.1 The 1-5 (or 1-10) point scale

Used by: Most private foundations, community foundations, many state grant programs.

Typical descriptors on a 5-point scale:
- **5 / Exceptional**: Criterion addressed comprehensively with specific evidence; no
  significant gaps; exceeds minimum expectations.
- **4 / Strong**: Criterion well-addressed; minor gaps that do not materially weaken
  the proposal.
- **3 / Adequate**: Criterion addressed but with notable gaps in specificity, evidence,
  or alignment; competitive in a low-volume field, not competitive in a high-volume one.
- **2 / Weak**: Criterion addressed superficially; major revision needed.
- **1 / Not addressed**: Criterion absent or addressed in a way that misunderstands the
  question.

The critical calibration point: **a 3 on a 5-point scale is not a passing grade** in
competitive federal review. In a highly competitive federal program where 300 applications
compete for 20 awards, the funded threshold often sits at 4.2–4.7 out of 5. A score of 3
(60% of max) is the floor for "this proposal will not be immediately rejected" — not the
floor for competitive funding.

### 1.2 The 1-100 point scale

Used by: Federal competitive grants (NIH study section, HRSA competitive programs, NSF,
DOE). Point weights are distributed across criteria by importance.

Typical criterion point allocations for a 100-point federal rubric:
- Need / Significance: 20–30 points
- Approach / Methodology: 25–40 points
- Capacity / Organizational Qualifications: 15–25 points
- Sustainability / Impact: 10–20 points
- Budget Adequacy: 5–10 points

A total score of 80/100 is typically competitive for funding consideration. Scores below
70/100 rarely fund in competitive programs with more applicants than awards. Scores above
90/100 are exceptional and rare for first-draft proposals.

### 1.3 Structural equivalences

The `ReviewMemo` represents scores as raw numbers relative to max (e.g., `"score": 17,
"max": 25`). The percentage — 68% in this example — is the cross-scale common currency:

| Percentage of max | 1-5 scale equivalent | Federal competitive interpretation |
|---|---|---|
| 90–100% | 4.5–5.0 | Exceptional; likely to fund |
| 80–89% | 4.0–4.4 | Strong; competitive |
| 70–79% | 3.5–3.9 | Adequate; competitive in low-volume programs |
| 60–69% | 3.0–3.4 | Threshold; not competitive in most federal programs |
| 40–59% | 2.0–2.9 | Weak; significant revision required |
| Below 40% | 1.0–1.9 | Not addressed; major restructuring required |

The `peer-review-simulation` skill flags criteria below 60% as requiring revision
(`must_fix` for below 40%, `should_fix` for 40–59%). This maps to the federal "not
competitive" threshold and the foundation "not adequate" threshold — a conservative,
defensible cutoff that applies across funder types.

---

## 2. Inter-rater consistency and what it means for simulation

### 2.1 Real-world inter-rater reliability in grant review

Studies of federal grant review panels consistently find moderate inter-rater reliability —
Pearson correlations of 0.4–0.6 between independent reviewers are common (Li & Agha, 2015,
Science; Pier et al., 2018, PLOS ONE). This means that two equally qualified reviewers
reading the same proposal will often differ by 10–15 points on a 100-point scale. The
implication for grant writers is sobering: even a well-written proposal has substantial
score variance due to reviewer assignment.

The two-persona simulation in this skill is designed to model the two ends of the plausible
reviewer distribution, not two equally probable reviewers. The `skeptical_federal_po`
represents the high-scrutiny end; the `generous_foundation_reviewer` represents the
high-charity end. The gap between these two personas' scores is a proxy for the variance
the proposal would experience across a real reviewer panel.

A proposal where the federal persona and the foundation persona score within 10 percentage
points of each other on every criterion is a robust proposal — one likely to score well
regardless of which specific reviewer reads it. A proposal where the two personas diverge
by 20+ percentage points on a key criterion has a criterion that is legible to a charitable
reader but fragile under scrutiny.

### 2.2 Implications for revision prioritization

When the two `ReviewMemo` outputs are compared, use the following calibration:

**Criteria where both personas score below 60%**: These are structural gaps. The evidence
is absent or too thin to support any reasonable interpretation. These are `must_fix` items
regardless of funder type.

**Criteria where only the federal persona scores below 60%**: These are evidentiary gaps —
the approach is described, but the federal bar for specificity is not met. Whether to fix
these depends on the target funder. For federal applications, treat them as `must_fix`.
For foundation applications, treat them as `should_fix`.

**Criteria where only the foundation persona scores above 80% but the federal persona scores
50–60%**: These represent the sweet spot of foundation-ready writing that needs
strengthening for federal submission. The draft is credible and mission-aligned but lacks
the quantified specificity federal review demands.

**Criteria where both personas score above 80%**: These are confirmed strengths. Do not
revise for revision's sake. Every edit to a strong section risks introducing language
that reduces the score.

### 2.3 The heuristic scorer's limitations

The v0.1 keyword-coverage scorer has a known limitation: it cannot distinguish between
a criterion that is addressed well with non-keyword language and a criterion that is not
addressed. A draft that describes "evidence-supported" activities (not matching keyword
"evidence-based") will score the Approach criterion lower than it deserves.

When interpreting `ReviewMemo` outputs from the heuristic scorer, apply these corrections:

- **Add 5–10 percentage points to each criterion score** if the draft is rich in synonyms
  and paraphrases for the rubric keywords. The heuristic is a floor estimator.
- **Treat any criterion scoring above 80% under the heuristic as genuinely strong**, because
  the keyword coverage is dense enough that even a skeptical synonym interpretation would
  keep it above the competitive threshold.
- **Focus revision energy on criteria scoring below 60% under both personas**, since those
  criteria are sparse enough that even synonym-generous interpretation would not lift them
  above the threshold.

---

## 3. The 60% threshold: structural meaning

The 60% of max threshold is not an arbitrary cutoff. It maps to three converging realities
in competitive grant review.

### 3.1 Federal review panels: the competitive funding line

In competitive federal programs, funded applications typically score at 75–90% of max.
Scores in the 60–74% range land in a "discussable" category — not immediately unfunded,
but not priority-funded without a strong overall score compensating. Scores below 60% on
a criterion signal to reviewers that the criterion is inadequately addressed, which in
federal review can trigger an application-level score reduction because reviewers weight
criterion failures more heavily than additive success.

The 60% threshold in this skill is deliberately conservative: it flags criteria that would
put the proposal in the "discussable" or worse category on that criterion. The goal is not
to produce a perfect proposal but to ensure no criterion is an obvious weak point.

### 3.2 Foundation review: the viability threshold

At community foundations, proposals below 60% of max on multiple criteria are typically
declined without a program officer recommendation — they do not make it to the board.
Program officers run an initial viability screen before full review, and proposals that
are consistently weak across criteria fail this screen. The 60% threshold aligns with
the viability line for foundation applications as well.

### 3.3 Self-assessment discipline

The playbook's Pattern 2 (persona-plus-rubric draft) asks the drafting AI to self-score
against the rubric after producing the draft. When the self-score returns a criterion
below 60%, that criterion needs a revision pass before the draft is shown to any human
reviewer. The 60% threshold is the quality gate for "draft is ready for human review" on
that criterion, not "draft is ready for submission."

### 3.4 The priority taxonomy

The `prioritized_revisions[]` array uses three priority levels:

- **`must_fix`**: Criterion scores below 40% of max. The criterion is either absent or
  represented only by tangential language. This is a submission risk that will almost
  certainly depress the overall score below the competitive threshold.

- **`should_fix`**: Criterion scores 40–59% of max. The criterion is present but thin.
  Fixing these items is high-leverage: a `should_fix` item that moves from 50% to 75% of
  max may push the overall score above the competitive threshold.

- **`nice_to_fix`**: Reserved for criteria scoring 60–74% of max where additional
  specificity would strengthen the proposal but is not required for viability. In the
  v0.1 scorer, `nice_to_fix` entries are not generated by default; they can be added
  in production Claude runs when the rubric has a "strong preferred over adequate" structure.

---

## 4. Translating rubric percentages to letter grades

Some reviewer panels — particularly at community foundations that use volunteer reviewers
who are not professional grant-makers — use letter grades or qualitative labels instead
of numeric scores. This section provides a translation table and guidance for working with
those systems.

### 4.1 Standard letter-grade equivalence

| Rubric percentage | Federal score equivalent | Letter grade | Foundation qualitative label |
|---|---|---|---|
| 90–100% | A+ / Exceptional | A | Highly competitive / Fund immediately |
| 80–89% | A / Strong | A- | Competitive / Fund |
| 70–79% | B+ / Good | B+ | Solid / Fund with conditions |
| 60–69% | B / Adequate | B | Adequate / Consider if budget allows |
| 50–59% | C+ / Marginal | C+ | Marginal / Decline unless resubmission invited |
| 40–49% | C / Weak | C | Weak / Decline |
| Below 40% | D-F / Incomplete | D or F | Not competitive / Decline |

### 4.2 Calibrating to specific funder rubrics

Not all rubrics weight criteria equally. A funder who weights Approach at 40 points and
Sustainability at 10 points is communicating that methodology is four times more important
than sustainability planning. When the `ReviewMemo` reports a score as a percentage, it
reports it as a percentage of that criterion's max — not as a percentage of the total rubric.

A proposal that earns 60% on Approach (24/40) and 90% on Sustainability (9/10) has earned
33/50 total — 66% of these two criteria combined. But from a revision-priority perspective,
the Approach criterion is more urgent to fix: it is worth more points and has more room to
improve.

When preparing a revision priority brief from the `ReviewMemo`, multiply the potential score
lift (current score vs. max) by the criterion max to get the point-impact of full resolution.
A criterion at 50% of a 40-point max has 20 points of potential uplift; a criterion at 50%
of a 10-point max has 5 points of potential uplift. Fix the high-point-value gaps first.

### 4.3 Using letter grades with review panels

When presenting the `ReviewMemo` to a non-technical review committee or to program staff
who contributed sections:

1. Map each criterion's percentage to a letter grade using the table above.
2. Present the letter grade alongside the percentage and the quoted passage that produced
   the score.
3. For criteria earning below B (below 70%), present the revision recommendation from
   `prioritized_revisions[]` as the concrete next action.
4. Reserve the full numeric `ReviewMemo` for technical staff and the grant writer; the
   letter-grade summary is a communication tool for the broader team.

This two-format approach — numeric for technical audiences, letter-grade for broader
review — aligns with how high-functioning development teams use reviewer simulation tools.
The goal is to make the revision priorities legible to the people who can act on them, not
to preserve the precision of the scoring model at the cost of stakeholder engagement.

---

## 5. Score interpretation for the Harborline sample draft

The sample draft at `tests/fixtures/proposal_drafting/sample_draft.md` (Harborline
Community Services Youth Mentoring Initiative) is the canonical test fixture for this
skill. Under the four-criterion test rubric (Need 25 pts, Approach 35 pts, Capacity 20 pts,
Sustainability 20 pts), the draft performs as follows under each persona:

**`skeptical_federal_po` (0.85 multiplier)**: The draft is strong on Need (multiple
quantified data points with ZIP code specificity), strong on Approach (MENTOR NEEP explicitly
cited, stages named), strong on Capacity (staff count, track record, audit opinion), and
strong on Sustainability (three named pillars with specific partners and earned revenue
mentioned). Under the heuristic scorer, keyword coverage is high across all four criteria.
After the 0.85 multiplier, the overall score will be in the 80–88% range, which is competitive
for federal review.

**`generous_foundation_reviewer` (1.10 multiplier, capped at max)**: The same draft earns
the 1.10 uplift on criteria already scoring well, pushing several to their max. Overall score
will approach 95–100% of max, reflecting the charitable reading a foundation reviewer would
give an asset-rich draft with strong community grounding.

The expected federal score being lower than the foundation score is the behavioral signature
of the two-persona system. Any draft where the federal score equals or exceeds the foundation
score is a signal that the heuristic multipliers are not operating correctly, and the test
`test_rubric_score_persona_difference` will catch that regression.
