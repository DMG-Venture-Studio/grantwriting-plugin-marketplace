"""_rfp_utils.py — Shared helpers for rfp_extractor.py.

Contains:
- Regex constants
- Per-field extractors (title, funder, deadline, eligibility, sections,
  evaluation_criteria, compliance_flags, attachments, timeline)
- Page-ref helper
- Extraction-meta builder (sha256 + extracted_at)

Imported by rfp_extractor.py; not intended to be run directly.
"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path


# ---------------------------------------------------------------------------
# Criterion denylist (I1)
# ---------------------------------------------------------------------------

_CRITERION_DENYLIST = (
    "total score", "maximum", "minimum", "applications will",
    "scoring summary", "review process", "panel will",
)


def _is_likely_criterion_name(name: str) -> bool:
    """Filter out preamble/summary lines that match the points regex spuriously."""
    if len(name) < 4:
        return False
    name_lc = name.lower()
    if any(kw in name_lc for kw in _CRITERION_DENYLIST):
        return False
    return True


# ---------------------------------------------------------------------------
# Page-ref helper
# ---------------------------------------------------------------------------

def pagenum(idx: int) -> str:
    return f"p. {idx + 1}"


# ---------------------------------------------------------------------------
# Regex constants
# ---------------------------------------------------------------------------

# Federal-agency patterns mapped to canonical name
FEDERAL_AGENCY_PATTERNS: dict[str, str] = {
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

DEADLINE_RE = re.compile(
    r"(?i)(?:deadline|due date|applications? due|closes?|submission deadline)"
    r"\s*[:]?\s*"
    r"([A-Za-z]+ \d{1,2},\s*\d{4})"
)
DEADLINE_FALLBACK_RE = re.compile(r"([A-Za-z]+ \d{1,2},\s*\d{4})")

ELIGIBILITY_HEADING_RE = re.compile(r"(?im)^\s*(?:section\s+)?[I1]\.?\s*Eligib")
MAJOR_HEADING_RE = re.compile(r"^(?:Section|[IVX]+\.|[0-9]+\.)\s+[A-Z]")

SECTION_HEADING_RE = re.compile(
    r"(?im)^\s*(?:Section\s+)?"
    r"(?P<num>II|III|IV|V|VI|VII|2|3|4|5|6|7)[\.\-]?\s+"
    r"(?P<name>[A-Z][^\n]{3,60})"
)
WORD_LIMIT_RE = re.compile(r"(\d[\d,]*)\s*(?:word)", re.IGNORECASE)
PAGE_LIMIT_RE = re.compile(r"(\d+)\s*(?:page)", re.IGNORECASE)
REQUIRED_RE = re.compile(r"\b(required|must include|mandatory)\b", re.IGNORECASE)

EVAL_SECTION_RE = re.compile(
    r"(?i)(evaluation criteria|review criteria|merit review|scoring rubric)"
)
CRITERION_POINTS_RE = re.compile(
    r"(?m)^(.{5,60}?)\s*[\(\[]?\s*(\d{1,3})\s*points?\s*[\)\]]?",
    re.IGNORECASE,
)
CRITERION_SCALE_RE = re.compile(
    r"(?m)^(.{5,60}?)\s*[—\-–]\s*(1[-–]5\s*scale[^.\n]*)",
    re.IGNORECASE,
)

ATTACHMENT_RE = re.compile(
    r"(?:Attachment|Appendix|Exhibit)\s+([A-Z0-9]+)\s*[:—\-]\s*([^\n]{5,80})",
    re.IGNORECASE,
)

TIMELINE_DATE_RE = re.compile(
    r"([A-Za-z]+ \d{1,2},?\s+\d{4}|\d{4}-\d{2}-\d{2})"
)
TIMELINE_KW_RE = re.compile(
    r"(?i)(deadline|due|open|close|award|notification|period|webinar|"
    r"submission|release|start|end|review|decision|letter)",
)

COMPLIANCE_PATTERNS: dict[str, str] = {
    "sam_gov_required": r"sam\.gov|system for award management",
    "uei_required": r"\buei\b|unique entity identifier",
    "plain_writing_act": r"plain writing act|5 u\.s\.c\.?\s*301",
    "section_508": r"section 508|rehabilitation act",
    "cfr_200": r"2 cfr\s*(?:part\s*)?200|uniform (?:administrative|guidance)",
    "single_audit": r"single audit act|single audit",
    "lobbying_restrictions": r"lobbying|byrd amendment|31 u\.s\.c\.?\s*1352",
}


# ---------------------------------------------------------------------------
# Extraction-meta builder
# ---------------------------------------------------------------------------

def build_extraction_meta(pdf_path: Path, extractor_version: str) -> dict:
    h = hashlib.sha256()
    with pdf_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return {
        "extracted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "extractor_version": extractor_version,
        "source_pdf_sha256": h.hexdigest(),
    }


# ---------------------------------------------------------------------------
# Per-field extractors
# ---------------------------------------------------------------------------

def extract_title(pages: list[str]) -> str:
    for line in pages[0].splitlines():
        line = line.strip()
        if line:
            return line
    return "Unknown RFP Title"


def extract_funder_and_type(full_text: str) -> tuple[str, str]:
    """Return (funder_name, funder_type)."""
    for pattern, name in FEDERAL_AGENCY_PATTERNS.items():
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


# Patterns for LOI / full-proposal disambiguation (I4)
_LOI_RE = re.compile(r"(?i)letter of intent|(?<!\w)loi(?!\w)")
_FULL_PROPOSAL_RE = re.compile(r"(?i)full proposal|application deadline")


def extract_deadline(full_text: str) -> tuple[str | None, bool]:
    """Return (ISO 8601 date string or None, ambiguous_deadline).

    ambiguous_deadline is True when both LOI and full-proposal deadline
    language are found in the text, indicating the extracted date may be
    the LOI deadline rather than the full-proposal deadline.
    """
    m = DEADLINE_RE.search(full_text) or DEADLINE_FALLBACK_RE.search(full_text)
    date_str: str | None = None
    if m:
        try:
            from dateutil import parser as dateutil_parser
            dt = dateutil_parser.parse(m.group(1))
            date_str = dt.date().isoformat()
        except Exception:
            pass

    has_loi = bool(_LOI_RE.search(full_text))
    has_full_proposal = bool(_FULL_PROPOSAL_RE.search(full_text))
    ambiguous = has_loi and has_full_proposal

    return date_str, ambiguous


def extract_eligibility(pages: list[str]) -> tuple[dict, bool]:
    """Find the eligibility section and return (eligibility_dict, found).

    If the eligibility heading is NOT found:
    - eligible is set to False (provisional — UNCONFIRMED)
    - criteria is set to []
    - verdict_rationale explains the provisional default
    - page_ref is set to ""
    - found is False

    The caller is responsible for emitting the canonical risk flag when
    found is False.
    """
    criteria: list[str] = []
    page_ref = "p. 1"
    heading_found = False
    verdict = "Eligibility criteria extracted; manual review required to confirm applicant qualifies."

    for idx, page_text in enumerate(pages):
        if ELIGIBILITY_HEADING_RE.search(page_text):
            page_ref = pagenum(idx)
            heading_found = True
            lines = page_text.splitlines()
            capture = False
            for line in lines:
                line = line.strip()
                if ELIGIBILITY_HEADING_RE.match(line) or ELIGIBILITY_HEADING_RE.search(line):
                    capture = True
                    continue
                if capture:
                    if MAJOR_HEADING_RE.match(line) and len(line) > 5:
                        if criteria:
                            break
                    if line.startswith("•") or line.startswith("-"):
                        criteria.append(line.lstrip("•- "))
                    elif len(line) > 20:
                        criteria.append(line)
            break

    if not heading_found:
        return (
            {
                "eligible": False,
                "criteria": [],
                "verdict_rationale": (
                    "Eligibility section heading not detected in source PDF; "
                    "defaulting to provisional ineligible. Manual review required."
                ),
                "page_ref": "",
            },
            False,
        )

    return (
        {
            "eligible": True,
            "criteria": criteria[:10] if criteria else ["See eligibility section for details"],
            "verdict_rationale": verdict,
            "page_ref": page_ref,
        },
        True,
    )


def extract_sections(pages: list[str]) -> list[dict]:
    """Scan pages for major section headings with word/page limits."""
    seen_names: set[str] = set()
    result: list[dict] = []

    for page_idx, page_text in enumerate(pages):
        for m in SECTION_HEADING_RE.finditer(page_text):
            raw_name = m.group("name").strip().rstrip(".")
            if raw_name.lower() in seen_names:
                continue
            seen_names.add(raw_name.lower())

            start = max(0, m.start() - 20)
            end = min(len(page_text), m.end() + 400)
            context = page_text[start:end]

            wm = WORD_LIMIT_RE.search(context)
            pm = PAGE_LIMIT_RE.search(context)
            word_limit = int(wm.group(1).replace(",", "")) if wm else None
            page_limit = int(pm.group(1)) if pm else None
            is_required = bool(REQUIRED_RE.search(context))

            result.append({
                "name": raw_name,
                "word_limit": word_limit,
                "page_limit": page_limit,
                "required": is_required,
                "page_ref": pagenum(page_idx),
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


def extract_evaluation_criteria(pages: list[str]) -> list[dict]:
    """Find the evaluation/review criteria section and extract each criterion."""
    result: list[dict] = []
    section_page: int | None = None

    for page_idx, page_text in enumerate(pages):
        if EVAL_SECTION_RE.search(page_text):
            section_page = page_idx
            break

    if section_page is None:
        return []

    search_text = "\n".join(pages[section_page: section_page + 2])
    page_ref = pagenum(section_page)
    seen: set[str] = set()

    for m in CRITERION_POINTS_RE.finditer(search_text):
        name = m.group(1).strip().strip("•-– ")
        if not _is_likely_criterion_name(name) or name.lower() in seen:
            continue
        seen.add(name.lower())
        result.append({"name": name, "weight": int(m.group(2)), "page_ref": page_ref})

    if not result:
        for m in CRITERION_SCALE_RE.finditer(search_text):
            name = m.group(1).strip().strip("•-– ")
            if len(name) < 4 or name.lower() in seen:
                continue
            seen.add(name.lower())
            result.append({"name": name, "weight": "1-5 scale", "page_ref": page_ref})

    return result


def extract_compliance_flags(full_text: str) -> dict:
    lower = full_text.lower()
    return {
        key: bool(re.search(pattern, lower))
        for key, pattern in COMPLIANCE_PATTERNS.items()
    }


def extract_attachments(full_text: str) -> list[str]:
    results: list[str] = []
    seen: set[str] = set()
    for m in ATTACHMENT_RE.finditer(full_text):
        label = f"Attachment {m.group(1)}: {m.group(2).strip()}"
        if label.lower() not in seen:
            seen.add(label.lower())
            results.append(label)
    return results


def extract_timeline(pages: list[str]) -> list[dict]:
    """Extract lines that pair a date with an event keyword."""
    results: list[dict] = []
    seen_dates: set[str] = set()

    for page_text in pages:
        for line in page_text.splitlines():
            line = line.strip()
            dm = TIMELINE_DATE_RE.search(line)
            if not dm or not TIMELINE_KW_RE.search(line):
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

    results.sort(key=lambda x: x["date"], reverse=True)
    return results


def sanitize_ein(ein: str) -> str:
    """Validate and normalize an EIN for use as a filename component.

    Only digits and dashes are permitted. Dashes are converted to underscores.
    Raises ValueError for empty input or any character outside [0-9-].
    """
    if not ein:
        raise ValueError("EIN cannot be empty")
    if not re.fullmatch(r"[0-9-]+", ein):
        raise ValueError(f"EIN contains invalid characters: {ein!r}")
    return ein.replace("-", "_")
