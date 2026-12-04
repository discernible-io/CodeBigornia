# Copyright (C) 2025-2026 Pablo Ruiz García <pablo.ruiz@gmail.com>
# Copyright (C) 2026 Discernible IO
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from pathlib import Path
from typing import Any

from findings.checks import load_sections, validate_finding
from findings.constants import (
    GOAL_LABELS,
    PHASE2_CORE_SECTIONS,
    PHASE2_REQUIRED_SECTIONS,
)
from findings.frontmatter import load_frontmatter_strict


_PLACEHOLDER_TEXT = {
    "",
    "pending.",
    "todo.",
    "tbd.",
    "not applicable.",
}

_TEMPLATE_MARKERS = [
    "State the gap in one or two sentences",
    "Cite the section by path and exact heading",
    "Give the primary location as `path:line`",
    "Name the essential behavior, contract, or runtime fact",
    "Answer all three. A finding that cannot answer them stays",
    "Give the one label from `AGENTS.md`",
    "Name the check and where it comes from",
    "This finding has not yet received an independent counter-analysis pass",
]

_NON_FINDING_MARKERS = [
    "does not represent an actual finding",
    "does not describe a real finding",
    "does not contain a finding",
    "no actual finding",
    "this is a test finding",
    "test finding created to verify",
    "template system itself does not contain a finding",
]


def _is_placeholder(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    return value.strip().lower() in _PLACEHOLDER_TEXT


def _contains_template_marker(value: str) -> bool:
    lowered = value.lower()
    return any(marker.lower() in lowered for marker in _TEMPLATE_MARKERS)


def _contains_non_finding_marker(value: str) -> bool:
    lowered = value.lower()
    return any(marker in lowered for marker in _NON_FINDING_MARKERS)


def _list_is_populated(data: dict[str, Any], key: str) -> bool:
    value = data.get(key)
    return isinstance(value, list) and any(str(item).strip() for item in value)


def _scalar_is_populated(data: dict[str, Any], key: str) -> bool:
    value = data.get(key)
    if not isinstance(value, str):
        return False
    return value.strip().lower() not in _PLACEHOLDER_TEXT


def validate_phase2_finding_quality(path: Path) -> list[str]:
    """Return Phase 2 quality errors for a candidate finding.

    This is intentionally stricter than frontmatter validation. A PENDING
    finding can be syntactically valid while still being unusable as a Phase 2
    durable artifact if it is mostly an untouched template.
    """
    errors: list[str] = []

    errors.extend(validate_finding(path))
    try:
        data = load_frontmatter_strict(path)
    except Exception as exc:
        return errors or [str(exc)]

    if data.get("status") != "PENDING":
        errors.append("Phase 2 findings must remain in PENDING status")

    title = str(data.get("title", "")).strip().lower()
    if title.startswith("test finding") or title.startswith("template test"):
        errors.append("Phase 2 findings must describe the target, not a test/template artifact")

    fingerprint = data.get("fingerprint")
    if not isinstance(fingerprint, str) or _is_placeholder(fingerprint):
        errors.append("Phase 2 requires a populated fingerprint")

    goal = data.get("goal")
    if not isinstance(goal, str) or goal not in GOAL_LABELS:
        errors.append("Phase 2 requires a valid goal label")

    standard = data.get("standard") if isinstance(data.get("standard"), dict) else {}
    for key in ("doc", "heading"):
        if not _scalar_is_populated(standard, key):
            errors.append(f"Phase 2 requires populated frontmatter field: standard.{key}")

    if not _list_is_populated(data, "locations"):
        errors.append("Phase 2 requires a non-empty locations list")

    if not _list_is_populated(data, "symbols"):
        errors.append("Phase 2 requires a non-empty symbols list")

    allowance = data.get("allowance") if isinstance(data.get("allowance"), dict) else {}
    for key in ("fallback", "generator", "named_consumer"):
        if not _scalar_is_populated(allowance, key):
            errors.append(f"Phase 2 requires populated frontmatter field: allowance.{key}")

    check = data.get("check") if isinstance(data.get("check"), dict) else {}
    for key in ("kind", "named_by", "command", "confirms_when", "rejects_when"):
        if not _scalar_is_populated(check, key):
            errors.append(f"Phase 2 requires populated frontmatter field: check.{key}")

    sections = load_sections(path)
    combined_sections = "\n".join(str(value) for value in sections.values())
    if _contains_non_finding_marker(combined_sections):
        errors.append("Phase 2 finding text says it is not an actual target finding")

    for section in PHASE2_REQUIRED_SECTIONS:
        body = sections.get(section)
        if body is None:
            errors.append(f"Phase 2 requires #{section} section")
            continue
        if section in PHASE2_CORE_SECTIONS:
            if _is_placeholder(body):
                errors.append(f"Phase 2 requires populated #{section} section")
            elif _contains_template_marker(body):
                errors.append(f"Phase 2 #{section} still contains template guidance")

    counter = sections.get("Counter-analysis", "")
    if counter and not _is_placeholder(counter) and _contains_template_marker(counter):
        errors.append("Phase 2 #Counter-analysis still contains template guidance")

    return errors


def phase2_summary_declares_no_findings(path: Path) -> bool:
    try:
        content = path.read_text(encoding="utf-8")
    except OSError:
        return False
    lowered = content.lower()
    if "# findings created" not in lowered:
        return False
    no_finding_markers = [
        "| - | none.",
        "| - | none |",
        "no findings created",
        "no new findings",
        "zero findings",
    ]
    return any(marker in lowered for marker in no_finding_markers)
