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
    build_okb_updates,
    compare_app_pair,
    find_tonal_inconsistencies,
    load_manifest,
    walk_apps,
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
# Claim extraction for one application
# ---------------------------------------------------------------------------

def _extract_claims_for_app(app_dir: Path, extractor_mod) -> list[dict]:
    """Return claims list for one application directory."""
    claims: list[dict] = []
    for draft in sorted(app_dir.glob("*.md")):
        text = draft.read_text(encoding="utf-8")
        claims.extend(extractor_mod.extract_claims(text))
    return claims


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def run(apps_dir: Path, window_months: int) -> dict:
    """Scan apps_dir and return a ConsistencyReport dict."""
    extractor = _load_claim_extractor()

    manifests = walk_apps(apps_dir, window_months)

    applications_scanned: list[dict] = []
    claims_by_application: dict[str, list[dict]] = {}
    app_texts: dict[str, str] = {}
    app_dates: dict[str, str] = {}

    for m in manifests:
        app_id = m["application_id"]
        app_dir = Path(m["path"])
        applications_scanned.append({
            "application_id": app_id,
            "funder_ref": m.get("funder_ref", ""),
            "submitted_at": m.get("submitted_at", ""),
            "path": m["path"],
        })
        claims_by_application[app_id] = _extract_claims_for_app(app_dir, extractor)
        app_texts[app_id] = "\n\n".join(
            d.read_text(encoding="utf-8") for d in sorted(app_dir.glob("*.md"))
        )
        app_dates[app_id] = m.get("submitted_at", "")

    # Cross-compare every pair
    contradictions: list[dict] = []
    app_ids = list(claims_by_application.keys())
    for i in range(len(app_ids)):
        for j in range(i + 1, len(app_ids)):
            id_a, id_b = app_ids[i], app_ids[j]
            contradictions.extend(
                compare_app_pair(
                    id_a, claims_by_application[id_a],
                    id_b, claims_by_application[id_b],
                )
            )

    tonal_inconsistencies = find_tonal_inconsistencies(app_texts)
    okb_updates = build_okb_updates(contradictions, app_dates)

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


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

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
