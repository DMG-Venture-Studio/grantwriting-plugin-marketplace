"""_review_utils.py — Shared helpers for peer-review-simulation scripts.

No line-count limit applies to this helper module.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Idempotent sys.path insert so scripts can import from proposal-drafting
# ---------------------------------------------------------------------------

_PLUGIN_ROOT = Path(__file__).resolve().parents[3]
_DRAFTING_SCRIPTS = _PLUGIN_ROOT / "skills" / "proposal-drafting" / "scripts"
if str(_DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_DRAFTING_SCRIPTS))

from _drafting_utils import tokenize_sentences  # noqa: E402


# ---------------------------------------------------------------------------
# Persona multipliers
# ---------------------------------------------------------------------------

PERSONA_MULTIPLIERS: dict[str, float] = {
    "skeptical_federal_po": 0.85,
    "generous_foundation_reviewer": 1.10,
    "custom": 1.0,
}

PERSONA_TONE_TEMPLATES: dict[str, str] = {
    "skeptical_federal_po": (
        "This proposal demonstrates some relevant experience but falls short of the "
        "evidentiary standard expected at the federal level; several criteria lack the "
        "specific, measurable data points that program officers require to defend a "
        "funding decision to agency leadership. "
        "Substantive revisions addressing the gaps identified below — particularly "
        "around quantified need and rigorous methodology — would materially strengthen "
        "the application's competitive position."
    ),
    "generous_foundation_reviewer": (
        "The proposal reflects a mission-aligned organization with genuine community "
        "roots and a promising programmatic approach that resonates with the foundation's "
        "priorities around equity and local capacity. "
        "A few targeted strengthening edits — especially to the sustainability and "
        "evaluation sections — would give the program officer the detail needed to "
        "recommend full funding without reservation."
    ),
    "custom": (
        "The draft covers the core rubric criteria with varying depth; stronger criteria "
        "benefit from concrete evidence while weaker ones would benefit from additional "
        "specificity. "
        "The prioritized revision list below identifies the highest-leverage edits."
    ),
}


# ---------------------------------------------------------------------------
# Sentence extractor for quoted passages
# ---------------------------------------------------------------------------

def extract_quoted_passages(draft_text: str, keywords: list[str], max_passages: int = 2) -> list[str]:
    """Return up to max_passages verbatim sentences from draft_text that contain
    at least one keyword (case-insensitive whole-word match).

    The first matching sentence is always included. A second non-overlapping
    sentence is included if a different keyword triggers it.
    """
    sentences = tokenize_sentences(draft_text)
    passages: list[str] = []
    used_sentences: set[str] = set()
    triggered_keywords: set[str] = set()

    kws_lower = [kw.lower() for kw in keywords]

    for sent in sentences:
        if len(passages) >= max_passages:
            break
        sent_lower = sent.lower()
        for kw in kws_lower:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, sent_lower) and sent not in used_sentences:
                # For the second passage, require a different triggering keyword
                if passages and kw in triggered_keywords:
                    continue
                passages.append(sent.strip())
                used_sentences.add(sent)
                triggered_keywords.add(kw)
                break

    return passages


# ---------------------------------------------------------------------------
# Per-criterion scorer with persona multiplier applied
# ---------------------------------------------------------------------------

def score_criterion_with_persona(
    criterion: dict,
    draft_text: str,
    persona: str,
) -> dict:
    """Score a single criterion dict against draft_text, applying the persona multiplier.

    Returns a dict matching the per_criterion_scores[] schema:
      criterion, score, max, quoted_passages, assessment
    """
    name = criterion.get("name", "")
    max_pts = criterion.get("max", 0)
    keywords = criterion.get("keywords", [])

    if not isinstance(max_pts, (int, float)):
        return {
            "criterion": name if name else "<unnamed>",
            "score": 0,
            "max": 0,
            "quoted_passages": [f"[Invalid rubric: 'max' must be numeric, got {type(max_pts).__name__}]"],
            "assessment": "Cannot score: criterion 'max' is not a number.",
            "_missed_keywords": [],
        }

    if not keywords:
        return {
            "criterion": name,
            "score": 0,
            "max": max_pts,
            "quoted_passages": ["No keywords defined; criterion cannot be scored automatically."],
            "assessment": "No keywords defined for this criterion.",
            "_missed_keywords": [],
        }

    draft_lower = draft_text.lower()
    matched_kws: list[str] = []
    missed_kws: list[str] = []

    for kw in keywords:
        pattern = r"\b" + re.escape(kw.lower()) + r"\b"
        if re.search(pattern, draft_lower):
            matched_kws.append(kw)
        else:
            missed_kws.append(kw)

    coverage = len(matched_kws) / len(keywords)
    base_score = int(max_pts * coverage)

    multiplier = PERSONA_MULTIPLIERS.get(persona, 1.0)
    if multiplier > 1.0:
        adjusted = min(max_pts, int(base_score * multiplier))
    else:
        adjusted = int(base_score * multiplier)

    # Build quoted passages
    passages = extract_quoted_passages(draft_text, keywords)
    if not passages:
        # Fallback: use a generic marker so the schema minItems constraint is met
        passages = [f"[No verbatim passage found for criterion '{name}'.]"]

    # Build assessment sentence
    if matched_kws and missed_kws:
        assessment = (
            f"Strong evidence of {', '.join(matched_kws[:2])}; "
            f"weaker on {', '.join(missed_kws[:2])}."
        )
    elif matched_kws:
        assessment = (
            f"All key terms present ({', '.join(matched_kws[:3])}); "
            f"criterion well-addressed."
        )
    else:
        assessment = (
            f"None of the expected terms ({', '.join(keywords[:3])}) found in the draft; "
            f"criterion unsupported."
        )

    return {
        "criterion": name,
        "score": adjusted,
        "max": max_pts,
        "quoted_passages": passages,
        "assessment": assessment,
        "_missed_keywords": missed_kws,
    }


# ---------------------------------------------------------------------------
# Prioritized-revision generator
# ---------------------------------------------------------------------------

REVISION_THRESHOLD = 0.60  # criteria below 60 % of max get a revision entry


def build_prioritized_revisions(per_criterion: list[dict], rubric_criteria: list[dict]) -> list[dict]:
    """For each criterion scoring below REVISION_THRESHOLD of its max,
    emit a prioritized_revisions[] entry.

    Scoring:
      < 40 % of max  -> must_fix
      40–59 %        -> should_fix
      >= 60 %        -> no entry (not a gap)
    """
    # Build keyword lookup by criterion name
    kw_by_name: dict[str, list[str]] = {
        c["name"]: c.get("keywords", []) for c in rubric_criteria
    }

    revisions: list[dict] = []
    for entry in per_criterion:
        score = entry["score"]
        max_pts = entry["max"]
        criterion = entry["criterion"]

        if max_pts == 0:
            continue

        pct = score / max_pts
        if pct >= REVISION_THRESHOLD:
            continue

        missed_kws = entry.get("_missed_keywords", kw_by_name.get(criterion, []))

        if missed_kws:
            revision_text = (
                f"Strengthen the '{criterion}' section by explicitly addressing: "
                f"{', '.join(missed_kws)}. "
                f"Add quantified evidence or cite specific program data for each missing term."
            )
        else:
            revision_text = (
                f"Expand the '{criterion}' section with additional specificity; "
                f"current coverage scores below the 60 % threshold."
            )

        expected_lift = round(max_pts * (REVISION_THRESHOLD - pct), 1)

        if pct < 0.40:
            priority = "must_fix"
        else:
            priority = "should_fix"

        entry_out: dict = {
            "priority": priority,
            "criterion": criterion,
            "revision": revision_text,
            "expected_score_lift": expected_lift,
        }
        revisions.append(entry_out)

    return revisions
