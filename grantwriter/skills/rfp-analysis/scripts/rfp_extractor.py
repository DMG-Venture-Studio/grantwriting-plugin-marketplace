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

import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[4]
EXTRACTOR_VERSION = "0.1.0"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_pages(path: Path) -> list[str]:
    """Return list of text strings, one per page. Delegates to pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError:
        print("ERROR: pypdf not installed. Run: uv sync", file=sys.stderr)
        sys.exit(1)
    reader = PdfReader(str(path))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return pages


def _pagenum(idx: int) -> str:
    return f"p. {idx + 1}"


# ---------------------------------------------------------------------------
# Field extractors
# ---------------------------------------------------------------------------

def _extract_title(pages: list[str]) -> str:
    for line in pages[0].splitlines():
        line = line.strip()
        if line:
            return line
    return "Unknown RFP Title"


def _detect_funder_type(full_text: str) -> tuple[str, str]:
    """Return (funder_name, funder_type)."""
    federal_agencies = {
        "HRSA": "HRSA",
        "HHS": "HHS",
        "SAMHSA": "SAMHSA",
        "NIH": "NIH",
        "NSF": "NSF",
        "NEH": "NEH",
        r"U\.S\. Department of Energy": "DOE",
        "DOE": "DOE",
        "HUD": "HUD",
        r"Centers for Medicare": "CMS",
        "CDC": "CDC",
    }
    for pattern, name in federal_agencies.items():
        if re.search(pattern, full_text):
            return name, "federal"
    if re.search(r"\bFoundation\b", full_text):
        m = re.search(r"([A-Z][A-Za-z]+ Foundation)", full_text)
        if m:
            return m.group(1), "foundation"
        return "Unknown Foundation", "foundation"
    if re.search(r"State of [A-Z][a-z]", full_text):
        return "State Agency", "state"
    return "Unknown Funder", "intermediary"


def _extract_deadline(full_text: str) -> str | None:
    """Return ISO 8601 date string or None."""
    pattern = re.compile(
        r"(?i)(?:deadline|due date|applications? due|closes?|submission deadline)"
        r"\s*[:]?\s*"
        r"([A-Za-z]+ \d{1,2},\s*\d{4})"
    )
    m = pattern.search(full_text)
    if not m:
        # fallback: bare date in context of application
        m = re.search(
            r"([A-Za-z]+ \d{1,2},\s*\d{4})",
            full_text,
        )
    if m:
        try:
            from dateutil import parser as dateutil_parser
            dt = dateutil_parser.parse(m.group(1))
            return dt.date().isoformat()
        except Exception:
            pass
    return None


def _extract_eligibility(pages: list[str]) -> dict:
    """Find the eligibility section and return an eligibility object."""
    heading_re = re.compile(
        r"(?im)^\s*(?:section\s+)?[I1]\.?\s*Eligib"
    )
    criteria: list[str] = []
    page_ref = "p. 1"
    found = False
    verdict = "Eligibility criteria extracted; manual review required to confirm applicant qualifies."

    for idx, page_text in enumerate(pages):
        if heading_re.search(page_text):
            page_ref = _pagenum(idx)
            found = True
            lines = page_text.splitlines()
            capture = False
            for line in lines:
                line = line.strip()
                if heading_re.match(line) or heading_re.search(line):
                    capture = True
                    continue
                if capture:
                    # Stop at next major heading
                    if re.match(r"^(?:Section|[IVX]+\.|[0-9]+\.)\s+[A-Z]", line) and len(line) > 5:
                        if criteria:
                            break
                    if line.startswith("•") or line.startswith("-"):
                        criteria.append(line.lstrip("•- "))
                    elif len(line) > 20:
                        criteria.append(line)
            break

    if not found:
        verdict = "Eligibility section not detected — manual review required."

    return {
        "eligible": True,
        "criteria": criteria[:10] if criteria else ["See eligibility section for details"],
        "verdict_rationale": verdict,
        "page_ref": page_ref,
    }


def _extract_sections(pages: list[str]) -> list[dict]:
    """Scan pages for major section headings with word/page limits."""
    heading_re = re.compile(
        r"(?im)^\s*(?:Section\s+)?"
        r"(?P<num>II|III|IV|V|VI|VII|2|3|4|5|6|7)[\.\-]?\s+"
        r"(?P<name>[A-Z][^\n]{3,60})"
    )
    word_re = re.compile(r"(\d[\d,]*)\s*(?:word)", re.IGNORECASE)
    page_lim_re = re.compile(r"(\d+)\s*(?:page)", re.IGNORECASE)
    required_re = re.compile(r"\b(required|must include|mandatory)\b", re.IGNORECASE)

    seen_names: set[str] = set()
    result: list[dict] = []

    for page_idx, page_text in enumerate(pages):
        for m in heading_re.finditer(page_text):
            raw_name = m.group("name").strip().rstrip(".")
            if raw_name.lower() in seen_names:
                continue
            seen_names.add(raw_name.lower())

            # Grab surrounding context (a few lines) for limit extraction
            start = max(0, m.start() - 20)
            end = min(len(page_text), m.end() + 400)
            context = page_text[start:end]

            wm = word_re.search(context)
            pm = page_lim_re.search(context)
            word_limit = int(wm.group(1).replace(",", "")) if wm else None
            page_limit = int(pm.group(1)) if pm else None
            is_required = bool(required_re.search(context))

            result.append({
                "name": raw_name,
                "word_limit": word_limit,
                "page_limit": page_limit,
                "required": is_required,
                "page_ref": _pagenum(page_idx),
            })

    if not result:
        result.append({
            "name": "Narrative (structure not parsed)",
            "word_limit": None,
            "page_limit": None,
            "required": True,
            "page_ref": "p. 1",
        })
    return result


def _extract_evaluation_criteria(pages: list[str]) -> list[dict]:
    """Find the evaluation/review criteria section and extract each criterion."""
    section_re = re.compile(
        r"(?i)(evaluation criteria|review criteria|merit review|scoring rubric)"
    )
    criterion_re = re.compile(
        r"(?m)^(.{5,60}?)\s*[\(\[]?\s*(\d{1,3})\s*points?\s*[\)\]]?",
        re.IGNORECASE,
    )
    scale_re = re.compile(
        r"(?m)^(.{5,60}?)\s*[—\-–]\s*(1[-–]5\s*scale[^.\n]*)",
        re.IGNORECASE,
    )

    result: list[dict] = []
    section_page: int | None = None

    for page_idx, page_text in enumerate(pages):
        if section_re.search(page_text):
            section_page = page_idx
            break

    if section_page is None:
        return []

    # Search the found page + next page for criteria
    search_text = "\n".join(pages[section_page: section_page + 2])
    page_ref = _pagenum(section_page)

    seen: set[str] = set()

    for m in criterion_re.finditer(search_text):
        name = m.group(1).strip().strip("•-– ")
        if len(name) < 4 or name.lower() in seen:
            continue
        seen.add(name.lower())
        weight = int(m.group(2))
        result.append({"name": name, "weight": weight, "page_ref": page_ref})

    if not result:
        for m in scale_re.finditer(search_text):
            name = m.group(1).strip().strip("•-– ")
            if len(name) < 4 or name.lower() in seen:
                continue
            seen.add(name.lower())
            result.append({"name": name, "weight": "1-5 scale", "page_ref": page_ref})

    return result


def _extract_compliance_flags(full_text: str) -> dict:
    lower = full_text.lower()
    return {
        "sam_gov_required": bool(re.search(r"sam\.gov|system for award management", lower)),
        "uei_required": bool(re.search(r"\buei\b|unique entity identifier", lower)),
        "plain_writing_act": bool(re.search(r"plain writing act|5 u\.s\.c\.?\s*301", lower)),
        "section_508": bool(re.search(r"section 508|rehabilitation act", lower)),
        "cfr_200": bool(re.search(r"2 cfr\s*(?:part\s*)?200|uniform (?:administrative|guidance)", lower)),
        "single_audit": bool(re.search(r"single audit act|single audit", lower)),
        "lobbying_restrictions": bool(re.search(r"lobbying|byrd amendment|31 u\.s\.c\.?\s*1352", lower)),
    }


def _extract_attachments(full_text: str) -> list[str]:
    results: list[str] = []
    seen: set[str] = set()
    # Match "Attachment A:", "Attachment 1:", "Appendix A:", etc.
    pattern = re.compile(
        r"(?:Attachment|Appendix|Exhibit)\s+([A-Z0-9]+)\s*[:—\-]\s*([^\n]{5,80})",
        re.IGNORECASE,
    )
    for m in pattern.finditer(full_text):
        label = f"Attachment {m.group(1)}: {m.group(2).strip()}"
        if label.lower() not in seen:
            seen.add(label.lower())
            results.append(label)
    return results


def _extract_timeline(pages: list[str]) -> list[dict]:
    """Extract lines that pair a date with an event keyword."""
    date_re = re.compile(
        r"([A-Za-z]+ \d{1,2},?\s+\d{4}|\d{4}-\d{2}-\d{2})"
    )
    event_kw_re = re.compile(
        r"(?i)(deadline|due|open|close|award|notification|period|webinar|"
        r"submission|release|start|end|review|decision|letter)",
    )

    results: list[dict] = []
    seen_dates: set[str] = set()

    for page_text in pages:
        for line in page_text.splitlines():
            line = line.strip()
            dm = date_re.search(line)
            if not dm:
                continue
            if not event_kw_re.search(line):
                continue
            raw_date = dm.group(1)
            try:
                from dateutil import parser as dp
                iso = dp.parse(raw_date).date().isoformat()
            except Exception:
                iso = raw_date
            if iso in seen_dates:
                continue
            seen_dates.add(iso)
            event_text = line[:dm.start()].strip().rstrip(":—-").strip()
            if not event_text:
                event_text = line[dm.end():].strip()[:80]
            if not event_text:
                event_text = line[:80]
            results.append({"event": event_text or line[:80], "date": iso})

    # Sort reverse-chronologically
    results.sort(key=lambda x: x["date"], reverse=True)
    return results


def _build_risk_flags(sections: list, criteria: list, deadline: str | None) -> list[str]:
    flags: list[str] = []
    if not sections or (len(sections) == 1 and "not parsed" in sections[0]["name"]):
        flags.append("sections extraction returned 0 items — manual review needed")
    if not criteria:
        flags.append("evaluation_criteria extraction returned 0 items — manual review needed")
    if deadline is None:
        flags.append("deadline not parsed — manual review needed")
    return flags


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def extract(pdf_path: Path, output_path: Path) -> dict:
    """Extract RequirementsMap from pdf_path; write JSON to output_path."""
    pages = _read_pages(pdf_path)
    full_text = "\n".join(pages)

    title = _extract_title(pages)
    funder, funder_type = _detect_funder_type(full_text)
    deadline = _extract_deadline(full_text)
    eligibility = _extract_eligibility(pages)
    sections = _extract_sections(pages)
    eval_criteria = _extract_evaluation_criteria(pages)
    compliance_flags = _extract_compliance_flags(full_text)
    attachments = _extract_attachments(full_text)
    timeline = _extract_timeline(pages)
    risk_flags = _build_risk_flags(sections, eval_criteria, deadline)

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
        "extraction_meta": {
            "extracted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "extractor_version": EXTRACTOR_VERSION,
            "source_pdf_sha256": _sha256(pdf_path),
        },
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)

    return doc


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
