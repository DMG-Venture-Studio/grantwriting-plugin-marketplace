"""okb_init.py — scaffold a new flat-file Organizational Knowledge Base directory.

CLI:  python okb_init.py <path>

Creates:
  <path>/
    okb.yaml              # schema_version, created_at, last_version_bump
    organization.yaml     # Organization entity stub
    README.md             # brief description
    programs/
    staff/
    board/
    boilerplate/
    funders/
    proposals/
    outcomes/

Exit 0 on success, 1 on failure.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

SUBDIRS = ["programs", "staff", "board", "boilerplate", "funders", "proposals", "outcomes"]

README_BODY = """\
# Organizational Knowledge Base

This directory is a flat-file OKB managed by the grantwriter plugin.

## Structure

- `okb.yaml` — control file (schema_version, created_at, last_version_bump)
- `organization.yaml` — Organization entity
- `programs/` — Program entities (one .yaml per program)
- `staff/` — Staff entities
- `board/` — Board member entities
- `boilerplate/` — BoilerplateBlock entities
- `funders/` — FunderProfile entities
- `proposals/` — Proposal entities
- `outcomes/` — OutcomesData entities

## Usage

Validate:  python scripts/okb_validate.py <path>
Retrieve:  python scripts/okb_retrieve.py --type FunderProfile --name "Ford" --path <path>
Version:   python scripts/okb_version.py <path> --bump patch
"""


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def init_okb(target: Path) -> int:
    """Create an OKB skeleton at target. Returns exit code."""
    if target.exists():
        contents = list(target.iterdir())
        if contents:
            print(
                f"ERROR: target directory '{target}' is non-empty ({len(contents)} items). "
                "Remove it or choose a new path.",
                file=sys.stderr,
            )
            return 1
    else:
        target.mkdir(parents=True)

    now = _now_iso()

    # okb.yaml
    okb_control = {
        "schema_version": "1.0",
        "created_at": now,
        "last_version_bump": now,
    }
    (target / "okb.yaml").write_text(yaml.dump(okb_control, default_flow_style=False, sort_keys=False))

    # organization.yaml stub
    org_stub = {
        "id": "organization",
        "type": "Organization",
        "version": "0.1.0",
        "updated_at": now,
        "legal_name": "<fill: legal name>",
        "ein": "00-0000000",
        "mission": "<fill: mission statement>",
        "year_founded": 2000,
        "budget_annual": 0,
        "address": {
            "street": "<fill>",
            "city": "<fill>",
            "state": "<fill>",
            "zip": "<fill>",
        },
        "website": "https://example.org",
    }
    (target / "organization.yaml").write_text(
        yaml.dump(org_stub, default_flow_style=False, sort_keys=False, allow_unicode=True)
    )

    # README.md
    (target / "README.md").write_text(README_BODY)

    # subdirectories
    for d in SUBDIRS:
        (target / d).mkdir(exist_ok=True)

    print(f"OK: OKB initialized at '{target}'")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scaffold a new flat-file Organizational Knowledge Base directory."
    )
    parser.add_argument("path", type=Path, help="Target directory to create.")
    args = parser.parse_args()
    return init_okb(args.path)


if __name__ == "__main__":
    sys.exit(main())
