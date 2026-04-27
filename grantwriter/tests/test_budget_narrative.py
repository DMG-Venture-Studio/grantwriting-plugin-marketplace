"""test_budget_narrative.py — Tests for the budget-narrative skill scripts.

Tests:
  1. test_reconciliation_passes_clean_pair
  2. test_reconciliation_flags_unreferenced_line
  3. test_reconciliation_flags_arithmetic_discrepancy
  4. test_reconciliation_flags_unallowable_cost
  5. test_indirect_cost_check_passes_correct_arithmetic
  6. test_indirect_cost_check_fails_arithmetic_discrepancy
  7. test_indirect_cost_check_warns_on_de_minimis_proxy
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import openpyxl
import pytest

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "budget-narrative"
SCRIPTS_DIR = SKILL_DIR / "scripts"
EXAMPLES_DIR = SKILL_DIR / "examples"

RECONCILIATION = SCRIPTS_DIR / "budget_reconciliation.py"
INDIRECT_CHECK = SCRIPTS_DIR / "indirect_cost_check.py"

FEDERAL_XLSX = EXAMPLES_DIR / "federal-budget.xlsx"
FEDERAL_NARRATIVE = EXAMPLES_DIR / "federal-budget-narrative.md"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run(script: Path, *args: str) -> subprocess.CompletedProcess:
    """Run a script via uv run python and capture output."""
    return subprocess.run(
        ["uv", "run", "python", str(script), *args],
        capture_output=True,
        text=True,
        cwd=str(PLUGIN_ROOT),
    )


def _build_simple_xlsx(path: Path, lines: list[tuple], total_override: float | None = None) -> None:
    """Write a minimal Budget sheet xlsx for testing.

    lines: list of (line_id, category, description, quantity, unit_cost)
    total_override: if given, writes a hardcoded wrong total instead of a SUM formula.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Budget"

    # Header row
    ws.append(["Line ID", "Category", "Description", "Quantity", "Unit Cost", "Amount", "Notes"])

    data_start = 2
    for row_idx, (line_id, category, description, quantity, unit_cost) in enumerate(
        lines, start=data_start
    ):
        ws.cell(row=row_idx, column=1, value=line_id)
        ws.cell(row=row_idx, column=2, value=category)
        ws.cell(row=row_idx, column=3, value=description)
        ws.cell(row=row_idx, column=4, value=quantity)
        ws.cell(row=row_idx, column=5, value=unit_cost)
        ws.cell(row=row_idx, column=6, value=f"=D{row_idx}*E{row_idx}")

    data_end = data_start + len(lines) - 1
    total_row = data_end + 1

    ws.cell(row=total_row, column=2, value="TOTAL DIRECT COSTS")
    if total_override is not None:
        # Write a hardcoded (wrong) total — triggers arithmetic discrepancy check
        ws.cell(row=total_row, column=6, value=total_override)
    else:
        ws.cell(row=total_row, column=6, value=f"=SUM(F{data_start}:F{data_end})")

    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(path))


def _build_simple_narrative(path: Path, content: str) -> None:
    """Write a plain-text narrative markdown file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Test 1: Clean pair — all lines referenced, totals match, no unallowables
# ---------------------------------------------------------------------------

class TestReconciliationPassesCleanPair:
    def test_reconciliation_passes_clean_pair(self) -> None:
        """Given the bundled federal-budget.xlsx + federal-budget-narrative.md,
        budget_reconciliation.py exits 0 with 'clean' status and no findings.
        Every line item must be referenced; totals must match; no unallowables.
        """
        assert FEDERAL_XLSX.exists(), f"Example not found: {FEDERAL_XLSX}"
        assert FEDERAL_NARRATIVE.exists(), f"Example not found: {FEDERAL_NARRATIVE}"

        result = _run(RECONCILIATION, str(FEDERAL_XLSX), str(FEDERAL_NARRATIVE))

        assert result.returncode == 0, (
            f"Expected exit 0 on clean pair, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )

        # Parse JSON from stdout
        out = result.stdout.strip()
        assert out, f"No stdout from reconciliation script.\nstderr: {result.stderr}"
        report = json.loads(out)

        assert report["reconciliation_status"] == "clean", (
            f"Expected status 'clean', got {report['reconciliation_status']!r}.\n"
            f"Findings: {report['reconciliation_findings']}"
        )
        assert report["reconciliation_findings"] == [], (
            f"Expected no findings, got: {report['reconciliation_findings']}"
        )
        # All 12 lines should be referenced
        unreferenced = [
            i["line_id"] for i in report["line_items"]
            if not i["referenced_in_program_narrative"]
        ]
        assert unreferenced == [], (
            f"Expected all lines referenced, got unreferenced: {unreferenced}"
        )
        # No unallowable flags
        flagged = [
            i["line_id"] for i in report["line_items"] if i["unallowable_flag"]
        ]
        assert flagged == [], f"Expected no unallowable flags, got: {flagged}"
        # Total should be $210,000
        assert report["total_direct_costs"] == pytest.approx(210000.0, abs=1.0), (
            f"Expected total $210,000, got {report['total_direct_costs']}"
        )


# ---------------------------------------------------------------------------
# Test 2: Unreferenced line — line appears in budget but not in narrative
# ---------------------------------------------------------------------------

class TestReconciliationFlagsUnreferencedLine:
    def test_reconciliation_flags_unreferenced_line(self, tmp_path: Path) -> None:
        """Given a budget with line 'Item-X $5,000' and a narrative that mentions
        only 'Personnel Coordinator', reconciliation flags an unreferenced-line finding
        for Item-X.
        """
        lines = [
            ("P-01", "personnel", "Personnel Coordinator", 1, 20000),
            ("X-01", "other_direct", "Item-X Special Equipment", 1, 5000),
        ]
        xlsx_path = tmp_path / "budget.xlsx"
        narrative_path = tmp_path / "narrative.md"

        _build_simple_xlsx(xlsx_path, lines)
        _build_simple_narrative(narrative_path, """
# Budget Narrative

## Personnel
Personnel Coordinator (1.0 FTE at $20,000) will lead all program activities.
The coordinator salary of $20,000 is fully allocated to this grant.
""")

        result = _run(RECONCILIATION, str(xlsx_path), str(narrative_path))

        assert result.returncode == 1, (
            f"Expected exit 1 when a line is unreferenced, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )

        combined = result.stdout + result.stderr
        assert "unreferenced_line" in combined, (
            f"Expected 'unreferenced_line' in output. Got:\n{combined}"
        )
        assert "Item-X" in combined or "X-01" in combined, (
            f"Expected the unreferenced line id or description to be mentioned. Got:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 3: Arithmetic discrepancy — TOTAL cell != sum of line amounts
# ---------------------------------------------------------------------------

class TestReconciliationFlagsArithmeticDiscrepancy:
    def test_reconciliation_flags_arithmetic_discrepancy(self, tmp_path: Path) -> None:
        """Given a budget where the TOTAL cell is hardcoded to a wrong value
        (not matching the sum of line amounts), reconciliation flags an
        arithmetic_discrepancy finding.
        """
        lines = [
            ("P-01", "personnel", "Program Coordinator", 1, 40000),
            ("S-01", "supplies", "Office Supplies", 1, 2000),
        ]
        correct_total = 42000.0
        wrong_total = 39999.0  # wrong by $2,001 — exceeds the $1 threshold

        xlsx_path = tmp_path / "budget.xlsx"
        narrative_path = tmp_path / "narrative.md"

        _build_simple_xlsx(xlsx_path, lines, total_override=wrong_total)
        _build_simple_narrative(narrative_path, """
# Budget Narrative

## Personnel
Program Coordinator (1.0 FTE at $40,000) manages the program.
$40,000 is the annual salary for this role.

## Supplies
Office Supplies ($2,000) cover consumables for the project year.
$2,000 funds paper, postage, and printer supplies.
""")

        result = _run(RECONCILIATION, str(xlsx_path), str(narrative_path))

        assert result.returncode == 1, (
            f"Expected exit 1 on arithmetic discrepancy, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )

        combined = result.stdout + result.stderr
        assert "arithmetic_discrepancy" in combined, (
            f"Expected 'arithmetic_discrepancy' in output. Got:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 4: Unallowable cost — budget line matches an unallowable keyword
# ---------------------------------------------------------------------------

class TestReconciliationFlagsUnallowableCost:
    def test_reconciliation_flags_unallowable_cost(self, tmp_path: Path) -> None:
        """Given a budget with a line containing 'Alcohol' (per 2 CFR 200.423)
        or 'Lobbying' (per 2 CFR 200.450), reconciliation flags it as unallowable.
        """
        lines = [
            ("P-01", "personnel", "Program Coordinator", 1, 30000),
            ("U-01", "other_direct", "Alcohol for Staff Reception", 1, 200),
        ]
        xlsx_path = tmp_path / "budget.xlsx"
        narrative_path = tmp_path / "narrative.md"

        _build_simple_xlsx(xlsx_path, lines)
        _build_simple_narrative(narrative_path, """
# Budget Narrative

## Personnel
Program Coordinator at $30,000 (1.0 FTE) leads program activities.

## Other Direct
Alcohol for Staff Reception ($200) for the annual appreciation event.
""")

        result = _run(RECONCILIATION, str(xlsx_path), str(narrative_path))

        assert result.returncode == 1, (
            f"Expected exit 1 when unallowable cost is present, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )

        combined = result.stdout + result.stderr
        assert "unallowable" in combined.lower(), (
            f"Expected 'unallowable' in output. Got:\n{combined}"
        )
        # Should cite the CFR section
        assert "200.423" in combined or "200.450" in combined, (
            f"Expected CFR citation 200.423 or 200.450 in output. Got:\n{combined}"
        )

    def test_reconciliation_flags_lobbying_cost(self, tmp_path: Path) -> None:
        """Given a budget with 'Lobbying Activities $5,000', reconciliation flags
        it as unallowable per 2 CFR 200.450.
        """
        lines = [
            ("P-01", "personnel", "Advocate Coordinator", 1, 45000),
            ("L-01", "other_direct", "Lobbying Activities", 1, 5000),
        ]
        xlsx_path = tmp_path / "budget.xlsx"
        narrative_path = tmp_path / "narrative.md"

        _build_simple_xlsx(xlsx_path, lines)
        _build_simple_narrative(narrative_path, """
# Budget Narrative

## Personnel
Advocate Coordinator at $45,000 (1.0 FTE).

## Other Direct
Lobbying Activities ($5,000) to influence state legislation.
""")

        result = _run(RECONCILIATION, str(xlsx_path), str(narrative_path))

        assert result.returncode == 1, (
            f"Expected exit 1 for lobbying line, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "200.450" in combined, (
            f"Expected 2 CFR 200.450 citation for lobbying. Got:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 5: Indirect cost check — correct arithmetic
# ---------------------------------------------------------------------------

class TestIndirectCostCheckPassesCorrectArithmetic:
    def test_indirect_cost_check_passes_correct_arithmetic(self) -> None:
        """Given direct base $100,000 and rate 10%, computed_indirect = $10,000.
        Script exits 0 and prints OK confirmation.
        """
        result = _run(
            INDIRECT_CHECK,
            "--direct-base", "100000",
            "--rate", "0.10",
            "--computed-indirect", "10000",
        )
        assert result.returncode == 0, (
            f"Expected exit 0 for correct arithmetic, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert "OK" in result.stdout, (
            f"Expected 'OK' in stdout. Got:\n{result.stdout}"
        )


# ---------------------------------------------------------------------------
# Test 6: Indirect cost check — arithmetic discrepancy
# ---------------------------------------------------------------------------

class TestIndirectCostCheckFailsArithmeticDiscrepancy:
    def test_indirect_cost_check_fails_arithmetic_discrepancy(self) -> None:
        """Given direct base $100,000, rate 10%, computed_indirect = $9,500
        (off by $500 from correct $10,000), script exits 1 with a finding
        that mentions the $500 discrepancy.
        """
        result = _run(
            INDIRECT_CHECK,
            "--direct-base", "100000",
            "--rate", "0.10",
            "--computed-indirect", "9500",
        )
        assert result.returncode == 1, (
            f"Expected exit 1 for arithmetic discrepancy, got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        combined = result.stdout + result.stderr
        assert "arithmetic_discrepancy" in combined or "discrepancy" in combined.lower(), (
            f"Expected discrepancy finding in output. Got:\n{combined}"
        )
        # Should mention $500 or 500.00 somewhere
        assert "500" in combined, (
            f"Expected the $500 discrepancy amount to appear in output. Got:\n{combined}"
        )


# ---------------------------------------------------------------------------
# Test 7: Indirect cost check — de minimis proxy warning
# ---------------------------------------------------------------------------

class TestIndirectCostCheckWarnsDeMinimusProxy:
    def test_indirect_cost_check_warns_on_de_minimis_proxy(self) -> None:
        """Given a non-NICRA org using 10% rate (de minimis under 2 CFR 200.414),
        script accepts the arithmetic and emits a warning note about de minimis
        eligibility. Exit code must be 0 (arithmetic is correct).
        """
        result = _run(
            INDIRECT_CHECK,
            "--direct-base", "100000",
            "--rate", "0.10",
            "--computed-indirect", "10000",
            # Note: --nicra NOT set, simulating non-NICRA org
        )
        assert result.returncode == 0, (
            f"Expected exit 0 when arithmetic is correct (de minimis warning only), "
            f"got {result.returncode}.\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        # Should emit a note/warning about de minimis
        combined = result.stdout + result.stderr
        assert "200.414" in combined or "de minimis" in combined.lower(), (
            f"Expected 2 CFR 200.414 or 'de minimis' in output. Got:\n{combined}"
        )
        # Should still confirm arithmetic is OK
        assert "OK" in combined, (
            f"Expected 'OK' confirmation even with de minimis warning. Got:\n{combined}"
        )
