"""_consistency_utils.py — Shared helpers for consistency-check scripts.

No line-count limit applies to this module.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

# ---------------------------------------------------------------------------
# Re-export FK grade from drafting utils (avoids duplicate implementation)
# ---------------------------------------------------------------------------

import sys

_DRAFTING_SCRIPTS = Path(__file__).resolve().parents[3] / "proposal-drafting" / "scripts"
if str(_DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_DRAFTING_SCRIPTS))

from _drafting_utils import flesch_kincaid_grade as compute_fk_grade  # noqa: F401
from dateutil.relativedelta import relativedelta  # noqa: E402

# ---------------------------------------------------------------------------
# Numeric extraction from claim objects
# ---------------------------------------------------------------------------

_UNIT_ALTERNATION = (
    r"families|family|youth|young people|students|clients|participants|"
    r"residents|individuals|people|patients|households|organizations|"
    r"volunteers|mentors|mentees|children|adults|seniors|members|"
    r"staff|employees|programs|sites|schools|hours|sessions|days|weeks|"
    r"months|years|dollars|percent|grants|awards|proposals|matches"
)

_NUMERIC_PAIR_RE = re.compile(
    r"\b(\d{1,3}(?:,\d{3})*|\d+)\s*(" + _UNIT_ALTERNATION + r")",
    re.IGNORECASE,
)

_TEMPORAL_TOPIC_WORDS = re.compile(
    r"\b(?:in|since|as of|by|from|through|until|starting|beginning)\s+(\d{4})\b",
    re.IGNORECASE,
)


def parse_number(value: str) -> float:
    """Parse a number string, stripping commas."""
    return float(value.replace(",", "").strip())


def extract_numeric_claims(
    claims: list[dict],
) -> list[tuple[str, float, str]]:
    """Return list of (unit_word, numeric_value, source_passage) from claim objects."""
    results: list[tuple[str, float, str]] = []
    for c in claims:
        if c.get("claim_type") not in ("numeric",):
            continue
        passage = c.get("claim", "")
        for m in _NUMERIC_PAIR_RE.finditer(passage):
            raw_num = m.group(1)
            unit = m.group(2).lower()
            try:
                num = parse_number(raw_num)
            except ValueError:
                continue
            results.append((unit, num, passage))
    return results


def extract_temporal_claims(
    claims: list[dict],
) -> list[tuple[str, int, str]]:
    """Return list of (topic_key, year, source_passage) for temporal claims.

    topic_key is a simple slug derived from the claim passage to help
    cross-app matching. Year must be 4-digit.
    """
    results: list[tuple[str, int, str]] = []
    for c in claims:
        if c.get("claim_type") not in ("temporal",):
            continue
        passage = c.get("claim", "")
        for m in _TEMPORAL_TOPIC_WORDS.finditer(passage):
            year = int(m.group(1))
            # Build a topic key: first alphabetic word before the year marker
            prefix = passage[: m.start()].strip()
            words = re.findall(r"[a-zA-Z]{4,}", prefix)
            topic = words[-1].lower() if words else "year"
            results.append((topic, year, passage))
    return results


def numeric_severity(pct_diff: float) -> str:
    """Map percent difference to severity string."""
    if pct_diff > 0.50:
        return "high"
    if pct_diff >= 0.10:
        return "medium"
    return "low"


def load_manifest(app_dir: Path) -> dict:
    """Load manifest.json from an application directory.

    Returns empty dict if file is absent or malformed.
    """
    manifest_path = app_dir / "manifest.json"
    if not manifest_path.exists():
        return {}
    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


# ---------------------------------------------------------------------------
# Window check (calendar-month accurate via dateutil)
# ---------------------------------------------------------------------------

def _is_within_window(
    submitted_at: str,
    window_months: int,
    now: datetime | None = None,
) -> bool:
    """Check if submitted_at is within the past `window_months` calendar months."""
    if not submitted_at:
        return False
    try:
        dt = datetime.fromisoformat(submitted_at.replace("Z", "+00:00"))
    except ValueError:
        return False
    if now is None:
        now = datetime.now(timezone.utc)
    cutoff = now - relativedelta(months=window_months)
    return dt >= cutoff


# ---------------------------------------------------------------------------
# Filesystem walking
# ---------------------------------------------------------------------------

def walk_apps(apps_dir: Path, window_months: int) -> list[dict]:
    """Walk apps_dir and return a list of manifest dicts for in-window apps.

    Each returned dict includes the original manifest keys plus a ``path``
    key pointing to the application directory.
    """
    results: list[dict] = []
    for app_dir in sorted(apps_dir.iterdir()):
        if not app_dir.is_dir():
            continue
        manifest_path = app_dir / "manifest.json"
        if not manifest_path.exists():
            continue
        manifest = load_manifest(app_dir)
        submitted_at = manifest.get("submitted_at", "")
        if not _is_within_window(submitted_at, window_months):
            continue
        entry = dict(manifest)
        entry.setdefault("application_id", app_dir.name)
        entry["path"] = str(app_dir)
        results.append(entry)
    return results


# ---------------------------------------------------------------------------
# Contradiction detection helpers
# ---------------------------------------------------------------------------

def compare_app_pair(
    id_a: str,
    claims_a: list[dict],
    id_b: str,
    claims_b: list[dict],
) -> list[dict]:
    """Compare two applications' claim lists and return contradiction dicts."""
    contradictions: list[dict] = []

    # Numeric disagreements
    numeric_a = extract_numeric_claims(claims_a)
    numeric_b = extract_numeric_claims(claims_b)
    for (unit, num_a, passage_a) in numeric_a:
        for (unit_b, num_b, passage_b) in numeric_b:
            if unit.lower() != unit_b.lower():
                continue
            if num_a == num_b:
                continue
            abs_diff = abs(num_a - num_b)
            smaller = min(num_a, num_b)
            if smaller == 0:
                continue
            pct_diff = abs_diff / smaller
            if pct_diff <= 0.05 and not (abs_diff >= 1 and smaller < 20):
                continue
            sev = numeric_severity(pct_diff)
            contradictions.append({
                "claim_type": "numeric_disagreement",
                "severity": sev,
                "claim_a": {
                    "value": str(num_a),
                    "application_id": id_a,
                    "source_passage": passage_a,
                },
                "claim_b": {
                    "value": str(num_b),
                    "application_id": id_b,
                    "source_passage": passage_b,
                },
                "proposed_resolution": (
                    f"Resolve via OKB FunderProfile.past_awards or "
                    f"OutcomesData entity. "
                    f"Applications {id_a!r} and {id_b!r} report "
                    f"different {unit} counts ({num_a} vs {num_b}). "
                    f"Development director should confirm the canonical "
                    f"value in the canonical-numbers SOP and update the "
                    f"OKB OutcomesData record before next submission."
                ),
            })

    # Temporal inconsistencies
    temporal_a = extract_temporal_claims(claims_a)
    temporal_b = extract_temporal_claims(claims_b)
    topics_a = {topic: (year, passage) for (topic, year, passage) in temporal_a}
    topics_b = {topic: (year, passage) for (topic, year, passage) in temporal_b}
    for topic in set(topics_a) & set(topics_b):
        year_a, passage_a_t = topics_a[topic]
        year_b, passage_b_t = topics_b[topic]
        if year_a != year_b:
            contradictions.append({
                "claim_type": "temporal_inconsistency",
                "severity": "high",
                "claim_a": {
                    "value": str(year_a),
                    "application_id": id_a,
                    "source_passage": passage_a_t,
                },
                "claim_b": {
                    "value": str(year_b),
                    "application_id": id_b,
                    "source_passage": passage_b_t,
                },
                "proposed_resolution": (
                    f"Resolve via OKB FunderProfile.past_awards or "
                    f"OutcomesData entity. "
                    f"Applications {id_a!r} and {id_b!r} reference "
                    f"different years ({year_a} vs {year_b}) for topic "
                    f"'{topic}'. Development director should confirm "
                    f"which year is accurate per canonical-numbers SOP."
                ),
            })

    return contradictions


def find_tonal_inconsistencies(app_texts: dict[str, str]) -> list[dict]:
    """Flag register_drift when FK grade delta > 4 between any two applications."""
    inconsistencies: list[dict] = []
    grades: dict[str, float | None] = {
        app_id: compute_fk_grade(text) for app_id, text in app_texts.items()
    }
    app_ids = [aid for aid, g in grades.items() if g is not None]
    for i in range(len(app_ids)):
        for j in range(i + 1, len(app_ids)):
            id_a, id_b = app_ids[i], app_ids[j]
            g_a = grades[id_a]
            g_b = grades[id_b]
            if g_a is None or g_b is None:
                continue
            if abs(g_a - g_b) > 4:
                inconsistencies.append({
                    "pattern": "register_drift",
                    "application_a": id_a,
                    "application_b": id_b,
                    "note": (
                        f"Flesch-Kincaid grade level differs by "
                        f"{abs(g_a - g_b):.1f} grades "
                        f"({id_a}: {g_a:.1f}, {id_b}: {g_b:.1f}). "
                        f"Applications targeting the same funder should "
                        f"maintain consistent register."
                    ),
                })
    return inconsistencies


# ---------------------------------------------------------------------------
# OKB update builder
# ---------------------------------------------------------------------------

def _infer_field_path(contradiction: dict, claim: dict) -> str:
    """Infer the OKB field path most relevant to this contradiction."""
    text = (claim.get("source_passage") or "").lower()
    if any(kw in text for kw in ["dollar", "$", "budget", "awarded", "grant"]):
        return "FunderProfile.past_awards"
    if any(kw in text for kw in ["staff", "fte", "employee", "personnel"]):
        return "Organization.staff_count"
    if any(kw in text for kw in ["percent", "%", "rate"]):
        return "OutcomesData.indicators"
    return "OutcomesData.people_served"  # default


def build_okb_updates(
    contradictions: list[dict],
    app_dates: dict[str, str],
) -> list[dict]:
    """Build okb_canonical_updates entries.

    Picks the value from the most recently submitted application
    (per submitted_at).  Most-recent-wins canonical.
    """
    updates: list[dict] = []
    seen: set[str] = set()
    for c in contradictions:
        if c["claim_type"] != "numeric_disagreement":
            continue
        a_date = app_dates.get(c["claim_a"]["application_id"], "")
        b_date = app_dates.get(c["claim_b"]["application_id"], "")
        # Most-recent-wins
        winner = c["claim_a"] if a_date >= b_date else c["claim_b"]
        loser = c["claim_b"] if winner is c["claim_a"] else c["claim_a"]
        field = _infer_field_path(c, winner)
        key = f"{field}:{loser['value']}:{winner['value']}"
        if key not in seen:
            seen.add(key)
            updates.append({
                "field_path": field,
                "old_value": str(loser["value"]),
                "new_value": str(winner["value"]),
                "confirmed_by_user": False,
            })
    return updates
