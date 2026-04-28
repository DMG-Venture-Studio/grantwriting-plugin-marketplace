"""boilerplate_extractor.py — Scan a corpus of past proposals, cluster
repeated paragraphs, and propose canonical BoilerplateBlock records.

CLI:
    uv run python boilerplate_extractor.py --corpus <dir> --out <out.json> \\
        [--min-occurrences 2]

Exit 0 on success; exit 1 on error.
Each output block validates against schemas/boilerplate_block.schema.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Idempotent sys.path insert so helpers are importable when run standalone
_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from _boilerplate_utils import (  # noqa: E402
    infer_tags,
    jaccard,
    now_iso,
    slugify,
    strip_frontmatter,
    token_signature,
    validate_block,
)

MIN_WORDS = 50
JACCARD_THRESHOLD = 0.70


def _split_paragraphs(text: str) -> list[str]:
    """Split text on double-newlines; return non-empty paragraphs."""
    return [p.strip() for p in text.split("\n\n") if p.strip()]


def _load_corpus(corpus_dir: Path) -> dict[str, list[str]]:
    """Walk corpus_dir for .md files; return {filepath: [paragraphs]}."""
    result: dict[str, list[str]] = {}
    for md in sorted(corpus_dir.glob("*.md")):
        raw = md.read_text(encoding="utf-8")
        body = strip_frontmatter(raw)
        paragraphs = _split_paragraphs(body)
        result[md.name] = paragraphs
    return result


def _cluster_paragraphs(
    corpus: dict[str, list[str]],
    min_occurrences: int,
) -> list[list[str]]:
    """Cluster paragraphs that appear in >= min_occurrences files with
    >= JACCARD_THRESHOLD similarity on token signatures.

    Returns list of clusters; each cluster is a list of raw paragraph strings.
    """
    # Build (file, para, sig) triples for paragraphs >= MIN_WORDS
    triples: list[tuple[str, str, frozenset[str]]] = []
    for fname, paras in corpus.items():
        for para in paras:
            if len(para.split()) >= MIN_WORDS:
                sig = token_signature(para)
                triples.append((fname, para, sig))

    # Union-find cluster by Jaccard similarity, enforcing distinct files
    clusters: list[list[tuple[str, str]]] = []  # each item: (file, para)

    for fname, para, sig in triples:
        placed = False
        for cluster in clusters:
            # Check similarity against first member's signature
            first_sig = token_signature(cluster[0][1])
            if jaccard(sig, first_sig) >= JACCARD_THRESHOLD:
                # Only add if this file not already represented
                existing_files = {c[0] for c in cluster}
                if fname not in existing_files:
                    cluster.append((fname, para))
                placed = True
                break
        if not placed:
            clusters.append([(fname, para)])

    # Keep only clusters with enough distinct-file occurrences
    return [
        [para for _, para in cl]
        for cl in clusters
        if len(cl) >= min_occurrences
    ]


def _make_block(cluster: list[str]) -> dict:
    """Build a BoilerplateBlock dict from a cluster of similar paragraphs.

    Picks the longest paragraph as the canonical text.
    """
    canonical = max(cluster, key=len)
    tags = infer_tags(canonical)
    block_id = slugify(canonical)
    ts = now_iso()
    return {
        "id": block_id,
        "title": " ".join(w.capitalize() for w in block_id.split("-")),
        "canonical_text": canonical,
        "tags": tags,
        "version": "0.1.0",
        "created_at": ts,
        "updated_at": ts,
        "last_used_at": None,
        "usage_count": 0,
        "contradicts_ids": [],
        "adapted_variants": [],
        "provenance": {
            "source_proposal_ref": None,
            "extracted_at": ts,
            "manual_curation": False,
        },
    }


def extract(
    corpus_dir: Path,
    min_occurrences: int = 2,
) -> list[dict]:
    """Run extraction pipeline; return list of BoilerplateBlock dicts."""
    corpus = _load_corpus(corpus_dir)
    clusters = _cluster_paragraphs(corpus, min_occurrences)
    blocks: list[dict] = []
    seen_ids: set[str] = set()
    for cluster in clusters:
        block = _make_block(cluster)
        # Ensure unique IDs
        base_id = block["id"]
        if base_id in seen_ids:
            block["id"] = f"{base_id}-{len(seen_ids)}"
        seen_ids.add(block["id"])
        errors = validate_block(block)
        if errors:
            # Log but still include so callers see partial results
            print(f"WARNING: block {block['id']!r} has schema errors: {errors}",
                  file=sys.stderr)
        blocks.append(block)
    return blocks


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Scan a corpus of proposal .md files and propose canonical boilerplate blocks."
    )
    parser.add_argument("--corpus", required=True, type=Path,
                        help="Directory of .md proposal files.")
    parser.add_argument("--out", required=True, type=Path,
                        help="Output JSON file path.")
    parser.add_argument("--min-occurrences", type=int, default=2,
                        help="Minimum number of distinct files a paragraph must appear in.")
    args = parser.parse_args()

    if not args.corpus.is_dir():
        print(f"ERROR: --corpus {args.corpus} is not a directory.", file=sys.stderr)
        return 1

    blocks = extract(args.corpus, args.min_occurrences)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(blocks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(blocks)} blocks to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
