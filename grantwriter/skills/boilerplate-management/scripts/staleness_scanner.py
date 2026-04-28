"""staleness_scanner.py — Scan a boilerplate library for stale blocks and
OKB consistency issues.

CLI:
    uv run python staleness_scanner.py \\
        --library <dir> \\
        [--okb <path>] \\
        [--threshold-months 6] \\
        [--out <report.json>]

Exit 1 if any blocks are flagged; exit 0 if all clean.

Staleness rules:
  - last_used_at is null → flag as "never_used"
  - last_used_at > threshold_months ago → flag as "stale"

OKB consistency (when --okb provided):
  - Extract numeric claims from canonical_text.
  - Compare against OutcomesData YAML in the OKB.
  - If a claim differs from an OKB value by > 10% on a shared metric keyword,
    flag as "contradicts_okb".
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from _boilerplate_utils import (  # noqa: E402
    find_okb_contradictions,
    load_block_yaml,
    load_okb_outcomes,
    months_since,
    walk_library,
)


def _check_staleness(
    block: dict[str, Any],
    yaml_path: Path,
    threshold_months: float,
) -> dict | None:
    """Return a stale-block record if block is stale, else None."""
    block_id = block.get("id", yaml_path.stem)
    last_used = block.get("last_used_at")
    if last_used is None:
        return {
            "block_id": block_id,
            "reason": "never_used",
            "last_used_at": None,
            "file": yaml_path.name,
        }
    age = months_since(str(last_used))
    if age is not None and age > threshold_months:
        return {
            "block_id": block_id,
            "reason": "stale",
            "last_used_at": str(last_used),
            "months_since_use": round(age, 1),
            "file": yaml_path.name,
        }
    return None


def scan(
    library_dir: Path,
    okb_path: Path | None = None,
    threshold_months: float = 6.0,
) -> dict[str, Any]:
    """Run staleness + OKB consistency scan.

    Returns a report dict with stale_blocks[] and contradicting_blocks[].
    """
    stale_blocks: list[dict] = []
    contradicting_blocks: list[dict] = []

    okb_outcomes: list[dict] = []
    if okb_path:
        okb_outcomes = load_okb_outcomes(okb_path)

    for yaml_path in walk_library(library_dir):
        block = load_block_yaml(yaml_path)
        if not block:
            continue
        record = _check_staleness(block, yaml_path, threshold_months)
        if record:
            stale_blocks.append(record)
        if okb_outcomes:
            contradicting_blocks.extend(find_okb_contradictions(block, okb_outcomes))

    return {
        "stale_blocks": stale_blocks,
        "contradicting_blocks": contradicting_blocks,
        "library_dir": str(library_dir),
        "threshold_months": threshold_months,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scan a boilerplate library for stale blocks and OKB inconsistencies."
    )
    parser.add_argument("--library", required=True, type=Path)
    parser.add_argument("--okb", type=Path, default=None,
                        help="Path to the OKB root directory.")
    parser.add_argument("--threshold-months", type=float, default=6.0,
                        help="Months of non-use before a block is flagged (default 6).")
    parser.add_argument("--out", type=Path, default=None,
                        help="Write JSON report to this file.")
    args = parser.parse_args()

    if not args.library.is_dir():
        print(f"ERROR: --library {args.library} is not a directory.", file=sys.stderr)
        return 1

    report = scan(args.library, args.okb, args.threshold_months)

    output = json.dumps(report, indent=2, ensure_ascii=False)
    print(output)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")

    flagged = len(report["stale_blocks"]) + len(report["contradicting_blocks"])
    return 1 if flagged > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
