from pathlib import Path
import json
import pytest
from jsonschema import Draft7Validator

SCHEMAS_DIR = Path(__file__).resolve().parents[1] / "schemas"

SCHEMA_FILES = sorted(SCHEMAS_DIR.glob("*.schema.json"))

@pytest.mark.parametrize("schema_path", SCHEMA_FILES, ids=lambda p: p.name)
def test_schema_is_valid_draft7(schema_path: Path) -> None:
    with schema_path.open() as fh:
        schema = json.load(fh)
    Draft7Validator.check_schema(schema)
    assert schema["$schema"] == "http://json-schema.org/draft-07/schema#"
    assert schema["type"] == "object"
    has_closed_root = schema.get("additionalProperties") is False
    has_discriminated_union = "oneOf" in schema
    assert has_closed_root or has_discriminated_union, \
        f"{schema_path.name} must either close the root with additionalProperties:false or use oneOf"
    assert "$id" in schema
    assert "title" in schema


def test_all_schemas_present() -> None:
    expected = {
        "requirements_map.schema.json",
        "okb_entity.schema.json",
        "section_draft.schema.json",
        "logic_model.schema.json",
        "budget_narrative.schema.json",
        "review_memo.schema.json",
        "compliance_report.schema.json",
        "measurement_plan.schema.json",
        "boilerplate_block.schema.json",
        "consistency_report.schema.json",
        "deidentification_log.schema.json",
        "disclosure_log.schema.json",
        "voice_brief.schema.json",
        "outreach_envelope.schema.json",
        "outreach_writing_brief.schema.json",
    }
    actual = {p.name for p in SCHEMA_FILES}
    assert actual == expected
