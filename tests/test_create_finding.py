from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from findings.constants import FindingsContext
from findings import create as create_module

REPO_ROOT = Path(__file__).resolve().parents[1]


def _mk_workspace(tmp_path):
    (tmp_path / "templates").mkdir(parents=True)
    (tmp_path / "itemdb" / "findings" / "PENDING").mkdir(parents=True)
    (tmp_path / "itemdb" / "evidence").mkdir(parents=True)


def test_create_finding_writes_expected_file(tmp_path):
    _mk_workspace(tmp_path)

    (tmp_path / "templates" / "finding.md").write_text(
        (REPO_ROOT / "templates" / "finding.md").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    ctx = FindingsContext(
        root=tmp_path,
        findings_root=tmp_path / "itemdb" / "findings",
        evidence_root=tmp_path / "itemdb" / "evidence",
        notes_root=tmp_path / "itemdb" / "notes",
        template_path=tmp_path / "templates" / "finding.md",
        evidence_template_path=tmp_path / "templates" / "evidence-readme.md",
    )

    args = Namespace(
        title="Missing auth check",
        id=None,
        slug=None,
        confidence="MEDIUM",
        force=False,
    )

    out = create_module.create_finding(args, ctx=ctx)
    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert 'id: "CB-0001"' in content
    assert 'title: "Missing auth check"' in content
    assert 'confidence: "MEDIUM"' in content
    assert 'plan_dir: "itemdb/evidence/CB-0001/plan"' in content
    assert "Pending." in content
    assert (tmp_path / "itemdb" / "evidence" / "CB-0001").exists()
    assert (tmp_path / "itemdb" / "evidence" / "CB-0001" / "plan").is_dir()


def test_create_finding_rejects_invalid_explicit_id(tmp_path):
    _mk_workspace(tmp_path)
    (tmp_path / "templates" / "finding.md").write_text('---\nid: "CB-0000"\n---\n', encoding="utf-8")

    ctx = FindingsContext(
        root=tmp_path,
        findings_root=tmp_path / "itemdb" / "findings",
        evidence_root=tmp_path / "itemdb" / "evidence",
        notes_root=tmp_path / "itemdb" / "notes",
        template_path=tmp_path / "templates" / "finding.md",
        evidence_template_path=tmp_path / "templates" / "evidence-readme.md",
    )

    args = Namespace(
        title="x",
        id="BAD-1",
        slug=None,
        confidence="LOW",
        force=False,
    )

    try:
        create_module.create_finding(args, ctx=ctx)
        raise AssertionError("Expected ValueError")
    except ValueError as exc:
        assert "Invalid finding id format" in str(exc)