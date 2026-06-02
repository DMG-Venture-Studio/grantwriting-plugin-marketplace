"""_build_examples.py — Regenerate the funder-brief-intake example fixtures.

Produces byte-stable outputs:
  examples/sample-outreach-envelope.json     (input)
  examples/sample-writing-brief.json         (output: live candidate's brief)
  examples/sample-writing-brief.md           (human-readable summary mirror)
  examples/sample-outreach-sidebar.json      (output: non-live candidates)
  examples/sample-funder-profile-stub.yaml   (output: stub for the live candidate)

Run when example content changes:
    uv run python skills/funder-brief-intake/scripts/_build_examples.py

Fixture grounding:
  - Target: Harborline Community Services, EIN 834471209 (drops hyphen for upstream
    contract conformance; the OKB stores the hyphenated form on the Organization record).
  - Candidates mirror the contract memo's "partial / lazy enrichment" example exactly:
      133957070 — live, fully enriched (Ford-Foundation-like prose, fictional details)
      237192256 — not_yet_fetched
      352013140 — dead URL
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _outreach_utils import (  # noqa: E402
    build_tone_seed,
    project_application_path,
    project_programs,
    project_suggested_ask,
    project_writing_slots,
    sha256_of_candidate,
    sidebar_entry,
    submit_by_from_path,
)
from funder_profile_stub import build_stub  # noqa: E402

EXAMPLES_DIR = _SCRIPTS_DIR.parent / "examples"
FIXED_NOW = datetime(2026, 5, 9, 12, 0, 0, tzinfo=timezone.utc)
FIXED_NOW_ISO = FIXED_NOW.strftime("%Y-%m-%dT%H:%M:%SZ")

INTAKE_VERSION = "0.2.0"
SOURCE_CONTRACT_REF = "npo-catalogue@2d20e25 / foundation-outreach"  # rev-2 (program-level)


def envelope() -> dict:
    """Build the input envelope. Grounded in Harborline + 3 candidates from the contract memo."""
    return {
        "target": {"ein": "834471209"},
        "candidates": [
            {
                "ein": "133957070",
                "relationship_status": "existing",
                "structural_match": {
                    "score": 0.78,
                    "rationale": (
                        "Same-county foundation that has funded health-equity organizations every year "
                        "2019-2024, with average grants around $50K to mid-size community service providers."
                    ),
                    "signals": {
                        "ntee_alignment": "P20",
                        "geo_distance_miles": 3.4,
                        "sector_flags": ["grants_to_human_services", "grants_to_health"],
                        "structural_match_query_id": "directory:human_services:port-crestwood:50mi",
                    },
                },
                "prior_relationship": {
                    "direct_grants": [
                        {
                            "tax_year": 2023,
                            "cash_grant_amount": 45000,
                            "purpose_of_grant_text": "General operating support for housing-navigation services",
                        },
                    ],
                    "peer_grants_summary": {
                        "peer_definition": "ntee_code like P2% AND counterparty_state = NY",
                        "grant_count": 8,
                        "total_amount": 320000,
                        "years_active": [2019, 2020, 2021, 2022, 2023, 2024],
                        "example_purpose_text": (
                            "Support for 'place-based community wellness' programming serving "
                            "'underserved coastal neighborhoods'"
                        ),
                    },
                },
                "web_enrichment": {
                    "url_status": "live",
                    "fetched_at": "2026-05-09T11:32:01Z",
                    "fetched_url": "https://example-foundation.org/grants",
                    "fetched_url_source": "directory_website_url",
                    "alignment_notes": (
                        "Foundation's 2026 program priorities explicitly name 'place-based wellness' "
                        "and 'housing-navigation as a public-health intervention'; Harborline's mission "
                        "of mentorship plus housing-navigation is a direct match."
                    ),
                    "programs": [
                        {
                            "program_name": "Community Wellness Grants",
                            "status": "open",
                            "reopens": None,
                            "max_award_amount": 50000,
                            "application_window": "2026-09-15",
                            "stated_focus_areas": [
                                "place-based wellness",
                                "housing-navigation as a public-health intervention",
                            ],
                            "mission_fit": "STRONG",
                            "source_url": "https://example-foundation.org/grants/community-wellness",
                            "submission": None,
                        },
                        {
                            "program_name": "Capital Facilities Fund",
                            "status": "open",
                            "reopens": None,
                            "max_award_amount": 250000,
                            "application_window": "2026-11-01",
                            "stated_focus_areas": ["building construction", "capital improvements"],
                            "mission_fit": "NONE",
                            "source_url": "https://example-foundation.org/grants/capital",
                            "submission": None,
                        },
                        {
                            "program_name": "Youth Arts Mini-Grants",
                            "status": "closed_until",
                            "reopens": "2027 cycle (date TBA)",
                            "max_award_amount": 5000,
                            "application_window": None,
                            "stated_focus_areas": ["K-12 arts education"],
                            "mission_fit": "NONE",
                            "source_url": "https://example-foundation.org/grants/arts",
                            "submission": None,
                        },
                    ],
                    "suggested_realistic_ask": {
                        "amount": 50000,
                        "target_programs": ["Community Wellness Grants"],
                        "basis": (
                            "Community Wellness Grants is the only STRONG-fit program and is open; "
                            "cap $50K. Capital Facilities ($250K) and Youth Arts ($5K) are off-mission."
                        ),
                        "is_current_cycle_open": True,
                    },
                    "application_path": {
                        "program_name": "Community Wellness Grants",
                        "window": "2026-09-15",
                        "portal_url": "https://example-foundation.org/apply",
                        "status": "open",
                    },
                    "deadline_bucket": "open_90d_plus",
                    "submission": {
                        "format": "online_portal",
                        "portal_url": "https://example-foundation.org/apply",
                        "required_content": [
                            "LOI (2 pages max)",
                            "Project budget",
                            "Most recent 990",
                        ],
                        "ancillary": [
                            "Board resolution authorizing application",
                            "Most recent audited financial statement",
                        ],
                    },
                },
            },
            {
                "ein": "237192256",
                "relationship_status": "net_new",
                "structural_match": {
                    "score": 0.64,
                    "rationale": "Adjacent-county human-services funder with a multi-year giving pattern to small community providers.",
                    "signals": {
                        "ntee_alignment": "P20",
                        "geo_distance_miles": 12.8,
                        "sector_flags": ["grants_to_human_services"],
                        "structural_match_query_id": None,
                    },
                },
                "prior_relationship": None,
                "web_enrichment": {
                    "url_status": "not_yet_fetched",
                    "fetched_at": None,
                    "fetched_url": None,
                    "fetched_url_source": None,
                    "alignment_notes": None,
                    "programs": [],
                    "suggested_realistic_ask": None,
                    "application_path": None,
                    "deadline_bucket": None,
                    "submission": None,
                },
            },
            {
                "ein": "352013140",
                "relationship_status": "net_new",
                "structural_match": {
                    "score": 0.58,
                    "rationale": "Regional corporate foundation with sporadic human-services giving; geographic stretch.",
                    "signals": {
                        "ntee_alignment": "P30",
                        "geo_distance_miles": 24.1,
                        "sector_flags": ["grants_to_human_services", "is_corporate_foundation"],
                        "structural_match_query_id": None,
                    },
                },
                "prior_relationship": None,
                "web_enrichment": {
                    "url_status": "dead",
                    "fetched_at": "2026-05-09T11:33:14Z",
                    "fetched_url": "https://corp-foundation.example/grants",
                    "fetched_url_source": "web_search_fallback",
                    "alignment_notes": None,
                    "programs": [],
                    "suggested_realistic_ask": None,
                    "application_path": None,
                    "deadline_bucket": None,
                    "submission": None,
                },
            },
        ],
    }


def build_brief(candidate: dict) -> dict:
    enrichment = candidate["web_enrichment"] or {}
    return {
        "funder_ein": candidate["ein"],
        "funder_id": f"ein:{candidate['ein']}",
        "relationship_status": candidate["relationship_status"],
        "source_envelope_sha256": sha256_of_candidate(candidate),
        "source_contract_ref": SOURCE_CONTRACT_REF,
        "intake_version": INTAKE_VERSION,
        "last_intake_at": FIXED_NOW_ISO,
        "deadline_bucket": enrichment.get("deadline_bucket") or "rolling",
        "submit_by": submit_by_from_path(enrichment),
        "structural_score": candidate["structural_match"]["score"],
        "suggested_ask": project_suggested_ask(enrichment),
        "application_path": project_application_path(enrichment),
        "programs": project_programs(enrichment),
        "writing_slots": project_writing_slots(candidate),
        "tone_seed": build_tone_seed(candidate),
        "provenance": {
            "fetched_url": enrichment.get("fetched_url"),
            "fetched_at": enrichment.get("fetched_at"),
            "url_status": enrichment.get("url_status"),
        },
    }


def _render_program_path(brief: dict) -> list[str]:
    """Render the rev-2 program-calibrated ask, application path, and program menu."""
    ask = brief["suggested_ask"]
    path = brief["application_path"]
    lines = ["## Program path & ask", ""]
    if ask:
        cycle = "open" if ask["is_current_cycle_open"] else "CLOSED — frame as a next-cycle ask"
        amount = f"${ask['amount']:,.0f}" if ask["amount"] is not None else "cap unstated"
        lines += [
            f"**Suggested ask:** {amount}  ({cycle})",
            f"- Target program(s): {', '.join(ask['target_programs']) or 'n/a'}",
            f"- Basis: {ask['basis']}",
            "",
        ]
    else:
        lines += ["**Suggested ask:** _no fitting program — do NOT derive an ask from annual giving_", ""]
    if path:
        lines += [
            f"**Apply to:** {path['program_name']}  (status: `{path['status']}`)",
            f"- Window: {path['window'] or 'n/a'}  |  Portal: {path['portal_url'] or 'n/a'}",
            "",
        ]
    lines += ["**Program menu (NONE-fit kept as context only):**"]
    if brief["programs"]:
        for p in brief["programs"]:
            cap = f"${p['max_award_amount']:,.0f}" if p["max_award_amount"] is not None else "cap n/a"
            # Show reopen for closed programs — the next-cycle planning signal.
            reopen = f", reopens {p['reopens']}" if p.get("reopens") else ""
            lines += [
                f"- **{p['program_name']}** — fit `{p['mission_fit']}`, status `{p['status']}`, "
                f"{cap}, window {p['application_window'] or 'n/a'}{reopen}"
            ]
    else:
        lines += ["- _none surfaced_"]
    lines += [""]
    return lines


def render_brief_markdown(brief: dict, target_ein: str) -> str:
    slots = brief["writing_slots"]
    tone = brief["tone_seed"]
    lines = [
        f"# Outreach writing brief — {brief['funder_id']}",
        "",
        f"- **Target NPO EIN:** {target_ein}",
        f"- **Foundation EIN:** {brief['funder_ein']}",
        f"- **Relationship:** `{brief['relationship_status']}`",
        f"- **Bucket:** `{brief['deadline_bucket']}`  |  **Submit by:** {brief['submit_by'] or 'n/a'}",
        f"- **Structural score:** {brief['structural_score']}",
        f"- **Source contract:** {brief['source_contract_ref']}",
        f"- **Last intake:** {brief['last_intake_at']}",
        "",
    ]
    lines += _render_program_path(brief)
    lines += [
        "## Writing slots",
        "",
        f"**Why us, why now:** {slots['why_us_why_now']}",
        "",
        f"**Continuity hook:** {slots['continuity_hook'] or '_first-time relationship_'}",
        "",
        "**Alignment phrases (mirror in narrative):**",
    ]
    lines += [f"- {p}" for p in slots["alignment_phrases"]] or ["- _none extracted_"]
    lines += ["", "**Required sections (drafting scope):**"]
    if slots["required_sections"]:
        lines += [f"- {s}" for s in slots["required_sections"]]
    elif slots["required_sections_complete"]:
        lines += ["- _no application sections required (rare; verify)_"]
    else:
        lines += ["- _scope unknown — homepage-only fetch; fetch program pages or ask user for direct contact_"]
    lines += ["", "**Pre-submission checklist (gates the timeline):**"]
    lines += [f"- {a}" for a in slots["pre_submission_checklist"]] or ["- _none specified_"]
    lines += [
        "",
        f"**Submission:** {slots['submission_format']}  |  Portal: {slots['portal_url'] or 'n/a'}",
        "",
        "## Tone seed",
        "",
        "**Vocabulary (preferred):**",
    ]
    lines += [f"- {v}" for v in tone["vocabulary_preferred"]] or ["- _none extracted_"]
    lines += ["", "**Thematic priorities (ordered):**"]
    lines += [f"- {p}" for p in tone["thematic_priorities"]]
    lines += ["", "**Corpus sources:**"]
    lines += [f"- {c['type']}: {c['path_or_url']} (retrieved {c['retrieved_at']})" for c in tone["corpus_sources"]] or ["- _none_"]
    lines += ["", "## Provenance", "", f"- url_status: `{brief['provenance']['url_status']}`",
              f"- fetched_url: {brief['provenance']['fetched_url'] or 'n/a'}",
              f"- fetched_at: {brief['provenance']['fetched_at'] or 'n/a'}", ""]
    return "\n".join(lines)


def write_json(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, indent=2, sort_keys=False, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)

    env = envelope()
    write_json(EXAMPLES_DIR / "sample-outreach-envelope.json", env)

    live = env["candidates"][0]
    brief = build_brief(live)
    write_json(EXAMPLES_DIR / "sample-writing-brief.json", brief)
    (EXAMPLES_DIR / "sample-writing-brief.md").write_text(
        render_brief_markdown(brief, env["target"]["ein"]) + "\n",
        encoding="utf-8",
    )

    sidebar_entries = [sidebar_entry(c) for c in env["candidates"] if (c.get("web_enrichment") or {}).get("url_status") not in {"live", "uninformative"}]
    sidebar_doc = {
        "intake_version": INTAKE_VERSION,
        "source_contract_ref": SOURCE_CONTRACT_REF,
        "generated_at": FIXED_NOW_ISO,
        "target_ein": env["target"]["ein"],
        "entries": sidebar_entries,
    }
    write_json(EXAMPLES_DIR / "sample-outreach-sidebar.json", sidebar_doc)

    stub = build_stub(live, now=FIXED_NOW)
    with (EXAMPLES_DIR / "sample-funder-profile-stub.yaml").open("w", encoding="utf-8") as fh:
        yaml.safe_dump(stub, fh, sort_keys=False, default_flow_style=False, allow_unicode=True)

    print(f"OK: regenerated 5 fixtures under {EXAMPLES_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
