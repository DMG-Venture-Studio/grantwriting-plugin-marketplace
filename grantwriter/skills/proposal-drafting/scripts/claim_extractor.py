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

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _drafting_utils import (  # noqa: E402
    ATTRIBUTION_TRIGGERS,
    NUMERIC_PATTERN,
    OKB_CITED_PATTERN,
    RATE_PATTERN,
    TEMPORAL_PATTERN,
    VAGUE_QUANT_PATTERN,
    claim_priority,
    extract_okb_ref,
    has_okb_citation,
    strip_markdown_keep_okb,
    strip_okb_annotations,
    tokenize_sentences,
)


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


def _has_okb_citation_for_line(lines: list[str], line_idx: int) -> bool:
    """Check if line ``line_idx`` itself or the next non-empty line is an OKB annotation.

    The next non-empty line qualifies only when it is a *standalone* annotation
    (starts with ``[OKB-CITED:`` and ends with ``]``) with no other text on that
    line — matching the convention used in the example files.
    """
    if "[OKB-CITED:" in lines[line_idx]:
        return True
    for j in range(line_idx + 1, min(line_idx + 3, len(lines))):
        s = lines[j].strip()
        if not s:
            continue
        if s.startswith("[OKB-CITED:") and s.endswith("]"):
            return True
        # Any other content interrupts the look-ahead
        return False
    return False


def _get_okb_ref_for_line(lines: list[str], line_idx: int) -> str | None:
    """Return the OKB reference ID for line ``line_idx`` or its next-line annotation."""
    ref = extract_okb_ref(lines[line_idx])
    if ref:
        return ref
    for j in range(line_idx + 1, min(line_idx + 3, len(lines))):
        s = lines[j].strip()
        if not s:
            continue
        if s.startswith("[OKB-CITED:") and s.endswith("]"):
            return extract_okb_ref(s)
        return None
    return None


def extract_claims(text: str) -> list[dict]:
    """Extract all verifiable claims from draft text.

    Strategy: process lines first to capture OKB annotations that may appear
    on the same line as (or immediately following) a claim sentence. Then
    sentence-tokenize each line and apply claim detection.
    """
    clean = strip_markdown_keep_okb(text)
    lines = clean.splitlines()
    claims: list[dict] = []

    for line_idx, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue

        has_okb = _has_okb_citation_for_line(lines, line_idx)
        okb_ref = _get_okb_ref_for_line(lines, line_idx) if has_okb else None

        sentences = tokenize_sentences(line)

        for sentence in sentences:
            if re.match(r"^\[OKB-CITED:", sentence.strip()):
                continue

            display = strip_okb_annotations(sentence).strip()
            if not display:
                continue

            # 1. Numeric claims (numbers + unit words)
            if NUMERIC_PATTERN.search(sentence):
                claims.append({
                    "claim": display,
                    "claim_type": "numeric",
                    "candidate_source": okb_ref,
                    "priority": claim_priority(has_okb),
                })
                continue

            # 2. Rate/percentage claims
            if RATE_PATTERN.search(sentence):
                claims.append({
                    "claim": display,
                    "claim_type": "numeric",
                    "candidate_source": okb_ref,
                    "priority": claim_priority(has_okb),
                })
                continue

            # 3. Temporal claims
            if TEMPORAL_PATTERN.search(sentence):
                claims.append({
                    "claim": display,
                    "claim_type": "temporal",
                    "candidate_source": okb_ref,
                    "priority": claim_priority(has_okb),
                })
                continue

            # 4. Attribution/factual claims
            if ATTRIBUTION_TRIGGERS.search(sentence):
                claims.append({
                    "claim": display,
                    "claim_type": "attribution",
                    "candidate_source": okb_ref,
                    "priority": claim_priority(has_okb),
                })
                continue

            # 5. Vague quantitative claims
            if VAGUE_QUANT_PATTERN.search(sentence):
                claims.append({
                    "claim": display,
                    "claim_type": "factual",
                    "candidate_source": okb_ref,
                    "priority": "nice_to_verify",
                })
                continue

            # 6. Pure OKB-cited sentence (no other match above)
            if has_okb:
                stripped = strip_okb_annotations(sentence).strip()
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
