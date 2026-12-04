from __future__ import annotations

from conftest import load_tool_module

VALID_BODY = """
# Summary

Pending.
"""

MINIMAL_FM = """---
id: "{id}"
title: "Valid finding"
fingerprint: ""
status: "{status}"
confidence: "LOW"
goal: ""
standard:
  doc: ""
  heading: ""
  decision: ""
locations: []
symbols: []
allowance:
  fallback: ""
  generator: ""
  named_consumer: ""
check:
  kind: ""
  named_by: ""
  command: ""
  confirms_when: ""
  rejects_when: ""
needs_validation:
  blockers: []
  local_check: ""
  owner_check: ""
validation:
  status: "NOT_STARTED"
  methods: []
  evidence_dir: "itemdb/evidence/{id}"
  missing_gate: ""
  summary: ""
remediation:
  status: "{remediation_status}"
  crosses_module_boundary: null
  accepted_by: ""
  accepted_at: ""
  plan_dir: "itemdb/evidence/{id}/plan"
  summary: ""
created_at: "2026-01-01"
updated_at: "2026-01-01"
---
"""


def _fm(
    *,
    id: str = "CB-0001",
    status: str = "PENDING",
    remediation_status: str = "NOT_STARTED",
    goal: str = "",
    extra: str = "",
) -> str:
    text = MINIMAL_FM.format(
        id=id,
        status=status,
        remediation_status=remediation_status,
    )
    text = text.replace('goal: ""', f'goal: "{goal}"', 1)
    if status in ("CONFIRMED", "PLANNED", "NEEDS_VALIDATION"):
        text = text.replace('named_by: ""', 'named_by: "standards/coding-standard.md § Tests"', 1)
        text = text.replace('kind: ""', 'kind: "search"', 1)
    if status in ("CONFIRMED", "PLANNED"):
        text = text.replace('confidence: "LOW"', 'confidence: "CONFIRMED"', 1)
    return text + extra + VALID_BODY


def test_validate_frontmatter_happy_path(tmp_path):
    module = load_tool_module("check_frontmatter", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0001-valid.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(_fm(status="PENDING"), encoding="utf-8")

    errors = module.validate_finding(finding)
    assert errors == []


def test_validate_frontmatter_status_directory_mismatch(tmp_path):
    module = load_tool_module("check_frontmatter_mismatch", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "CONFIRMED" / "CB-0001-valid.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(_fm(status="PENDING"), encoding="utf-8")

    errors = module.validate_finding(finding)
    assert any("status mismatch" in e for e in errors)


def test_validate_frontmatter_planned_requires_accepted_remediation(tmp_path):
    module = load_tool_module("check_frontmatter_planned", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PLANNED" / "CB-0001-planned.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(
        _fm(status="PLANNED", remediation_status="PROPOSED"),
        encoding="utf-8",
    )

    errors = module.validate_finding(finding)
    assert any("requires remediation.status ACCEPTED" in e for e in errors)


def test_validate_frontmatter_planned_requires_plan_readme(tmp_path):
    module = load_tool_module("check_frontmatter_planned_readme", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PLANNED" / "CB-0001-planned.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(
        _fm(status="PLANNED", remediation_status="ACCEPTED"),
        encoding="utf-8",
    )

    errors = module.validate_finding(finding, root=tmp_path)
    assert any("plan/README.md" in e for e in errors)


def test_validate_frontmatter_planned_with_plan_readme_passes(tmp_path):
    module = load_tool_module("check_frontmatter_planned_ok", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PLANNED" / "CB-0001-planned.md"
    finding.parent.mkdir(parents=True)
    plan_dir = tmp_path / "itemdb" / "evidence" / "CB-0001" / "plan"
    plan_dir.mkdir(parents=True)
    (plan_dir / "README.md").write_text("# Plan\n", encoding="utf-8")
    finding.write_text(
        _fm(status="PLANNED", remediation_status="ACCEPTED", goal="safe to change"),
        encoding="utf-8",
    )

    errors = module.validate_finding(finding, root=tmp_path)
    assert errors == []


def test_validate_frontmatter_confirmed_requires_populated_goal(tmp_path):
    module = load_tool_module("check_frontmatter_goal", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "CONFIRMED" / "CB-0001-goal.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(_fm(status="CONFIRMED"), encoding="utf-8")

    errors = module.validate_finding(finding)
    assert any("requires a populated goal" in e for e in errors)


def test_validate_frontmatter_rejects_invalid_goal(tmp_path):
    module = load_tool_module("check_frontmatter_bad_goal", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0001-bad-goal.md"
    finding.parent.mkdir(parents=True)
    text = _fm(status="PENDING").replace('goal: ""', 'goal: "critical"')
    finding.write_text(text, encoding="utf-8")

    errors = module.validate_finding(finding)
    assert any("invalid goal" in e for e in errors)


def test_validate_frontmatter_rejects_invalid_check_kind(tmp_path):
    module = load_tool_module("check_frontmatter_bad_kind", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0001-bad-kind.md"
    finding.parent.mkdir(parents=True)
    text = _fm(status="PENDING").replace('kind: ""', 'kind: "manual"')
    finding.write_text(text, encoding="utf-8")

    errors = module.validate_finding(finding)
    assert any("invalid check.kind" in e for e in errors)


def test_validate_frontmatter_reports_yaml_parse_error(tmp_path):
    module = load_tool_module("check_frontmatter_yaml_error", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0002-invalid-yaml.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(
        """---
id: "CB-0002"
title: "Invalid yaml"
status: "PENDING"
validation:
status: "NOT_STARTED"
  methods: []
---

# Summary

Broken.
""",
        encoding="utf-8",
    )

    errors = module.validate_finding(finding)
    assert len(errors) == 1
    assert "while parsing a block mapping" in errors[0]


def test_validate_rejects_bare_cb_xxxx_filename(tmp_path):
    module = load_tool_module("check_frontmatter_bare_name", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0001.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(_fm(), encoding="utf-8")

    errors = module.validate_finding(finding)
    assert any("bare CB-XXXX.md names are not allowed" in e for e in errors)


def test_validate_accepts_slug_filename(tmp_path):
    module = load_tool_module("check_frontmatter_slug", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0001-some-finding.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(_fm(), encoding="utf-8")

    errors = module.validate_finding(finding)
    assert errors == []


def test_validate_rejects_bare_with_valid_frontmatter(tmp_path):
    module = load_tool_module("check_frontmatter_bare_valid_fm", "tools/check-frontmatter.py")
    finding = tmp_path / "itemdb" / "findings" / "CONFIRMED" / "CB-0003.md"
    finding.parent.mkdir(parents=True)
    finding.write_text(
        _fm(id="CB-0003", status="CONFIRMED"),
        encoding="utf-8",
    )

    errors = module.validate_finding(finding)
    filename_errors = [e for e in errors if "bare CB-XXXX.md names" in e]
    assert len(filename_errors) == 1
    assert "CB-0003.md" in filename_errors[0]