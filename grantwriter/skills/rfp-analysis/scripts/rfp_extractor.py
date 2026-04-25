"""rfp_extractor.py — Heuristic PDF-to-RequirementsMap extractor.

CLI:
    python rfp_extractor.py <pdf-path> <output-json-path>

Reads a grant RFP or federal NOFO PDF and emits a RequirementsMap JSON
document conforming to schemas/requirements_map.schema.json.

Implementation notes (v0.1):
    This module uses deterministic regular-expression heuristics.
    v0.2+ will delegate chunk-level extraction to Claude for richer results.
    The schema is the contract; the extraction strategy is an implementation detail.

PDF reading:
    Delegate PDF text extraction to the upstream `pdf` skill
    (https://github.com/anthropics/skills/tree/main/skills/pdf).
    In v0.1, this module wraps pypdf directly, which is what the upstream
    pdf skill uses internally.

Exit codes: 0 on success, 1 on error.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from _rfp_utils import (  # noqa: E402
    build_extraction_meta,
    extract_attachments,
    extract_compliance_flags,
    extract_deadline,
    extract_eligibility,
    extract_evaluation_criteria,
    extract_funder_and_type,
    extract_sections,
    extract_timeline,
    extract_title,
)

EXTRACTOR_VERSION = "0.1.0"


# ---------------------------------------------------------------------------
# PDF reader
# ---------------------------------------------------------------------------

def _read_pages(path: Path) -> list[str]:
    """Return list of text strings, one per page. Delegates to pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError:
        print("ERROR: pypdf not installed. Run: uv sync", file=sys.stderr)
        sys.exit(1)
    reader = PdfReader(str(path))
    return [page.extract_text() or "" for page in reader.pages]


# ---------------------------------------------------------------------------
# Risk-flag aggregation
# ---------------------------------------------------------------------------

def _build_risk_flags(
    sections: list,
    criteria: list,
    deadline: str | None,
    eligibility_found: bool,
    ambiguous_deadline: bool,
) -> list[str]:
    flags: list[str] = []
    if not eligibility_found:
        flags.append("eligibility section not found — manual review needed")
    if not sections or (len(sections) == 1 and "not parsed" in sections[0]["name"]):
        flags.append("sections extraction returned 0 items — manual review needed")
    if not criteria:
        flags.append("evaluation_criteria extraction returned 0 items — manual review needed")
    if deadline is None:
        flags.append("deadline not parsed — manual review needed")
    if ambiguous_deadline:
        flags.append(
            "deadline may be LOI deadline rather than full proposal deadline — manual review needed"
        )
    return flags


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def extract(pdf_path: Path, output_path: Path) -> dict:
    """Extract RequirementsMap from pdf_path; write JSON to output_path."""
    pages = _read_pages(pdf_path)
    full_text = "\n".join(pages)

    title = extract_title(pages)
    funder, funder_type = extract_funder_and_type(full_text)
    deadline, ambiguous_deadline = extract_deadline(full_text)
    eligibility, eligibility_found = extract_eligibility(pages)
    sections = extract_sections(pages)
    eval_criteria = extract_evaluation_criteria(pages)
    compliance_flags = extract_compliance_flags(full_text)
    attachments = extract_attachments(full_text)
    timeline = extract_timeline(pages)
    risk_flags = _build_risk_flags(
        sections, eval_criteria, deadline, eligibility_found, ambiguous_deadline
    )

    doc: dict = {
        "rfp_title": title,
        "funder": funder,
        "funder_type": funder_type,
        "deadline": deadline or "1900-01-01",
        "eligibility": eligibility,
        "sections": sections,
        "evaluation_criteria": eval_criteria,
        "compliance_flags": compliance_flags,
        "attachments": attachments,
        "timeline": timeline,
        "risk_flags": risk_flags,
        "extraction_meta": build_extraction_meta(pdf_path, EXTRACTOR_VERSION),
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)

    return doc


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <pdf-path> <output-json-path>", file=sys.stderr)
        return 1
    pdf_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    if not pdf_path.exists():
        print(f"ERROR: PDF not found: {pdf_path}", file=sys.stderr)
        return 1
    extract(pdf_path, output_path)
    print(f"OK: {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
