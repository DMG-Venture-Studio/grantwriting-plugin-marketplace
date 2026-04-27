"""_logic_utils.py — Shared helpers for logic-model-toc scripts.

Provides: schema loader, file reader (yaml/json/markdown-frontmatter),
item iterator, id collector, cross-link integrity checker, and
strength-distribution counter.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

_SCRIPTS_DIR = Path(__file__).resolve().parent
_SCHEMA_PATH = _SCRIPTS_DIR.parents[2] / "schemas" / "logic_model.schema.json"

STRENGTH_VALUES = ("well-supported", "plausible", "unverified")

OUTCOME_SUBS = ("short_term", "medium_term", "long_term")
TOP_COLS = ("inputs", "activities", "outputs", "impact")


# ---------------------------------------------------------------------------
# Schema loader
# ---------------------------------------------------------------------------

def load_schema() -> dict:
    """Load and return the logic_model JSON schema dict."""
    return json.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))


def schema_path() -> Path:
    return _SCHEMA_PATH


# ---------------------------------------------------------------------------
# File reader
# ---------------------------------------------------------------------------

def _extract_frontmatter(text: str) -> str:
    """Return the YAML frontmatter body from a ---...--- block, or the full text."""
    if not text.startswith("---"):
        return text
    end = text.find("\n---", 3)
    if end == -1:
        return text  # malformed — let YAML parser surface the error
    return text[3:end]


def load_file(path: Path) -> dict:
    """Load a JSON, YAML, or Markdown-frontmatter file as a dict."""
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    content = _extract_frontmatter(text)
    return yaml.safe_load(content)


# ---------------------------------------------------------------------------
# Item iterator
# ---------------------------------------------------------------------------

def iter_items(model: dict):
    """Yield (column_label, item_dict) for every column item in the model."""
    for col in TOP_COLS:
        for item in model.get(col, []) or []:
            if isinstance(item, dict):
                yield col, item
    outcomes = model.get("outcomes") or {}
    if isinstance(outcomes, dict):
        for sub in OUTCOME_SUBS:
            for item in outcomes.get(sub, []) or []:
                if isinstance(item, dict):
                    yield f"outcomes.{sub}", item


# ---------------------------------------------------------------------------
# ID collector
# ---------------------------------------------------------------------------

def collect_ids(model: dict) -> dict[str, set[str]]:
    """Return {column -> set(ids)} for every column in the model."""
    result: dict[str, set[str]] = {col: set() for col in (*TOP_COLS, *OUTCOME_SUBS)}
    for col in TOP_COLS:
        for item in model.get(col, []):
            if isinstance(item, dict) and "id" in item:
                result[col].add(item["id"])
    outcomes = model.get("outcomes", {})
    if isinstance(outcomes, dict):
        for sub in OUTCOME_SUBS:
            for item in outcomes.get(sub, []):
                if isinstance(item, dict) and "id" in item:
                    result[sub].add(item["id"])
    return result


# ---------------------------------------------------------------------------
# Cross-link integrity checker
# ---------------------------------------------------------------------------

def check_crosslinks(model: dict, fail) -> None:
    """Call fail(field, reason) for every broken cross-link found."""
    ids = collect_ids(model)
    activity_ids = ids["activities"]
    output_ids = ids["outputs"]

    for i, output in enumerate(model.get("outputs", [])):
        if not isinstance(output, dict):
            continue
        for ref in output.get("produced_by_activities", []):
            if ref not in activity_ids:
                fail(
                    f"outputs[{i}].produced_by_activities",
                    f"activity id '{ref}' not found in activities column",
                )

    outcomes_obj = model.get("outcomes", {}) or {}
    if isinstance(outcomes_obj, dict):
        for sub in OUTCOME_SUBS:
            for i, item in enumerate(outcomes_obj.get(sub, [])):
                if not isinstance(item, dict):
                    continue
                for ref in item.get("driven_by_outputs", []):
                    if ref not in output_ids:
                        fail(
                            f"outcomes.{sub}[{i}].driven_by_outputs",
                            f"output id '{ref}' not found in outputs column",
                        )


# ---------------------------------------------------------------------------
# Strength-distribution counter
# ---------------------------------------------------------------------------

def count_strength_distribution(model: dict) -> dict[str, int]:
    """Return {strength_value -> count} across all assumptions in the model."""
    dist: dict[str, int] = dict.fromkeys(STRENGTH_VALUES, 0)
    for _col, item in iter_items(model):
        for assum in item.get("assumptions", []) or []:
            if isinstance(assum, dict):
                s = assum.get("strength", "unverified")
                if s in dist:
                    dist[s] += 1
    return dist


# ---------------------------------------------------------------------------
# Item counter (for validator summary line)
# ---------------------------------------------------------------------------

def count_items(model: dict) -> int:
    """Return total number of column items in the model."""
    total = 0
    for col in TOP_COLS:
        total += len(model.get(col, []) or [])
    outcomes = model.get("outcomes") or {}
    if isinstance(outcomes, dict):
        for sub in OUTCOME_SUBS:
            total += len(outcomes.get(sub, []) or [])
    return total
