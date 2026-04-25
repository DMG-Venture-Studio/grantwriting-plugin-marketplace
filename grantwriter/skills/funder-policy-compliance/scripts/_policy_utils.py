"""_policy_utils.py — shared helpers for funder-policy-compliance scripts.

Not intended to be run directly. Imported by disclosure_paragraph.py and
policy_refresh.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Default snapshot path resolver
# ---------------------------------------------------------------------------

def default_snapshot_path() -> Path:
    """Return the default policy snapshot path relative to this file."""
    return (
        Path(__file__).resolve().parent.parent
        / "references"
        / "policy-snapshot-2026-04.json"
    )


# ---------------------------------------------------------------------------
# Snapshot loading helper
# ---------------------------------------------------------------------------

def load_snapshot(snapshot_path: Path) -> list[dict] | None:
    """Load and validate a policy snapshot JSON file.

    Returns the parsed list on success, or None (with error printed to stderr)
    on failure.
    """
    try:
        data = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot load snapshot '{snapshot_path}': {exc}", file=sys.stderr)
        return None
    if not isinstance(data, list):
        print(
            f"ERROR: snapshot must be a JSON array, got {type(data).__name__}",
            file=sys.stderr,
        )
        return None
    return data


# ---------------------------------------------------------------------------
# Generic JSON file loader (used by policy_refresh)
# ---------------------------------------------------------------------------

def load_json_file(path: Path) -> list | dict | None:
    """Load any JSON file; return parsed object or None on error."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot load '{path}': {exc}", file=sys.stderr)
        return None


# ---------------------------------------------------------------------------
# Funder lookup helper
# ---------------------------------------------------------------------------

def find_funder(snapshot: list[dict], funder_id: str) -> dict | None:
    """Return the funder entry matching *funder_id*, or None."""
    for entry in snapshot:
        if entry.get("funder_id") == funder_id:
            return entry
    return None


# ---------------------------------------------------------------------------
# Diff helpers (used by policy_refresh)
# ---------------------------------------------------------------------------

def as_funder_map(snapshot: Any) -> dict[str, dict]:
    """Index a snapshot list by funder_id."""
    if not isinstance(snapshot, list):
        return {}
    return {entry["funder_id"]: entry for entry in snapshot if "funder_id" in entry}


def diff_funders(old: dict, new: dict) -> list[str]:
    """Return per-field diff lines for two funder dicts."""
    lines: list[str] = []
    all_keys = sorted(set(old) | set(new))
    for key in all_keys:
        old_val = old.get(key, "<absent>")
        new_val = new.get(key, "<absent>")
        if old_val != new_val:
            lines.append(f"  - {key}: {json.dumps(old_val)} -> {json.dumps(new_val)}")
    return lines


def format_diff_report(snapshot_map: dict, candidate_map: dict) -> tuple[str, bool]:
    """Build a full diff report string and return (report, any_diff)."""
    all_ids = sorted(set(snapshot_map) | set(candidate_map))
    any_diff = False
    parts: list[str] = []

    for fid in all_ids:
        old = snapshot_map.get(fid)
        new = candidate_map.get(fid)

        if old is None:
            parts.append(f"\n## Funder: {fid} [NEW in candidate]")
            parts.append("  + (not in snapshot)")
            any_diff = True
        elif new is None:
            parts.append(f"\n## Funder: {fid} [REMOVED in candidate]")
            parts.append("  - (present in snapshot, absent in candidate)")
            any_diff = True
        else:
            diff_lines = diff_funders(old, new)
            if diff_lines:
                parts.append(f"\n## Funder: {fid}")
                parts.extend(diff_lines)
                any_diff = True

    if not any_diff:
        parts.append("policy_refresh: no differences found between snapshot and candidate.")
    else:
        parts.append(
            "\npolicy_refresh: diff complete. Review changes above and manually update "
            "the snapshot file if changes are accepted. Do NOT auto-apply."
        )

    return "\n".join(parts), any_diff


# ---------------------------------------------------------------------------
# URL fetcher (used by policy_refresh)
# ---------------------------------------------------------------------------

try:
    from urllib.request import urlopen
    from urllib.error import URLError
    _HAS_URLLIB = True
except ImportError:  # pragma: no cover
    _HAS_URLLIB = False


def fetch_urls(urls: list[str]) -> int:
    """Fetch each URL and print up to 4000 bytes of content. Returns exit code."""
    if not _HAS_URLLIB:
        print("ERROR: urllib not available", file=sys.stderr)
        return 1
    for url in urls:
        if not url.startswith(("https://", "http://")):
            print(f"WARNING: refusing non-HTTP(S) URL: {url}", file=sys.stderr)
            continue
        print(f"\n=== {url} ===")
        try:
            with urlopen(url, timeout=15) as resp:  # noqa: S310
                content = resp.read().decode("utf-8", errors="replace")
            print(content[:4000])
            if len(content) > 4000:
                print(f"... [truncated; full length {len(content)} bytes]")
        except URLError as exc:
            print(f"FETCH ERROR: {exc}", file=sys.stderr)
    return 0
