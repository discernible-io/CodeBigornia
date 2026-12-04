from __future__ import annotations

from findings import listing as listing_module
from findings.constants import FindingsContext


def test_filter_eligible_for_plan_only_returns_supported_statuses():
    rows = [
        {"id": "CB-0001", "status": "CONFIRMED", "remediation_status": ""},
        {"id": "CB-0002", "status": "CONFIRMED", "remediation_status": "PROPOSED"},
        {"id": "CB-0003", "status": "CONFIRMED", "remediation_status": "ACCEPTED"},
        {"id": "CB-0004", "status": "PENDING", "remediation_status": ""},
    ]

    out = listing_module.filter_eligible_for_plan(rows)
    ids = [row["id"] for row in out]
    assert ids == ["CB-0001", "CB-0002"]


def test_load_findings_skips_invalid_yaml_frontmatter(tmp_path, monkeypatch):
    findings_root = tmp_path / "itemdb" / "findings"
    pending_dir = findings_root / "PENDING"
    confirmed_dir = findings_root / "CONFIRMED"
    pending_dir.mkdir(parents=True)
    confirmed_dir.mkdir(parents=True)

    broken = pending_dir / "CB-9998-broken.md"
    broken.write_text(
        """---
id: \"CB-9998\"
title: \"Broken\"
status: \"PENDING\"
validation:
status: \"NOT_STARTED\"
  methods: []
---

# Summary
Broken.
""",
        encoding="utf-8",
    )

    valid = confirmed_dir / "CB-9999-valid.md"
    valid.write_text(
        """---
id: \"CB-9999\"
title: \"Valid\"
status: \"CONFIRMED\"
confidence: \"MEDIUM\"
goal: \"safe to change\"
standard:
  doc: \"standards/coding-standard.md\"
  heading: \"Tests\"
  decision: \"\"
---

# Summary
Valid.
""",
        encoding="utf-8",
    )

    rows = listing_module.load_findings(
        None,
        ctx=FindingsContext(
            root=tmp_path,
            itemdb_root=tmp_path / "itemdb",
            findings_root=findings_root,
        ),
    )

    assert [row["id"] for row in rows] == ["CB-9998", "CB-9999"]
    broken_row = next(row for row in rows if row["id"] == "CB-9998")
    valid_row = next(row for row in rows if row["id"] == "CB-9999")

    assert broken_row["status"] == "PENDING"
    assert broken_row["title"] == "CB-9998-broken"
    assert valid_row["status"] == "CONFIRMED"
    assert valid_row["title"] == "Valid"
    assert valid_row["goal"] == "safe to change"
    assert valid_row["standard_heading"] == "Tests"