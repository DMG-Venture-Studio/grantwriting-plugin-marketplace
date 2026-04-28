"""_compliance_utils.py — Shared helpers for compliance-reporting scripts.

Imported by section_508_lint.py (and any future compliance scripts) to keep
each script under its line-limit budget.
"""
from __future__ import annotations

import re

try:
    from docx.oxml.ns import qn
except ImportError:
    # Callers should catch ImportError on docx; re-raise here
    raise


# ---------------------------------------------------------------------------
# Readability helpers
# ---------------------------------------------------------------------------

def count_syllables(word: str) -> int:
    """Approximate syllable count for an English word."""
    word = word.lower().strip("'")
    if not word:
        return 0
    count = len(re.findall(r'[aeiouy]+', word))
    if word.endswith('e') and len(word) > 2:
        count -= 1
    return max(1, count)


def flesch_kincaid_grade(text: str) -> float:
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
    n_syllables = sum(count_syllables(w) for w in words_raw)

    if n_words == 0:
        return 0.0

    grade = (0.39 * (n_words / n_sentences)) + (11.8 * (n_syllables / n_words)) - 15.59
    return round(grade, 2)


# ---------------------------------------------------------------------------
# Body-text extraction
# ---------------------------------------------------------------------------

def extract_body_text(doc) -> str:
    """Return all paragraph text joined with spaces for readability analysis."""
    parts = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            parts.append(text)
    return " ".join(parts)


# ---------------------------------------------------------------------------
# Table header helpers
# ---------------------------------------------------------------------------

def cell_is_bold(cell) -> bool:
    """Return True if the first non-empty paragraph in a cell has any bold run."""
    for para in cell.paragraphs:
        if para.text.strip():
            for run in para.runs:
                if run.bold:
                    return True
            if para.style and para.style.name.startswith("Heading"):
                return True
    return False


def table_has_header_row(table) -> bool:
    """Heuristic: the table has a header row if the first row's cells are bold
    or use a Heading style, OR if the tblHeader XML property is set on the first row.
    """
    if not table.rows:
        return False

    first_row = table.rows[0]

    trPr = first_row._tr.find(qn('w:trPr'))
    if trPr is not None:
        tblHeader = trPr.find(qn('w:tblHeader'))
        if tblHeader is not None:
            return True

    for cell in first_row.cells:
        if cell_is_bold(cell):
            return True

    return False
