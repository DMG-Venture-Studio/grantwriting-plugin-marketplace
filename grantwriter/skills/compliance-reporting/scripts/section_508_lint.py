"""section_508_lint.py — Section 508 accessibility lint for .docx documents.

CLI:
    uv run python skills/compliance-reporting/scripts/section_508_lint.py <docx-path>

Checks:
    1. All inline images must have non-empty alt text (title or description on
       the drawing element).
    2. All tables must have a header row (heuristic: first row contains at least
       one bold cell, OR the paragraph in the first cell uses a Heading style).
    3. Heading levels must not skip ranks (no Heading 3 directly under Heading 1
       without a Heading 2 in between; no Heading 4 without Heading 3; etc.).
    4. Plain Writing Act proxy: Flesch-Kincaid grade level on extracted body text
       must be <= 14. Flags if FK > 14.

Output per finding:
    FAIL: <description of finding>
    OK: passed

Exit 0 if no FAIL findings; exit 1 if any FAIL findings.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Ensure sibling scripts directory is importable regardless of working dir
# ---------------------------------------------------------------------------
_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

# ---------------------------------------------------------------------------
# Dependency imports
# ---------------------------------------------------------------------------
try:
    from docx import Document
    from docx.oxml.ns import qn
except ImportError:
    print("ERROR: python-docx is required. Install with: pip install python-docx",
          file=sys.stderr)
    sys.exit(2)

from _compliance_utils import (
    extract_body_text,
    flesch_kincaid_grade,
    table_has_header_row,
)


# ---------------------------------------------------------------------------
# Image alt-text extraction
# ---------------------------------------------------------------------------

def _get_image_alt_text(inline_shape) -> str:
    """Extract alt text from an inline shape's XML drawing element.

    python-docx exposes InlineShape objects; alt text lives in
    wp:docPr/@title or wp:docPr/@descr attributes.
    """
    element = inline_shape._inline
    doc_pr = element.find(qn('wp:docPr'))
    if doc_pr is None:
        return ""
    title = doc_pr.get("title") or ""
    descr = doc_pr.get("descr") or ""
    return (title + " " + descr).strip()


# ---------------------------------------------------------------------------
# Main lint function
# ---------------------------------------------------------------------------

def lint_document(docx_path: Path) -> list[str]:
    """Run all Section 508 checks on the document.

    Returns a list of finding strings. Empty list means no issues found.
    """
    findings: list[str] = []

    try:
        doc = Document(str(docx_path))
    except Exception as e:
        findings.append(f"Cannot open document: {e}")
        return findings

    # ------------------------------------------------------------------
    # Check 1: Inline images must have non-empty alt text
    # ------------------------------------------------------------------
    for i, shape in enumerate(doc.inline_shapes):
        alt = _get_image_alt_text(shape)
        if not alt:
            findings.append(
                f"Image {i + 1} (inline shape) is missing alt text. "
                "All images must have descriptive alt text for Section 508 compliance."
            )

    # ------------------------------------------------------------------
    # Check 2: Tables must have a header row
    # ------------------------------------------------------------------
    for t_idx, table in enumerate(doc.tables):
        if not table_has_header_row(table):
            findings.append(
                f"Table {t_idx + 1} does not have a header row. "
                "The first row must use bold text or a Heading style for Section 508 compliance."
            )

    # ------------------------------------------------------------------
    # Check 3: Heading levels must not skip ranks
    # ------------------------------------------------------------------
    heading_pattern = re.compile(r'^Heading (\d+)$')
    current_level = 0
    for para in doc.paragraphs:
        style_name = para.style.name if para.style else ""
        m = heading_pattern.match(style_name)
        if m:
            level = int(m.group(1))
            if level > current_level + 1 and current_level > 0:
                findings.append(
                    f"Heading level skipped: found Heading {level} directly after "
                    f"Heading {current_level} (no Heading {current_level + 1} in between). "
                    "Heading levels must form a logical outline for Section 508 compliance."
                )
            current_level = level

    # ------------------------------------------------------------------
    # Check 4: Plain Writing Act proxy — Flesch-Kincaid grade <= 14
    # ------------------------------------------------------------------
    body_text = extract_body_text(doc)
    if body_text:
        fk = flesch_kincaid_grade(body_text)
        if fk > 14.0:
            findings.append(
                f"Plain Writing Act proxy: Flesch-Kincaid grade level is {fk:.1f} "
                "(threshold: 14.0). Simplify sentence structure and vocabulary."
            )

    return findings


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv

    if not args:
        print(f"Usage: {Path(sys.argv[0]).name} <docx-path>", file=sys.stderr)
        return 2

    docx_path = Path(args[0])
    if not docx_path.exists():
        print(f"ERROR: file not found: {docx_path}", file=sys.stderr)
        return 2

    findings = lint_document(docx_path)

    if findings:
        for f in findings:
            print(f"FAIL: {f}")
        return 1
    else:
        print("OK: passed")
        return 0


if __name__ == "__main__":
    sys.exit(main())
