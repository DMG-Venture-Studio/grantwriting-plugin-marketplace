"""okb_version.py — read and optionally bump the OKB schema_version.

CLI:  python okb_version.py <path> [--bump patch|minor|major]

Reads okb.yaml:schema_version.
With --bump: increments the version per semver rules, writes back, and
emits a short change report to stdout.
Without --bump: prints the current version.

Exit 0 on success, 1 on failure.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

_SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SCRIPT_DIR))
from _okb_utils import load_okb_control, semver_bump  # noqa: E402


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def version_okb(okb_path: Path, bump: str | None) -> int:
    """Read or bump the OKB schema_version. Returns exit code."""
    okb_path = okb_path.resolve()

    try:
        control = load_okb_control(okb_path)
    except FileNotFoundError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    current = str(control.get("schema_version", "1.0"))

    if bump is None:
        print(f"schema_version: {current}")
        return 0

    try:
        new_version = semver_bump(current, bump)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    control["schema_version"] = new_version
    control["last_version_bump"] = _now_iso()

    control_path = okb_path / "okb.yaml"
    control_path.write_text(
        yaml.dump(control, default_flow_style=False, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )

    print(f"Bumped OKB schema_version: {current} -> {new_version}")
    print(f"last_version_bump: {control['last_version_bump']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read or bump the OKB schema_version in okb.yaml."
    )
    parser.add_argument("path", type=Path, help="Path to the OKB root directory.")
    parser.add_argument(
        "--bump",
        choices=["patch", "minor", "major"],
        default=None,
        help="Semver segment to increment.",
    )
    args = parser.parse_args()
    return version_okb(args.path, args.bump)


if __name__ == "__main__":
    sys.exit(main())
