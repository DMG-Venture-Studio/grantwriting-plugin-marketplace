"""self_score.py — Heuristic rubric self-scorer for proposal drafts.

CLI: uv run python self_score.py --rubric <rubric.json> --draft <draft.md> --out <out.json>

HEURISTIC v0.1 NOTE: This script uses keyword-coverage scoring as a proxy for
rubric alignment. In production usage, Claude performs the actual rubric scoring
and this script handles two deterministic post-processing tasks:
  1. Deficit-framing detection (canonical, not LLM-dependent).
  2. Keyword-coverage scoring as a sanity heuristic for CI pipelines.

SKILL.md explicitly documents this distinction. Do not treat keyword scores as
editorial feedback — they are a mechanical gate, not a quality assessment.

Output JSON structure (partial SectionDraft):
  {
    "rubric_self_score": [...],   // per-criterion scores
    "deficit_framing_flags": [...] // phrases from avoidance table
  }
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _drafting_utils import (  # noqa: E402
    detect_deficit_framing,
    load_avoidance_table,
    score_criteria,
)

_SKILL_DIR = _SCRIPTS_DIR.parent
_AVOIDANCE_MD = _SKILL_DIR / "references" / "deficit-framing-avoidance.md"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Heuristic rubric self-scorer with deficit-framing detection."
    )
    parser.add_argument("--rubric", required=True, type=Path, help="Path to rubric JSON file.")
    parser.add_argument("--draft", required=True, type=Path, help="Path to draft Markdown file.")
    parser.add_argument("--out", required=True, type=Path, help="Path for output JSON file.")
    args = parser.parse_args()

    try:
        rubric = json.loads(args.rubric.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        print(f"ERROR: Cannot read rubric: {e}", file=sys.stderr)
        return 1

    try:
        draft_text = args.draft.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: Cannot read draft: {e}", file=sys.stderr)
        return 1

    rubric_self_score = score_criteria(rubric, draft_text)
    avoidance_pairs = load_avoidance_table(_AVOIDANCE_MD)
    deficit_framing_flags = detect_deficit_framing(draft_text, avoidance_pairs)

    output = {
        "rubric_self_score": rubric_self_score,
        "deficit_framing_flags": deficit_framing_flags,
    }

    try:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(output, indent=2), encoding="utf-8")
    except OSError as e:
        print(f"ERROR: Cannot write output: {e}", file=sys.stderr)
        return 1

    n_criteria = len(rubric_self_score)
    n_flags = len(deficit_framing_flags)
    print(f"OK: scored {n_criteria} criteria, {n_flags} deficit-framing flag(s) detected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
