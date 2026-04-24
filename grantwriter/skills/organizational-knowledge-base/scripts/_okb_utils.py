"""_okb_utils.py — shared helpers for OKB scripts.

Not a CLI entry point. Imported by okb_validate.py, okb_retrieve.py, etc.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Iterator

import yaml


def iter_entities(okb_path: Path) -> Iterator[tuple[Path, dict[str, Any]]]:
    """Yield (yaml_path, parsed_dict) for every .yaml entity file under okb_path.

    Skips okb.yaml (the control file). Raises yaml.YAMLError on parse failure.
    """
    for yaml_file in sorted(okb_path.rglob("*.yaml")):
        if yaml_file.name == "okb.yaml":
            continue
        data = yaml.safe_load(yaml_file.read_text(encoding="utf-8"))
        if data is None:
            continue
        yield yaml_file, data


def load_okb_control(okb_path: Path) -> dict[str, Any]:
    """Load and return the okb.yaml control record."""
    control_path = okb_path / "okb.yaml"
    if not control_path.exists():
        raise FileNotFoundError(f"okb.yaml not found at {okb_path}")
    return yaml.safe_load(control_path.read_text(encoding="utf-8")) or {}


def semver_bump(version: str, part: str) -> str:
    """Bump a semver string by the named part (patch, minor, major).

    Normalises 'X.Y' to 'X.Y.0' first.
    """
    parts = str(version).split(".")
    while len(parts) < 3:
        parts.append("0")
    major, minor, patch = (int(p) for p in parts[:3])
    if part == "patch":
        patch += 1
    elif part == "minor":
        minor += 1
        patch = 0
    elif part == "major":
        major += 1
        minor = 0
        patch = 0
    else:
        raise ValueError(f"Unknown bump part: {part!r}. Use patch, minor, or major.")
    return f"{major}.{minor}.{patch}"
