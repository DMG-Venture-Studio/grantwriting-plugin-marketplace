"""disclosure_paragraph.py — emit the funder-specific disclosure paragraph.

CLI:
  disclosure_paragraph.py --funder <funder_id> --action <action_type>
                          [--snapshot <path>]

  --funder    The funder_id from the policy snapshot (e.g. 'nih', 'wellcome').
  --action    The action type being performed (e.g. 'draft', 'summary').
  --snapshot  Path to the policy snapshot JSON. Defaults to
              references/policy-snapshot-2026-04.json relative to this script.

Exit codes:
  0 — success (paragraph printed to stdout, or empty if disclosure not required)
  1 — funder not found in snapshot, or snapshot cannot be loaded
  2 — action is prohibited by funder policy (refusal message printed to stderr)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_DEFAULT_SNAPSHOT = (
    Path(__file__).resolve().parent.parent
    / "references"
    / "policy-snapshot-2026-04.json"
)


def load_snapshot(snapshot_path: Path) -> list[dict] | None:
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


def find_funder(snapshot: list[dict], funder_id: str) -> dict | None:
    for entry in snapshot:
        if entry.get("funder_id") == funder_id:
            return entry
    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Emit the funder-specific AI-disclosure paragraph.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--funder", required=True, help="Funder ID from the snapshot.")
    parser.add_argument("--action", required=True, help="Action type being performed.")
    parser.add_argument(
        "--snapshot",
        type=Path,
        default=_DEFAULT_SNAPSHOT,
        help="Path to policy-snapshot JSON (default: references/policy-snapshot-2026-04.json).",
    )
    args = parser.parse_args()

    snapshot = load_snapshot(args.snapshot)
    if snapshot is None:
        return 1

    funder = find_funder(snapshot, args.funder)
    if funder is None:
        print(
            f"ERROR: funder '{args.funder}' not found in snapshot '{args.snapshot}'.",
            file=sys.stderr,
        )
        print(
            "Available funder IDs: "
            + ", ".join(e.get("funder_id", "?") for e in snapshot),
            file=sys.stderr,
        )
        return 1

    # Check prohibited actions
    prohibited = funder.get("actions_prohibited", [])
    if args.action in prohibited:
        policy_profile = funder.get("policy_profile", "unknown")
        name = funder.get("name", args.funder)
        sources = funder.get("sources", [])
        source_url = sources[0]["url"] if sources else "(no source URL)"
        print(
            f"REFUSED: Funder '{name}' policy '{policy_profile}' prohibits action '{args.action}'.",
            file=sys.stderr,
        )
        print(f"See: {source_url}", file=sys.stderr)
        return 2

    # Disclosure required?
    disclosure_required = funder.get("disclosure_required", False)
    if not disclosure_required:
        name = funder.get("name", args.funder)
        policy_profile = funder.get("policy_profile", "unknown")
        print("", end="")  # empty stdout
        print(
            f"(disclosure not required for {name}; tool action permitted under policy '{policy_profile}')",
            file=sys.stderr,
        )
        return 0

    # Emit disclosure paragraph
    template = funder.get("disclosure_text_template", "")
    print(template)
    return 0


if __name__ == "__main__":
    sys.exit(main())
