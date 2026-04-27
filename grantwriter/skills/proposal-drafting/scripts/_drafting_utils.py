"""_drafting_utils.py — Shared helpers for proposal-drafting scripts.

Imported by self_score.py, reading_level_check.py, and claim_extractor.py.
No line-count limit applies to this module.
"""
from __future__ import annotations

import re
from pathlib import Path

# ---------------------------------------------------------------------------
# Regex constants for claim_extractor
# ---------------------------------------------------------------------------

_NUMERIC_UNIT_WORDS = (
    r"(?:families|family|youth|young people|students|clients|participants|"
    r"residents|individuals|people|patients|households|organizations|"
    r"volunteers|mentors|mentees|children|adults|seniors|members|"
    r"staff|employees|programs|sites|schools|hours|sessions|days|weeks|"
    r"months|years|dollars|percent|%|grants|awards|proposals|matches)"
)
NUMERIC_PATTERN = re.compile(
    r"\b(\d{1,3}(?:,\d{3})*|\d+)\s*" + _NUMERIC_UNIT_WORDS,
    re.IGNORECASE,
)

TEMPORAL_PATTERN = re.compile(
    r"\b(?:in|since|as of|by|from|through|until|starting|beginning)\s+(\d{4})\b",
    re.IGNORECASE,
)

RATE_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:%|percent)\b",
    re.IGNORECASE,
)

ATTRIBUTION_TRIGGERS = re.compile(
    r"\b(?:research shows?|studies? (?:show|suggest|indicate|find|demonstrate)|"
    r"data (?:show|indicate|suggest)|evidence (?:shows?|suggests?|indicates?)|"
    r"according to|has been shown|proven to|demonstrated to|"
    r"nationally[,\s]+\w+|literature (?:shows?|suggests?))\b",
    re.IGNORECASE,
)

OKB_CITED_PATTERN = re.compile(r"\[OKB-CITED:\s*([^\]]+)\]")

VAGUE_QUANT_PATTERN = re.compile(
    r"\b(?:decades? of (?:experience|service|work)|"
    r"years? of (?:experience|service|work|expertise)|"
    r"long(?:-|\s)standing|long history|extensive experience|"
    r"proven track record|many years)\b",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Sentence / word tokenizers
# ---------------------------------------------------------------------------

def tokenize_sentences(text: str) -> list[str]:
    """Split text into sentences on .!? boundaries."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sentences if s.strip()]


def tokenize_words(text: str) -> list[str]:
    """Extract alphabetic words from text."""
    return re.findall(r"[a-zA-Z]+(?:'[a-zA-Z]+)*", text)


# ---------------------------------------------------------------------------
# Syllable counter (shared by self_score and reading_level_check)
# ---------------------------------------------------------------------------

def count_syllables(word: str) -> int:
    """Estimate syllable count for a word using a vowel-group heuristic.

    Algorithm:
      1. Strip non-alpha characters; lowercase.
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


# ---------------------------------------------------------------------------
# Flesch-Kincaid grade level
# ---------------------------------------------------------------------------

def strip_markdown(text: str) -> str:
    """Remove Markdown formatting tokens before FK analysis."""
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`[^`]+`", " ", text)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*{1,3}|_{1,3}", "", text)
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
    text = re.sub(r"\[OKB-CITED:[^\]]*\]", " ", text)
    return text


def flesch_kincaid_grade(text: str) -> float | None:
    """Compute the Flesch-Kincaid Grade Level for the given text.

    Formula: 0.39 * (words/sentences) + 11.8 * (syllables/words) - 15.59

    Returns None if the text contains fewer than 5 prose words (not enough
    content to compute a meaningful reading level).
    """
    clean = strip_markdown(text)
    sentences = tokenize_sentences(clean)
    words = tokenize_words(clean)

    n_sentences = len(sentences)
    n_words = len(words)

    if n_sentences == 0 or n_words < 5:
        return None

    n_syllables = sum(count_syllables(w) for w in words)

    asl = n_words / n_sentences       # average sentence length
    asw = n_syllables / n_words        # average syllables per word

    grade = 0.39 * asl + 11.8 * asw - 15.59
    return round(grade, 2)


# ---------------------------------------------------------------------------
# Deficit-framing table parser
# ---------------------------------------------------------------------------

def load_avoidance_table(md_path: Path) -> list[tuple[str, str]]:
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
                in_table = False
            continue

        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 2:
            continue

        if not header_seen:
            c0, c1 = cells[0].lower(), cells[1].lower()
            if "avoid" in c0 and ("use" in c1 or "instead" in c1):
                in_table = True
                header_seen = True
            continue

        if re.match(r"^[-:]+$", cells[0]):
            continue

        avoid = cells[0].strip('"').strip("'")
        replacement = cells[1].strip('"').strip("'")
        if avoid and replacement:
            pairs.append((avoid, replacement))

    return pairs


# ---------------------------------------------------------------------------
# Rubric keyword counter
# ---------------------------------------------------------------------------

def score_criteria(rubric: dict, draft_text: str, max_evidence_chars: int = 200) -> list[dict]:
    """Score each rubric criterion against draft text using keyword coverage.

    Returns a list of per-criterion score dicts with keys:
      criterion, score, max, rationale, quoted_evidence.
    """
    scores = []
    draft_lower = draft_text.lower()
    sentences = tokenize_sentences(draft_text)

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

        matched = 0
        for kw in keywords:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, draft_lower):
                matched += 1

        ratio = matched / len(keywords)
        raw_score = min(max_pts, round(max_pts * ratio))

        quoted = ""
        for sent in sentences:
            sent_lower = sent.lower()
            if any(re.search(r"\b" + re.escape(kw) + r"\b", sent_lower)
                   for kw in keywords):
                quoted = sent.strip()[:max_evidence_chars]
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


# ---------------------------------------------------------------------------
# Deficit-framing detector
# ---------------------------------------------------------------------------

def detect_deficit_framing(draft_text: str, avoidance_pairs: list[tuple[str, str]]) -> list[dict]:
    """Detect deficit-framing phrases in the draft and emit flags with offsets.

    Longer phrases are matched first so that "at-risk youth" produces a single
    flag rather than two overlapping flags ("at-risk youth" + "at-risk").
    Any subsequent match whose span overlaps an already-emitted flag is skipped.
    """
    flags: list[dict] = []
    occupied: list[tuple[int, int]] = []  # (start, end) of already-emitted flags

    # Build a lookup from phrase -> replacement, sorted longest-first
    table: dict[str, str] = {avoid: replacement for avoid, replacement in avoidance_pairs}
    sorted_phrases = sorted(table.keys(), key=len, reverse=True)

    for phrase in sorted_phrases:
        replacement = table[phrase]
        for match in re.finditer(re.escape(phrase), draft_text, flags=re.IGNORECASE):
            start, end = match.start(), match.end()
            if any(s <= start < e or s < end <= e for s, e in occupied):
                continue
            flags.append({
                "phrase": match.group(),
                "start_offset": start,
                "suggested_replacement": replacement,
            })
            occupied.append((start, end))

    flags.sort(key=lambda f: f["start_offset"])
    return flags


# ---------------------------------------------------------------------------
# OKB-citation detector (used by claim_extractor)
# ---------------------------------------------------------------------------

def has_okb_citation(line: str) -> bool:
    """Return True if the line contains an [OKB-CITED: ...] annotation."""
    return bool(OKB_CITED_PATTERN.search(line))


def extract_okb_ref(line: str) -> str | None:
    """Return the first OKB reference ID found in the line, or None."""
    m = OKB_CITED_PATTERN.search(line)
    return m.group(1).strip() if m else None


def strip_okb_annotations(text: str) -> str:
    """Remove [OKB-CITED: ...] from display text."""
    return OKB_CITED_PATTERN.sub("", text).strip()


# ---------------------------------------------------------------------------
# Priority categorizer for claim_extractor
# ---------------------------------------------------------------------------

def claim_priority(has_okb: bool, claim_type: str = "numeric") -> str:
    """Map claim attributes to priority level.

    Args:
        has_okb: Whether the claim's line has an [OKB-CITED: ...] annotation.
        claim_type: The claim classification (unused here; reserved for future logic).

    Returns:
        'should_verify' if OKB-cited, 'must_verify' otherwise.
    """
    return "should_verify" if has_okb else "must_verify"


# ---------------------------------------------------------------------------
# Markdown stripper that preserves OKB annotations (for claim_extractor)
# ---------------------------------------------------------------------------

def strip_markdown_keep_okb(text: str) -> str:
    """Remove Markdown formatting but preserve [OKB-CITED: ...] annotations."""
    text = re.sub(r"```[\s\S]*?```", " ", text)
    text = re.sub(r"`[^`]+`", " ", text)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"\*{1,3}|_{1,3}", "", text)
    # Keep [OKB-CITED: ...] intact — do NOT strip
    return text
