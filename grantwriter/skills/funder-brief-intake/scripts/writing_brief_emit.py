"""writing_brief_emit.py — Validate, bucket, and emit per-candidate writing briefs.

CLI:
    python writing_brief_emit.py <envelope-json> --okb-root <path> [--now-iso ISO]

Pipeline:
  1. Validate envelope against outreach_envelope.schema.json (FormatChecker on).
  2. Resolve and verify --okb-root (path-traversal safe).
  3. Partition candidates by web_enrichment.url_status:
       live or uninformative -> emit a writing brief + stub if no profile exists
       anything else         -> append to sidebar (never drop)
  4. Write a bucket-ordered index across emitted briefs.

Exit codes: 0 = ok, 1 = validation error or write failure.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _outreach_utils import (  # noqa: E402
    bucket_sort_key,
    build_tone_seed,
    find_schema,
    project_application_path,
    project_programs,
    project_suggested_ask,
    project_writing_slots,
    resolve_okb_root,
    sha256_of_candidate,
    sidebar_entry,
    submit_by_from_path,
    validate_against,
)
from funder_profile_stub import build_stub, write_stub  # noqa: E402
from outreach_envelope_validate import validate as validate_envelope  # noqa: E402

INTAKE_VERSION = "0.2.0"
SOURCE_CONTRACT_REF = "npo-catalogue@2d20e25 / foundation-outreach"  # rev-2 (program-level)
EMITTING_STATUSES = {"live", "uninformative"}


def _iso_now(now: datetime | None = None) -> str:
    return (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _build_brief(candidate: dict, *, now: datetime | None = None) -> dict:
    """Project a Candidate (with url_status in EMITTING_STATUSES) to a brief dict."""
    enrichment = candidate.get("web_enrichment") or {}
    # A live/uninformative candidate without a bucket is degenerate; default to
    # 'rolling' so the schema enum is satisfied without surfacing as urgent.
    bucket = enrichment.get("deadline_bucket") or "rolling"

    return {
        "funder_ein": candidate["ein"],
        "funder_id": f"ein:{candidate['ein']}",
        "relationship_status": candidate["relationship_status"],
        "source_envelope_sha256": sha256_of_candidate(candidate),
        "source_contract_ref": SOURCE_CONTRACT_REF,
        "intake_version": INTAKE_VERSION,
        "last_intake_at": _iso_now(now),
        "deadline_bucket": bucket,
        "submit_by": submit_by_from_path(enrichment),
        "structural_score": candidate.get("structural_match", {}).get("score", 0),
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


def _write_json(path: Path, data: dict) -> None:
    path.write_text(
        json.dumps(data, indent=2, sort_keys=False, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def emit(envelope_path: Path, okb_root: Path, *, now: datetime | None = None) -> tuple[int, list[str]]:
    """Run the pipeline. Returns (exit_code, log_lines)."""
    log: list[str] = []

    ok, errs, envelope = validate_envelope(envelope_path)
    if not ok:
        log.extend(f"FAIL: envelope: {e}" for e in errs)
        return 1, log

    brief_schema = json.loads(find_schema("outreach_writing_brief.schema.json").read_text(encoding="utf-8"))
    funders_dir = okb_root / "funders"
    funders_dir.mkdir(parents=True, exist_ok=True)

    emitted: list[dict] = []
    sidebar: list[dict] = []

    for candidate in envelope.get("candidates", []):
        enrichment = candidate.get("web_enrichment")
        status = enrichment.get("url_status") if enrichment else None

        if status not in EMITTING_STATUSES:
            sidebar.append(sidebar_entry(candidate))
            continue

        brief = _build_brief(candidate, now=now)
        verrs = validate_against(brief, brief_schema)
        if verrs:
            log.extend(f"FAIL: brief[{candidate['ein']}]: {e}" for e in verrs)
            return 1, log

        brief_path = funders_dir / f"{candidate['ein']}-outreach-brief.json"
        _write_json(brief_path, brief)
        emitted.append(brief)
        log.append(f"OK: emitted {brief_path.relative_to(okb_root)}")

        stub_path = funders_dir / f"{candidate['ein']}.yaml"
        if stub_path.exists():
            log.append(f"SKIP: existing profile {stub_path.relative_to(okb_root)}")
        else:
            write_stub(stub_path, build_stub(candidate, now=now))
            log.append(f"OK: wrote stub {stub_path.relative_to(okb_root)}")

    # Bucket-ordered index across emitted briefs.
    index_entries = sorted(
        ({
            "ein": b["funder_ein"],
            "funder_id": b["funder_id"],
            "deadline_bucket": b["deadline_bucket"],
            "submit_by": b["submit_by"],
            "structural_score": b["structural_score"],
            "brief_path": f"funders/{b['funder_ein']}-outreach-brief.json",
        } for b in emitted),
        key=lambda e: bucket_sort_key({
            "ein": e["ein"],
            "structural_match": {"score": e["structural_score"]},
            "web_enrichment": {"deadline_bucket": e["deadline_bucket"]},
        }),
    )

    summary = {
        "intake_version": INTAKE_VERSION,
        "source_contract_ref": SOURCE_CONTRACT_REF,
        "generated_at": _iso_now(now),
        "target_ein": envelope.get("target", {}).get("ein"),
    }
    _write_json(funders_dir / "_outreach-index.json", {**summary, "entries": index_entries})
    _write_json(funders_dir / "_outreach-sidebar.json", {**summary, "entries": sidebar})

    log.append(f"OK: index ({len(index_entries)} entries), sidebar ({len(sidebar)} entries)")
    return 0, log


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("envelope", type=Path)
    parser.add_argument("--okb-root", required=True)
    parser.add_argument("--now-iso", help="Override last_intake_at + stub updated_at (deterministic fixtures).")
    args = parser.parse_args()

    if not args.envelope.exists():
        print(f"ERROR: envelope not found: {args.envelope}", file=sys.stderr)
        return 1

    try:
        okb_root = resolve_okb_root(args.okb_root)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    now = None
    if args.now_iso:
        try:
            now = datetime.fromisoformat(args.now_iso.replace("Z", "+00:00"))
        except ValueError as exc:
            print(f"ERROR: --now-iso parse failed: {exc}", file=sys.stderr)
            return 1

    rc, log = emit(args.envelope, okb_root, now=now)
    for line in log:
        print(line)
    return rc


if __name__ == "__main__":
    sys.exit(main())
