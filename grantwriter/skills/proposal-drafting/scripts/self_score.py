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
import re
import sys
from pathlib import Path

# Maximum characters to return as quoted_evidence
_MAX_EVIDENCE_CHARS = 200

# Path to deficit-framing-avoidance.md relative to this script
_SCRIPT_DIR = Path(__file__).resolve().parent
_SKILL_DIR = _SCRIPT_DIR.parent
_AVOIDANCE_MD = _SKILL_DIR / "references" / "deficit-framing-avoidance.md"


def _load_avoidance_table(md_path: Path) -> list[tuple[str, str]]:
    """Parse the substitution table from deficit-framing-avoidance.md.

    Parses markdown table rows with columns 'Avoid' and 'Use instead'.
    Returns list of (avoid_phrase, replacement_phrase) tuples.
    Table format contract: lines starting with '|', two data columns,
    first row is header with 'Avoid' and 'Use instead'.
    """
    pairs: list[tuple[str, str]] = []
    if not md_path.exists():
        return pairs

    text = md_path.read_text(encoding="utf-8")
    in_table = False
    header_seen = False

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            if in_table:
                # Table ended
                in_table = False
            continue

        # Strip leading/trailing pipes and split
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 2:
            continue

        # Detect header row
        if not header_seen:
            c0, c1 = cells[0].lower(), cells[1].lower()
            if "avoid" in c0 and ("use" in c1 or "instead" in c1):
                in_table = True
                header_seen = True
            continue

        # Skip separator rows (---)
        if re.match(r"^[-:]+$", cells[0]):
            continue

        # Data row
        avoid = cells[0].strip('"').strip("'")
        replacement = cells[1].strip('"').strip("'")
        if avoid and replacement:
            pairs.append((avoid, replacement))

    return pairs


def _count_syllables(word: str) -> int:
    """Simple vowel-group syllable counter (same heuristic as reading_level_check.py)."""
    word = word.lower().strip(".,!?;:\"'()")
    if not word:
        return 0
    count = len(re.findall(r"[aeiouy]+", word))
    # Trailing silent e reduces count
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)


def _score_criteria(rubric: dict, draft_text: str) -> list[dict]:
    """Score each rubric criterion against the draft using keyword coverage."""
    scores = []
    draft_lower = draft_text.lower()

    # Tokenize into sentences for quoted_evidence lookup
    sentences = re.split(r"(?<=[.!?])\s+", draft_text)

    for criterion in rubric.get("criteria", []):
        name = criterion.get("name", "")
        max_pts = criterion.get("max", 0)
        keywords = [kw.lower() for kw in criterion.get("keywords", [])]

        if not keywords:
            scores.append({
                "criterion": name,
                "score": 0,
                "max": max_pts,
                "rationale": "No keywords defined for this criterion.",
                "quoted_evidence": "",
            })
            continue

        # Count distinct keywords found (whole-word, case-insensitive)
        matched = 0
        for kw in keywords:
            pattern = r"\b" + re.escape(kw.replace("-", r"[\-\s]?")) + r"\b"
            if re.search(pattern, draft_lower):
                matched += 1

        # Score = min(max, round(max * matched/total * 1.0))
        ratio = matched / len(keywords)
        raw_score = min(max_pts, round(max_pts * ratio))

        # Find first sentence containing any keyword as quoted_evidence
        quoted = ""
        for sent in sentences:
            sent_lower = sent.lower()
            if any(re.search(r"\b" + re.escape(kw.replace("-", r"[\-\s]?")) + r"\b", sent_lower)
                   for kw in keywords):
                quoted = sent.strip()[:_MAX_EVIDENCE_CHARS]
                break

        if quoted:
            rationale = (
                f"{matched}/{len(keywords)} keywords matched "
                f"({', '.join(kw for kw in keywords if re.search(r'\\b' + re.escape(kw) + r'\\b', draft_lower))})."
            )
        else:
            rationale = f"No matching evidence found for criterion '{name}'."

        scores.append({
            "criterion": name,
            "score": raw_score,
            "max": max_pts,
            "rationale": rationale,
            "quoted_evidence": quoted,
        })

    return scores


def _detect_deficit_framing(draft_text: str, avoidance_pairs: list[tuple[str, str]]) -> list[dict]:
    """Detect deficit-framing phrases in the draft and emit flags with offsets."""
    flags: list[dict] = []
    draft_lower = draft_text.lower()

    for avoid, replacement in avoidance_pairs:
        avoid_lower = avoid.lower()
        # Search case-insensitively for the phrase
        start = 0
        while True:
            idx = draft_lower.find(avoid_lower, start)
            if idx == -1:
                break
            flags.append({
                "phrase": draft_text[idx: idx + len(avoid)],
                "start_offset": idx,
                "suggested_replacement": replacement,
            })
            start = idx + len(avoid)

    return flags


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Heuristic rubric self-scorer with deficit-framing detection."
    )
    parser.add_argument("--rubric", required=True, type=Path, help="Path to rubric JSON file.")
    parser.add_argument("--draft", required=True, type=Path, help="Path to draft Markdown file.")
    parser.add_argument("--out", required=True, type=Path, help="Path for output JSON file.")
    args = parser.parse_args()

    # Load rubric
    try:
        rubric = json.loads(args.rubric.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        print(f"ERROR: Cannot read rubric: {e}", file=sys.stderr)
        return 1

    # Load draft
    try:
        draft_text = args.draft.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: Cannot read draft: {e}", file=sys.stderr)
        return 1

    # Score criteria
    rubric_self_score = _score_criteria(rubric, draft_text)

    # Load deficit-framing avoidance table
    avoidance_pairs = _load_avoidance_table(_AVOIDANCE_MD)

    # Detect deficit framing
    deficit_framing_flags = _detect_deficit_framing(draft_text, avoidance_pairs)

    # Write output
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
