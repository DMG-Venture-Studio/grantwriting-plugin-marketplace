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
import sys
from pathlib import Path

from _policy_utils import (
    as_funder_map,
    fetch_urls,
    format_diff_report,
    load_json_file,
)


def cmd_diff(snapshot_path: Path, candidate_path: Path) -> int:
    snapshot_data = load_json_file(snapshot_path)
    candidate_data = load_json_file(candidate_path)
    if snapshot_data is None or candidate_data is None:
        return 1

    snapshot_map = as_funder_map(snapshot_data)
    candidate_map = as_funder_map(candidate_data)

    report, _ = format_diff_report(snapshot_map, candidate_map)
    print(report)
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
        result = fetch_urls(args.source_urls)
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
