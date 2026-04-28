"""test_compliance_reporting.py — Tests for the compliance-reporting skill.

Tests:
  1. test_variance_explainer_drafts_text_for_underperformance
  2. test_variance_explainer_drafts_text_for_overperformance
  3. test_variance_explainer_handles_null_actual
  4. test_section_508_lint_flags_image_without_alt_text
  5. test_section_508_lint_flags_table_without_header_row
  6. test_section_508_lint_passes_clean_doc
  7. test_compliance_report_validates_against_schema
  8. test_never_invent_numbers_emits_todo_for_missing_actual
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest
import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "compliance-reporting"
SCRIPTS_DIR = SKILL_DIR / "scripts"
EXAMPLES_DIR = SKILL_DIR / "examples"
SCHEMAS_DIR = PLUGIN_ROOT / "schemas"

VARIANCE_EXPLAINER = SCRIPTS_DIR / "variance_explainer.py"
SECTION_508_LINT = SCRIPTS_DIR / "section_508_lint.py"
HRSA_DOCX = EXAMPLES_DIR / "hrsa-nccpr-sample.docx"
SCHEMA_PATH = SCHEMAS_DIR / "compliance_report.schema.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run(script: Path, *args: str) -> subprocess.CompletedProcess:
    """Run a skill script via uv run python and capture output."""
    return subprocess.run(
        ["uv", "run", "python", str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(PLUGIN_ROOT),
    )


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _build_docx_with_image_no_alt(path: Path) -> None:
    """Build a docx that has a wp:inline drawing element without alt text.

    python-docx exposes inline shapes via doc.inline_shapes by scanning for
    wp:inline elements in paragraph runs. We inject a minimal wp:inline element
    whose wp:docPr has no title and no descr attributes — which is what
    section_508_lint.py checks for empty alt text.
    """
    from docx import Document
    from docx.oxml.ns import qn, nsmap
    from docx.oxml import OxmlElement
    from lxml import etree

    doc = Document()
    doc.add_heading("Test document", level=1)

    para = doc.add_paragraph()
    run = para.add_run()

    # Build wp:inline with wp:docPr (no title= no descr= => no alt text)
    # Use Clark-notation tags so lxml handles namespaces correctly.
    WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
    A  = "http://schemas.openxmlformats.org/drawingml/2006/main"

    inline = etree.SubElement(run._r,
                               "{%s}drawing" % "http://schemas.openxmlformats.org/wordprocessingml/2006/main")

    # Rebuild properly: append a w:drawing containing wp:inline
    drawing_el = OxmlElement('w:drawing')
    inline_el = etree.Element("{%s}inline" % WP,
                               distT="0", distB="0", distL="0", distR="0")

    extent_el = etree.SubElement(inline_el, "{%s}extent" % WP,
                                  cx="2743200", cy="1828800")
    eff_el = etree.SubElement(inline_el, "{%s}effectExtent" % WP,
                               l="0", t="0", r="0", b="0")

    # docPr with id and name but deliberately NO title and NO descr
    doc_pr_el = etree.SubElement(inline_el, "{%s}docPr" % WP,
                                  id="1", name="Image 1")

    cnv_el = etree.SubElement(inline_el, "{%s}cNvGraphicFramePr" % WP)

    graphic_el = etree.SubElement(inline_el, "{%s}graphic" % A)
    gd_el = etree.SubElement(
        graphic_el,
        "{%s}graphicData" % A,
        uri="http://schemas.openxmlformats.org/drawingml/2006/picture",
    )

    drawing_el.append(inline_el)
    # Remove the spurious w:drawing we created above, replace with proper one
    run._r.remove(inline)
    run._r.append(drawing_el)

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def _build_docx_table_no_header(path: Path) -> None:
    """Build a docx with a table whose first row has no bold text (no header)."""
    from docx import Document

    doc = Document()
    doc.add_heading("Test document", level=1)
    table = doc.add_table(rows=3, cols=2)
    table.style = "Table Grid"
    # First row: plain (non-bold) text — fails header heuristic
    table.rows[0].cells[0].text = "Column A"
    table.rows[0].cells[1].text = "Column B"
    table.rows[1].cells[0].text = "Value 1"
    table.rows[1].cells[1].text = "Value 2"
    table.rows[2].cells[0].text = "Value 3"
    table.rows[2].cells[1].text = "Value 4"

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


# ---------------------------------------------------------------------------
# Test 1: Variance explainer — underperformance
# ---------------------------------------------------------------------------

class TestVarianceExplainerUnderperformance:
    def test_variance_explainer_drafts_text_for_underperformance(
        self, tmp_path: Path
    ) -> None:
        """Given target=100, actual=72, variance_explainer emits text with
        'underperformance' or 'variance' and the percentage.
        """
        plan = [{"indicator_id": "IND-01", "indicator_name": "Youth served",
                  "target": 100, "unit": "participants"}]
        actuals = [{"indicator_id": "IND-01", "actual": 72}]

        plan_path = tmp_path / "plan.json"
        actual_path = tmp_path / "actual.json"
        _write_json(plan_path, plan)
        _write_json(actual_path, actuals)

        result = _run(VARIANCE_EXPLAINER,
                      "--plan", str(plan_path),
                      "--actual", str(actual_path))

        assert result.returncode == 0, (
            f"Expected exit 0, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )

        output_lower = result.stdout.lower()
        assert "underperformance" in output_lower or "variance" in output_lower, (
            f"Expected 'underperformance' or 'variance' in output.\nGot:\n{result.stdout}"
        )
        # Should include the percentage (28%)
        assert "28" in result.stdout, (
            f"Expected percentage figure '28' in output.\nGot:\n{result.stdout}"
        )


# ---------------------------------------------------------------------------
# Test 2: Variance explainer — overperformance
# ---------------------------------------------------------------------------

class TestVarianceExplainerOverperformance:
    def test_variance_explainer_drafts_text_for_overperformance(
        self, tmp_path: Path
    ) -> None:
        """Given target=100, actual=130, variance_explainer emits text with
        'overperformance' or similar; does not claim it as a triumph.
        """
        plan = [{"indicator_id": "IND-02", "indicator_name": "Sessions held",
                  "target": 100, "unit": "sessions"}]
        actuals = [{"indicator_id": "IND-02", "actual": 130}]

        plan_path = tmp_path / "plan.json"
        actual_path = tmp_path / "actual.json"
        _write_json(plan_path, plan)
        _write_json(actual_path, actuals)

        result = _run(VARIANCE_EXPLAINER,
                      "--plan", str(plan_path),
                      "--actual", str(actual_path))

        assert result.returncode == 0, (
            f"Expected exit 0, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )

        output_lower = result.stdout.lower()
        # Should mention overperformance
        assert "overperformance" in output_lower or "above" in output_lower or "exceeded" in output_lower, (
            f"Expected overperformance language in output.\nGot:\n{result.stdout}"
        )
        # Should NOT be pure triumph language — must include an explanatory word
        assert any(word in output_lower for word in [
            "reason", "referral", "methodology", "expanded", "pipeline", "explain"
        ]), (
            f"Expected explanatory language (reasons/causes) for overperformance.\n"
            f"Got:\n{result.stdout}"
        )


# ---------------------------------------------------------------------------
# Test 3: Variance explainer — null actual
# ---------------------------------------------------------------------------

class TestVarianceExplainerNullActual:
    def test_variance_explainer_handles_null_actual(
        self, tmp_path: Path
    ) -> None:
        """Given actual=null, variance_explainer emits a TODO placeholder
        and never fabricates a number.
        """
        plan = [{"indicator_id": "IND-03", "indicator_name": "Outcomes collected",
                  "target": 50, "unit": "participants"}]
        actuals = [{"indicator_id": "IND-03", "actual": None}]

        plan_path = tmp_path / "plan.json"
        actual_path = tmp_path / "actual.json"
        _write_json(plan_path, plan)
        _write_json(actual_path, actuals)

        result = _run(VARIANCE_EXPLAINER,
                      "--plan", str(plan_path),
                      "--actual", str(actual_path))

        assert result.returncode == 0, (
            f"Expected exit 0, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )

        assert "TODO" in result.stdout, (
            f"Expected 'TODO' placeholder in output when actual is null.\n"
            f"Got:\n{result.stdout}"
        )
        assert "cannot compute variance" in result.stdout, (
            f"Expected 'cannot compute variance' in output.\nGot:\n{result.stdout}"
        )
        # Verify the JSON output has actual: null and variance: null
        entries = json.loads(result.stdout)
        assert len(entries) == 1
        entry = entries[0]
        assert entry["actual"] is None, "actual should be null"
        assert entry["variance"] is None, "variance should be null"
        assert entry["variance_pct"] is None, "variance_pct should be null"


# ---------------------------------------------------------------------------
# Test 4: Section 508 lint — flags image without alt text
# ---------------------------------------------------------------------------

class TestSection508LintFlagsImageWithoutAltText:
    def test_section_508_lint_flags_image_without_alt_text(
        self, tmp_path: Path
    ) -> None:
        """Given a docx with an inline image lacking alt text, lint exits 1
        with a finding mentioning the image.
        """
        docx_path = tmp_path / "no_alt.docx"
        _build_docx_with_image_no_alt(docx_path)

        result = _run(SECTION_508_LINT, str(docx_path))

        assert result.returncode == 1, (
            f"Expected exit 1 for missing alt text, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "alt" in combined.lower() or "image" in combined.lower(), (
            f"Expected 'alt' or 'image' in lint output.\nGot:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 5: Section 508 lint — flags table without header row
# ---------------------------------------------------------------------------

class TestSection508LintFlagsTableWithoutHeaderRow:
    def test_section_508_lint_flags_table_without_header_row(
        self, tmp_path: Path
    ) -> None:
        """Given a docx with a table whose first row has no bold text,
        lint exits 1 with a table-related finding.
        """
        docx_path = tmp_path / "no_header.docx"
        _build_docx_table_no_header(docx_path)

        result = _run(SECTION_508_LINT, str(docx_path))

        assert result.returncode == 1, (
            f"Expected exit 1 for table without header row, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "table" in combined.lower() or "header" in combined.lower(), (
            f"Expected 'table' or 'header' in lint output.\nGot:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 6: Section 508 lint — passes all 3 clean example docs (parametrized)
# ---------------------------------------------------------------------------

class TestSection508LintPassesCleanDoc:
    @pytest.mark.parametrize("docx_name", [
        "hrsa-nccpr-sample.docx",
        "samhsa-block-grant-sample.docx",
        "foundation-final-report-sample.docx",
    ])
    def test_section_508_lint_passes_clean_doc(self, docx_name: str) -> None:
        """All three bundled example docx files must pass section 508 lint."""
        docx_path = PLUGIN_ROOT / "skills/compliance-reporting/examples" / docx_name
        result = subprocess.run(
            ["uv", "run", "python", str(SCRIPTS_DIR / "section_508_lint.py"), str(docx_path)],
            capture_output=True, text=True, cwd=PLUGIN_ROOT,
        )
        assert result.returncode == 0, f"{docx_name} failed lint: {result.stdout}{result.stderr}"


# ---------------------------------------------------------------------------
# Test 7: Compliance report validates against schema
# ---------------------------------------------------------------------------

class TestComplianceReportValidatesAgainstSchema:
    def test_compliance_report_validates_against_schema(self) -> None:
        """Load each example meta YAML file and validate against the
        ComplianceReport JSON schema.
        """
        assert SCHEMA_PATH.exists(), f"Schema not found: {SCHEMA_PATH}"
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

        meta_files = sorted(EXAMPLES_DIR.glob("*-meta.yaml"))
        assert len(meta_files) >= 3, (
            f"Expected at least 3 meta YAML files in {EXAMPLES_DIR}, "
            f"found: {[f.name for f in meta_files]}"
        )

        for meta_path in meta_files:
            data = yaml.safe_load(meta_path.read_text(encoding="utf-8"))
            try:
                jsonschema.validate(instance=data, schema=schema)
            except jsonschema.ValidationError as e:
                pytest.fail(
                    f"Schema validation failed for {meta_path.name}:\n{e.message}"
                )


# ---------------------------------------------------------------------------
# Test 8: Never-invent-numbers — null actual emits TODO in placeholders
# ---------------------------------------------------------------------------

class TestNeverInventNumbersEmitsTodoForMissingActual:
    def test_never_invent_numbers_emits_todo_for_missing_actual(
        self, tmp_path: Path
    ) -> None:
        """Generate a compliance report where plan_vs_actual has actual: null.
        Verify the variance_explainer output contains a TODO: placeholder string
        rather than a fabricated number, and that the entry can be used to
        construct a valid ComplianceReport with placeholders[].
        """
        plan = [
            {"indicator_id": "IND-NULL", "indicator_name": "Pending outcome data",
             "target": 80, "unit": "participants"},
        ]
        actuals = [{"indicator_id": "IND-NULL", "actual": None}]

        plan_path = tmp_path / "plan.json"
        actual_path = tmp_path / "actual.json"
        out_path = tmp_path / "explanations.json"
        _write_json(plan_path, plan)
        _write_json(actual_path, actuals)

        result = _run(VARIANCE_EXPLAINER,
                      "--plan", str(plan_path),
                      "--actual", str(actual_path),
                      "--out", str(out_path))

        assert result.returncode == 0, (
            f"Expected exit 0, got {result.returncode}.\n"
            f"stderr: {result.stderr}"
        )
        assert out_path.exists(), "Output file was not written."

        entries = json.loads(out_path.read_text(encoding="utf-8"))
        assert len(entries) == 1
        entry = entries[0]

        # The narrative must contain a TODO placeholder
        assert "TODO" in entry["narrative"], (
            f"Expected TODO in narrative, got: {entry['narrative']}"
        )
        # actual must be null — script must not invent a number
        assert entry["actual"] is None, (
            f"Expected actual=null, got: {entry['actual']}"
        )
        assert entry["variance"] is None, (
            f"Expected variance=null, got: {entry['variance']}"
        )

        # Demonstrate the entry feeds correctly into a ComplianceReport placeholders[]
        report = {
            "template_id": "custom_foundation",
            "application_id": "TEST-001",
            "period_start": "2026-01-01",
            "period_end": "2026-06-30",
            "version": "0.1.0",
            "created_at": "2026-07-01T00:00:00Z",
            "plan_vs_actual": [
                {
                    "indicator_id": entry["indicator_id"],
                    "indicator_name": entry["indicator_name"],
                    "target": entry["target"],
                    "actual": entry["actual"],
                    "variance": entry["variance"],
                    "variance_pct": entry["variance_pct"],
                    "unit": entry["unit"],
                }
            ],
            "variance_explanations": [
                {
                    "indicator_id": entry["indicator_id"],
                    "narrative": entry["narrative"],
                    "material": entry["material"],
                }
            ],
            "narrative_sections": {},
            "attachments": [],
            "placeholders": [entry["narrative"]],  # TODO marker surfaced here
            "compliance_flags": {
                "plain_writing_act": False,
                "section_508": False,
                "pii_check_passed": True,
                "signoffs_present": [],
            },
        }

        # The placeholders list must contain the TODO string
        assert any("TODO" in p for p in report["placeholders"]), (
            "placeholders[] must carry the TODO marker rather than a fabricated number."
        )

        # Validate the constructed report against the schema
        schema_path = PLUGIN_ROOT / "schemas" / "compliance_report.schema.json"
        if schema_path.exists():
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            jsonschema.validate(instance=report, schema=schema)
