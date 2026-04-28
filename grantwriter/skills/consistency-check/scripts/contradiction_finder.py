"""contradiction_finder.py — Cross-application claim contradiction detector.

CLI: uv run python contradiction_finder.py
       --apps <dir>           directory whose subdirs are application folders
       [--window-months 12]   how many months back to include (default 12)
       [--json]               write JSON to stdout (default: human summary)
       [--out <path>]         write JSON to file instead of stdout

Exit 0 if no contradictions; exit 1 if any contradictions found.

Algorithm:
  1. Walk --apps for subdirectories; each is one application.
  2. Each application subdir must contain manifest.json
     (keys: application_id, funder_ref, submitted_at).
  3. Load claim_extractor from the proposal-drafting scripts folder.
  4. Run extractor on every *.md draft inside the application subdir.
  5. Cross-compare numeric claims across applications within the window.
  6. Emit numeric_disagreement when same unit/topic, numbers differ.
  7. Emit temporal_inconsistency when year tokens differ on matching topics.
  8. Compute FK grade per application; flag register_drift when delta > 4.
  9. Propose OKB canonical updates for each contradiction found.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Path bootstrapping
# ---------------------------------------------------------------------------

_SCRIPTS_DIR = Path(__file__).resolve().parent
_SKILL_ROOT = _SCRIPTS_DIR.parent
_PLUGIN_ROOT = _SKILL_ROOT.parents[1]
_DRAFTING_SCRIPTS = _PLUGIN_ROOT / "skills" / "proposal-drafting" / "scripts"

if str(_DRAFTING_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_DRAFTING_SCRIPTS))

from _consistency_utils import (  # noqa: E402
    compute_fk_grade,
    extract_numeric_claims,
    extract_temporal_claims,
    load_manifest,
    numeric_severity,
    parse_number,
)

# ---------------------------------------------------------------------------
# claim_extractor import (handles symlink & direct-import both)
# ---------------------------------------------------------------------------

def _load_claim_extractor():
    """Import claim_extractor from the consistency-check scripts dir (symlink
    or real file) or fall back to proposal-drafting scripts."""
    local = _SCRIPTS_DIR / "claim_extractor.py"
    target = local if local.exists() else (_DRAFTING_SCRIPTS / "claim_extractor.py")
    spec = importlib.util.spec_from_file_location("claim_extractor", target)
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


# ---------------------------------------------------------------------------
# Core scanning
# ---------------------------------------------------------------------------

def _scan_application(app_dir: Path, extractor_mod) -> tuple[dict, list[dict]]:
    """Return (manifest_dict, claims_list) for one application directory."""
    manifest = load_manifest(app_dir)
    claims: list[dict] = []
    for draft in sorted(app_dir.glob("*.md")):
        text = draft.read_text(encoding="utf-8")
        claims.extend(extractor_mod.extract_claims(text))
    return manifest, claims


def _is_within_window(submitted_at: str, window_months: int) -> bool:
    """Return True if submitted_at is within window_months of today."""
    try:
        dt = datetime.fromisoformat(submitted_at.rstrip("Z"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return False
    now = datetime.now(tz=timezone.utc)
    delta_days = (now - dt).days
    return delta_days <= window_months * 31


# ---------------------------------------------------------------------------
# Contradiction detection
# ---------------------------------------------------------------------------

def _find_contradictions(
    claims_by_app: dict[str, list[dict]],
) -> list[dict]:
    """Cross-compare numeric claims across applications."""
    contradictions: list[dict] = []
    app_ids = list(claims_by_app.keys())

    for i in range(len(app_ids)):
        for j in range(i + 1, len(app_ids)):
            id_a, id_b = app_ids[i], app_ids[j]
            claims_a = claims_by_app[id_a]
            claims_b = claims_by_app[id_b]

            numeric_a = extract_numeric_claims(claims_a)
            numeric_b = extract_numeric_claims(claims_b)

            for (unit, num_a, passage_a) in numeric_a:
                for (unit_b, num_b, passage_b) in numeric_b:
                    if unit.lower() != unit_b.lower():
                        continue
                    if num_a == num_b:
                        continue
                    # Require minimum absolute difference
                    abs_diff = abs(num_a - num_b)
                    smaller = min(num_a, num_b)
                    if smaller == 0:
                        continue
                    pct_diff = abs_diff / smaller
                    # Threshold: >5% OR >=1 absolute when smaller < 20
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

            # Temporal inconsistency check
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


def _find_tonal_inconsistencies(
    app_texts: dict[str, str],
) -> list[dict]:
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


def _build_okb_updates(contradictions: list[dict]) -> list[dict]:
    """Propose OKB canonical updates for each numeric contradiction."""
    updates: list[dict] = []
    seen: set[str] = set()
    for c in contradictions:
        if c["claim_type"] != "numeric_disagreement":
            continue
        val_a = c["claim_a"]["value"]
        val_b = c["claim_b"]["value"]
        # Prefer the larger number as the most-recent / most-conservative claim
        try:
            num_a = parse_number(val_a)
            num_b = parse_number(val_b)
        except (ValueError, TypeError):
            continue
        new_val = str(max(num_a, num_b))
        old_val = str(min(num_a, num_b))
        field = "OutcomesData.people_served"
        key = f"{field}:{old_val}:{new_val}"
        if key not in seen:
            seen.add(key)
            updates.append({
                "field_path": field,
                "old_value": old_val,
                "new_value": new_val,
                "confirmed_by_user": False,
            })
    return updates


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def run(apps_dir: Path, window_months: int) -> dict:
    """Scan apps_dir and return a ConsistencyReport dict."""
    extractor = _load_claim_extractor()

    applications_scanned: list[dict] = []
    claims_by_application: dict[str, list[dict]] = {}
    app_texts: dict[str, str] = {}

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

        app_id = manifest.get("application_id", app_dir.name)
        funder_ref = manifest.get("funder_ref", "")

        applications_scanned.append({
            "application_id": app_id,
            "funder_ref": funder_ref,
            "submitted_at": submitted_at,
            "path": str(app_dir),
        })

        _, claims = _scan_application(app_dir, extractor)
        claims_by_application[app_id] = claims

        combined_text = "\n\n".join(
            d.read_text(encoding="utf-8") for d in sorted(app_dir.glob("*.md"))
        )
        app_texts[app_id] = combined_text

    contradictions = _find_contradictions(claims_by_application)
    tonal_inconsistencies = _find_tonal_inconsistencies(app_texts)
    okb_updates = _build_okb_updates(contradictions)

    return {
        "window_months": window_months,
        "version": "0.1.0",
        "created_at": datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "applications_scanned": applications_scanned,
        "claims_by_application": claims_by_application,
        "contradictions": contradictions,
        "tonal_inconsistencies": tonal_inconsistencies,
        "okb_canonical_updates": okb_updates,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Cross-application claim contradiction finder."
    )
    parser.add_argument("--apps", required=True, type=Path,
                        help="Directory whose subdirectories are application folders.")
    parser.add_argument("--window-months", type=int, default=12,
                        help="Months back from today to include (default: 12).")
    parser.add_argument("--json", action="store_true", dest="emit_json",
                        help="Emit JSON to stdout (or --out if specified).")
    parser.add_argument("--out", type=Path, default=None,
                        help="Write JSON report to this file path.")
    args = parser.parse_args()

    report = run(args.apps, args.window_months)

    if args.emit_json or args.out:
        output = json.dumps(report, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(output, encoding="utf-8")
            print(f"OK: report written to {args.out}", file=sys.stderr)
        else:
            print(output)
    else:
        n = len(report["contradictions"])
        n_apps = len(report["applications_scanned"])
        print(f"Scanned {n_apps} application(s) in window.")
        if n == 0:
            print("No contradictions found.")
        else:
            print(f"{n} contradiction(s) found:")
            for c in report["contradictions"]:
                print(
                    f"  [{c['severity'].upper()}] {c['claim_type']}: "
                    f"{c['claim_a']['application_id']} vs {c['claim_b']['application_id']}"
                )

    return 1 if report["contradictions"] else 0


if __name__ == "__main__":
    sys.exit(main())
