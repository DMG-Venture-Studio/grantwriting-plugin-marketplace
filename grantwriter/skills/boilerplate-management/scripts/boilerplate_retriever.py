"""boilerplate_retriever.py — Retrieve the best-matching boilerplate block
from a library directory, adapting it to a word limit if needed.

CLI:
    uv run python boilerplate_retriever.py \\
        --library <dir> --tag <tag> \\
        [--max-words N] [--funder-ref <id>] [--out <text-file>]

Prints the adapted text to stdout (and optionally writes --out).
Updates usage_count and last_used_at on the source YAML file.
Exit 0 on success; exit 1 if no matching block found.
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from _boilerplate_utils import (  # noqa: E402
    count_words,
    load_block_yaml,
    now_iso,
    walk_library,
)

import yaml  # noqa: E402


def _compress_text(text: str, max_words: int) -> str:
    """Heuristic compression: keep first sentence, last sentence, and enough
    middle sentences to stay within max_words. Appends [ADAPTED] marker.
    """
    # Reserve 1 word in budget for the [ADAPTED] marker
    budget_total = max_words - 1

    # Split into sentences (naively on ". ")
    sentences = [s.strip() for s in text.replace("\n", " ").split(". ") if s.strip()]
    if not sentences:
        result = " ".join(text.split()[:budget_total])
        return result + " [ADAPTED]"

    if len(sentences) == 1:
        words = sentences[0].split()
        result = " ".join(words[:budget_total])
        return result + " [ADAPTED]"

    first = sentences[0]
    last = sentences[-1]
    # Ensure first sentence ends with period
    if not first.endswith("."):
        first += "."

    budget = budget_total - count_words(first) - count_words(last)
    middle_parts: list[str] = []
    for sent in sentences[1:-1]:
        w = count_words(sent)
        if budget - w >= 0:
            middle_parts.append(sent if sent.endswith(".") else sent + ".")
            budget -= w
        if budget <= 0:
            break

    parts = [first] + middle_parts + [last]
    result = " ".join(parts)
    assert len(result.split()) + 1 <= max_words, (
        f"compress_text exceeded budget: {len(result.split()) + 1} > {max_words}"
    )
    return result + " [ADAPTED]"


def retrieve(
    library_dir: Path,
    tag: str,
    max_words: int | None = None,
    funder_ref: str | None = None,
    record_use: bool = True,
) -> tuple[str, Path | None]:
    """Find best-matching block; return (adapted_text, source_yaml_path).

    Updates usage_count and last_used_at on the source YAML by default.
    Pass record_use=False for read-only callers that must not mutate the library.

    Returns ("", None) if no block matches.
    """
    candidates: list[tuple[int, str, Path, dict]] = []  # (usage_count, updated_at, path, block)
    tag_lower = tag.lower()

    for yaml_path in walk_library(library_dir):
        block = load_block_yaml(yaml_path)
        tags = [t.lower() for t in block.get("tags", [])]
        if tag_lower not in tags:
            continue
        uc = block.get("usage_count", 0)
        ua = block.get("updated_at", "")
        candidates.append((uc, ua, yaml_path, block))

    if not candidates:
        return "", None

    # Sort: highest usage_count first; tie-break: most recent updated_at descending
    candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    _uc, _ua, best_path, best_block = candidates[0]

    # Determine text to return
    canonical = best_block.get("canonical_text", "")
    text = canonical

    if max_words is not None and count_words(text) > max_words:
        # Check adapted_variants first
        found_variant = False
        for variant in best_block.get("adapted_variants", []):
            v_text = variant.get("text", "")
            v_funder = variant.get("funder_ref")
            wc = count_words(v_text)
            if wc <= max_words:
                # Prefer funder-specific variant if funder_ref matches
                if funder_ref and v_funder == funder_ref:
                    text = v_text
                    found_variant = True
                    break
                elif not found_variant:
                    text = v_text
                    found_variant = True
        if not found_variant:
            text = _compress_text(canonical, max_words)

    if record_use:
        _update_yaml(best_path, load_block_yaml(best_path))

    return text, best_path


def _update_yaml(path: Path, block: dict) -> None:
    """Write back updated usage_count and last_used_at to the YAML file."""
    block["usage_count"] = block.get("usage_count", 0) + 1
    block["last_used_at"] = now_iso()
    # Preserve comments by re-reading and patching specific keys
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines(keepends=True)
    new_lines: list[str] = []
    for line in lines:
        if line.startswith("usage_count:"):
            new_lines.append(f"usage_count: {block['usage_count']}\n")
        elif line.startswith("last_used_at:"):
            new_lines.append(f'last_used_at: "{block["last_used_at"]}"\n')
        else:
            new_lines.append(line)
    path.write_text("".join(new_lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Retrieve and adapt a boilerplate block from a library."
    )
    parser.add_argument("--library", required=True, type=Path,
                        help="Directory of .yaml boilerplate block files.")
    parser.add_argument("--tag", required=True,
                        help="Tag to filter on (e.g. capacity, mission).")
    parser.add_argument("--max-words", type=int, default=None,
                        help="Maximum word count for the returned text.")
    parser.add_argument("--funder-ref", default=None,
                        help="Prefer a variant adapted for this funder ID.")
    parser.add_argument("--out", type=Path, default=None,
                        help="Write adapted text to this file.")
    args = parser.parse_args()

    if not args.library.is_dir():
        print(f"ERROR: --library {args.library} is not a directory.", file=sys.stderr)
        return 1

    text, source_path = retrieve(args.library, args.tag, args.max_words, args.funder_ref)
    if not text:
        print(f"ERROR: no block found with tag {args.tag!r}", file=sys.stderr)
        return 1

    print(text)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")

    return 0


if __name__ == "__main__":
    sys.exit(main())
