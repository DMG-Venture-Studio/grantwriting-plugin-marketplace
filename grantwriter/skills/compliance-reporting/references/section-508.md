# Section 508 Accessibility Reference

## Statutory Basis

Section 508 of the Rehabilitation Act of 1973 (29 U.S.C. 794d), as amended by the Workforce Investment Act of 1998, requires federal agencies to ensure that the electronic and information technology they develop, procure, maintain, or use is accessible to people with disabilities. The Access Board's implementing standards (36 CFR Part 1194) establish specific technical and functional requirements.

For nonprofit grant recipients, Section 508 applies when:

- A document is submitted to a federal agency as a grant deliverable (including progress reports, final reports, and attachments).
- A document is produced under a federal grant and will be published or distributed to the public through a federally-funded communication channel.
- A federal agency will post or distribute the document (e.g., a funder publishes grantee reports on its website).

Section 508 does not technically apply to documents a nonprofit produces for purely internal use. However, HRSA and SAMHSA expect all report attachments to meet accessibility standards, and compliance is increasingly a condition in NoA terms.

## Core Requirements for Word Documents and PDFs

### 1. Alternative Text for Images

Every image, chart, diagram, and decorative graphic must have descriptive alternative text (alt text) that conveys the same information as the visual to a user who cannot see it.

**What constitutes sufficient alt text:**
- A photograph of a program activity: "Photo of three youth participants working on a craft project at a mentoring workshop" is sufficient; "photo.jpg" is not.
- A bar chart of outcomes: "Bar chart showing enrollment increased from 54 participants in Q1 to 72 in Q2 and 85 in Q3" is sufficient; "chart" is not.
- A logo: Organizational logos used as decorative elements can be marked as decorative (alt="") in Word, but logos that communicate substantive information need descriptive alt text.

**In Word documents (.docx):**
Right-click the image → "Edit Alt Text." The Description field should contain the plain-language description of the image's content and purpose. The Title field is optional but useful for navigation.

**In the python-docx API:**
Alt text lives on the `wp:docPr` element's `title` and `descr` attributes. The `section_508_lint.py` script checks both; it flags an image as missing alt text if both attributes are absent or empty.

**Purely decorative images:**
Mark with `descr=""` (empty alt text) so screen readers skip them. Do not leave the attribute absent — absent is not the same as empty.

### 2. Table Accessibility

Tables in Word documents must have a designated header row so that assistive technology can associate data cells with their column headers.

**Requirements:**
- The first row of every data table must contain column headers.
- Headers must be bold, or the row must be marked as a header row in Word's Table Properties dialog (Table Tools → Layout → Repeat Header Rows).
- Avoid merged or split cells in header rows; they confuse screen reader navigation.
- Avoid using tables for layout purposes (i.e., to position text in columns). Use tables only for tabular data.

**In python-docx:**
The `section_508_lint.py` script uses a two-part heuristic: (a) checks whether the first row's `trPr` element contains a `w:tblHeader` XML property (the official Word "repeat header" flag), and (b) checks whether any cell in the first row contains bold text. If neither condition holds, the table fails the check.

Best practice is to set both: use bold text in header cells AND enable the Repeat Header Rows property. The `_build_examples.py` script does both for all tables in the sample documents.

**Caption and summary:**
Word does not expose a `<caption>` equivalent at the OOXML level the same way HTML does. The compensating practice is to place a descriptive paragraph immediately before each table: "Table 1: Comparison of planned and actual enrollment by quarter." This gives screen reader users context before entering the table.

### 3. Heading Structure

Heading styles (Heading 1, Heading 2, Heading 3) create navigational landmarks in Word documents that assistive technology uses to let users jump between sections. Proper heading structure means:

- The document has exactly one Heading 1 (the document title).
- Subsequent sections use Heading 2.
- Subsections of Heading 2 sections use Heading 3.
- **Heading levels must not skip:** A Heading 3 may not appear directly after a Heading 1 without a Heading 2 in between. Skipping levels disrupts assistive technology navigation.

The `section_508_lint.py` script checks for heading-level skips and reports the specific levels involved.

**Do not use heading styles for visual formatting.** If text needs to look large or bold without being a structural heading, apply direct character formatting rather than a heading style. Misuse of heading styles creates false navigation landmarks.

### 4. Color and Contrast

**Contrast ratio requirement:**
WCAG 2.1 AA (which Section 508 incorporates by reference for web content and applies to electronic documents) requires a contrast ratio of at least 4.5:1 for normal text and 3:1 for large text (18pt or 14pt bold).

**Color as the sole information carrier:**
Information must not be conveyed by color alone. A table that uses red text to indicate "Not Achieved" and green text for "Achieved" fails Section 508 if the only distinguishing factor is the color. Add a text label, symbol, or other non-color cue.

**The `section_508_lint.py` script does not check color contrast** in its current v0.1 implementation (this requires pixel-level image analysis beyond the scope of the python-docx inspection). Color contrast checking should be performed manually using the Microsoft Word Accessibility Checker or a dedicated tool (ANDI, WAVE, Adobe Acrobat Pro accessibility checker).

### 5. Reading Order and Language

**Reading order:**
The reading order of a Word document should be the same as the visual order. Word documents are generally linear, so this is usually not a problem unless text boxes, floating images, or complex table layouts are used.

**Document language:**
Set the document language in Word (Review → Language → Set Proofing Language). This allows screen readers to pronounce text correctly. For reports in English: File → Options → Language → confirm English (United States) is set as the display and editing language.

### 6. Hyperlinks

All hyperlinks must have descriptive link text. "Click here" and "read more" are not accessible; they do not convey the destination or purpose of the link. Use the full URL or a descriptive phrase: "HRSA reporting requirements" rather than "click here for requirements."

### 7. PDF Accessibility

If the final submission is a PDF (converted from Word):

- Use "Save as PDF" from Word with the "Document structure tags for accessibility" option checked. Do not print to PDF — printing removes tag structure.
- Verify the PDF is tagged (File → Properties → Security tab in Adobe Acrobat shows "Tagged PDF: Yes").
- Run Adobe Acrobat Pro's accessibility checker, or use the free PAC 3 (PDF Accessibility Checker) tool.
- Ensure the PDF has a document title set in the document properties.

The `section_508_lint.py` script checks `.docx` files. PDF accessibility checking is outside its scope; if the submission format is PDF, convert from a Word document that has passed the lint check, then verify the resulting PDF using a PDF-specific checker.

## Using `section_508_lint.py`

```
uv run python skills/compliance-reporting/scripts/section_508_lint.py <docx-path>
```

**Output format:**
- `FAIL: <finding description>` — one line per issue found.
- `OK: passed` — if no issues found.

**Exit codes:**
- `0` — no issues found.
- `1` — one or more issues found.
- `2` — usage error or file not found.

**Checks performed (v0.1):**
1. Inline images without alt text (`wp:docPr` title and descr both absent or empty).
2. Tables without a header row (no `w:tblHeader` property and no bold text in first row).
3. Heading level skips (Heading N appearing directly after Heading M where N > M + 1).
4. Flesch-Kincaid grade > 14 (Plain Writing Act proxy).

**Checks NOT performed (out of scope for v0.1):**
- Color contrast ratios.
- PDF tagging.
- Floating text boxes or shapes.
- Hyperlink text descriptiveness.

## Setting `compliance_flags.section_508`

Set `compliance_flags.section_508: true` in the `ComplianceReport` only after:

1. `section_508_lint.py` exits 0 on the generated document.
2. Any image alt text that is auto-generated has been reviewed by a human for accuracy.
3. If submitting as PDF, the PDF has been verified with a PDF-specific checker.

The `section_508` flag must not be set to `true` by default or as a placeholder; it must reflect an actual check.

## Integration with the HITL Gate

The program director and finance director sign-off required by this skill's HITL gate implicitly includes accessibility review. Suggest the following checklist item in the sign-off workflow:

- "I confirm that all images in the attached report have accurate descriptive alt text."
- "I confirm that all tables have a labeled header row."
- "I have run `section_508_lint.py` and the document exits 0."

## Reference Links

- Section 508 program and standards: https://www.section508.gov
- WCAG 2.1 (Web Content Accessibility Guidelines): https://www.w3.org/TR/WCAG21/
- Microsoft Word accessibility checker: https://support.microsoft.com/en-us/office/improve-accessibility-with-the-accessibility-checker
- PAC 3 — PDF Accessibility Checker: https://pdfua.foundation/en/pdf-accessibility-checker-pac/
- U.S. Access Board (Section 508 standards): https://www.access-board.gov/ict/

## Accessibility as Program Quality

Accessibility compliance is not only a legal requirement; it reflects the organizational values that federal and foundation funders increasingly look for in grantees. A compliance report that is inaccessible to a program officer who uses assistive technology — or to a member of the public who requests it under FOIA — signals that the organization's commitment to inclusion does not extend to its own documents. Building accessibility review into the report production workflow, rather than treating it as a final-step check, reduces rework and demonstrates that accessibility is embedded in organizational practice rather than bolted on. The `section_508_lint.py` script is designed to be run early in the drafting cycle, not only at submission time.
