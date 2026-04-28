"""_boilerplate_utils.py — shared helpers for boilerplate-management scripts.

Imported by boilerplate_extractor, boilerplate_retriever, boilerplate_diff,
and staleness_scanner. No external dependencies beyond stdlib + pyyaml +
jsonschema + python-dateutil.
"""
from __future__ import annotations

import difflib
import json
import re
import string
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from dateutil.relativedelta import relativedelta

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SCHEMA_PATH = (
    Path(__file__).resolve().parents[4] / "schemas" / "boilerplate_block.schema.json"
)

STOPWORDS: frozenset[str] = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but",
    "by", "do", "for", "from", "had", "has", "have", "he", "her", "his",
    "i", "if", "in", "is", "it", "its", "no", "not", "of", "on", "or",
    "our", "that", "the", "their", "them", "they", "this", "to", "us",
    "was", "we", "were", "which", "who", "will", "with",
})

# Keyword → tag map used by extractor and tag inference
TAG_KEYWORD_MAP: dict[str, list[str]] = {
    "mission": [
        "mission", "vision", "founded", "nonprofit", "501", "c3", "501c3",
        "community", "serve", "services", "organization",
    ],
    "capacity": [
        "capacity", "staff", "director", "infrastructure", "credentials",
        "uei", "sam", "indirect", "2cfr200", "cfr", "compliance",
        "volunteers", "volunteer", "multi-year", "multi-funder",
    ],
    "dei": [
        "diversity", "equity", "inclusion", "dei", "equitable", "anti-racist",
        "lived", "experience", "color", "latino", "trauma-informed",
        "structural", "inequities", "disparities", "bipoc",
    ],
    "financial_health": [
        "audit", "audited", "audits", "501", "years of operation", "operating",
        "budget", "reserve", "financial", "revenue", "current ratio",
        "unmodified", "opinion", "debt", "diversified", "funding mix",
    ],
    "past_performance": [
        "outcomes", "served", "evaluation", "performance", "exceeded",
        "target", "benchmark", "compliance", "reporting", "track record",
        "grant management", "on time", "submitted",
    ],
    "letter_intro": [
        "pleased to submit", "on behalf", "funding opportunity",
        "request", "grateful", "partnership", "proposal",
    ],
    "logic_model": [
        "logic model", "inputs", "activities", "outputs", "theory of change",
        "evidence-based", "framework", "causal", "assumptions",
    ],
    "evaluation_capacity": [
        "evaluation", "measure", "indicators", "data-sharing", "survey",
        "pre/post", "baseline", "endline", "quarterly", "annually", "aea",
    ],
}


def infer_tags(text: str) -> list[str]:
    """Infer boilerplate tags from text via keyword matching.

    Returns a list of matched tag strings from TAG_KEYWORD_MAP.
    Always returns at least one tag; falls back to ['mission'] if no
    keywords match.
    """
    lower = text.lower()
    matched: list[str] = []
    for tag, keywords in TAG_KEYWORD_MAP.items():
        for kw in keywords:
            if kw in lower:
                matched.append(tag)
                break
    return matched if matched else ["mission"]


def tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, split on whitespace, remove stopwords."""
    translator = str.maketrans("", "", string.punctuation)
    cleaned = text.lower().translate(translator)
    return [t for t in cleaned.split() if t and t not in STOPWORDS]


def token_signature(text: str, top_n: int = 30) -> frozenset[str]:
    """Return the top_n most-frequent content tokens as a frozenset."""
    tokens = tokenize(text)
    if not tokens:
        return frozenset()
    freq: dict[str, int] = {}
    for t in tokens:
        freq[t] = freq.get(t, 0) + 1
    ranked = sorted(freq, key=lambda k: -freq[k])
    return frozenset(ranked[:top_n])


def jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    """Jaccard similarity between two frozensets."""
    if not a and not b:
        return 1.0
    union = a | b
    if not union:
        return 0.0
    return len(a & b) / len(union)


def slugify(text: str, max_words: int = 5) -> str:
    """Return a kebab-case slug from the first max_words words of text."""
    words = re.sub(r"[^a-z0-9\s]", "", text.lower()).split()
    return "-".join(words[:max_words]) or "block"


def strip_frontmatter(text: str) -> str:
    """Remove YAML frontmatter (--- ... ---) from Markdown text."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4:].lstrip("\n")
    return text


def now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def count_words(text: str) -> int:
    """Return simple whitespace-split word count."""
    return len(text.split())


def load_block_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML boilerplate block file, skipping comment-only lines."""
    text = path.read_text(encoding="utf-8")
    return yaml.safe_load(text) or {}


def validate_block(block: dict[str, Any]) -> list[str]:
    """Validate a block dict against the BoilerplateBlock JSON Schema.

    Returns a list of error messages (empty = valid).
    Silently skips validation if jsonschema is unavailable.
    """
    try:
        import jsonschema
    except ImportError:
        return []

    if not SCHEMA_PATH.exists():
        return []

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = jsonschema.Draft7Validator(schema)
    return [e.message for e in validator.iter_errors(block)]


def walk_library(library_dir: Path) -> list[Path]:
    """Return sorted list of .yaml files in library_dir (non-recursive)."""
    return sorted(library_dir.glob("*.yaml"))


def months_since(date_str: str | None, now: datetime | None = None) -> int | None:
    """Calendar months between date_str and now. Returns 0 if date_str is in the future.

    Returns None if date_str is None or unparseable.
    Uses dateutil.relativedelta for calendar-accurate month counting.
    """
    if not date_str:
        return None
    try:
        if now is None:
            now = datetime.now(timezone.utc)
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        delta = relativedelta(now, dt)
        return max(0, delta.years * 12 + delta.months)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# OKB helpers (used by staleness_scanner)
# ---------------------------------------------------------------------------

_NUMBER_RE = re.compile(r"\b(\d{1,3}(?:,\d{3})*(?:\.\d+)?|\d+(?:\.\d+)?)\b")

METRIC_KEYWORDS: list[str] = [
    "families", "youth", "households", "participants", "community members",
    "staff", "volunteers", "sites", "programs", "years",
]


def extract_numbers_with_context(text: str) -> list[tuple[str, str]]:
    """Extract (raw_number_string, surrounding_context) pairs from text."""
    words = text.split()
    results: list[tuple[str, str]] = []
    for i, word in enumerate(words):
        cleaned = word.strip(".,;:!?()'\"")
        if _NUMBER_RE.fullmatch(cleaned.replace(",", "")):
            start = max(0, i - 5)
            end = min(len(words), i + 6)
            context = " ".join(words[start:end]).lower()
            results.append((cleaned, context))
    return results


def normalize_number(s: str) -> float:
    """Convert a number string (possibly with commas) to float."""
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return 0.0


def load_okb_outcomes(okb_path: Path) -> list[dict[str, Any]]:
    """Walk okb_path/outcomes/*.yaml and return parsed outcome dicts."""
    outcomes: list[dict] = []
    outcomes_dir = okb_path / "outcomes"
    if not outcomes_dir.is_dir():
        return outcomes
    for f in sorted(outcomes_dir.glob("*.yaml")):
        try:
            data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
            data["_source_file"] = f.name
            outcomes.append(data)
        except Exception:
            pass
    return outcomes


def find_okb_contradictions(
    block: dict[str, Any],
    okb_outcomes: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Check if numeric claims in block.canonical_text contradict OKB outcomes."""
    canonical = block.get("canonical_text", "")
    contradictions: list[dict] = []
    block_numbers = extract_numbers_with_context(canonical)
    if not block_numbers:
        return contradictions

    okb_numbers: list[tuple[float, str, str]] = []
    for outcome in okb_outcomes:
        text_fields: list[str] = []
        for key in ("summary", "description", "notes", "canonical_text"):
            val = outcome.get(key)
            if isinstance(val, str):
                text_fields.append(val)
        for val in outcome.values():
            if isinstance(val, (int, float)):
                text_fields.append(str(val))
        for tf in text_fields:
            for raw, ctx in extract_numbers_with_context(tf):
                okb_numbers.append(
                    (normalize_number(raw), ctx, outcome.get("_source_file", ""))
                )

    for raw_num, b_ctx in block_numbers:
        b_val = normalize_number(raw_num)
        if b_val == 0:
            continue
        ctx_has_metric = any(kw in b_ctx for kw in METRIC_KEYWORDS)
        if not ctx_has_metric:
            continue
        for okb_val, okb_ctx, okb_src in okb_numbers:
            if okb_val == 0:
                continue
            shared = [kw for kw in METRIC_KEYWORDS if kw in b_ctx and kw in okb_ctx]
            if not shared:
                continue
            diff_ratio = abs(b_val - okb_val) / max(b_val, okb_val)
            if diff_ratio > 0.10:
                contradictions.append({
                    "block_id": block.get("id"),
                    "block_claim": f"{raw_num} (context: {b_ctx!r})",
                    "okb_value": str(okb_val),
                    "okb_source": okb_src,
                    "shared_keywords": shared,
                    "diff_pct": round(diff_ratio * 100, 1),
                })
                break
    return contradictions


# ---------------------------------------------------------------------------
# Diff helpers (moved from boilerplate_diff.py — C1)
# ---------------------------------------------------------------------------

def _load_text(path: Path) -> tuple[str, str]:
    """Return (block_id, canonical_text) from a YAML or Markdown file."""
    if path.suffix in (".yaml", ".yml"):
        block = load_block_yaml(path)
        return block.get("id", path.stem), block.get("canonical_text", "")
    else:
        raw = path.read_text(encoding="utf-8")
        body = strip_frontmatter(raw)
        return path.stem, body.strip()


def _char_change_ratio(old: str, new: str) -> float:
    """Compute character-change ratio relative to OLD text length.

    Returns the fraction of characters in *old* that were changed to produce
    *new*, measured via difflib matching blocks. A purely additive change of
    N chars to a block of size M returns a ratio > 0 (some chars must shift).
    """
    if not old:
        return 1.0 if new else 0.0
    sm = difflib.SequenceMatcher(None, old, new)
    matching = sum(block.size for block in sm.get_matching_blocks())
    changed = len(old) - matching
    return changed / len(old)
