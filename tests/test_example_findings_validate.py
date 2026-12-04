from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from findings.checks import validate_finding  # noqa: E402
from findings.constants import REQUIRED_FIELDS, TEMPLATE_PATH  # noqa: E402
from findings.frontmatter import load_frontmatter_strict  # noqa: E402


def test_finding_template_has_required_frontmatter_fields():
    data = load_frontmatter_strict(TEMPLATE_PATH)
    missing = [field for field in REQUIRED_FIELDS if field not in data]
    assert missing == [], f"templates/finding.md missing fields: {missing}"


def test_example_findings_validate_clean():
    examples_root = ROOT / "examples" / "findings"
    paths = sorted(examples_root.rglob("CB-*.md"))
    assert paths, "expected at least one example finding under examples/findings/"
    failures: list[str] = []
    for path in paths:
        errors = validate_finding(path, root=ROOT)
        if errors:
            failures.append(f"{path.relative_to(ROOT)}: {errors}")
    assert failures == []