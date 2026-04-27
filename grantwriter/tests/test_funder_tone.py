"""test_funder_tone.py — Tests for the funder-tone-adaptation skill.

Tests:
  1. test_corpus_indexer_emits_top_terms
  2. test_corpus_indexer_handles_empty_dir
  3. test_tone_shift_diff_emits_readable_diff
  4. test_tone_shift_diff_flags_preserve_claims_violation
  5. test_tone_shift_diff_passes_when_claims_preserved
  6. test_voice_brief_validates_against_schema
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
import jsonschema

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "funder-tone-adaptation"
SCRIPTS_DIR = SKILL_DIR / "scripts"

CORPUS_INDEXER = SCRIPTS_DIR / "funder_corpus_indexer.py"
TONE_DIFF = SCRIPTS_DIR / "tone_shift_diff.py"

VOICE_BRIEF_FORD = SKILL_DIR / "examples" / "voice-brief-ford.md"
SCHEMA_PATH = PLUGIN_ROOT / "schemas" / "voice_brief.schema.json"


def _run(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["uv", "run", "python", *args],
        capture_output=True,
        text=True,
        cwd=str(cwd or PLUGIN_ROOT),
    )


# ---------------------------------------------------------------------------
# Test 1: corpus_indexer emits top_terms
# ---------------------------------------------------------------------------

class TestCorpusIndexer:
    def test_corpus_indexer_emits_top_terms(self, tmp_path: Path) -> None:
        """funder_corpus_indexer.py reads .md files and emits top_terms with frequency > 0."""
        corpus = tmp_path / "corpus"
        corpus.mkdir()

        # Write two small documents with repeated terms
        (corpus / "doc1.md").write_text(
            "Harborline Community Services strengthens families and individuals. "
            "We provide equity-centered services that build community power. "
            "Our programs serve 1,200 families navigating structural barriers. "
            "Equity-centered service design is at the heart of our work."
        )
        (corpus / "doc2.md").write_text(
            "Structural inequality affects families and communities. "
            "Community power-building is central to systems change. "
            "Equity requires investment in families and youth. "
            "Our equity-centered approach addresses community needs directly."
        )

        out = tmp_path / "index.json"
        result = _run(str(CORPUS_INDEXER), "--in", str(corpus), "--out", str(out))

        assert result.returncode == 0, (
            f"funder_corpus_indexer.py exited {result.returncode}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert out.exists(), "Output JSON was not created."

        data = json.loads(out.read_text())

        # top_terms must be a list of {term, frequency} objects
        assert "top_terms" in data, "Missing 'top_terms' key"
        top_terms = data["top_terms"]
        assert isinstance(top_terms, list), "top_terms must be a list"
        assert len(top_terms) > 0, "Expected at least one top term"

        for entry in top_terms:
            assert "term" in entry, f"top_terms entry missing 'term': {entry}"
            assert "frequency" in entry, f"top_terms entry missing 'frequency': {entry}"
            assert entry["frequency"] > 0, f"frequency must be > 0: {entry}"

        # sentence_length_stats must be present with required keys
        assert "sentence_length_stats" in data, "Missing 'sentence_length_stats'"
        stats = data["sentence_length_stats"]
        for key in ("mean", "median"):
            assert key in stats, f"sentence_length_stats missing '{key}'"
            assert isinstance(stats[key], (int, float)), f"'{key}' must be numeric"

        # corpus_size_words and n_documents
        assert data.get("n_documents") == 2, (
            f"Expected n_documents=2, got {data.get('n_documents')}"
        )
        assert data.get("corpus_size_words", 0) > 0, "corpus_size_words must be > 0"

        # 'equity' or 'families' should appear in top terms (both occur 3+ times)
        term_names = {e["term"] for e in top_terms}
        assert any(t in term_names for t in ("equity", "families", "community")), (
            f"Expected a high-frequency term in top_terms; got: {sorted(term_names)[:10]}"
        )

    # ---------------------------------------------------------------------------
    # Test 2: empty corpus
    # ---------------------------------------------------------------------------

    def test_corpus_indexer_handles_empty_dir(self, tmp_path: Path) -> None:
        """Empty corpus dir exits 0 with top_terms: [] and no crash."""
        corpus = tmp_path / "empty_corpus"
        corpus.mkdir()
        out = tmp_path / "empty_index.json"

        result = _run(str(CORPUS_INDEXER), "--in", str(corpus), "--out", str(out))

        assert result.returncode == 0, (
            f"Expected exit 0 for empty corpus, got {result.returncode}\n"
            f"stderr: {result.stderr}"
        )
        assert out.exists(), "Output JSON was not created."

        data = json.loads(out.read_text())
        assert data["top_terms"] == [], (
            f"Expected top_terms=[] for empty corpus, got: {data['top_terms']}"
        )
        assert data.get("n_documents") == 0, (
            f"Expected n_documents=0, got {data.get('n_documents')}"
        )


# ---------------------------------------------------------------------------
# Test 3: tone_shift_diff emits readable Markdown diff
# ---------------------------------------------------------------------------

class TestToneShiftDiff:
    def test_tone_shift_diff_emits_readable_diff(self, tmp_path: Path) -> None:
        """tone_shift_diff.py produces a Markdown diff with line-by-line changes."""
        before = tmp_path / "before.md"
        after = tmp_path / "after.md"
        out = tmp_path / "diff.md"

        before.write_text(
            "Harborline serves at-risk youth and disadvantaged families in Port Crestwood. "
            "We provide direct services to 850 individuals experiencing poverty."
        )
        after.write_text(
            "Harborline serves youth navigating structural barriers and families "
            "building economic stability in Port Crestwood. "
            "We provide equity-centered support to 850 individuals navigating poverty."
        )

        result = _run(str(TONE_DIFF), "--before", str(before), "--after", str(after), "--out", str(out))

        assert result.returncode == 0, (
            f"tone_shift_diff.py exited {result.returncode}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert out.exists(), "Diff output file was not created."

        diff_text = out.read_text()
        assert len(diff_text) > 0, "Diff output is empty."
        # Must contain Markdown heading
        assert "#" in diff_text, "Expected Markdown heading in diff output."
        # Must contain diff markers or a 'changes' section
        assert "BEFORE" in diff_text or "AFTER" in diff_text or "diff" in diff_text.lower(), (
            "Expected diff content referencing BEFORE/AFTER files."
        )

    # ---------------------------------------------------------------------------
    # Test 4: claims dropped — exit 1 with annotation
    # ---------------------------------------------------------------------------

    def test_tone_shift_diff_flags_preserve_claims_violation(self, tmp_path: Path) -> None:
        """Dropped [CLAIM: ...] annotation causes WARNING annotation and exit 1 with --strict-claims."""
        before = tmp_path / "before_claim.md"
        after = tmp_path / "after_no_claim.md"
        out = tmp_path / "diff_claim.md"

        before.write_text(
            "We served [CLAIM: served 1,200 families] through our housing navigation program. "
            "Outcomes improved significantly across all metrics."
        )
        # after deliberately drops the claim
        after.write_text(
            "We provided housing navigation services to families in our community. "
            "Outcomes improved significantly across all metrics."
        )

        result = _run(
            str(TONE_DIFF),
            "--before", str(before),
            "--after", str(after),
            "--out", str(out),
            "--strict-claims",
        )

        assert result.returncode == 1, (
            f"Expected exit 1 when claim dropped with --strict-claims, "
            f"got {result.returncode}\nstdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert out.exists(), "Diff output file was not created."

        diff_text = out.read_text()
        assert "WARNING: claim dropped" in diff_text, (
            f"Expected 'WARNING: claim dropped' annotation in diff output:\n{diff_text}"
        )
        # The dropped claim text should appear in the warning
        assert "1,200 families" in diff_text or "served 1,200 families" in diff_text, (
            f"Expected the dropped claim text in diff output:\n{diff_text}"
        )

    # ---------------------------------------------------------------------------
    # Test 5: claims preserved — exit 0
    # ---------------------------------------------------------------------------

    def test_tone_shift_diff_passes_when_claims_preserved(self, tmp_path: Path) -> None:
        """Claims present in both BEFORE and AFTER — exit 0 even with --strict-claims."""
        before = tmp_path / "before_kept.md"
        after = tmp_path / "after_kept.md"
        out = tmp_path / "diff_kept.md"

        before.write_text(
            "We served [CLAIM: served 1,200 families] through our housing navigation program. "
            "This demonstrates our capacity to provide equity-centered services."
        )
        # after preserves the claim text
        after.write_text(
            "Through our housing navigation program, we served 1,200 families "
            "with equity-centered, community-responsive services. "
            "This work demonstrates our deep capacity and commitment to structural change."
        )

        result = _run(
            str(TONE_DIFF),
            "--before", str(before),
            "--after", str(after),
            "--out", str(out),
            "--strict-claims",
        )

        assert result.returncode == 0, (
            f"Expected exit 0 when claims preserved, got {result.returncode}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
        assert out.exists(), "Diff output file was not created."

        diff_text = out.read_text()
        # No dropped-claim warnings expected
        assert "WARNING: claim dropped" not in diff_text, (
            f"Unexpected 'WARNING: claim dropped' in diff output:\n{diff_text}"
        )


# ---------------------------------------------------------------------------
# Test 6: voice_brief_ford YAML frontmatter validates against schema
# ---------------------------------------------------------------------------

class TestVoiceBriefSchema:
    def test_voice_brief_validates_against_schema(self) -> None:
        """voice-brief-ford.md YAML frontmatter validates against voice_brief.schema.json."""
        assert VOICE_BRIEF_FORD.exists(), f"voice-brief-ford.md not found at {VOICE_BRIEF_FORD}"
        assert SCHEMA_PATH.exists(), f"voice_brief.schema.json not found at {SCHEMA_PATH}"

        text = VOICE_BRIEF_FORD.read_text(encoding="utf-8")

        # Extract YAML frontmatter between --- delimiters
        if not text.startswith("---"):
            pytest.fail("voice-brief-ford.md does not have YAML frontmatter (no leading ---)")

        end = text.find("\n---", 3)
        if end == -1:
            pytest.fail("voice-brief-ford.md frontmatter is not closed with ---")

        yaml_block = text[3:end]
        try:
            frontmatter = yaml.safe_load(yaml_block)
        except yaml.YAMLError as e:
            pytest.fail(f"YAML parse error in voice-brief-ford.md frontmatter: {e}")

        assert isinstance(frontmatter, dict), "Frontmatter must be a YAML mapping."

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

        try:
            jsonschema.validate(instance=frontmatter, schema=schema)
        except jsonschema.ValidationError as e:
            pytest.fail(
                f"voice-brief-ford.md frontmatter failed schema validation:\n"
                f"  Path: {' -> '.join(str(p) for p in e.absolute_path)}\n"
                f"  Message: {e.message}"
            )
