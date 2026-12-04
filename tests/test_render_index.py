from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from findings import render_index as render_index_module
from findings.constants import FindingsContext


def test_render_index_includes_per_finding_rows_with_all_columns():
    rows = [
        {
            "id": "CB-0001",
            "status": "PENDING",
            "goal": "safe to change",
            "standard_heading": "One implementation",
            "fingerprint": "coding/one-off:src/app.js#timer",
            "confidence": "MEDIUM",
            "remediation_status": "",
            "validation_status": "NOT_STARTED",
            "title": "Timer in request process",
            "finding_path": "itemdb/findings/PENDING/CB-0001-timer.md",
            "evidence": "evidence/CB-0001",
        },
        {
            "id": "CB-0002",
            "status": "PENDING",
            "goal": "easier to understand",
            "standard_heading": "Names",
            "fingerprint": "coding/names:src/cli.js#help",
            "confidence": "HIGH",
            "remediation_status": "",
            "validation_status": "NOT_STARTED",
            "title": "Misleading export name",
            "finding_path": "itemdb/findings/PENDING/CB-0002-names.md",
            "evidence": "evidence/CB-0002",
        },
        {
            "id": "CB-0003",
            "status": "CONFIRMED",
            "goal": "more scalable",
            "standard_heading": "One-off work",
            "fingerprint": "coding/one-off-work:src/app.js#sweep",
            "confidence": "CONFIRMED",
            "remediation_status": "NOT_STARTED",
            "validation_status": "CONFIRMED",
            "title": "Repeated sweep job",
            "finding_path": "itemdb/findings/CONFIRMED/CB-0003-sweep.md",
            "evidence": "evidence/CB-0003",
        },
    ]

    ctx = render_index_module.FindingsContext.default()
    out = render_index_module.render_index(rows, ctx=ctx)

    assert (
        "| ID | Status | Goal | Standard | Fingerprint | Confidence | Title | Finding | Evidence |"
        in out
    )
    assert "CB-0001" in out
    assert "CB-0002" in out
    assert "CB-0003" in out
    assert "safe to change" in out
    assert "coding/one-off-work:src/app.js#sweep" in out

    assert "[evidence](evidence/CB-0001)" in out
    assert "[finding](findings/PENDING/CB-0001-timer.md)" in out

    ctx_empty = FindingsContext.default()
    empty_out = render_index_module.render_index([], ctx=ctx_empty)
    assert "| ID |" in empty_out