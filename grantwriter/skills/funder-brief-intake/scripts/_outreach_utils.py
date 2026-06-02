"""_outreach_utils.py — Shared helpers for funder-brief-intake.

Helpers grouped:
- Hashing: canonical_json, sha256_of_candidate
- Bucket sort: BUCKET_PRECEDENCE, bucket_sort_key
- Programs (rev-2): submit_by_from_path, project_suggested_ask,
  project_application_path, project_programs
- Phrase extraction: extract_alignment_phrases
- Projection: project_writing_slots, build_tone_seed, sector_flag_to_priority
- Schema location + validation: find_schema, validate_against, format_errors
- Path safety: resolve_okb_root
- Sidebar building: sidebar_entry, sidebar_reason

Imported by writing_brief_emit.py and funder_profile_stub.py; not run directly.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from jsonschema import Draft7Validator, FormatChecker

# ---------------------------------------------------------------------------
# Bucket precedence (contract-defined order)
# ---------------------------------------------------------------------------

BUCKET_PRECEDENCE: dict[str, int] = {
    "open_within_30d": 0,
    "open_30_to_90d": 1,
    "open_90d_plus": 2,
    "rolling": 3,
    "invitation_only": 4,
    "recently_closed": 5,
}

# ---------------------------------------------------------------------------
# Canonical hashing
# ---------------------------------------------------------------------------


def canonical_json(obj: Any) -> str:
    """Serialize obj with sorted keys + UTF-8, no insignificant whitespace.

    Used so the same logical Candidate produces the same SHA-256 across runs.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_of_candidate(candidate: dict) -> str:
    """SHA-256 hex of a Candidate object's canonical JSON."""
    return hashlib.sha256(canonical_json(candidate).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------------------
# Bucket sort key
# ---------------------------------------------------------------------------


def bucket_sort_key(candidate: dict) -> tuple[int, float, str]:
    """Sort key for ordering candidates by bucket precedence then score desc.

    For candidates with web_enrichment=null (no enrichment requested) or
    deadline_bucket=null (not_yet_fetched), assigns the lowest precedence so
    they trail enriched candidates. Score-desc within bucket is encoded as -score.
    EIN is the final tie-breaker for deterministic ordering.
    """
    enrichment = candidate.get("web_enrichment")
    bucket = enrichment.get("deadline_bucket") if enrichment else None
    bucket_rank = BUCKET_PRECEDENCE.get(bucket, 99)
    score = float(candidate.get("structural_match", {}).get("score", 0))
    ein = candidate.get("ein", "")
    return (bucket_rank, -score, ein)


# ---------------------------------------------------------------------------
# Program-level helpers (rev-2: programs[] replaces the flat deadlines[])
# ---------------------------------------------------------------------------

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def submit_by_from_path(enrichment: dict | None) -> str | None:
    """ISO submit-by date for the selected program, or None.

    rev-2 derives the submit-by from web_enrichment.application_path.window — the
    window of the single best-actionable program the host selected. Returns the
    window only when it is an exact ISO date (YYYY-MM-DD); descriptive windows
    ("Q3 2026"), rolling, and invitation-only cycles have no fixed date, so the
    brief carries submit_by=None and the drafter falls back to deadline_bucket.
    """
    if not enrichment:
        return None
    path = enrichment.get("application_path")
    if not path:
        return None
    window = path.get("window")
    if isinstance(window, str) and _ISO_DATE.match(window):
        return window
    return None


def project_suggested_ask(enrichment: dict | None) -> dict | None:
    """Pass through web_enrichment.suggested_realistic_ask verbatim, or None.

    Carried unchanged so the drafter uses the program-cap-calibrated amount and
    never derives an ask from annual giving (rev-2 contract invariant). None when
    upstream found no fitting program.
    """
    if not enrichment:
        return None
    ask = enrichment.get("suggested_realistic_ask")
    if not ask:
        return None
    return {
        "amount": ask.get("amount"),
        "target_programs": list(ask.get("target_programs") or []),
        "basis": ask.get("basis", ""),
        "is_current_cycle_open": bool(ask.get("is_current_cycle_open")),
    }


def project_application_path(enrichment: dict | None) -> dict | None:
    """Pass through web_enrichment.application_path verbatim, or None."""
    if not enrichment:
        return None
    path = enrichment.get("application_path")
    if not path:
        return None
    return {
        "program_name": path.get("program_name"),
        "window": path.get("window"),
        "portal_url": path.get("portal_url"),
        "status": path.get("status"),
    }


def project_programs(enrichment: dict | None) -> list[dict]:
    """Project web_enrichment.programs[] into the brief's program-menu context.

    Keeps every program — including mission_fit == 'NONE' — as context only, so
    the drafter sees the full menu and does not mistakenly target an off-mission
    program. Order is preserved from upstream.
    """
    if not enrichment:
        return []
    return [
        {
            "program_name": p.get("program_name"),
            "status": p.get("status"),
            "max_award_amount": p.get("max_award_amount"),
            "application_window": p.get("application_window"),
            # reopens is the one signal a closed_until program needs for next-cycle
            # planning (handoff ask #3); carry it so the drafter can decide whether
            # the cycle is worth waiting for instead of re-consulting the payload.
            "reopens": p.get("reopens"),
            "mission_fit": p.get("mission_fit"),
        }
        for p in enrichment.get("programs", []) or []
    ]


# ---------------------------------------------------------------------------
# Phrase extraction
# ---------------------------------------------------------------------------

# Match single- or double-quoted phrases at a word boundary. Requires the opening
# quote to be at string-start or preceded by whitespace/(/[ AND the closing quote to
# be followed by EOL or a non-alpha character. This rejects contraction apostrophes
# like "Foundation's" while still catching "'place-based wellness'". The upper
# length bound is 200 chars to accommodate the longer foundation-priority phrases
# the upstream contract surfaces (some upstream alignment_notes quote full mission
# statements as single phrases).
_QUOTED_PHRASE = re.compile(r"""(?:^|[\s\(\[])(['"])([^'"]{3,200}?)\1(?=$|[^A-Za-z])""")

# Tokens that almost always indicate boilerplate filler when whole-phrase.
_PHRASE_STOPWORDS = frozenset({
    "the foundation", "this foundation", "their work", "the program",
    "this program", "the funder", "the priorities", "their priorities",
})


def extract_alignment_phrases(alignment_notes: str | None) -> list[str]:
    """Best-effort noun-phrase extraction from alignment_notes.

    Strategy:
      1. Pull quoted phrases first — the contract's example uses these to highlight
         the foundation's verbatim priority terms (e.g. 'urban primary care').
      2. If no quotes, fall back to splitting on commas/semicolons and keeping
         fragments with at least two alphabetic words and not in the stopword set.
    Always returns a deduplicated, order-preserving list.
    """
    if not alignment_notes:
        return []

    quoted = [m.group(2).strip() for m in _QUOTED_PHRASE.finditer(alignment_notes)]
    if quoted:
        return _dedupe_preserving_order(quoted)

    # Comma/semicolon split fallback.
    fragments = re.split(r"[;,]", alignment_notes)
    candidates: list[str] = []
    for frag in fragments:
        cleaned = frag.strip(" .\t\n")
        if not cleaned:
            continue
        # Keep fragments with at least two alphabetic words.
        words = [w for w in cleaned.split() if any(c.isalpha() for c in w)]
        if len(words) < 2:
            continue
        if cleaned.lower() in _PHRASE_STOPWORDS:
            continue
        # Trim leading qualifiers ("explicitly name", "focus on") that add no signal.
        candidates.append(cleaned)
    return _dedupe_preserving_order(candidates)


def _dedupe_preserving_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for it in items:
        key = it.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out


# ---------------------------------------------------------------------------
# Sector-flag translation
# ---------------------------------------------------------------------------

SECTOR_FLAG_PROSE: dict[str, str] = {
    "grants_to_health": "health care and health equity",
    "grants_to_education": "education",
    "grants_to_arts": "arts and culture",
    "grants_to_environment": "environment and conservation",
    "grants_to_faith_organizations": "faith-based community work",
    "grants_to_human_services": "human services",
    "grants_to_international": "international development",
    "receives_from_health": "health-sector partnerships",
    "receives_from_education": "education partnerships",
    "is_family_foundation": "family-foundation giving",
    "is_corporate_foundation": "corporate-foundation giving",
    "is_community_foundation": "community-foundation giving",
}


def sector_flag_to_priority(flag: str) -> str:
    """Translate a sector flag to a human-readable priority phrase.

    Unknown flags fall back to a slug-prettified form so unfamiliar future
    catalogue flags still produce a reasonable string.
    """
    if flag in SECTOR_FLAG_PROSE:
        return SECTOR_FLAG_PROSE[flag]
    # Generic fallback: 'grants_to_x_y' -> 'x y'
    cleaned = flag.replace("grants_to_", "").replace("receives_from_", "")
    cleaned = cleaned.replace("is_", "").replace("_foundation", " foundation")
    return cleaned.replace("_", " ").strip() or flag


# ---------------------------------------------------------------------------
# Writing slots projection
# ---------------------------------------------------------------------------


def project_writing_slots(candidate: dict) -> dict:
    """Project a Candidate into the writing_slots sub-object."""
    sm = candidate.get("structural_match", {})
    rationale = sm.get("rationale", "")
    enrichment = candidate.get("web_enrichment") or {}
    alignment = enrichment.get("alignment_notes") or ""
    submission = enrichment.get("submission") or {}
    url_status = enrichment.get("url_status")

    why_us = rationale.strip()
    if alignment:
        glue = " " if why_us.endswith(".") else ". "
        why_us = (why_us + glue + alignment).strip() if why_us else alignment.strip()
    if not why_us:
        # Fall back to a minimal anchor so the brief never has an empty opener.
        why_us = "Structural match without enrichment narrative; see signals for context."

    continuity = _continuity_hook(candidate)

    required_sections = list(submission.get("required_content") or [])
    # Distinguish "homepage fetch returned nothing yet — fetch more" from "page
    # genuinely disclosed nothing — additional fetches won't help". The first is
    # an actionable follow-up; the second routes to user contact. See
    # references/writing-brief-schema.md.
    required_sections_complete = bool(required_sections) or url_status == "uninformative"

    return {
        "why_us_why_now": why_us,
        "continuity_hook": continuity,
        "alignment_phrases": extract_alignment_phrases(alignment),
        "required_sections": required_sections,
        "required_sections_complete": required_sections_complete,
        "pre_submission_checklist": list(submission.get("ancillary") or []),
        "submission_format": submission.get("format") or "unknown",
        "portal_url": submission.get("portal_url"),
    }


def _continuity_hook(candidate: dict) -> str | None:
    """Most recent direct-grant purpose text, or None for first-time relationships."""
    pr = candidate.get("prior_relationship")
    if not pr:
        return None
    grants = pr.get("direct_grants") or []
    if not grants:
        return None
    # Pick the most recent tax_year with a non-null purpose.
    sorted_grants = sorted(
        (g for g in grants if g.get("purpose_of_grant_text")),
        key=lambda g: g.get("tax_year", 0),
        reverse=True,
    )
    return sorted_grants[0]["purpose_of_grant_text"] if sorted_grants else None


# ---------------------------------------------------------------------------
# Tone seed projection
# ---------------------------------------------------------------------------


def build_tone_seed(candidate: dict) -> dict:
    """Project a Candidate into the tone_seed sub-object.

    vocabulary_preferred merges alignment_phrases and peer example_purpose phrases.
    thematic_priorities seeds from sector_flags (always at least one entry per schema
    minItems=1; callers must pass candidates with at least one sector flag) and then
    appends alignment_phrases as secondary themes.
    corpus_sources carries the fetched_url + fetched_at as a single
    'published_priorities' entry when both are present.
    """
    enrichment = candidate.get("web_enrichment") or {}
    alignment_phrases = extract_alignment_phrases(enrichment.get("alignment_notes"))

    peer_phrases: list[str] = []
    pr = candidate.get("prior_relationship")
    if pr:
        peer = pr.get("peer_grants_summary") or {}
        peer_text = peer.get("example_purpose_text")
        if peer_text:
            peer_phrases = extract_alignment_phrases(peer_text)
            if not peer_phrases:
                # If no quoted/comma phrases, take the whole sentence as a single seed.
                peer_phrases = [peer_text.strip()]

    vocabulary_preferred = _dedupe_preserving_order(alignment_phrases + peer_phrases)

    signals = candidate.get("structural_match", {}).get("signals", {})
    sector_flags = signals.get("sector_flags") or []
    sector_priorities = [sector_flag_to_priority(f) for f in sector_flags]
    thematic_priorities = _dedupe_preserving_order(sector_priorities + alignment_phrases)
    if not thematic_priorities:
        # Schema requires minItems=1. Fall back to a generic seed; this should be rare
        # because well-formed envelopes carry at least one sector flag.
        thematic_priorities = ["general giving"]

    corpus_sources: list[dict] = []
    fetched_url = enrichment.get("fetched_url")
    fetched_at = enrichment.get("fetched_at")
    if fetched_url and fetched_at:
        corpus_sources.append({
            "type": "published_priorities",
            "path_or_url": fetched_url,
            "retrieved_at": fetched_at,
        })

    return {
        "vocabulary_preferred": vocabulary_preferred,
        "thematic_priorities": thematic_priorities,
        "corpus_sources": corpus_sources,
    }


# ---------------------------------------------------------------------------
# Schema location + validation
# ---------------------------------------------------------------------------


def find_schema(filename: str) -> Path:
    """Resolve a schema filename to its path under grantwriter/schemas/.

    Layout: scripts/ -> funder-brief-intake/ -> skills/ -> grantwriter/ -> schemas/
    Falls back one level deeper for callers invoked via a parents[4] path.
    """
    here = Path(__file__).resolve()
    for parents_up in (3, 4):
        candidate = here.parents[parents_up] / "schemas" / filename
        if candidate.exists():
            return candidate
    raise FileNotFoundError(f"{filename} not found under any expected schemas/ root.")


def format_errors(errors) -> list[str]:
    """Format jsonschema errors as 'dot.path: message' strings."""
    return [
        ("." + ".".join(str(p) for p in e.absolute_path) if e.absolute_path else "$")
        + ": "
        + e.message
        for e in errors
    ]


def validate_against(instance: Any, schema: dict) -> list[str]:
    """Validate an instance against a schema using FormatChecker. Returns error strings."""
    validator = Draft7Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path))
    return format_errors(errors)


# ---------------------------------------------------------------------------
# Path safety
# ---------------------------------------------------------------------------


def resolve_okb_root(raw: str) -> Path:
    """Reject path traversal; require an existing directory.

    Per CLAUDE.md gotcha: scripts taking user-supplied paths must resolve() and
    confirm the result. We additionally refuse '..' segments in the raw input
    as defense in depth even when resolution would be safe.
    """
    if ".." in Path(raw).parts:
        raise ValueError(f"refusing path with '..' segments: {raw!r}")
    resolved = Path(raw).resolve()
    if not resolved.exists() or not resolved.is_dir():
        raise ValueError(f"OKB root does not exist or is not a directory: {resolved}")
    return resolved


# ---------------------------------------------------------------------------
# Sidebar building (for non-emitting candidates)
# ---------------------------------------------------------------------------

_SIDEBAR_STATUS_REASONS: dict[str, str] = {
    "dead": "foundation website unreachable; try direct contact",
    "wrong_target": "fetched URL did not belong to this foundation; needs an authoritative URL",
    "not_yet_fetched": "candidate listed but not yet enriched; resume in a later turn",
    "uninformative": "page is the right foundation but carries no grant guidance",
}


def sidebar_reason(enrichment: dict | None) -> str:
    """Human-readable reason a candidate was not emitted as a brief."""
    if not enrichment:
        return "web_enrichment was null — no enrichment requested upstream"
    bucket = enrichment.get("deadline_bucket")
    if bucket == "recently_closed":
        return "best-fit program(s) currently closed; next-cycle planning"
    if bucket == "invitation_only":
        return "applications gated by invitation; warm intro needed before cold outreach"
    status = enrichment.get("url_status")
    return _SIDEBAR_STATUS_REASONS.get(status, f"status={status!r}")


def sidebar_entry(candidate: dict) -> dict:
    """Project a non-emitting Candidate into a sidebar entry."""
    enrichment = candidate.get("web_enrichment") or {}
    return {
        "ein": candidate["ein"],
        "structural_score": candidate.get("structural_match", {}).get("score", 0),
        "url_status": enrichment.get("url_status") if enrichment else "no_enrichment_requested",
        "deadline_bucket": enrichment.get("deadline_bucket"),
        "reason": sidebar_reason(enrichment if enrichment else None),
    }
