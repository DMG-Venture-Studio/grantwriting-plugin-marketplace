"""reading_level_check.py — Flesch-Kincaid grade-level checker for proposal drafts.

CLI: uv run python reading_level_check.py --draft <md> [--target-grade N] [--json]

Computes the Flesch-Kincaid Grade Level using a stdlib-only syllable heuristic
(vowel-group counting). No external dependencies required.

Exit codes:
  0 — FK grade level <= target_grade (meets target)
  1 — FK grade level >  target_grade (over target)

Default target grades (Plain Writing Act compliance proxies):
  Federal funders:    FK <= 14
  Foundation funders: FK <= 16

The --target-grade flag overrides the default.

Text output (default):
  FK Grade: <grade>  [PASS|FAIL] (target: <N>)

JSON output (--json):
  {"flesch_kincaid_grade": <float>, "target_max": <int>, "meets_target": <bool>}
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

_DEFAULT_TARGET_FEDERAL = 14
_DEFAULT_TARGET_FOUNDATION = 16


def _count_syllables(word: str) -> int:
    """Estimate syllable count for a word using vowel-group heuristic.

    Algorithm:
      1. Strip punctuation from word edges.
      2. Count contiguous vowel groups (aeiouy).
      3. Subtract 1 for a trailing silent 'e' when count > 1.
      4. Return at least 1.
    """
    word = re.sub(r"[^a-zA-Z]", "", word).lower()
    if not word:
        return 0
    vowel_groups = re.findall(r"[aeiouy]+", word)
    count = len(vowel_groups)
    if word.endswith("e") and count > 1:
        count -= 1
    return max(1, count)


def _strip_markdown(text: str) -> str:
    """Remove Markdown formatting tokens before analysis."""
    # Remove code blocks
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`[^`]+`", " ", text)
    # Remove headings markers
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    # Remove links [text](url)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    # Remove bold/italic markers
    text = re.sub(r"\*{1,3}|_{1,3}", "", text)
    # Remove HTML comments
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    # Remove OKB annotations like [OKB-CITED: ...]
    text = re.sub(r"\[OKB-CITED:[^\]]*\]", " ", text)
    return text


def _tokenize_sentences(text: str) -> list[str]:
    """Split text into sentences on .!? boundaries."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sentences if s.strip()]


def _tokenize_words(text: str) -> list[str]:
    """Extract alphabetic words from text."""
    return re.findall(r"[a-zA-Z]+(?:'[a-zA-Z]+)*", text)


def compute_fk_grade(text: str) -> float:
    """Compute the Flesch-Kincaid Grade Level for the given text.

    Formula: 0.39 * (words/sentences) + 11.8 * (syllables/words) - 15.59

    Returns 0.0 if the text contains no words or sentences.
    """
    clean = _strip_markdown(text)
    sentences = _tokenize_sentences(clean)
    words = _tokenize_words(clean)

    n_sentences = len(sentences)
    n_words = len(words)

    if n_sentences == 0 or n_words == 0:
        return 0.0

    n_syllables = sum(_count_syllables(w) for w in words)

    asl = n_words / n_sentences       # average sentence length
    asw = n_syllables / n_words        # average syllables per word

    grade = 0.39 * asl + 11.8 * asw - 15.59
    return round(grade, 2)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute Flesch-Kincaid grade level for a proposal draft."
    )
    parser.add_argument("--draft", required=True, type=Path,
                        help="Path to draft Markdown file.")
    parser.add_argument("--target-grade", type=int, default=None,
                        help="Maximum acceptable FK grade level. "
                             f"Defaults to {_DEFAULT_TARGET_FEDERAL} (federal) "
                             f"or {_DEFAULT_TARGET_FOUNDATION} (foundation).")
    parser.add_argument("--json", action="store_true", dest="json_output",
                        help="Emit JSON output instead of text.")
    args = parser.parse_args()

    try:
        text = args.draft.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: Cannot read draft: {e}", file=sys.stderr)
        return 1

    grade = compute_fk_grade(text)
    target = args.target_grade if args.target_grade is not None else _DEFAULT_TARGET_FEDERAL
    meets = grade <= target

    if args.json_output:
        result = {
            "flesch_kincaid_grade": grade,
            "target_max": target,
            "meets_target": meets,
        }
        print(json.dumps(result))
    else:
        status = "PASS" if meets else "FAIL"
        print(f"FK Grade: {grade:.2f}  [{status}] (target: <= {target})")

    return 0 if meets else 1


if __name__ == "__main__":
    sys.exit(main())
