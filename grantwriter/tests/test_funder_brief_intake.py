"""test_funder_brief_intake.py — Tests for the funder-brief-intake skill.

Tests:
    1. test_outreach_envelope_validates_sample
    2. test_emit_produces_briefs_for_live_candidates_only
    3. test_emitted_brief_validates_against_schema
    4. test_bucket_order_preserved_in_index
    5. test_sidebar_captures_non_live_candidates
    6. test_funder_profile_stub_written_when_absent
    7. test_funder_profile_not_overwritten_when_present
    8. test_tone_seed_provenance_carries_fetched_url
    9. test_path_traversal_rejected
   10. test_examples_are_deterministic
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft7Validator, FormatChecker

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = PLUGIN_ROOT / "skills" / "funder-brief-intake"
SCRIPTS_DIR = SKILL_DIR / "scripts"
EXAMPLES_DIR = SKILL_DIR / "examples"
SCHEMAS_DIR = PLUGIN_ROOT / "schemas"
SAMPLE_OKB = PLUGIN_ROOT / "skills" / "organizational-knowledge-base" / "examples" / "sample-okb"

ENVELOPE_SCHEMA = SCHEMAS_DIR / "outreach_envelope.schema.json"
BRIEF_SCHEMA = SCHEMAS_DIR / "outreach_writing_brief.schema.json"
OKB_ENTITY_SCHEMA = SCHEMAS_DIR / "okb_entity.schema.json"

VALIDATOR = SCRIPTS_DIR / "outreach_envelope_validate.py"
EMITTER = SCRIPTS_DIR / "writing_brief_emit.py"
BUILD_EXAMPLES = SCRIPTS_DIR / "_build_examples.py"

SAMPLE_ENVELOPE = EXAMPLES_DIR / "sample-outreach-envelope.json"
SAMPLE_BRIEF = EXAMPLES_DIR / "sample-writing-brief.json"

FIXED_NOW_ISO = "2026-05-09T12:00:00Z"


def _run(script: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *args],
        capture_output=True,
        text=True,
    )


def _load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _fresh_okb(tmp_path: Path) -> Path:
    """Copy sample-okb into tmp_path so writes don't pollute the real fixture."""
    dst = tmp_path / "okb"
    shutil.copytree(SAMPLE_OKB, dst)
    return dst


@pytest.fixture(scope="session")
def envelope_schema() -> dict:
    return _load_json(ENVELOPE_SCHEMA)


@pytest.fixture(scope="session")
def brief_schema() -> dict:
    return _load_json(BRIEF_SCHEMA)


@pytest.fixture(scope="session")
def okb_entity_schema() -> dict:
    return _load_json(OKB_ENTITY_SCHEMA)


# ---------------------------------------------------------------------------
# 1. Envelope sample validates
# ---------------------------------------------------------------------------


def test_outreach_envelope_validates_sample(envelope_schema):
    """The fixture envelope passes Draft7+FormatChecker validation."""
    instance = _load_json(SAMPLE_ENVELOPE)
    validator = Draft7Validator(envelope_schema, format_checker=FormatChecker())
    errors = list(validator.iter_errors(instance))
    assert errors == [], "\n".join(
        f"  {list(e.absolute_path)}: {e.message}" for e in errors
    )


# ---------------------------------------------------------------------------
# 2. Emitter produces briefs only for live/uninformative candidates
# ---------------------------------------------------------------------------


def test_emit_produces_briefs_for_live_candidates_only(tmp_path):
    """The sample envelope yields one brief (the live candidate); two go to sidebar."""
    okb = _fresh_okb(tmp_path)
    result = _run(EMITTER, str(SAMPLE_ENVELOPE), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, f"emit failed: {result.stderr}\n{result.stdout}"

    funders = okb / "funders"
    brief_files = sorted(p.name for p in funders.glob("*-outreach-brief.json"))
    assert brief_files == ["133957070-outreach-brief.json"], (
        f"expected one brief for the live candidate, got {brief_files}"
    )


# ---------------------------------------------------------------------------
# 3. Emitted brief validates against the brief schema
# ---------------------------------------------------------------------------


def test_emitted_brief_validates_against_schema(tmp_path, brief_schema):
    """Every emitted brief passes Draft7+FormatChecker validation."""
    okb = _fresh_okb(tmp_path)
    result = _run(EMITTER, str(SAMPLE_ENVELOPE), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, result.stderr

    validator = Draft7Validator(brief_schema, format_checker=FormatChecker())
    for brief_file in (okb / "funders").glob("*-outreach-brief.json"):
        instance = _load_json(brief_file)
        errors = list(validator.iter_errors(instance))
        assert errors == [], (
            f"{brief_file.name} invalid:\n"
            + "\n".join(f"  {list(e.absolute_path)}: {e.message}" for e in errors)
        )


# ---------------------------------------------------------------------------
# 4. Bucket-ordered index respects precedence + score-desc
# ---------------------------------------------------------------------------


def test_bucket_order_preserved_in_index(tmp_path):
    """The index entries are sorted by bucket precedence then by score descending."""
    okb = _fresh_okb(tmp_path)
    # Construct a multi-candidate envelope spanning several buckets to exercise sort.
    base = _load_json(SAMPLE_ENVELOPE)
    live_template = base["candidates"][0]

    def make(ein: str, bucket: str, score: float) -> dict:
        c = json.loads(json.dumps(live_template))  # deep copy
        c["ein"] = ein
        c["structural_match"]["score"] = score
        c["web_enrichment"]["deadline_bucket"] = bucket
        return c

    base["candidates"] = [
        make("111111111", "open_90d_plus", 0.40),
        make("222222222", "open_within_30d", 0.60),
        make("333333333", "open_within_30d", 0.85),
        make("444444444", "rolling", 0.95),
    ]
    envelope_path = tmp_path / "multi.json"
    envelope_path.write_text(json.dumps(base), encoding="utf-8")

    result = _run(EMITTER, str(envelope_path), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, result.stderr

    index = _load_json(okb / "funders" / "_outreach-index.json")
    eins = [e["ein"] for e in index["entries"]]
    # Expected order: open_within_30d (0.85, 0.60), open_90d_plus (0.40), rolling (0.95)
    assert eins == ["333333333", "222222222", "111111111", "444444444"], eins


# ---------------------------------------------------------------------------
# 5. Sidebar captures every non-live candidate; never drops
# ---------------------------------------------------------------------------


def test_sidebar_captures_non_live_candidates(tmp_path):
    """dead and not_yet_fetched candidates appear in the sidebar with reason text."""
    okb = _fresh_okb(tmp_path)
    result = _run(EMITTER, str(SAMPLE_ENVELOPE), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, result.stderr

    sidebar = _load_json(okb / "funders" / "_outreach-sidebar.json")
    eins_by_status = {e["ein"]: e["url_status"] for e in sidebar["entries"]}
    assert eins_by_status == {"237192256": "not_yet_fetched", "352013140": "dead"}
    for entry in sidebar["entries"]:
        assert entry["reason"], f"sidebar entry for {entry['ein']} missing reason"


# ---------------------------------------------------------------------------
# 6. FunderProfile stub written when no existing file
# ---------------------------------------------------------------------------


def test_funder_profile_stub_written_when_absent(tmp_path, okb_entity_schema):
    """A new EIN gets a stub at <ein>.yaml that validates as a FunderProfile."""
    okb = _fresh_okb(tmp_path)
    target_ein = "133957070"
    stub_path = okb / "funders" / f"{target_ein}.yaml"
    assert not stub_path.exists(), "preconditions: stub should not exist before run"

    result = _run(EMITTER, str(SAMPLE_ENVELOPE), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, result.stderr
    assert stub_path.exists(), "stub was not written"

    stub = yaml.safe_load(stub_path.read_text(encoding="utf-8"))
    validator = Draft7Validator(okb_entity_schema, format_checker=FormatChecker())
    errors = list(validator.iter_errors(stub))
    assert errors == [], "\n".join(
        f"  {list(e.absolute_path)}: {e.message}" for e in errors
    )
    assert stub["type"] == "FunderProfile"
    assert stub["id"] == f"ein:{target_ein}"


# ---------------------------------------------------------------------------
# 7. Existing profile preserved
# ---------------------------------------------------------------------------


def test_funder_profile_not_overwritten_when_present(tmp_path):
    """An existing <ein>.yaml is left untouched (mtime unchanged)."""
    okb = _fresh_okb(tmp_path)
    target_ein = "133957070"
    existing = okb / "funders" / f"{target_ein}.yaml"
    existing.write_text("id: pre-existing\ntype: FunderProfile\n", encoding="utf-8")
    before_mtime = existing.stat().st_mtime_ns
    before_text = existing.read_text(encoding="utf-8")

    result = _run(EMITTER, str(SAMPLE_ENVELOPE), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, result.stderr

    assert existing.read_text(encoding="utf-8") == before_text, "existing file content changed"
    assert existing.stat().st_mtime_ns == before_mtime, "existing file mtime changed"


# ---------------------------------------------------------------------------
# 8a. required_sections_complete distinguishes homepage-only-fetch from genuine empty
# ---------------------------------------------------------------------------


def test_required_sections_complete_distinguishes_homepage_fetch(tmp_path):
    """live + empty required_content -> complete=False; uninformative + empty -> True; non-empty -> True."""
    okb = _fresh_okb(tmp_path)
    base = _load_json(SAMPLE_ENVELOPE)
    live_template = base["candidates"][0]

    def make(ein: str, url_status: str, required: list[str]) -> dict:
        c = json.loads(json.dumps(live_template))
        c["ein"] = ein
        c["web_enrichment"]["url_status"] = url_status
        c["web_enrichment"]["submission"]["required_content"] = required
        return c

    base["candidates"] = [
        make("111000001", "live", []),                       # homepage-only fetch
        make("111000002", "live", ["LOI (2 pages)"]),        # full disclosure
        make("111000003", "uninformative", []),              # page genuinely silent
    ]
    envelope_path = tmp_path / "scope.json"
    envelope_path.write_text(json.dumps(base), encoding="utf-8")

    result = _run(EMITTER, str(envelope_path), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, result.stderr

    funders = okb / "funders"
    flag_by_ein = {}
    for path in funders.glob("*-outreach-brief.json"):
        b = _load_json(path)
        flag_by_ein[b["funder_ein"]] = b["writing_slots"]["required_sections_complete"]

    assert flag_by_ein == {
        "111000001": False,
        "111000002": True,
        "111000003": True,
    }, flag_by_ein


# ---------------------------------------------------------------------------
# 8b. rev-2: program-calibrated ask, application path, and submit_by projection
# ---------------------------------------------------------------------------


def test_suggested_ask_and_application_path_projected():
    """The live brief carries the upstream ask + path verbatim; submit_by is the path window."""
    brief = _load_json(SAMPLE_BRIEF)

    assert brief["relationship_status"] == "existing"

    ask = brief["suggested_ask"]
    assert ask is not None
    assert ask["amount"] == 50000, "ask must be the selected program cap, not annual giving"
    assert ask["target_programs"] == ["Community Wellness Grants"]
    assert ask["is_current_cycle_open"] is True

    path = brief["application_path"]
    assert path["program_name"] == "Community Wellness Grants"
    assert path["status"] == "open"

    # submit_by is derived from application_path.window (an ISO date), not a deadlines[] scan.
    assert brief["submit_by"] == "2026-09-15"


def test_none_fit_programs_retained_as_context():
    """NONE-fit programs stay in the brief's program menu as context (rev-2 instruction)."""
    brief = _load_json(SAMPLE_BRIEF)
    by_name = {p["program_name"]: p for p in brief["programs"]}

    assert by_name["Community Wellness Grants"]["mission_fit"] == "STRONG"
    # Off-mission programs are not dropped — the drafter must see the full menu.
    assert by_name["Capital Facilities Fund"]["mission_fit"] == "NONE"
    assert by_name["Youth Arts Mini-Grants"]["mission_fit"] == "NONE"
    assert by_name["Youth Arts Mini-Grants"]["status"] == "closed_until"
    # A closed_until program keeps its reopen date for next-cycle planning.
    assert by_name["Youth Arts Mini-Grants"]["reopens"] == "2027 cycle (date TBA)"


def test_submit_by_is_null_for_descriptive_window():
    """submit_by_from_path returns None when application_path.window is not an exact ISO date."""
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    from _outreach_utils import submit_by_from_path

    # ISO date -> carried through.
    iso = {"application_path": {"window": "2026-09-15", "status": "open"}}
    assert submit_by_from_path(iso) == "2026-09-15"

    # Descriptive window -> None (must not leak a non-ISO string into submit_by).
    descriptive = {"application_path": {"window": "Q3 2026", "status": "open"}}
    assert submit_by_from_path(descriptive) is None

    # Rolling cycle with a null window -> None.
    rolling = {"application_path": {"window": None, "status": "rolling"}}
    assert submit_by_from_path(rolling) is None

    # No application_path at all -> None.
    assert submit_by_from_path({"application_path": None}) is None


def test_no_fitting_program_yields_null_ask(tmp_path, brief_schema):
    """A live candidate with no fitting program emits null ask/path, null submit_by — and validates."""
    okb = _fresh_okb(tmp_path)
    base = _load_json(SAMPLE_ENVELOPE)
    cand = json.loads(json.dumps(base["candidates"][0]))
    cand["ein"] = "990000001"
    enr = cand["web_enrichment"]
    # Only off-mission programs survive; the host selected nothing.
    enr["programs"] = [p for p in enr["programs"] if p["mission_fit"] == "NONE"]
    enr["suggested_realistic_ask"] = None
    enr["application_path"] = None
    enr["deadline_bucket"] = "recently_closed"
    base["candidates"] = [cand]

    envelope_path = tmp_path / "no-fit.json"
    envelope_path.write_text(json.dumps(base), encoding="utf-8")
    result = _run(EMITTER, str(envelope_path), "--okb-root", str(okb), "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 0, result.stderr

    brief = _load_json(okb / "funders" / "990000001-outreach-brief.json")
    assert brief["suggested_ask"] is None
    assert brief["application_path"] is None
    assert brief["submit_by"] is None
    assert [p["mission_fit"] for p in brief["programs"]] == ["NONE", "NONE"]

    validator = Draft7Validator(brief_schema, format_checker=FormatChecker())
    assert list(validator.iter_errors(brief)) == []


# ---------------------------------------------------------------------------
# 8. tone_seed.corpus_sources[0] carries fetched_url + fetched_at verbatim
# ---------------------------------------------------------------------------


def test_tone_seed_provenance_carries_fetched_url():
    """The emitted live-candidate brief's tone_seed corpus_sources[0] equals upstream fetched_url."""
    envelope = _load_json(SAMPLE_ENVELOPE)
    live = envelope["candidates"][0]
    expected_url = live["web_enrichment"]["fetched_url"]
    expected_at = live["web_enrichment"]["fetched_at"]

    brief = _load_json(SAMPLE_BRIEF)
    sources = brief["tone_seed"]["corpus_sources"]
    assert len(sources) == 1, sources
    assert sources[0]["type"] == "published_priorities"
    assert sources[0]["path_or_url"] == expected_url
    assert sources[0]["retrieved_at"] == expected_at
    assert brief["provenance"]["fetched_url"] == expected_url
    assert brief["provenance"]["fetched_at"] == expected_at


# ---------------------------------------------------------------------------
# 9. Path traversal rejected on --okb-root
# ---------------------------------------------------------------------------


def test_path_traversal_rejected(tmp_path):
    """An --okb-root containing '..' segments is refused before any write occurs."""
    okb = _fresh_okb(tmp_path)
    bad_root = f"{okb}/../okb"  # contains '..'
    result = _run(EMITTER, str(SAMPLE_ENVELOPE), "--okb-root", bad_root, "--now-iso", FIXED_NOW_ISO)
    assert result.returncode == 1, (
        f"expected exit 1 on '..' segments, got {result.returncode}\n{result.stdout}\n{result.stderr}"
    )
    assert "'..'" in result.stderr, f"expected '..' rejection in stderr, got: {result.stderr}"


# ---------------------------------------------------------------------------
# 10. Examples are deterministic
# ---------------------------------------------------------------------------


def test_examples_are_deterministic(tmp_path):
    """Running _build_examples.py twice produces byte-identical fixtures."""

    def hash_examples() -> dict[str, str]:
        return {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(EXAMPLES_DIR.iterdir())
            if p.is_file()
        }

    before = hash_examples()
    result = _run(BUILD_EXAMPLES)
    assert result.returncode == 0, result.stderr
    after = hash_examples()
    assert before == after, (
        "fixture regeneration is not deterministic; diffs:\n"
        + "\n".join(f"  {k}: {before.get(k)} -> {after.get(k)}" for k in set(before) | set(after) if before.get(k) != after.get(k))
    )
