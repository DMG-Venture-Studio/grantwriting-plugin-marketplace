"""funder_corpus_indexer.py — Build a retrieval index over a funder corpus.

CLI:
    uv run python funder_corpus_indexer.py --in <dir> --out <index.json> [--top-n 50]

Algorithm:
    1. Walk directory for .md and .txt files.
    2. Tokenize: lowercase, strip punctuation, split on whitespace.
    3. Filter stopwords (embedded common English list, stdlib only).
    4. Count term frequencies; emit top-N.
    5. Compute sentence-length statistics from [.!?]\\s+ split: mean/median/p25/p75.
    6. Write JSON: top_terms, sentence_length_stats, corpus_size_words, n_documents.
    7. Exit 0.

Output JSON shape:
    {
      "top_terms": [{"term": str, "frequency": int}, ...],
      "sentence_length_stats": {"mean": float, "median": float, "p25": float, "p75": float},
      "corpus_size_words": int,
      "n_documents": int
    }
"""
from __future__ import annotations

import argparse
import json
import re
import string
import sys
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Embedded English stopwords (stdlib only — no NLTK)
# ---------------------------------------------------------------------------
_STOPWORDS: frozenset[str] = frozenset({
    "a", "about", "above", "after", "again", "against", "all", "also", "am", "an",
    "and", "any", "are", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can", "could", "did", "do", "does",
    "doing", "down", "during", "each", "few", "for", "from", "get", "got", "had",
    "has", "have", "having", "he", "her", "here", "hers", "herself", "him",
    "himself", "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself",
    "just", "let", "may", "me", "more", "most", "must", "my", "myself", "no",
    "nor", "not", "now", "of", "off", "on", "once", "only", "or", "other", "our",
    "out", "over", "own", "s", "same", "she", "should", "so", "some", "such",
    "than", "that", "the", "their", "theirs", "them", "themselves", "then",
    "there", "these", "they", "this", "those", "through", "to", "too", "under",
    "until", "up", "us", "very", "was", "we", "were", "what", "when", "where",
    "which", "while", "who", "whom", "why", "will", "with", "would", "you",
    "your", "yours", "yourself", "yourselves", "the", "a", "an",
})

_PUNCT_TABLE = str.maketrans("", "", string.punctuation)
_SENT_SPLIT = re.compile(r"[.!?]+\s+")


def _strip_frontmatter(text: str) -> str:
    """Remove YAML frontmatter (---...---) from the start of a document."""
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4:]
    return text


def _tokenize(text: str) -> list[str]:
    """Lowercase, strip punctuation, split on whitespace, filter stopwords and short tokens."""
    lowered = text.lower()
    stripped = lowered.translate(_PUNCT_TABLE)
    tokens = stripped.split()
    return [t for t in tokens if t not in _STOPWORDS and len(t) > 1]


def _sentence_lengths(text: str) -> list[int]:
    """Return word counts per sentence, splitting on [.!?]+\\s+."""
    sentences = _SENT_SPLIT.split(text.strip())
    lengths = []
    for sent in sentences:
        words = sent.split()
        if words:
            lengths.append(len(words))
    return lengths


def _percentile(sorted_vals: list[float], p: float) -> float:
    """Compute p-th percentile (0–100) of a pre-sorted list using linear interpolation."""
    n = len(sorted_vals)
    if n == 0:
        return 0.0
    if n == 1:
        return float(sorted_vals[0])
    idx = (p / 100) * (n - 1)
    lo = int(idx)
    hi = lo + 1
    if hi >= n:
        return float(sorted_vals[-1])
    frac = idx - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def build_index(corpus_dir: Path, top_n: int) -> dict:
    """Walk corpus_dir, index all .md/.txt files, return the index dict."""
    freq: Counter[str] = Counter()
    all_sentence_lengths: list[int] = []
    total_words = 0
    n_docs = 0

    files = sorted(
        p for p in corpus_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in (".md", ".txt")
    )

    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        text = _strip_frontmatter(text)
        tokens = _tokenize(text)
        freq.update(tokens)
        total_words += len(text.split())
        all_sentence_lengths.extend(_sentence_lengths(text))
        n_docs += 1

    top_terms = [
        {"term": term, "frequency": count}
        for term, count in freq.most_common(top_n)
    ]

    if all_sentence_lengths:
        sv = sorted(float(x) for x in all_sentence_lengths)
        mean_len = sum(sv) / len(sv)
        median_len = _percentile(sv, 50)
        p25 = _percentile(sv, 25)
        p75 = _percentile(sv, 75)
    else:
        mean_len = median_len = p25 = p75 = 0.0

    return {
        "top_terms": top_terms,
        "sentence_length_stats": {
            "mean": round(mean_len, 2),
            "median": round(median_len, 2),
            "p25": round(p25, 2),
            "p75": round(p75, 2),
        },
        "corpus_size_words": total_words,
        "n_documents": n_docs,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a retrieval index over a funder corpus of .md/.txt files."
    )
    parser.add_argument("--in", dest="corpus_dir", required=True, type=Path,
                        help="Directory containing .md/.txt corpus files.")
    parser.add_argument("--out", required=True, type=Path,
                        help="Output JSON index file path.")
    parser.add_argument("--top-n", type=int, default=50,
                        help="Number of top terms to emit (default: 50).")
    args = parser.parse_args()

    corpus_dir = args.corpus_dir.resolve()
    if not corpus_dir.exists() or not corpus_dir.is_dir():
        print(f"ERROR: corpus dir not found: {corpus_dir}", file=sys.stderr)
        return 1

    index = build_index(corpus_dir, args.top_n)

    try:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(index, indent=2), encoding="utf-8")
    except OSError as e:
        print(f"ERROR: cannot write output: {e}", file=sys.stderr)
        return 1

    print(
        f"OK: indexed {index['n_documents']} document(s), "
        f"{index['corpus_size_words']} words, "
        f"{len(index['top_terms'])} top terms -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
