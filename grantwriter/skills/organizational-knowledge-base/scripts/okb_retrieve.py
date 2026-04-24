"""okb_retrieve.py — retrieve entities from a flat-file OKB.

CLI:
  python okb_retrieve.py --type <EntityType> [--name <substring>] [--tag <tag>]
                         [--json] --path <okb-path>

Filters by:
  --type   Entity type (Organization, Program, Staff, Board,
           BoilerplateBlock, FunderProfile, Proposal, OutcomesData)
  --name   Case-insensitive substring match on the 'name' or 'legal_name' field
  --tag    Tag match on the 'tags' array (BoilerplateBlock only in practice)

Output:
  YAML (default) or JSON (--json), list of matched entities.
  Exit 0 with results, exit 0 with empty output if no matches,
  exit 1 on error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))
from _okb_utils import iter_entities  # noqa: E402


def _normalize_type(s: str) -> str:
    """Normalize a type identifier for comparison: lowercase, strip underscores/hyphens."""
    return s.lower().replace("_", "").replace("-", "")


def retrieve(
    okb_path: Path,
    entity_type: str,
    name: str | None = None,
    tag: str | None = None,
) -> list[dict[str, Any]]:
    """Return matching entity dicts from the OKB."""
    results: list[dict[str, Any]] = []

    for _yaml_file, data in iter_entities(okb_path):
        # Filter by type (case-insensitive, underscore/hyphen-normalized)
        if _normalize_type(data.get("type", "")) != _normalize_type(entity_type):
            continue

        # Filter by name substring
        if name is not None:
            candidate = data.get("name") or data.get("legal_name") or data.get("title") or ""
            if name.lower() not in candidate.lower():
                continue

        # Filter by tag (checks 'tags' array)
        if tag is not None:
            entity_tags = data.get("tags") or []
            if tag.lower() not in [t.lower() for t in entity_tags]:
                continue

        results.append(data)

    return results


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Retrieve entities from a flat-file OKB."
    )
    parser.add_argument("--type", required=True, dest="entity_type",
                        help="Entity type to retrieve (e.g. FunderProfile).")
    parser.add_argument("--name", default=None,
                        help="Case-insensitive substring match on name/legal_name.")
    parser.add_argument("--tag", default=None,
                        help="Tag to filter by (BoilerplateBlock tags).")
    parser.add_argument("--json", dest="output_json", action="store_true",
                        help="Output as JSON array instead of YAML.")
    parser.add_argument("--path", required=True, type=Path,
                        help="Path to the OKB root directory.")
    args = parser.parse_args()

    if not args.path.exists():
        print(f"ERROR: OKB path '{args.path}' does not exist.", file=sys.stderr)
        return 1

    try:
        results = retrieve(
            okb_path=args.path,
            entity_type=args.entity_type,
            name=args.name,
            tag=args.tag,
        )
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if not results:
        # Exit 0 but produce no output — caller can check for empty stdout
        return 0

    if args.output_json:
        print(json.dumps(results, indent=2, default=str))
    else:
        # Emit as multi-document YAML separated by ---
        for i, record in enumerate(results):
            if i > 0:
                print("---")
            print(yaml.dump(record, default_flow_style=False, allow_unicode=True, sort_keys=False), end="")

    return 0


if __name__ == "__main__":
    sys.exit(main())
