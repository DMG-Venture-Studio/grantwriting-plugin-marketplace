"""claim_extractor.py — Extracts verifiable claims from proposal draft text.

CLI: uv run python claim_extractor.py --draft <md> [--out <json>]

Algorithm:
  1. Split draft into paragraphs/lines; identify OKB annotations per line.
  2. Tokenize into sentences, carrying OKB context from the line.
  3. Numeric claims: regex for numbers + unit words.
  4. Temporal claims: year patterns ("in 2024", "since 2018", "as of 2023").
  5. Factual/attribution claims: sentences with attribution triggers.
  5. OKB-cited sentences are 'should_verify' (already grounded).
  6. Bare numeric claims without OKB citation -> 'must_verify'.
  7. Vague quantitative claims ("decades of experience") -> 'nice_to_verify'.

OKB annotation handling: [OKB-CITED: id] may appear anywhere on the same
*line* as the claim sentence. The extractor looks at the raw line to detect
OKB presence before sentence-splitting, then attributes the OKB ref to all
claims extracted from that line.

Output: JSON list matching SectionDraft.claims_needing_verification schema.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Patterns
# ---------------------------------------------------------------------------

_NUMERIC_UNIT_WORDS = (
    r"(?:families|family|youth|young people|students|clients|participants|"
    r"residents|individuals|people|patients|households|organizations|"
    r"volunteers|mentors|mentees|children|adults|seniors|members|"
    r"staff|employees|programs|sites|schools|hours|sessions|days|weeks|"
    r"months|years|dollars|percent|%|grants|awards|proposals|matches)"
)
_NUMERIC_PATTERN = re.compile(
    r"\b(\d{1,3}(?:,\d{3})*|\d+)\s*" + _NUMERIC_UNIT_WORDS,
    re.IGNORECASE,
)

_TEMPORAL_PATTERN = re.compile(
    r"\b(?:in|since|as of|by|from|through|until|starting|beginning)\s+(\d{4})\b",
    re.IGNORECASE,
)

_RATE_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:%|percent)\b",
    re.IGNORECASE,
)

_ATTRIBUTION_TRIGGERS = re.compile(
    r"\b(?:research shows?|studies? (?:show|suggest|indicate|find|demonstrate)|"
    r"data (?:show|indicate|suggest)|evidence (?:shows?|suggests?|indicates?)|"
    r"according to|has been shown|proven to|demonstrated to|"
    r"nationally[,\s]+\w+|literature (?:shows?|suggests?))\b",
    re.IGNORECASE,
)

_OKB_CITED_PATTERN = re.compile(r"\[OKB-CITED:\s*([^\]]+)\]")

_VAGUE_QUANT_PATTERN = re.compile(
    r"\b(?:decades? of (?:experience|service|work)|"
    r"years? of (?:experience|service|work|expertise)|"
    r"long(?:-|\s)standing|long history|extensive experience|"
    r"proven track record|many years)\b",
    re.IGNORECASE,
)


def _strip_markdown_keep_okb(text: str) -> str:
    """Remove Markdown formatting but preserve [OKB-CITED: ...] annotations."""
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`[^`]+`", " ", text)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*{1,3}|_{1,3}", "", text)
    # Keep [OKB-CITED: ...] intact — do NOT strip
    return text


def _strip_okb_annotations(text: str) -> str:
    """Remove [OKB-CITED: ...] from display text."""
    return _OKB_CITED_PATTERN.sub("", text).strip()


def _tokenize_sentences(text: str) -> list[str]:
    """Split text into sentences on .!? boundaries."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sentences if s.strip()]


def _deduplicate(claims: list[dict]) -> list[dict]:
    """Remove duplicate claims (same claim text, case-insensitive)."""
    seen: set[str] = set()
    result = []
    for c in claims:
        key = c["claim"].strip().lower()
        if key not in seen:
            seen.add(key)
            result.append(c)
    return result


def extract_claims(text: str) -> list[dict]:
    """Extract all verifiable claims from draft text.

    Strategy: process lines first to capture OKB annotations that may appear
    on the same line as (or immediately following) a claim sentence. Then
    sentence-tokenize each line and apply claim detection.
    """
    clean = _strip_markdown_keep_okb(text)
    lines = clean.splitlines()
    claims: list[dict] = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Detect OKB annotation on this line
        has_okb = bool(_OKB_CITED_PATTERN.search(line))
        okb_ref = None
        if has_okb:
            m = _OKB_CITED_PATTERN.search(line)
            okb_ref = m.group(1).strip() if m else None

        # Sentence-tokenize the line (minus OKB annotation for matching purposes)
        line_for_sentences = line
        sentences = _tokenize_sentences(line_for_sentences)

        for sentence in sentences:
            # Skip sentences that are purely OKB annotation
            if re.match(r"^\[OKB-CITED:", sentence.strip()):
                continue

            display = _strip_okb_annotations(sentence).strip()
            if not display:
                continue

            # 1. Numeric claims (numbers + unit words)
            if _NUMERIC_PATTERN.search(sentence):
                priority = "should_verify" if has_okb else "must_verify"
                claims.append({
                    "claim": display,
                    "claim_type": "numeric",
                    "candidate_source": okb_ref,
                    "priority": priority,
                })
                continue

            # 2. Rate/percentage claims
            if _RATE_PATTERN.search(sentence):
                priority = "should_verify" if has_okb else "must_verify"
                claims.append({
                    "claim": display,
                    "claim_type": "numeric",
                    "candidate_source": okb_ref,
                    "priority": priority,
                })
                continue

            # 3. Temporal claims
            if _TEMPORAL_PATTERN.search(sentence):
                priority = "should_verify" if has_okb else "must_verify"
                claims.append({
                    "claim": display,
                    "claim_type": "temporal",
                    "candidate_source": okb_ref,
                    "priority": priority,
                })
                continue

            # 4. Attribution/factual claims
            if _ATTRIBUTION_TRIGGERS.search(sentence):
                priority = "should_verify" if has_okb else "must_verify"
                claims.append({
                    "claim": display,
                    "claim_type": "attribution",
                    "candidate_source": okb_ref,
                    "priority": priority,
                })
                continue

            # 5. Vague quantitative claims
            if _VAGUE_QUANT_PATTERN.search(sentence):
                claims.append({
                    "claim": display,
                    "claim_type": "factual",
                    "candidate_source": okb_ref,
                    "priority": "nice_to_verify",
                })
                continue

            # 6. Pure OKB-cited sentence (no other match above)
            if has_okb:
                # Only emit if the sentence itself has substantive claim content
                # (not just the annotation residue)
                stripped = _strip_okb_annotations(sentence).strip()
                if len(stripped.split()) > 3:
                    claims.append({
                        "claim": stripped,
                        "claim_type": "factual",
                        "candidate_source": okb_ref,
                        "priority": "should_verify",
                    })

    return _deduplicate(claims)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract verifiable claims from a proposal draft."
    )
    parser.add_argument("--draft", required=True, type=Path,
                        help="Path to draft Markdown file.")
    parser.add_argument("--out", type=Path, default=None,
                        help="Path for output JSON file. Prints to stdout if omitted.")
    args = parser.parse_args()

    try:
        text = args.draft.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR: Cannot read draft: {e}", file=sys.stderr)
        return 1

    claims = extract_claims(text)
    output = json.dumps(claims, indent=2)

    if args.out:
        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(output, encoding="utf-8")
        except OSError as e:
            print(f"ERROR: Cannot write output: {e}", file=sys.stderr)
            return 1
        print(f"OK: {len(claims)} claim(s) extracted -> {args.out}")
    else:
        print(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
