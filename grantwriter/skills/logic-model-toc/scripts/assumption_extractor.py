"""assumption_extractor.py — Extract and audit named assumptions from a LogicModel document.

CLI:  python assumption_extractor.py <file.yaml|file.json> [--json] [--strict]

Exit 0 = every column item has at least one named assumption.
Exit 1 = one or more items have an empty assumptions array.

--json  Emit a machine-readable JSON report to stdout.
--strict  Also exit 1 if ANY assumption has strength 'unverified'.

Human-readable report (default):
  UNNAMED_ASSUMPTION: <column>/<item-id>: assumptions array is empty
  UNVERIFIED_ASSUMPTION: <column>/<item-id>/<assumption-id>: strength is unverified
  SUMMARY: <total> assumptions across <items> items
  STRENGTH_DISTRIBUTION: well-supported=N plausible=N unverified=N
  Items with no assumptions: N
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

STRENGTH_VALUES = ("well-supported", "plausible", "unverified")


def _extract_content(text: str) -> str:
    """If text starts with YAML frontmatter (---...---), return just the frontmatter block.
    Supports .md files with YAML frontmatter."""
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    if end == -1:
        return text
    return text[3:end]


def _load_file(path: Path) -> dict:
    """Load JSON or YAML; try JSON first, fall back to YAML.
    Supports .md files with YAML frontmatter by stripping the frontmatter block."""
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    content = _extract_content(text)
    return yaml.safe_load(content)


def _iter_items(model: dict):
    """Yield (column_label, item_dict) for every column item in the model."""
    for col in ("inputs", "activities", "outputs", "impact"):
        for item in model.get(col, []) or []:
            if isinstance(item, dict):
                yield col, item
    outcomes = model.get("outcomes") or {}
    if isinstance(outcomes, dict):
        for sub in ("short_term", "medium_term", "long_term"):
            for item in outcomes.get(sub, []) or []:
                if isinstance(item, dict):
                    yield f"outcomes.{sub}", item


def extract(path: Path, strict: bool = False) -> dict:
    """Load model and extract assumption statistics.

    Returns a report dict:
      {
        "unnamed_items": [{"column": ..., "item_id": ...}, ...],
        "unverified_assumptions": [{"column": ..., "item_id": ..., "assumption_id": ...}, ...],
        "total_assumptions": int,
        "total_items": int,
        "strength_distribution": {"well-supported": int, "plausible": int, "unverified": int},
        "exit_code": int,
      }
    """
    model = _load_file(path)
    if not isinstance(model, dict):
        return {
            "error": "top-level value must be an object",
            "unnamed_items": [],
            "unverified_assumptions": [],
            "total_assumptions": 0,
            "total_items": 0,
            "strength_distribution": dict.fromkeys(STRENGTH_VALUES, 0),
            "exit_code": 1,
        }

    unnamed_items: list[dict] = []
    unverified_assumptions: list[dict] = []
    total_assumptions = 0
    total_items = 0
    dist: dict[str, int] = dict.fromkeys(STRENGTH_VALUES, 0)

    for col, item in _iter_items(model):
        total_items += 1
        item_id = item.get("id", "<unknown>")
        assumptions = item.get("assumptions", []) or []

        if not assumptions:
            unnamed_items.append({"column": col, "item_id": item_id})
        else:
            for assum in assumptions:
                if not isinstance(assum, dict):
                    continue
                total_assumptions += 1
                strength = assum.get("strength", "unverified")
                if strength in dist:
                    dist[strength] += 1
                if strength == "unverified":
                    unverified_assumptions.append({
                        "column": col,
                        "item_id": item_id,
                        "assumption_id": assum.get("id", "<unknown>"),
                    })

    exit_code = 0
    if unnamed_items:
        exit_code = 1
    if strict and unverified_assumptions:
        exit_code = 1

    return {
        "unnamed_items": unnamed_items,
        "unverified_assumptions": unverified_assumptions,
        "total_assumptions": total_assumptions,
        "total_items": total_items,
        "strength_distribution": dist,
        "exit_code": exit_code,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract and audit named assumptions from a LogicModel document."
    )
    parser.add_argument("file", type=Path, help="Path to a .yaml or .json logic model file")
    parser.add_argument(
        "--json", dest="as_json", action="store_true",
        help="Emit machine-readable JSON report to stdout",
    )
    parser.add_argument(
        "--strict", action="store_true",
        help="Also exit 1 if any assumption has strength 'unverified'",
    )
    args = parser.parse_args()

    report = extract(args.file, strict=args.strict)

    if args.as_json:
        print(json.dumps(report, indent=2))
        return report["exit_code"]

    # Human-readable output
    for entry in report.get("unnamed_items", []):
        print(f"UNNAMED_ASSUMPTION: {entry['column']}/{entry['item_id']}: assumptions array is empty")

    if args.strict:
        for entry in report.get("unverified_assumptions", []):
            print(
                f"UNVERIFIED_ASSUMPTION: {entry['column']}/{entry['item_id']}"
                f"/{entry['assumption_id']}: strength is unverified"
            )

    dist = report.get("strength_distribution", {})
    print(f"SUMMARY: {report['total_assumptions']} assumptions across {report['total_items']} items")
    print(
        f"STRENGTH_DISTRIBUTION: "
        f"well-supported={dist.get('well-supported', 0)} "
        f"plausible={dist.get('plausible', 0)} "
        f"unverified={dist.get('unverified', 0)}"
    )
    unnamed_count = len(report.get("unnamed_items", []))
    print(f"Items with no assumptions: {unnamed_count}")

    return report["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
