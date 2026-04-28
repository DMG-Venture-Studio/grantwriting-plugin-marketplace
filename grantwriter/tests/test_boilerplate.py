"""test_boilerplate.py — Tests for the boilerplate-management skill.

Tests:
  1. test_extractor_clusters_corpus_into_canonical_blocks
  2. test_retriever_returns_under_word_limit
  3. test_retriever_picks_best_match_by_tag
  4. test_staleness_scanner_flags_blocks_unused_6_months
  5. test_staleness_scanner_flags_contradiction_with_newer_data
  6. test_diff_compares_versions_of_block
  7. test_extractor_assigns_tags_from_content
"""
from __future__ import annotations

import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pytest
import yaml

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "boilerplate-management"
SCRIPTS_DIR = SKILL_DIR / "scripts"
SAMPLE_LIBRARY = SKILL_DIR / "examples" / "sample-library"
SAMPLE_OKB = (
    PLUGIN_ROOT / "skills" / "organizational-knowledge-base"
    / "examples" / "sample-okb"
)
SCHEMAS_DIR = PLUGIN_ROOT / "schemas"

# Idempotent sys.path inserts
for _p in [str(SCRIPTS_DIR)]:
    if _p not in sys.path:
        sys.path.insert(0, _p)


# ---------------------------------------------------------------------------
# Module loaders
# ---------------------------------------------------------------------------

def _load_module(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def _iso_ago(months: float) -> str:
    """Return an ISO 8601 UTC timestamp approximately `months` months ago."""
    days = int(months * 30.44)
    dt = datetime.now(tz=timezone.utc) - timedelta(days=days)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------
# Test 1: extractor clusters corpus into canonical blocks
# ---------------------------------------------------------------------------

class TestExtractorClusters:
    def test_extractor_clusters_corpus_into_canonical_blocks(
        self, tmp_path: Path
    ) -> None:
        """Given 5 proposal .md files sharing repeated mission/capacity paragraphs,
        the extractor proposes >= 1 canonical block per repeated cluster and each
        block validates against the schema."""

        # Shared mission paragraph (70+ words, repeated in 4 files)
        mission_para = (
            "Harborline Community Services is a 501(c)(3) nonprofit founded in 2009 "
            "and headquartered in Port Crestwood California. Our mission is to strengthen "
            "families and individuals in greater Port Crestwood by providing mentorship "
            "food security and housing navigation services that build lasting self-sufficiency "
            "and community connection. We served more than 900 unique community members "
            "through three core programs with an annual operating budget of 2.1 million "
            "and a team of 22 staff across three program sites combining direct service "
            "with systems advocacy."
        )

        # Shared capacity paragraph (60+ words, repeated in 3 files)
        capacity_para = (
            "Harborline has a demonstrated track record of managing multi-year multi-funder "
            "grants with strong fiscal controls and program outcomes. Our finance infrastructure "
            "includes a full-time Director of Finance and a 7-member board Finance and Audit "
            "Committee. Our FY2023 audit received an unmodified opinion with no material "
            "weaknesses. We maintain active SAM.gov registration and compliance with "
            "2 CFR 200 for all federally funded programs with master-level credentials staff."
        )

        corpus_dir = tmp_path / "corpus"
        corpus_dir.mkdir()

        # 5 proposal files: mission appears in 4, capacity in 3
        files_content = [
            # file 1: both
            f"# Proposal Alpha\n\n{mission_para}\n\n{capacity_para}\n\nUnique text for this proposal only here.",
            # file 2: both
            f"# Proposal Beta\n\n{mission_para}\n\nSome unique content about program beta.\n\n{capacity_para}",
            # file 3: mission + capacity (slightly varied whitespace)
            f"# Proposal Gamma\n\n{mission_para}\n\n{capacity_para}\n\nGamma specific details about the work.",
            # file 4: mission only
            f"# Proposal Delta\n\n{mission_para}\n\nDelta unique narrative section here.",
            # file 5: unique content only
            "# Proposal Epsilon\n\nThis proposal has entirely unique content for testing.\n\nNo shared paragraphs appear here at all.",
        ]
        for i, content in enumerate(files_content, 1):
            (corpus_dir / f"proposal-{i:02d}.md").write_text(content, encoding="utf-8")

        extractor = _load_module("boilerplate_extractor")
        blocks: list[dict] = extractor.extract(corpus_dir, min_occurrences=2)

        assert len(blocks) >= 1, (
            f"Expected >= 1 canonical block from corpus, got {len(blocks)}"
        )

        # Validate each block against schema
        try:
            import jsonschema
            schema_path = SCHEMAS_DIR / "boilerplate_block.schema.json"
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            for block in blocks:
                errors = list(jsonschema.Draft7Validator(schema).iter_errors(block))
                assert errors == [], (
                    f"Block {block.get('id')!r} fails schema validation:\n"
                    + "\n".join(e.message for e in errors)
                )
        except ImportError:
            pytest.skip("jsonschema not available")


# ---------------------------------------------------------------------------
# Test 2: retriever respects max-words limit
# ---------------------------------------------------------------------------

class TestRetrieverWordLimit:
    def test_retriever_returns_under_word_limit(self, tmp_path: Path) -> None:
        """A 200-word capacity block retrieved with --max-words 120 returns
        adapted text of <= 120 words."""

        lib_dir = tmp_path / "library"
        lib_dir.mkdir()

        # Build a 200-word capacity block
        long_text = (
            "Harborline Community Services has a demonstrated track record of managing "
            "multi-year multi-funder grants with strong fiscal controls and program outcomes. "
            "Our finance infrastructure includes a full-time Director of Finance and Operations "
            "a seven-member board Finance and Audit Committee and annual independent audits "
            "conducted by a certified public accounting firm. Our FY2023 audit received an "
            "unmodified opinion with no material weaknesses or significant deficiencies. "
            "Harborline maintains active SAM.gov registration with UEI HCS7XK2NQ4PL a "
            "negotiated indirect cost rate of twelve percent and compliance with 2 CFR 200 "
            "for all federally funded programs. Our program staff includes five directors "
            "with masters-level credentials in social work public health and counseling "
            "supported by thirteen front-line staff and a robust volunteer program that "
            "contributed over four thousand two hundred hours in FY2024 across all sites."
        )
        # Verify it's actually > 120 words
        assert len(long_text.split()) > 120, "Test setup: block must be > 120 words"

        block = {
            "id": "capacity-long",
            "title": "Capacity Long",
            "canonical_text": long_text,
            "tags": ["capacity"],
            "version": "0.1.0",
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
            "last_used_at": "2024-06-01T00:00:00Z",
            "usage_count": 5,
            "contradicts_ids": [],
            "adapted_variants": [],
            "provenance": {
                "source_proposal_ref": None,
                "extracted_at": None,
                "manual_curation": False,
            },
        }
        (lib_dir / "capacity-long.yaml").write_text(
            yaml.dump(block, allow_unicode=True), encoding="utf-8"
        )

        retriever = _load_module("boilerplate_retriever")
        text, source = retriever.retrieve(lib_dir, tag="capacity", max_words=120)

        assert text, "Expected non-empty text from retriever"
        word_count = len(text.split())
        assert word_count <= 120, (
            f"Expected <= 120 words but got {word_count} words:\n{text}"
        )


# ---------------------------------------------------------------------------
# Test 3: retriever picks best match by tag
# ---------------------------------------------------------------------------

class TestRetrieverTagSelection:
    def _write_block(
        self,
        lib_dir: Path,
        block_id: str,
        tags: list[str],
        usage_count: int,
        canonical_text: str,
    ) -> None:
        block = {
            "id": block_id,
            "title": block_id.replace("-", " ").title(),
            "canonical_text": canonical_text,
            "tags": tags,
            "version": "0.1.0",
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
            "last_used_at": "2024-06-01T00:00:00Z",
            "usage_count": usage_count,
            "contradicts_ids": [],
            "adapted_variants": [],
            "provenance": {
                "source_proposal_ref": None,
                "extracted_at": None,
                "manual_curation": False,
            },
        }
        (lib_dir / f"{block_id}.yaml").write_text(
            yaml.dump(block, allow_unicode=True), encoding="utf-8"
        )

    def test_retriever_picks_best_match_by_tag(self, tmp_path: Path) -> None:
        """Library has 2 capacity blocks and 1 dei block.
        --tag capacity returns one of the capacity blocks.
        --tag dei returns the dei block.
        """
        lib_dir = tmp_path / "library"
        lib_dir.mkdir()

        cap_text = (
            "Harborline has strong organizational capacity with experienced staff "
            "and a solid track record of managing grants and delivering outcomes "
            "for low-income families across Port Crestwood."
        )
        dei_text = (
            "Harborline is committed to diversity equity and inclusion. Our board "
            "and staff reflect the communities we serve with lived experience of "
            "food insecurity housing instability and involvement in child welfare."
        )

        self._write_block(lib_dir, "capacity-a", ["capacity"], 10, cap_text)
        self._write_block(lib_dir, "capacity-b", ["capacity"], 5,
                          cap_text + " Additional capacity text appears here.")
        self._write_block(lib_dir, "dei-block", ["dei"], 3, dei_text)

        retriever = _load_module("boilerplate_retriever")

        # capacity tag → one of the two capacity blocks
        cap_text_out, cap_source = retriever.retrieve(lib_dir, tag="capacity")
        assert cap_text_out, "Expected a capacity block to be returned"
        assert cap_source is not None
        cap_block = yaml.safe_load(cap_source.read_text(encoding="utf-8"))
        assert "capacity" in cap_block.get("tags", []), (
            f"Expected a block tagged 'capacity', got tags: {cap_block.get('tags')}"
        )

        # dei tag → the dei block
        dei_text_out, dei_source = retriever.retrieve(lib_dir, tag="dei")
        assert dei_text_out, "Expected a dei block to be returned"
        assert dei_source is not None
        dei_block = yaml.safe_load(dei_source.read_text(encoding="utf-8"))
        assert "dei" in dei_block.get("tags", []), (
            f"Expected a block tagged 'dei', got tags: {dei_block.get('tags')}"
        )

        # Wrong tag → no result
        no_text, no_source = retriever.retrieve(lib_dir, tag="past_performance")
        assert no_text == "", "Expected empty string for missing tag"
        assert no_source is None


# ---------------------------------------------------------------------------
# Test 4: staleness scanner flags unused blocks
# ---------------------------------------------------------------------------

class TestStalenessScannerUnused:
    def _write_block(
        self,
        lib_dir: Path,
        block_id: str,
        last_used_at: str | None,
    ) -> None:
        block = {
            "id": block_id,
            "title": block_id.title(),
            "canonical_text": "Harborline serves families in Port Crestwood.",
            "tags": ["mission"],
            "version": "0.1.0",
            "created_at": "2023-01-01T00:00:00Z",
            "updated_at": "2023-01-01T00:00:00Z",
            "last_used_at": last_used_at,
            "usage_count": 0 if last_used_at is None else 3,
            "contradicts_ids": [],
            "adapted_variants": [],
            "provenance": {
                "source_proposal_ref": None,
                "extracted_at": None,
                "manual_curation": False,
            },
        }
        (lib_dir / f"{block_id}.yaml").write_text(
            yaml.dump(block, allow_unicode=True), encoding="utf-8"
        )

    def test_staleness_scanner_flags_blocks_unused_6_months(
        self, tmp_path: Path
    ) -> None:
        """
        - 7-month-old last_used_at → flagged as stale.
        - 5-month-old last_used_at → not flagged.
        - last_used_at: null → flagged as never_used.
        """
        lib_dir = tmp_path / "library"
        lib_dir.mkdir()

        self._write_block(lib_dir, "old-block", _iso_ago(7))
        self._write_block(lib_dir, "recent-block", _iso_ago(5))
        self._write_block(lib_dir, "never-used-block", None)

        scanner = _load_module("staleness_scanner")
        report = scanner.scan(lib_dir, threshold_months=6.0)

        stale_ids = {b["block_id"] for b in report["stale_blocks"]}
        stale_reasons = {b["block_id"]: b["reason"] for b in report["stale_blocks"]}

        assert "old-block" in stale_ids, (
            f"Expected 'old-block' (7mo) in stale_blocks; got {stale_ids}"
        )
        assert stale_reasons.get("old-block") == "stale", (
            f"Expected reason='stale'; got {stale_reasons.get('old-block')!r}"
        )

        assert "recent-block" not in stale_ids, (
            f"'recent-block' (5mo) should NOT be flagged; got {stale_ids}"
        )

        assert "never-used-block" in stale_ids, (
            f"Expected 'never-used-block' in stale_blocks; got {stale_ids}"
        )
        assert stale_reasons.get("never-used-block") == "never_used", (
            f"Expected reason='never_used'; got {stale_reasons.get('never-used-block')!r}"
        )


# ---------------------------------------------------------------------------
# Test 5: staleness scanner flags OKB contradiction
# ---------------------------------------------------------------------------

class TestStalenessScannerOKBContradiction:
    def test_staleness_scanner_flags_contradiction_with_newer_data(
        self, tmp_path: Path
    ) -> None:
        """Block claims 'we serve 1,200 families' but the OKB outcomes say 1,500.
        The scanner should flag this block in contradicting_blocks."""

        lib_dir = tmp_path / "library"
        lib_dir.mkdir()

        # Block with outdated claim: 1,200 families
        block = {
            "id": "outdated-families",
            "title": "Families Served",
            "canonical_text": (
                "Harborline Community Services serves 1,200 families annually "
                "through our three core programs in Port Crestwood. Our housing "
                "navigation program supports families navigating instability."
            ),
            "tags": ["mission"],
            "version": "0.1.0",
            "created_at": "2022-01-01T00:00:00Z",
            "updated_at": "2022-06-01T00:00:00Z",
            "last_used_at": _iso_ago(2),
            "usage_count": 8,
            "contradicts_ids": [],
            "adapted_variants": [],
            "provenance": {
                "source_proposal_ref": None,
                "extracted_at": None,
                "manual_curation": False,
            },
        }
        (lib_dir / "outdated-families.yaml").write_text(
            yaml.dump(block, allow_unicode=True), encoding="utf-8"
        )

        # Create an OKB outcomes dir with a newer record showing 1,500 families
        okb_dir = tmp_path / "okb"
        outcomes_dir = okb_dir / "outcomes"
        outcomes_dir.mkdir(parents=True)

        outcome_data = {
            "program": "housing-navigation",
            "fiscal_year": "FY2024",
            "summary": (
                "The housing navigation program served 1,500 families in FY2024, "
                "achieving an 82% housing stability rate at six months."
            ),
        }
        (outcomes_dir / "housing-navigation-2024.yaml").write_text(
            yaml.dump(outcome_data, allow_unicode=True), encoding="utf-8"
        )

        scanner = _load_module("staleness_scanner")
        report = scanner.scan(lib_dir, okb_path=okb_dir, threshold_months=6.0)

        contra_ids = [c["block_id"] for c in report["contradicting_blocks"]]
        assert "outdated-families" in contra_ids, (
            f"Expected 'outdated-families' in contradicting_blocks; "
            f"got {contra_ids}\nFull report: {json.dumps(report, indent=2)}"
        )


# ---------------------------------------------------------------------------
# Test 6: diff compares two versions of a block
# ---------------------------------------------------------------------------

class TestDiffCompare:
    def test_diff_compares_versions_of_block(self, tmp_path: Path) -> None:
        """Given block-v0.1.0.yaml and block-v0.2.0.yaml with same id but
        different canonical_text, boilerplate_diff produces a Markdown diff
        with substantive/cosmetic annotation."""

        old_text = (
            "Harborline Community Services is a nonprofit founded in 2009. "
            "We serve families in Port Crestwood through mentoring food access "
            "and housing navigation. In FY2023 we served 800 community members."
        )
        new_text = (
            "Harborline Community Services is a 501(c)(3) nonprofit founded in 2009. "
            "We serve families in greater Port Crestwood through mentoring food security "
            "and housing navigation services. In FY2024 we served over 900 unique "
            "community members through three core programs."
        )

        def _block_yaml(ver: str, text: str) -> dict:
            return {
                "id": "mission-overview",
                "title": "Mission Overview",
                "canonical_text": text,
                "tags": ["mission"],
                "version": ver,
                "created_at": "2023-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z",
                "last_used_at": "2024-06-01T00:00:00Z",
                "usage_count": 5,
                "contradicts_ids": [],
                "adapted_variants": [],
                "provenance": {
                    "source_proposal_ref": None,
                    "extracted_at": None,
                    "manual_curation": True,
                },
            }

        old_path = tmp_path / "block-v0.1.0.yaml"
        new_path = tmp_path / "block-v0.2.0.yaml"
        old_path.write_text(yaml.dump(_block_yaml("0.1.0", old_text)), encoding="utf-8")
        new_path.write_text(yaml.dump(_block_yaml("0.2.0", new_text)), encoding="utf-8")

        diff_mod = _load_module("boilerplate_diff")
        report = diff_mod.diff_blocks(old_path, new_path)

        # Must be a non-empty Markdown string
        assert isinstance(report, str) and len(report) > 0, (
            "diff_blocks must return a non-empty string"
        )

        # Must contain substantive OR cosmetic annotation
        assert "SUBSTANTIVE" in report or "COSMETIC" in report, (
            f"Expected SUBSTANTIVE or COSMETIC in diff output; got:\n{report}"
        )

        # The two texts differ substantially — should be SUBSTANTIVE
        assert "SUBSTANTIVE" in report, (
            f"Expected SUBSTANTIVE annotation for a major text revision;\ngot:\n{report}"
        )

        # Must contain a diff section
        assert "```diff" in report, (
            "Expected a fenced ```diff code block in the output"
        )


# ---------------------------------------------------------------------------
# Test 8: retrieve() updates usage_count and last_used_at (library-API write-through)
# ---------------------------------------------------------------------------

class TestRetrieverWriteThrough:
    def test_retrieve_updates_usage_count_and_last_used_at(self, tmp_path: Path) -> None:
        """Library-API retrieve() must update usage_count and last_used_at on disk."""
        src = SAMPLE_LIBRARY / "capacity.yaml"
        dst = tmp_path / "capacity.yaml"
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

        before = yaml.safe_load(dst.read_text(encoding="utf-8"))
        initial_count = before["usage_count"]
        initial_last_used = before.get("last_used_at")

        retriever = _load_module("boilerplate_retriever")
        text, path = retriever.retrieve(tmp_path, tag="capacity")

        assert text, "Expected non-empty text from retrieve()"
        assert path is not None

        after = yaml.safe_load(dst.read_text(encoding="utf-8"))
        assert after["usage_count"] == initial_count + 1, (
            f"Expected usage_count {initial_count + 1}, got {after['usage_count']}"
        )
        assert after["last_used_at"] != initial_last_used, (
            f"Expected last_used_at to be updated from {initial_last_used!r}"
        )

    def test_retrieve_record_use_false_does_not_mutate(self, tmp_path: Path) -> None:
        """retrieve(record_use=False) must NOT update usage_count or last_used_at."""
        src = SAMPLE_LIBRARY / "capacity.yaml"
        dst = tmp_path / "capacity.yaml"
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

        before_text = dst.read_text(encoding="utf-8")

        retriever = _load_module("boilerplate_retriever")
        text, path = retriever.retrieve(tmp_path, tag="capacity", record_use=False)

        assert text, "Expected non-empty text from retrieve()"
        assert dst.read_text(encoding="utf-8") == before_text, (
            "retrieve(record_use=False) must not modify the YAML file"
        )


# ---------------------------------------------------------------------------
# Test 7: extractor assigns tags from content heuristics
# ---------------------------------------------------------------------------

class TestExtractorTagAssignment:
    def test_extractor_assigns_tags_from_content(self, tmp_path: Path) -> None:
        """A paragraph mentioning '501(c)(3) status, 8 years of operation,
        audited financials' should produce a block tagged financial_health."""

        financial_para = (
            "Harborline Community Services holds 501c3 status and has maintained "
            "audited financials for eight years of operation. Our annual independent "
            "audit has received an unmodified opinion every year since our founding. "
            "We maintain a diversified revenue mix with a 90-day operating reserve "
            "and an annual operating budget reflecting strong financial health "
            "across government contracts foundation grants and individual donors."
        )

        corpus_dir = tmp_path / "corpus"
        corpus_dir.mkdir()

        # Two files share the financial paragraph so it's clustered
        for i in (1, 2):
            (corpus_dir / f"proposal-{i:02d}.md").write_text(
                f"# Proposal {i}\n\n{financial_para}\n\nUnique content for proposal {i} only.",
                encoding="utf-8",
            )

        extractor = _load_module("boilerplate_extractor")
        blocks = extractor.extract(corpus_dir, min_occurrences=2)

        assert blocks, "Expected at least one block to be extracted"

        all_tags: list[str] = []
        for block in blocks:
            all_tags.extend(block.get("tags", []))

        assert "financial_health" in all_tags, (
            f"Expected 'financial_health' tag in extracted blocks; "
            f"got all tags: {all_tags}"
        )
