"""boilerplate_diff.py — Compare two versions of a boilerplate block and
render a Markdown diff annotated as substantive or cosmetic.

CLI:
    uv run python boilerplate_diff.py --old <yaml-or-md> --new <yaml-or-md> \\
        [--out <diff.md>]

Substantive: >= 10% character change relative to the old canonical_text length.
Cosmetic: < 10% character change.
Exit 0 always (diff is informational).
"""
from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from _boilerplate_utils import load_block_yaml, strip_frontmatter  # noqa: E402

SUBSTANTIVE_THRESHOLD = 0.10  # 10% character change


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
    """Fraction of characters changed relative to old text length."""
    if not old:
        return 1.0 if new else 0.0
    matcher = difflib.SequenceMatcher(None, old, new)
    matching = sum(block.size for block in matcher.get_matching_blocks())
    return 1.0 - (matching / max(len(old), 1))


def diff_blocks(old_path: Path, new_path: Path) -> str:
    """Return a Markdown-formatted diff report."""
    old_id, old_text = _load_text(old_path)
    new_id, new_text = _load_text(new_path)

    ratio = _char_change_ratio(old_text, new_text)
    verdict = "SUBSTANTIVE" if ratio >= SUBSTANTIVE_THRESHOLD else "COSMETIC"
    pct = f"{ratio * 100:.1f}%"

    unified = list(difflib.unified_diff(
        old_text.splitlines(keepends=True),
        new_text.splitlines(keepends=True),
        fromfile=f"{old_id} (old)",
        tofile=f"{new_id} (new)",
    ))

    lines: list[str] = [
        f"# Boilerplate Diff: `{old_id}`",
        "",
        f"**Change assessment**: {verdict} ({pct} character change)",
        "",
        "## Unified Diff",
        "",
        "```diff",
    ]
    if unified:
        lines.extend(line.rstrip("\n") for line in unified)
    else:
        lines.append("(no differences)")
    lines += ["```", ""]

    if verdict == "SUBSTANTIVE":
        lines += [
            "## Action Required",
            "",
            "This diff represents a substantive change of meaning. Review before promoting to canonical.",
            "- Bump the MAJOR version if the meaning changed significantly.",
            "- Bump the MINOR version if tone or length was adapted.",
            "",
        ]
    else:
        lines += [
            "## Action",
            "",
            "This is a cosmetic change (typo fix, punctuation, whitespace). Bump the PATCH version.",
            "",
        ]

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compare two versions of a boilerplate block."
    )
    parser.add_argument("--old", required=True, type=Path,
                        help="Old version: .yaml or .md file.")
    parser.add_argument("--new", required=True, type=Path,
                        help="New version: .yaml or .md file.")
    parser.add_argument("--out", type=Path, default=None,
                        help="Write diff report to this Markdown file.")
    args = parser.parse_args()

    for p in (args.old, args.new):
        if not p.exists():
            print(f"ERROR: file not found: {p}", file=sys.stderr)
            return 1

    report = diff_blocks(args.old, args.new)
    print(report)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(report, encoding="utf-8")

    return 0


if __name__ == "__main__":
    sys.exit(main())
