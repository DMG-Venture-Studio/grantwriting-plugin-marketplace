"""validate_plugin.py — grantwriter plugin manifest validator.

CLI: uv run python scripts/validate_plugin.py [--plugin-root PATH]
Exit 0 = all checks pass; exit 1 = one or more findings.
Each finding: FAIL: <relative-path>: <reason>
Final line:   PASS: <N> skills, <M> agents, <K> commands
           or FAIL: <total> findings
"""
import argparse
import ast
import json
import re
import sys
from pathlib import Path

SKILLS = [
    "rfp-analysis", "organizational-knowledge-base", "proposal-drafting",
    "logic-model-toc", "budget-narrative", "funder-tone-adaptation",
    "peer-review-simulation", "compliance-reporting", "outcome-framework-design",
    "boilerplate-management", "consistency-check", "pii-deidentification",
    "funder-policy-compliance", "funder-brief-intake",
]
AGENTS = [
    "grant-drafting-agent", "compliance-reporting-agent", "boilerplate-curator-agent",
    "proposal-reviewer-agent", "plugin-validator", "skill-reviewer",
]
COMMANDS = [
    "new", "extract", "draft", "review", "logic-model", "budget-narrative",
    "adapt", "consistency", "boilerplate", "disclosure", "report", "deidentify", "create",
]
REQUIRED_PLUGIN_KEYS = {
    "name", "version", "description", "author", "category",
    "subcategories", "reuses_skills", "requires", "safety_label",
}
REQUIRED_REUSES = {"docx", "xlsx", "pptx", "pdf"}
REQUIRED_SAFETY_KEYS = {
    "pii_handling", "data_residency", "training_on_your_data",
    "funder_policy_compliance", "not_compliant_with", "audit_log_emitted",
}
REF_PATTERN = re.compile(r'`((?:references|scripts|examples)/[^`]+\.(?:md|py|json|xlsx|docx|csv|pdf|jsonl|yaml|yml|sh|txt))`')


def rp(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return str(path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate grantwriter plugin manifest.")
    parser.add_argument("--plugin-root", type=Path, default=None)
    args = parser.parse_args()
    root = (Path(__file__).resolve().parent.parent
            if args.plugin_root is None else Path(args.plugin_root).resolve())

    findings: list[str] = []

    def fail(path: str, reason: str) -> None:
        findings.append(f"FAIL: {path}: {reason}")

    # 1. plugin.json exists and parses
    pj = root / ".claude-plugin" / "plugin.json"
    pj_r = rp(root, pj)
    data: dict = {}
    if not pj.exists():
        fail(pj_r, "file does not exist")
    else:
        try:
            data = json.loads(pj.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            fail(pj_r, f"JSON parse error: {e}")

    # 2. Required top-level keys
    if data:
        for k in sorted(REQUIRED_PLUGIN_KEYS - set(data)):
            fail(pj_r, f"missing required key: {k!r}")

    # 3. author object with name + email
    if data:
        author = data.get("author")
        if not isinstance(author, dict):
            fail(pj_r, "author must be an object")
        else:
            for k in ("name", "email"):
                if k not in author:
                    fail(pj_r, f"author missing key: {k!r}")

    # 4. reuses_skills contains required formats
    if data:
        reuses = data.get("reuses_skills", [])
        if not isinstance(reuses, list):
            fail(pj_r, "reuses_skills must be a list")
        else:
            for item in sorted(REQUIRED_REUSES - set(reuses)):
                fail(pj_r, f"reuses_skills missing: {item!r}")

    # 5. safety_label required keys
    if data:
        safety = data.get("safety_label", {})
        if not isinstance(safety, dict):
            fail(pj_r, "safety_label must be an object")
        else:
            for k in sorted(REQUIRED_SAFETY_KEYS - set(safety)):
                fail(pj_r, f"safety_label missing key: {k!r}")

    # 6. Named skills have SKILL.md
    for name in SKILLS:
        f = root / "skills" / name / "SKILL.md"
        if not f.exists():
            fail(rp(root, f), "SKILL.md does not exist")

    # 7. Named agents have agents/<name>.md
    for name in AGENTS:
        f = root / "agents" / f"{name}.md"
        if not f.exists():
            fail(rp(root, f), "agent file does not exist")

    # 8. Named commands have commands/<name>.md
    for name in COMMANDS:
        f = root / "commands" / f"{name}.md"
        if not f.exists():
            fail(rp(root, f), "command file does not exist")

    # 9. hooks/hooks.json exists and parses
    hj = root / "hooks" / "hooks.json"
    hj_r = rp(root, hj)
    if not hj.exists():
        fail(hj_r, "hooks/hooks.json does not exist; created in Phase 8")
    else:
        try:
            json.loads(hj.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            fail(hj_r, f"JSON parse error: {e}")

    # 10. SKILL.md body references resolve to files on disk
    for skill_md in sorted((root / "skills").glob("*/SKILL.md")):
        body = skill_md.read_text(encoding="utf-8")
        skill_dir = skill_md.parent
        for m in REF_PATTERN.finditer(body):
            ref = m.group(1)
            if not (skill_dir / ref).exists() and not (root / ref).exists():
                fail(rp(root, skill_md), f"referenced file not found: {ref!r}")

    # 11. Skill scripts/*.py parse as Python
    for py in sorted((root / "skills").glob("*/scripts/*.py")):
        try:
            ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
        except SyntaxError as e:
            fail(rp(root, py), f"Python syntax error: {e}")

    # Summary
    n_skills = sum(1 for s in SKILLS if (root / "skills" / s / "SKILL.md").exists())
    n_agents = sum(1 for a in AGENTS if (root / "agents" / f"{a}.md").exists())
    n_cmds = sum(1 for c in COMMANDS if (root / "commands" / f"{c}.md").exists())

    for line in findings:
        print(line)

    if findings:
        print(f"FAIL_SUMMARY: {len(findings)} findings")
        return 1
    print(f"PASS: {n_skills} skills, {n_agents} agents, {n_cmds} commands")
    return 0


if __name__ == "__main__":
    sys.exit(main())
