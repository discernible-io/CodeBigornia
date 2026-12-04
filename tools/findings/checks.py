# Copyright (C) 2025-2026 Pablo Ruiz García <pablo.ruiz@gmail.com>
# Copyright (C) 2026 Discernible IO
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

from findings.constants import (
    CHECK_KINDS,
    CONFIDENCES,
    FINGERPRINT_MAX_LEN,
    FINGERPRINT_RE,
    FINDING_FILENAME_RE,
    FINDING_ID_FORMAT_RE,
    FINDINGS_ROOT,
    FRONTMATTER_RE,
    GOAL_LABELS,
    LIVE_STATUSES,
    REMEDIATION_STATUSES,
    REQUIRED_ALLOWANCE_FIELDS,
    REQUIRED_CHECK_FIELDS,
    REQUIRED_FIELDS,
    REQUIRED_NEEDS_VALIDATION_FIELDS,
    REQUIRED_REMEDIATION_FIELDS,
    REQUIRED_STANDARD_FIELDS,
    REQUIRED_VALIDATION_FIELDS,
    ROOT,
    SECTION_RE,
    STANDARDS_ROOT,
    STATUSES_SET,
    VALIDATION_STATUSES,
)
from findings.frontmatter import load_frontmatter_strict


PLACEHOLDER_VALUES = {"", "pending.", "todo.", "tbd."}


def is_placeholder(value: str) -> bool:
    return value.strip().lower() in PLACEHOLDER_VALUES


def load_sections(path: Path) -> Dict[str, str]:
    content = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(content)
    body = content[match.end() :] if match else content
    sections: Dict[str, str] = {}

    for section_match in SECTION_RE.finditer(body):
        title = section_match.group("title").strip()
        sections[title] = section_match.group("body").strip()

    return sections


def _as_bool(value: object) -> bool | None:
    if isinstance(value, bool):
        return value
    if value in ("true", "yes"):
        return True
    if value in ("false", "no"):
        return False
    return None


def resolve_workspace_path(finding_path: Path, relative: str, *, root: Path = ROOT) -> Path:
    """Resolve a frontmatter path; ``examples/`` stands in for ``itemdb/``."""
    candidate = root / relative
    if candidate.exists():
        return candidate
    if "examples" in finding_path.parts and relative.startswith("itemdb/"):
        alt = root / "examples" / relative[len("itemdb/") :]
        return alt
    return candidate


def validate_fingerprint(data: Dict[str, object], status: object) -> List[str]:
    """Validate the ``fingerprint`` field.

    Optional for empty PENDING drafts; required for NEEDS_VALIDATION and for
    every status once a non-empty value is present.
    """
    fingerprint = data.get("fingerprint")
    if fingerprint is None or fingerprint == "":
        if status == "NEEDS_VALIDATION":
            return ["NEEDS_VALIDATION status requires a populated fingerprint"]
        return []
    if not isinstance(fingerprint, str):
        return ["fingerprint must be a string"]
    if len(fingerprint) > FINGERPRINT_MAX_LEN:
        return [f"fingerprint must be at most {FINGERPRINT_MAX_LEN} characters"]
    if not FINGERPRINT_RE.fullmatch(fingerprint):
        return [
            f"invalid fingerprint {fingerprint!r}: use letters, digits and . _ : / @ + # - "
            "(no spaces), starting with a letter or digit"
        ]
    return []


def validate_needs_validation(data: Dict[str, object], status: object) -> List[str]:
    """Validate the ``needs_validation`` block."""
    block = data.get("needs_validation")
    if block is None:
        if status == "NEEDS_VALIDATION":
            return ["NEEDS_VALIDATION status requires a needs_validation block"]
        return []
    if not isinstance(block, dict):
        return ["needs_validation must be an object"]

    errors: List[str] = []
    for field in REQUIRED_NEEDS_VALIDATION_FIELDS:
        if field not in block:
            errors.append(f"missing needs_validation field: needs_validation.{field}")

    blockers = block.get("blockers")
    if blockers is not None and not isinstance(blockers, list):
        errors.append("needs_validation.blockers must be a list")
    for key in ("local_check", "owner_check"):
        value = block.get(key)
        if value is not None and not isinstance(value, str):
            errors.append(f"needs_validation.{key} must be a string")

    if status == "NEEDS_VALIDATION":
        real_blockers = [
            b for b in (blockers if isinstance(blockers, list) else [])
            if isinstance(b, str) and not is_placeholder(b)
        ]
        if not real_blockers:
            errors.append("NEEDS_VALIDATION status requires at least one needs_validation.blockers entry")
        checks = [block.get("local_check"), block.get("owner_check")]
        if not any(isinstance(c, str) and not is_placeholder(c) for c in checks):
            errors.append(
                "NEEDS_VALIDATION status requires needs_validation.local_check "
                "or needs_validation.owner_check"
            )
    return errors


def validate_standard(
    data: Dict[str, object],
    *,
    standards_root: Path = STANDARDS_ROOT,
) -> List[str]:
    standard = data.get("standard")
    if not isinstance(standard, dict):
        return ["standard must be an object"]

    errors: List[str] = []
    for field in REQUIRED_STANDARD_FIELDS:
        if field not in standard:
            errors.append(f"missing standard field: standard.{field}")

    doc = standard.get("doc")
    heading = standard.get("heading")
    if isinstance(doc, str) and doc and not is_placeholder(doc):
        if Path(doc).parts and Path(doc).parts[0] == "standards":
            doc_path = ROOT / doc
        else:
            doc_path = standards_root / doc
        if not doc_path.is_file():
            errors.append(f"standard.doc does not exist: {doc}")
        elif isinstance(heading, str) and heading and not is_placeholder(heading):
            text = doc_path.read_text(encoding="utf-8")
            heading_re = re.compile(
                rf"^#{{1,6}}\s+{re.escape(heading)}\s*$",
                re.MULTILINE,
            )
            if not heading_re.search(text):
                errors.append(f"standard.heading {heading!r} not found in {doc}")
    return errors


def validate_goal(data: Dict[str, object], status: object) -> List[str]:
    goal = data.get("goal")
    if goal is None:
        return ["missing required field: goal"]
    if not isinstance(goal, str):
        return ["goal must be a string"]
    if is_placeholder(goal):
        if status in ("CONFIRMED", "PLANNED", "NEEDS_VALIDATION"):
            return [f"{status} status requires a populated goal"]
        return []
    if goal not in GOAL_LABELS:
        return [f"invalid goal: {goal!r}"]
    return []


def validate_check_block(
    data: Dict[str, object],
    status: object,
    finding_path: Path,
    *,
    root: Path = ROOT,
) -> List[str]:
    check = data.get("check")
    if not isinstance(check, dict):
        return ["check must be an object"]

    errors: List[str] = []
    for field in REQUIRED_CHECK_FIELDS:
        if field not in check:
            errors.append(f"missing check field: check.{field}")

    kind = check.get("kind")
    if isinstance(kind, str) and kind and not is_placeholder(kind):
        if kind not in CHECK_KINDS:
            errors.append(f"invalid check.kind: {kind!r}")

    named_by = check.get("named_by")
    if status in ("CONFIRMED", "PLANNED") and isinstance(named_by, str):
        named_by_norm = named_by.strip().lower()
        if named_by_norm in {"", "none"}:
            validation = data.get("validation") if isinstance(data.get("validation"), dict) else {}
            missing_gate = validation.get("missing_gate") if isinstance(validation, dict) else None
            if not isinstance(missing_gate, str) or is_placeholder(missing_gate):
                errors.append(
                    f"{status} status with check.named_by none requires validation.missing_gate"
                )
            evidence_rel = ""
            if isinstance(validation, dict):
                evidence_rel = str(validation.get("evidence_dir") or "")
            if evidence_rel:
                evidence_dir = resolve_workspace_path(finding_path, evidence_rel, root=root)
                todo_row = evidence_dir / "todo-row.md"
                if not todo_row.is_file():
                    errors.append(
                        f"{status} status with check.named_by none requires {evidence_rel}/todo-row.md"
                    )
    return errors


def validate_remediation(
    data: Dict[str, object],
    status: object,
    finding_path: Path,
    *,
    root: Path = ROOT,
) -> List[str]:
    remediation = data.get("remediation")
    if not isinstance(remediation, dict):
        return ["remediation must be an object"]

    errors: List[str] = []
    for field in REQUIRED_REMEDIATION_FIELDS:
        if field not in remediation:
            errors.append(f"missing remediation field: remediation.{field}")

    rem_status = remediation.get("status")
    if isinstance(rem_status, str) and rem_status and rem_status not in REMEDIATION_STATUSES:
        errors.append(f"invalid remediation.status: {rem_status!r}")

    crosses = remediation.get("crosses_module_boundary")
    if crosses is not None and crosses != "" and _as_bool(crosses) is None:
        errors.append("remediation.crosses_module_boundary must be true, false, or null")

    plan_rel = remediation.get("plan_dir")
    if status == "PLANNED":
        if rem_status != "ACCEPTED":
            errors.append("PLANNED status requires remediation.status ACCEPTED")
        if not isinstance(plan_rel, str) or is_placeholder(plan_rel):
            errors.append("PLANNED status requires remediation.plan_dir")
        else:
            plan_dir = resolve_workspace_path(finding_path, plan_rel, root=root)
            plan_readme = plan_dir / "README.md"
            if not plan_readme.is_file():
                errors.append(f"PLANNED status requires {plan_rel}/README.md")
        if _as_bool(crosses) is True:
            accepted_by = remediation.get("accepted_by")
            if not isinstance(accepted_by, str) or is_placeholder(accepted_by):
                errors.append(
                    "PLANNED status with crosses_module_boundary true requires remediation.accepted_by"
                )
    return errors


def validate_finding(
    path: Path,
    *,
    root: Path = ROOT,
    standards_root: Optional[Path] = None,
) -> List[str]:
    errors: List[str] = []
    standards_root = standards_root if standards_root is not None else STANDARDS_ROOT

    try:
        data = load_frontmatter_strict(path)
    except Exception as exc:
        return [str(exc)]

    for field in REQUIRED_FIELDS:
        if field not in data:
            errors.append(f"missing required field: {field}")

    finding_id = data.get("id")
    if not isinstance(finding_id, str) or not FINDING_ID_FORMAT_RE.fullmatch(finding_id):
        errors.append(f"invalid id: {finding_id!r}")

    status = data.get("status")
    if status not in STATUSES_SET:
        errors.append(f"invalid status: {status!r}")

    if status and path.parent.name != status:
        errors.append(f"status mismatch: frontmatter={status!r}, directory={path.parent.name!r}")

    filename = path.name
    if not FINDING_FILENAME_RE.match(filename):
        errors.append(
            f"filename must follow CB-XXXX-slug-title.md convention: "
            f"bare CB-XXXX.md names are not allowed (got {filename!r})"
        )

    confidence = data.get("confidence")
    if confidence not in CONFIDENCES:
        errors.append(f"invalid confidence: {confidence!r}")

    if confidence == "CONFIRMED" and status not in ("CONFIRMED", "PLANNED"):
        errors.append("confidence CONFIRMED requires status CONFIRMED or PLANNED")

    errors.extend(validate_goal(data, status))
    errors.extend(validate_standard(data, standards_root=standards_root))
    errors.extend(validate_fingerprint(data, status))
    errors.extend(validate_needs_validation(data, status))
    errors.extend(validate_check_block(data, status, path, root=root))
    errors.extend(validate_remediation(data, status, path, root=root))

    locations = data.get("locations")
    if "locations" in data and not isinstance(locations, list):
        errors.append("locations must be a list")

    symbols = data.get("symbols")
    if "symbols" in data and not isinstance(symbols, list):
        errors.append("symbols must be a list")

    allowance = data.get("allowance")
    if isinstance(allowance, dict):
        for field in REQUIRED_ALLOWANCE_FIELDS:
            if field not in allowance:
                errors.append(f"missing allowance field: allowance.{field}")
    elif "allowance" in data:
        errors.append("allowance must be an object")

    validation = data.get("validation")
    if not isinstance(validation, dict):
        errors.append("validation must be an object")
    else:
        for field in REQUIRED_VALIDATION_FIELDS:
            if field not in validation:
                errors.append(f"missing validation field: validation.{field}")
        val_status = validation.get("status")
        if isinstance(val_status, str) and val_status and val_status not in VALIDATION_STATUSES:
            errors.append(f"invalid validation.status: {val_status!r}")
        methods = validation.get("methods")
        if methods is not None and not isinstance(methods, list):
            errors.append("validation.methods must be a list")

    return errors


def validate_file_risk_index() -> List[str]:
    errors: List[str] = []
    index_path = ROOT / "itemdb" / "notes" / "file-risk-index.yml"

    if not index_path.exists():
        return errors

    try:
        content = index_path.read_text(encoding="utf-8")
        data = yaml.safe_load(content) or {}
    except Exception as exc:
        return [f"file-risk-index.yml is invalid YAML: {exc}"]

    if not isinstance(data, dict):
        return ["file-risk-index.yml must contain a YAML object at the root"]

    files = data.get("files")
    if files is not None:
        if not isinstance(files, list):
            errors.append("file-risk-index.yml 'files' property must be a list")
        else:
            for i, entry in enumerate(files):
                if not isinstance(entry, dict):
                    errors.append(f"file-risk-index.yml files[{i}] must be an object")
                    continue
                path = entry.get("path")
                if not path or not isinstance(path, str):
                    errors.append(f"file-risk-index.yml files[{i}] missing string 'path' field")

                try:
                    int(entry.get("score", 0))
                except (ValueError, TypeError):
                    errors.append(f"file-risk-index.yml files[{i}] 'score' must be an integer")

    return errors


def find_duplicate_fingerprints(paths: List[Path]) -> Dict[str, List[Path]]:
    """Return fingerprints shared by more than one live finding."""
    seen: Dict[str, List[Path]] = {}
    for path in paths:
        try:
            data = load_frontmatter_strict(path)
        except Exception:
            continue
        fingerprint = data.get("fingerprint")
        if not isinstance(fingerprint, str) or not fingerprint:
            continue
        if data.get("status") not in LIVE_STATUSES:
            continue
        seen.setdefault(fingerprint, []).append(path)
    return {fp: ps for fp, ps in seen.items() if len(ps) > 1}


def iter_all_finding_files() -> List[Path]:
    return sorted(FINDINGS_ROOT.rglob("CB-*.md"))
