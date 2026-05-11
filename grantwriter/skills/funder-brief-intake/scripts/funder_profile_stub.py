"""funder_profile_stub.py — Generate a minimal OKB FunderProfile stub.

Used when intake encounters a foundation EIN that has no curated profile yet at
<okb-root>/funders/<ein>.yaml. The stub bridges an outreach hit into the OKB so
downstream skills can resolve the EIN to a FunderProfile id without manual
onboarding. Validates against okb_entity.schema.json#FunderProfile.

CLI (mostly for tests):
    python funder_profile_stub.py <candidate-json-path> <out-yaml-path>

Exit codes: 0 = written, 1 = error or schema-invalid.

Importable helpers used by writing_brief_emit.py:
    build_stub(candidate, now=None) -> dict
    write_stub(path, stub)
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _outreach_utils import find_schema, sector_flag_to_priority, validate_against  # noqa: E402

STUB_VERSION = "0.1.0"


def build_stub(candidate: dict, *, now: datetime | None = None) -> dict:
    """Project a Candidate into a FunderProfile stub dict.

    The upstream contract does not carry a foundation display name in v0.1, so
    'name' falls back to 'Foundation EIN <ein>'. 'policy_profile' defaults to
    'restrictive' as the safe stance for unknown foundations.
    """
    ein = candidate["ein"]
    sm = candidate.get("structural_match", {})
    signals = sm.get("signals", {})
    sector_flags = signals.get("sector_flags") or []
    enrichment = candidate.get("web_enrichment") or {}

    when = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")

    priorities = [sector_flag_to_priority(f) for f in sector_flags]
    if not priorities:
        priorities = ["general giving (outreach-derived stub, no sector flags upstream)"]

    stub: dict = {
        "id": f"ein:{ein}",
        "type": "FunderProfile",
        "version": STUB_VERSION,
        "updated_at": when,
        "name": f"Foundation EIN {ein}",
        "funder_type": "foundation",
        "priorities": priorities,
        "policy_profile": "restrictive",
    }

    alignment = enrichment.get("alignment_notes")
    if alignment:
        stub["tone_brief"] = alignment

    pr = candidate.get("prior_relationship")
    if pr:
        past_awards = []
        for g in pr.get("direct_grants") or []:
            past_awards.append({
                "year": g["tax_year"],
                "amount_awarded": g["cash_grant_amount"],
                "project_title": g.get("purpose_of_grant_text") or "Purpose not stated in 990",
            })
        if past_awards:
            stub["past_awards"] = past_awards

    fetched_url = enrichment.get("fetched_url")
    if fetched_url:
        stub["contact"] = {"url": fetched_url}

    stub["notes"] = [
        "Auto-generated stub from funder-brief-intake. Replace with a curated "
        "FunderProfile before relying on this for tone adaptation or compliance.",
    ]

    return stub


def write_stub(path: Path, stub: dict) -> None:
    """Write the stub as deterministic YAML (no flow style, preserved key order)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        yaml.safe_dump(stub, fh, sort_keys=False, default_flow_style=False, allow_unicode=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("candidate_json", type=Path)
    parser.add_argument("out_yaml", type=Path)
    parser.add_argument("--now-iso", help="Override updated_at (for deterministic fixtures).")
    args = parser.parse_args()

    if not args.candidate_json.exists():
        print(f"ERROR: candidate JSON not found: {args.candidate_json}", file=sys.stderr)
        return 1

    candidate = json.loads(args.candidate_json.read_text(encoding="utf-8"))

    now = None
    if args.now_iso:
        try:
            now = datetime.fromisoformat(args.now_iso.replace("Z", "+00:00"))
        except ValueError as exc:
            print(f"ERROR: --now-iso parse failed: {exc}", file=sys.stderr)
            return 1

    stub = build_stub(candidate, now=now)

    schema = json.loads(find_schema("okb_entity.schema.json").read_text(encoding="utf-8"))
    errors = validate_against(stub, schema)
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        print(f"FAIL_SUMMARY: {len(errors)} schema errors", file=sys.stderr)
        return 1

    write_stub(args.out_yaml, stub)
    print(f"OK: wrote stub {args.out_yaml}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
