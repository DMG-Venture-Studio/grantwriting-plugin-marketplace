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
# Dependency imports
# ---------------------------------------------------------------------------
try:
    from docx import Document
    from docx.oxml.ns import qn
except ImportError:
    print("ERROR: python-docx is required. Install with: pip install python-docx",
          file=sys.stderr)
    sys.exit(2)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _extract_body_text(doc) -> str:
    """Return all paragraph text joined with spaces for readability analysis."""
    parts = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            parts.append(text)
    return " ".join(parts)


def _flesch_kincaid_grade(text: str) -> float:
    """Compute Flesch-Kincaid grade level using the standard formula.

    FK Grade = 0.39 * (words/sentences) + 11.8 * (syllables/words) - 15.59
    Returns 0.0 if text is too short to analyse meaningfully.
    """
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    words_raw = re.findall(r"[a-zA-Z']+", text)
    if not sentences or not words_raw:
        return 0.0

    n_sentences = len(sentences)
    n_words = len(words_raw)
    n_syllables = sum(_count_syllables(w) for w in words_raw)

    if n_words == 0:
        return 0.0

    grade = (0.39 * (n_words / n_sentences)) + (11.8 * (n_syllables / n_words)) - 15.59
    return round(grade, 2)


def _count_syllables(word: str) -> int:
    """Approximate syllable count for an English word."""
    word = word.lower().strip("'")
    if not word:
        return 0
    # Count vowel groups
    count = len(re.findall(r'[aeiouy]+', word))
    # Silent 'e' at end
    if word.endswith('e') and len(word) > 2:
        count -= 1
    # Every word has at least 1 syllable
    return max(1, count)


def _cell_is_bold(cell) -> bool:
    """Return True if the first non-empty paragraph in a cell has any bold run."""
    for para in cell.paragraphs:
        if para.text.strip():
            for run in para.runs:
                if run.bold:
                    return True
            # Also check style name
            if para.style and para.style.name.startswith("Heading"):
                return True
    return False


def _table_has_header_row(table) -> bool:
    """Heuristic: the table has a header row if the first row's cells are bold
    or use a Heading style, OR if the tblHeader XML property is set on the first row.
    """
    if not table.rows:
        return False

    first_row = table.rows[0]

    # Check XML tblHeader property (docx repeat-header-row flag)
    trPr = first_row._tr.find(qn('w:trPr'))
    if trPr is not None:
        tblHeader = trPr.find(qn('w:tblHeader'))
        if tblHeader is not None:
            return True

    # Heuristic: at least one cell in first row has bold text or Heading style
    for cell in first_row.cells:
        if _cell_is_bold(cell):
            return True

    return False


def _get_image_alt_text(inline_shape) -> str:
    """Extract alt text from an inline shape's XML drawing element.

    python-docx exposes InlineShape objects; alt text lives in
    wp:docPr/@title or wp:docPr/@descr attributes.
    """
    # Access the underlying XML element of the inline shape
    element = inline_shape._inline
    # Look for wp:docPr element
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
    for section in doc.sections:
        pass  # sections don't hold inline shapes directly

    # Gather inline shapes from the document body
    inline_shapes = doc.inline_shapes
    for i, shape in enumerate(inline_shapes):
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
        if not _table_has_header_row(table):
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
    body_text = _extract_body_text(doc)
    if body_text:
        fk = _flesch_kincaid_grade(body_text)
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
