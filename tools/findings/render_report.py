# Copyright (C) 2025-2026 Pablo Ruiz García <pablo.ruiz@gmail.com>
# Copyright (C) 2026 Discernible IO
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Dict, List

import _colors as C

from findings.constants import DEFAULT_OUTPUT, NOTES_ROOT, ROOT, STATUSES, FindingsContext
from findings.frontmatter import extract_sections, load_frontmatter
from findings.ids import extract_id_from_path, iter_findings


def load_findings(*, ctx: FindingsContext | None = None) -> List[Dict[str, str]]:
    ctx = ctx if ctx is not None else FindingsContext.default()
    rows: List[Dict[str, str]] = []

    for path in iter_findings(
        None,
        findings_root=ctx.findings_root,
        statuses=ctx.statuses,
        notes_root=ctx.notes_root,
    ):
        frontmatter = load_frontmatter(path)

        validation = frontmatter.get("validation")
        remediation = frontmatter.get("remediation")
        evidence_dir = ""
        validation_status = ""
        remediation_status = ""
        missing_gate = ""
        plan_dir = ""

        if isinstance(validation, dict):
            evidence_dir = str(validation.get("evidence_dir", ""))
            validation_status = str(validation.get("status", ""))
            missing_gate = str(validation.get("missing_gate") or "")

        if isinstance(remediation, dict):
            remediation_status = str(remediation.get("status", ""))
            plan_dir = str(remediation.get("plan_dir") or "")

        standard = frontmatter.get("standard") if isinstance(frontmatter.get("standard"), dict) else {}
        nv_block = frontmatter.get("needs_validation")
        blockers: List[str] = []
        local_check = owner_check = ""
        if isinstance(nv_block, dict):
            raw_blockers = nv_block.get("blockers")
            if isinstance(raw_blockers, list):
                blockers = [str(b) for b in raw_blockers if str(b).strip()]
            local_check = str(nv_block.get("local_check") or "")
            owner_check = str(nv_block.get("owner_check") or "")

        sections = extract_sections(path)
        locations = frontmatter.get("locations")
        location_text = ", ".join(str(item) for item in locations) if isinstance(locations, list) else ""

        rows.append(
            {
                "id": str(frontmatter.get("id", extract_id_from_path(path))),
                "status": str(frontmatter.get("status", path.parent.name)),
                "goal": str(frontmatter.get("goal") or ""),
                "standard_doc": str(standard.get("doc") or ""),
                "standard_heading": str(standard.get("heading") or ""),
                "fingerprint": str(frontmatter.get("fingerprint") or ""),
                "confidence": str(frontmatter.get("confidence", "")),
                "locations": location_text,
                "title": str(frontmatter.get("title", path.stem)),
                "validation_status": validation_status,
                "remediation_status": remediation_status,
                "missing_gate": missing_gate,
                "finding_path": str(path.relative_to(ctx.root)),
                "evidence": evidence_dir,
                "plan_dir": plan_dir,
                "summary": sections.get("Summary", "Pending."),
                "what_is_wrong": sections.get("What is wrong", "Pending."),
                "validation_result": sections.get("Validation result", "Pending."),
                "remediation_plan": sections.get("Remediation plan", "Pending."),
                "blockers": "; ".join(blockers),
                "local_check": local_check,
                "owner_check": owner_check,
            }
        )

    rows.sort(
        key=lambda row: (
            STATUSES.index(row["status"]) if row["status"] in STATUSES else 99,
            row["id"],
        )
    )
    return rows


def read_note_excerpt(name: str, max_chars: int = 1200) -> str:
    path = NOTES_ROOT / name

    if not path.exists():
        return "_Not available yet._"

    text = path.read_text(encoding="utf-8").strip()

    if not text:
        return "_Empty._"

    if len(text) > max_chars:
        return text[:max_chars].rstrip() + "\n\n_Excerpt truncated._"

    return text


def cluster_by_fingerprint(rows: List[Dict[str, str]]) -> List[Dict[str, object]]:
    """Group open findings by fingerprint. Canonical row is the first live one."""
    open_statuses = {"CONFIRMED", "PLANNED"}
    clusters: Dict[str, Dict[str, object]] = {}
    order: List[str] = []

    for row in rows:
        if row["status"] not in open_statuses:
            continue
        fingerprint = row["fingerprint"] or row["id"]
        if fingerprint not in clusters:
            clusters[fingerprint] = {
                "fingerprint": fingerprint,
                "canonical": row,
                "members": [row],
            }
            order.append(fingerprint)
        else:
            clusters[fingerprint]["members"].append(row)  # type: ignore[attr-defined]

    return [clusters[key] for key in order]


def table_for(rows: List[Dict[str, str]]) -> List[str]:
    lines = [
        "| ID | Status | Goal | Standard | Fingerprint | Confidence | Title | Evidence |",
        "|---|---|---|---|---|---|---|---|",
    ]

    if not rows:
        lines.append("| - | - | - | - | - | - | None. | - |")
        return lines

    for row in rows:
        evidence = f"`{row['evidence']}`" if row["evidence"] else "-"
        standard = row.get("standard_heading") or row.get("standard_doc") or "-"
        lines.append(
            f"| {row['id']} "
            f"| {row['status']} "
            f"| {row.get('goal') or '-'} "
            f"| {standard} "
            f"| {row.get('fingerprint') or '-'} "
            f"| {row['confidence']} "
            f"| [{row['title']}]({row['finding_path']}) "
            f"| {evidence} |"
        )

    return lines


def render_cluster_block(clusters: List[Dict[str, object]]) -> List[str]:
    lines: List[str] = ["# Open clusters", ""]

    if not clusters:
        lines.append("None.")
        lines.append("")
        return lines

    for cluster in clusters:
        canonical = cluster["canonical"]  # type: ignore[assignment]
        members = cluster["members"]  # type: ignore[assignment]
        assert isinstance(canonical, dict)
        assert isinstance(members, list)
        lines.append(f"## {canonical['id']} — {canonical['title']}")
        lines.append("")
        lines.append(f"- Fingerprint: `{cluster['fingerprint']}`")
        lines.append(f"- Goal: {canonical.get('goal') or '-'}")
        lines.append(
            f"- Standard: {canonical.get('standard_doc') or '-'} "
            f"§ {canonical.get('standard_heading') or '-'}"
        )
        lines.append(f"- Status: {canonical['status']}")
        lines.append(f"- Confidence: {canonical['confidence']}")
        lines.append(f"- Locations: {canonical.get('locations') or 'Pending.'}")
        lines.append(f"- Evidence: `{canonical['evidence']}`" if canonical["evidence"] else "- Evidence: Pending.")
        if len(members) > 1:
            member_ids = ", ".join(str(m["id"]) for m in members)
            lines.append(f"- Cluster members: {member_ids}")
        lines.append("")
        lines.append("### Summary")
        lines.append("")
        lines.append(str(canonical.get("summary") or "Pending."))
        lines.append("")
        lines.append("### What is wrong")
        lines.append("")
        lines.append(str(canonical.get("what_is_wrong") or "Pending."))
        lines.append("")
        lines.append("### Validation result")
        lines.append("")
        lines.append(str(canonical.get("validation_result") or "Pending."))
        lines.append("")
        lines.append("### Remediation plan")
        lines.append("")
        lines.append(str(canonical.get("remediation_plan") or "Pending."))
        lines.append("")

    return lines


def render_todo_rows(clusters: List[Dict[str, object]]) -> List[str]:
    lines: List[str] = ["# Proposed TODO.md rows", ""]
    if not clusters:
        lines.append("None.")
        lines.append("")
        return lines

    for cluster in clusters:
        canonical = cluster["canonical"]
        assert isinstance(canonical, dict)
        gate = canonical.get("missing_gate") or "name the missing gate"
        lines.append(
            f"- [ ] {canonical['id']}: restore "
            f"`{canonical.get('standard_doc') or 'standards/…'}` "
            f"§ {canonical.get('standard_heading') or '…'} "
            f"at {canonical.get('locations') or 'location'}; "
            f"gate: {gate}."
        )
    lines.append("")
    return lines


def render_decision_drafts_note() -> List[str]:
    reports = ROOT / "itemdb" / "reports" / "decisions"
    lines = ["# Decision drafts", ""]
    if reports.exists():
        drafts = sorted(reports.glob("*.md"))
        if drafts:
            for draft in drafts:
                lines.append(f"- `{draft.relative_to(ROOT)}`")
            lines.append("")
            return lines
    lines.append(
        "None. Write a `itemdb/reports/decisions/<verb-phrase>.md` draft only when "
        "a cluster is a new architectural choice under "
        "`standards/documentation-standard.md` § Decisions."
    )
    lines.append("")
    return lines


def render_needs_validation_block(rows: List[Dict[str, str]]) -> List[str]:
    lines: List[str] = []
    lines.append("# Leads blocked on external facts (NEEDS_VALIDATION)")
    lines.append("")
    if not rows:
        lines.append("None.")
        lines.append("")
        return lines
    lines.append(
        "Source-grounded leads that could not be confirmed or rejected because a "
        "decisive fact is outside the repository and sandbox."
    )
    lines.append("")
    lines.append("| ID | Title | Blocker | Local check | Owner check |")
    lines.append("|---|---|---|---|---|")
    for row in rows:
        cells = [
            row["id"],
            row["title"],
            row.get("blockers", "") or "-",
            row.get("local_check", "") or "-",
            row.get("owner_check", "") or "-",
        ]
        cells = [c.replace("|", "\\|").replace("\n", " ") for c in cells]
        lines.append("| " + " | ".join(cells) + " |")
    lines.append("")
    return lines


def render_report(rows: List[Dict[str, str]]) -> str:
    planned = [row for row in rows if row["status"] == "PLANNED"]
    confirmed = [row for row in rows if row["status"] == "CONFIRMED"]
    pending = [row for row in rows if row["status"] == "PENDING"]
    blocked = [row for row in rows if row["status"] == "NEEDS_VALIDATION"]
    rejected = [row for row in rows if row["status"] == "REJECTED"]
    duplicate = [row for row in rows if row["status"] == "DUPLICATE"]
    clusters = cluster_by_fingerprint(rows)

    lines: List[str] = []

    lines.append("# CodeBigornia Report")
    lines.append("")
    lines.append(f"Generated: {date.today().isoformat()}")
    lines.append("")

    lines.append("# Target summary")
    lines.append("")
    lines.append(
        f"This report summarizes the current CodeBigornia workspace state. "
        f"It includes {len(planned)} planned finding(s), "
        f"{len(confirmed)} confirmed finding(s), "
        f"{len(pending)} finding(s) still pending review or validation, "
        f"{len(blocked)} lead(s) blocked on facts outside the source (NEEDS_VALIDATION), "
        f"{len(rejected)} rejected finding(s), and "
        f"{len(duplicate)} duplicate finding(s)."
    )
    lines.append("")
    lines.append(f"Open clusters by fingerprint: **{len(clusters)}**.")
    lines.append("")

    lines.append("# Applicability")
    lines.append("")
    lines.append(read_note_excerpt("applicability.md"))
    lines.append("")
    lines.append("## Target profile")
    lines.append("")
    lines.append(read_note_excerpt("target-profile.md"))
    lines.append("")

    lines.append("# Methodology")
    lines.append("")
    lines.append("CodeBigornia uses a phased workflow:")
    lines.append("")
    lines.append("1. Profile and applicability.")
    lines.append("2. Gap hypotheses.")
    lines.append("3. Counter-analysis.")
    lines.append("4. Validation.")
    lines.append("5. Remediation planning.")
    lines.append("6. Reporting.")
    lines.append("")
    lines.append("This report is generated from files under `itemdb/`.")
    lines.append("")

    lines.append("# Findings summary")
    lines.append("")
    lines.extend(table_for(rows))
    lines.append("")

    lines.extend(render_cluster_block(clusters))
    lines.extend(render_todo_rows(clusters))
    lines.extend(render_decision_drafts_note())

    lines.append("# Findings needing validation")
    lines.append("")
    lines.extend(table_for(pending))
    lines.append("")

    lines.extend(render_needs_validation_block(blocked))

    lines.append("# Rejected findings")
    lines.append("")
    lines.extend(table_for(rejected))
    lines.append("")

    lines.append("# Duplicate findings")
    lines.append("")
    lines.extend(table_for(duplicate))
    lines.append("")

    lines.append("# Evidence summary")
    lines.append("")
    if planned or confirmed:
        for row in planned + confirmed:
            evidence = row["evidence"] or "No evidence directory listed."
            status_label = f" ({row['status']})" if row["status"] == "PLANNED" else ""
            lines.append(f"- `{row['id']}`{status_label}: `{evidence}`")
    else:
        lines.append("No confirmed evidence is currently available.")
    lines.append("")

    lines.append("# Limitations")
    lines.append("")
    lines.append("- This report is generated from local Markdown artifacts.")
    lines.append("- Findings may have been generated by AI and should receive human review.")
    lines.append("- Unvalidated findings are hypotheses, not confirmed gaps.")
    lines.append("- Runtime validation depends on the local sandbox being representative.")
    lines.append("")

    lines.append("# Recommended next steps")
    lines.append("")
    if pending:
        lines.append("- Validate remaining findings under `itemdb/findings/PENDING/`.")
    if blocked:
        lines.append(
            "- Resolve the blockers listed under *Leads blocked on external facts*, "
            "then re-run Phase 4 on those findings."
        )
    if confirmed and not planned:
        lines.append("- Write remediation plans for CONFIRMED findings (Phase 5).")
    if not pending and not blocked and not confirmed and not planned:
        lines.append("- Run Phase 1 and Phase 2 to create findings.")
    lines.append("- Review generated findings manually.")
    lines.append("- Regenerate `itemdb/index.md` and this report after changes.")
    lines.append("")

    lines.append("# Appendix")
    lines.append("")
    lines.append("- Finding index: `itemdb/index.md`")
    lines.append("- Workspace config: `codecome.yml`")
    lines.append("- Agent instructions: `AGENTS.md`")
    lines.append("")

    return "\n".join(lines)


def build_parser():
    import argparse
    parser = argparse.ArgumentParser(description="Render a CodeBigornia Markdown report.")

    parser.add_argument(
        "--output",
        default=str(DEFAULT_OUTPUT.relative_to(ROOT)),
        help="Output report path.",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    output_path = ROOT / args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows = load_findings()
    output_path.write_text(render_report(rows), encoding="utf-8")

    print(C.ok(f"Rendered {output_path.relative_to(ROOT)}"))
    return 0
