"""policy_refresh.py — compare or fetch funder policy snapshots.

CLI:
  policy_refresh.py --snapshot <path>
                    [--candidate <path>]
                    [--source-url <url> ...]
                    [--online]

  --snapshot     Path to the current pinned policy snapshot JSON (required).
  --candidate    Path to a candidate (updated) snapshot JSON to diff against
                 the current snapshot. Produces a structured diff report.
  --source-url   One or more URLs to fetch when --online is set.
  --online       Enable URL fetching via urllib. Without this flag the script
                 runs in offline mode only.

Behavior:
  1. Load the pinned snapshot.
  2. If --candidate provided: diff candidate against snapshot; print report.
  3. If --online and --source-url provided: fetch each URL and print content.
     The snapshot is NEVER modified by this script; diffs are report-only.
  4. Default (no --candidate, no --online): print offline-mode notice.

Exit 0 always (this is a reporting tool, not a validator).

IMPORTANT: This script never mutates the snapshot file. All changes to the
snapshot require a human to review the diff output and manually update the
file, then commit the change with a dated file name.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

try:
    from urllib.request import urlopen
    from urllib.error import URLError
    _HAS_URLLIB = True
except ImportError:  # pragma: no cover
    _HAS_URLLIB = False


def load_json_file(path: Path) -> list | dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot load '{path}': {exc}", file=sys.stderr)
        return None


def _as_funder_map(snapshot: Any) -> dict[str, dict]:
    """Index a snapshot list by funder_id."""
    if not isinstance(snapshot, list):
        return {}
    return {entry["funder_id"]: entry for entry in snapshot if "funder_id" in entry}


def _diff_funders(old: dict, new: dict) -> list[str]:
    """Return per-field diff lines for two funder dicts."""
    lines: list[str] = []
    all_keys = sorted(set(old) | set(new))
    for key in all_keys:
        old_val = old.get(key, "<absent>")
        new_val = new.get(key, "<absent>")
        if old_val != new_val:
            lines.append(f"  - {key}: {json.dumps(old_val)} -> {json.dumps(new_val)}")
    return lines


def cmd_diff(snapshot_path: Path, candidate_path: Path) -> int:
    snapshot_data = load_json_file(snapshot_path)
    candidate_data = load_json_file(candidate_path)
    if snapshot_data is None or candidate_data is None:
        return 1

    snapshot_map = _as_funder_map(snapshot_data)
    candidate_map = _as_funder_map(candidate_data)

    all_ids = sorted(set(snapshot_map) | set(candidate_map))
    any_diff = False

    for fid in all_ids:
        old = snapshot_map.get(fid)
        new = candidate_map.get(fid)

        if old is None:
            print(f"\n## Funder: {fid} [NEW in candidate]")
            print(f"  + (not in snapshot)")
            any_diff = True
        elif new is None:
            print(f"\n## Funder: {fid} [REMOVED in candidate]")
            print(f"  - (present in snapshot, absent in candidate)")
            any_diff = True
        else:
            diff_lines = _diff_funders(old, new)
            if diff_lines:
                print(f"\n## Funder: {fid}")
                for line in diff_lines:
                    print(line)
                any_diff = True

    if not any_diff:
        print("policy_refresh: no differences found between snapshot and candidate.")
    else:
        print(
            "\npolicy_refresh: diff complete. Review changes above and manually update "
            "the snapshot file if changes are accepted. Do NOT auto-apply."
        )
    return 0


def cmd_fetch_urls(urls: list[str]) -> int:
    if not _HAS_URLLIB:
        print("ERROR: urllib not available", file=sys.stderr)
        return 1
    for url in urls:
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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compare or fetch funder policy snapshots.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--snapshot", type=Path, required=True, help="Path to the current snapshot JSON."
    )
    parser.add_argument(
        "--candidate",
        type=Path,
        default=None,
        help="Candidate snapshot to diff against current.",
    )
    parser.add_argument(
        "--source-url",
        dest="source_urls",
        metavar="URL",
        nargs="*",
        default=[],
        help="URLs to fetch when --online is set.",
    )
    parser.add_argument(
        "--online",
        action="store_true",
        default=False,
        help="Enable URL fetching via urllib (default: offline).",
    )
    args = parser.parse_args()

    did_something = False

    if args.candidate:
        result = cmd_diff(args.snapshot, args.candidate)
        if result != 0:
            return result
        did_something = True

    if args.online and args.source_urls:
        result = cmd_fetch_urls(args.source_urls)
        if result != 0:
            return result
        did_something = True
    elif args.online and not args.source_urls:
        print("policy_refresh: --online set but no --source-url provided; nothing to fetch.")
        did_something = True

    if not did_something:
        print(
            "policy_refresh: offline mode; pass --online to fetch URLs, "
            "or --candidate <path> to diff a candidate snapshot."
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
