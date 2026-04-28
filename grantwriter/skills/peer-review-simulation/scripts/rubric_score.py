"""rubric_score.py — Deterministic v0.1 peer-review scorer.

CLI:
    uv run python skills/peer-review-simulation/scripts/rubric_score.py \\
        --rubric <rubric.json> \\
        --draft  <draft.md> \\
        --persona <skeptical_federal_po|generous_foundation_reviewer|custom> \\
        [--out <out.json>] \\
        [--funder-ref <id>]

Exit 0 on success; exit 1 on usage / IO error.

Algorithm (deterministic v0.1):
  For each criterion in the rubric:
    1. Count whole-word keyword hits (case-insensitive).
    2. Extract up to 2 verbatim quoted passages from the draft.
    3. Compute base_score = int(max * coverage).
    4. Apply persona multiplier (skeptical=0.85, generous=1.10, custom=1.0).
    5. Emit assessment sentence from hit/miss pattern.
  Sum criterion scores -> overall_score.
  Emit prioritized_revisions for criteria scoring < 60 % of max.
  Emit persona-templated tone_summary.
  Write JSON conforming to review_memo.schema.json.

NOTE: This heuristic scorer is v0.1 scaffolding. In production usage,
Claude performs the actual review; rubric_score.py provides a deterministic
baseline for CI testing and diff-against-AI comparisons.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# ---------------------------------------------------------------------------
# Idempotent sys.path insert
# ---------------------------------------------------------------------------
_SKILL_SCRIPTS = Path(__file__).resolve().parent
if str(_SKILL_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SKILL_SCRIPTS))

from _review_utils import (  # noqa: E402
    PERSONA_MULTIPLIERS,
    PERSONA_TONE_TEMPLATES,
    build_prioritized_revisions,
    score_criterion_with_persona,
)

SCHEMA_VERSION = "0.1.0"


def _load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Cannot parse JSON at {path}: {exc}", file=sys.stderr)
        sys.exit(1)
    except OSError as exc:
        print(f"ERROR: Cannot read {path}: {exc}", file=sys.stderr)
        sys.exit(1)


def _load_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: Cannot read {path}: {exc}", file=sys.stderr)
        sys.exit(1)


def build_memo(
    rubric: dict,
    draft_text: str,
    persona: str,
    funder_ref: str,
    rubric_ref: str | None,
    draft_ref: str,
) -> dict:
    """Build and return a ReviewMemo dict (schema-conformant)."""
    criteria = rubric.get("criteria", [])

    per_criterion: list[dict] = []
    for crit in criteria:
        entry = score_criterion_with_persona(crit, draft_text, persona)
        per_criterion.append(entry)

    overall_score = sum(e["score"] for e in per_criterion)
    overall_max = sum(e["max"] for e in per_criterion)

    prioritized_revisions = build_prioritized_revisions(per_criterion, criteria)
    tone_summary = PERSONA_TONE_TEMPLATES.get(persona, PERSONA_TONE_TEMPLATES["custom"])

    # C1: warn when zero coverage collapses the persona-difference invariant
    if overall_score == 0 and overall_max > 0:
        print(
            "WARNING: zero keyword coverage on this draft; persona-difference invariant does not apply",
            file=sys.stderr,
        )
        tone_summary = f"[zero-coverage] {tone_summary}"

    # I1: strip private keys (prefixed with "_") before serializing
    clean_per_criterion = [
        {k: v for k, v in entry.items() if not k.startswith("_")}
        for entry in per_criterion
    ]

    memo: dict = {
        "persona": persona,
        "funder_ref": funder_ref,
        "rubric_ref": rubric_ref,
        "version": SCHEMA_VERSION,
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "draft_ref": draft_ref,
        "per_criterion_scores": clean_per_criterion,
        "overall_score": overall_score,
        "overall_max": overall_max,
        "prioritized_revisions": prioritized_revisions,
        "tone_summary": tone_summary,
    }
    return memo


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Score a proposal draft against a rubric with a reviewer persona."
    )
    parser.add_argument("--rubric", required=True, type=Path, help="Path to rubric JSON file.")
    parser.add_argument("--draft", required=True, type=Path, help="Path to draft Markdown file.")
    parser.add_argument(
        "--persona",
        required=True,
        choices=list(PERSONA_MULTIPLIERS.keys()),
        help="Reviewer persona enum value.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output path for ReviewMemo JSON. Defaults to stdout.",
    )
    parser.add_argument(
        "--funder-ref",
        default="unknown-funder",
        help="OKB FunderProfile id for this review.",
    )
    args = parser.parse_args()

    rubric = _load_json(args.rubric)
    draft_text = _load_text(args.draft)

    rubric_ref = str(args.rubric)
    draft_ref = str(args.draft)
    funder_ref = args.funder_ref

    memo = build_memo(
        rubric=rubric,
        draft_text=draft_text,
        persona=args.persona,
        funder_ref=funder_ref,
        rubric_ref=rubric_ref,
        draft_ref=draft_ref,
    )

    output = json.dumps(memo, indent=2)

    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")
        print(f"ReviewMemo written to {args.out}", file=sys.stderr)
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
