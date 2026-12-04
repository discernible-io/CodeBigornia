from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))


def _write_phase2_finding(path: Path, *, title: str, summary: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "---\n"
        'id: "CB-0099"\n'
        f'title: "{title}"\n'
        'fingerprint: "coding/tests:src/ipp.c#ippReadIO"\n'
        'status: "PENDING"\n'
        'confidence: "MEDIUM"\n'
        'goal: "safe to change"\n'
        "standard:\n"
        '  doc: "standards/coding-standard.md"\n'
        '  heading: "One implementation"\n'
        '  decision: ""\n'
        'locations: ["scheduler/ipp.c:120"]\n'
        'symbols: ["ippReadIO"]\n'
        "allowance:\n"
        '  fallback: "No allowed fallback applies; only one path reaches the sink."\n'
        '  generator: "Handwritten; no generator emits this symbol."\n'
        '  named_consumer: "No named consumer documented for this export."\n'
        "check:\n"
        '  kind: "search"\n'
        '  named_by: "standards/coding-standard.md § Tests"\n'
        '  command: "rg -n ippReadIO scheduler/"\n'
        '  confirms_when: "The cited line shows missing validation before authorization."\n'
        '  rejects_when: "A single canonical validation runs before the sink."\n'
        "needs_validation:\n"
        "  blockers: []\n"
        '  local_check: ""\n'
        '  owner_check: ""\n'
        "validation:\n"
        '  status: "NOT_STARTED"\n'
        "  methods: []\n"
        '  evidence_dir: "itemdb/evidence/CB-0099"\n'
        '  missing_gate: ""\n'
        '  summary: ""\n'
        "remediation:\n"
        '  status: "NOT_STARTED"\n'
        "  crosses_module_boundary: null\n"
        '  accepted_by: ""\n'
        '  accepted_at: ""\n'
        '  plan_dir: "itemdb/evidence/CB-0099/plan"\n'
        '  summary: ""\n'
        'created_at: "2026-06-18"\n'
        'updated_at: "2026-06-18"\n'
        "---\n\n"
        "# Summary\n\n"
        f"{summary}\n\n"
        "# Standard section\n\n"
        "The gap breaks `standards/coding-standard.md` § One implementation for the scheduler IPP parser.\n\n"
        "# Location\n\n"
        "Primary location `scheduler/ipp.c:120`, symbol `ippReadIO`.\n\n"
        "# What is wrong\n\n"
        "A remote client may control the user identity attribute that reaches an authorization decision.\n\n"
        "# Allowance check\n\n"
        "Fallback does not apply. No generator emits this path. No named consumer was documented.\n\n"
        "# Goal\n\n"
        "Label `safe to change` from AGENTS.md for § One implementation.\n\n"
        "# Check\n\n"
        "Run `rg -n ippReadIO scheduler/` and inspect authorization handoff.\n\n"
        "# Counter-analysis\n\n"
        "Review parser normalization and later authorization checks.\n\n"
        "# Validation result\n\n"
        "Pending.\n\n"
        "# Evidence\n\n"
        "Pending.\n\n"
        "# Remediation plan\n\n"
        "Pending.\n\n"
        "# Notes\n\n"
        "Pending.\n",
        encoding="utf-8",
    )


def test_phase2_quality_rejects_test_template_artifact(tmp_path: Path) -> None:
    from findings.quality import validate_phase2_finding_quality

    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0099-test-finding.md"
    _write_phase2_finding(
        finding,
        title="Test finding to see template",
        summary="This is a test finding created to verify the template system. It does not represent an actual finding.",
    )

    errors = validate_phase2_finding_quality(finding)

    assert any("test/template artifact" in error for error in errors), errors
    assert any("not an actual target finding" in error for error in errors), errors


def test_phase2_quality_rejects_case_insensitive_template_markers(tmp_path: Path) -> None:
    from findings.quality import validate_phase2_finding_quality

    finding = tmp_path / "itemdb" / "findings" / "PENDING" / "CB-0099-case-variant.md"
    _write_phase2_finding(
        finding,
        title="IPP identity bypass in request parser",
        summary="A remote client may inject identity attributes.",
    )
    content = finding.read_text(encoding="utf-8")
    content = content.replace(
        "A remote client may control the user identity attribute",
        "state the gap in one or two sentences. the parser accepts unvalidated identity attributes.",
    )
    finding.write_text(content, encoding="utf-8")

    errors = validate_phase2_finding_quality(finding)

    assert any("contains template guidance" in error for error in errors), errors