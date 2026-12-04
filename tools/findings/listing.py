# Copyright (C) 2025-2026 Pablo Ruiz García <pablo.ruiz@gmail.com>
# Copyright (C) 2026 Discernible IO
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

from typing import Optional

import _colors as C

from findings.constants import FindingsContext
from findings.frontmatter import load_frontmatter
from findings.ids import extract_id_from_path, iter_findings


def load_findings(
    status_filter: str | None,
    *,
    ctx: Optional[FindingsContext] = None,
) -> list[dict[str, object]]:
    ctx = ctx if ctx is not None else FindingsContext.default()

    rows: list[dict[str, object]] = []

    for path in iter_findings(
        status_filter,
        findings_root=ctx.findings_root,
        statuses=ctx.statuses,
        notes_root=ctx.notes_root,
    ):
        frontmatter = load_frontmatter(path)
        standard = frontmatter.get("standard")
        standard_doc = ""
        standard_heading = ""
        if isinstance(standard, dict):
            standard_doc = str(standard.get("doc") or "")
            standard_heading = str(standard.get("heading") or "")

        remediation = frontmatter.get("remediation")
        remediation_status = ""
        if isinstance(remediation, dict):
            remediation_status = str(remediation.get("status") or "")

        rows.append(
            {
                "id": frontmatter.get("id", extract_id_from_path(path)),
                "status": frontmatter.get("status", path.parent.name),
                "goal": frontmatter.get("goal", ""),
                "standard_doc": standard_doc,
                "standard_heading": standard_heading,
                "fingerprint": frontmatter.get("fingerprint", ""),
                "confidence": frontmatter.get("confidence", ""),
                "remediation_status": remediation_status,
                "title": frontmatter.get("title", path.stem),
                "path": str(path.relative_to(ctx.root)),
            }
        )

    rows.sort(key=lambda row: str(row["id"]))
    return rows


def print_plain(rows: list[dict[str, object]]) -> None:
    if not rows:
        print(C.info("No findings."))
        return

    for row in rows:
        sid = str(row["id"])
        goal = str(row.get("goal") or "-")
        conf = C.confidence_color(str(row["confidence"]))
        stat = C.status_color(str(row["status"]))
        heading = str(row.get("standard_heading") or "-")
        print(
            f"{C.BOLD}{sid}{C.RESET} "
            f"[{stat}] "
            f"{goal}/{conf} "
            f"{C.DIM}{heading}{C.RESET} "
            f'- {row["title"]} '
            f'{C.DIM}({row["path"]}){C.RESET}'
        )


def print_markdown(rows: list[dict[str, object]]) -> None:
    print("| ID | Status | Goal | Standard | Confidence | Title | Path |")
    print("|---|---|---|---|---|---|---|")

    if not rows:
        print("| - | - | - | - | - | No findings yet. | - |")
        return

    for row in rows:
        standard = row.get("standard_heading") or row.get("standard_doc") or "-"
        print(
            f'| {row["id"]} '
            f'| {row["status"]} '
            f'| {row.get("goal") or "-"} '
            f"| {standard} "
            f'| {row["confidence"]} '
            f'| {row["title"]} '
            f'| `{row["path"]}` |'
        )


def print_ids(rows: list[dict[str, object]]) -> None:
    for row in rows:
        print(row["id"])


def filter_eligible_for_plan(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    eligible_statuses = {"", "NOT_STARTED", "PROPOSED"}
    return [
        row
        for row in rows
        if row["status"] == "CONFIRMED"
        and str(row.get("remediation_status", "")) in eligible_statuses
    ]


def build_parser():
    import argparse
    parser = argparse.ArgumentParser(description="List CodeBigornia findings.")

    parser.add_argument(
        "--status",
        choices=sorted(FindingsContext.default().statuses),
        help="Only list findings with this status directory.",
    )

    parser.add_argument(
        "--format",
        choices=["plain", "markdown", "ids"],
        default="plain",
        help="Output format.",
    )

    parser.add_argument(
        "--eligible-for-plan",
        action="store_true",
        help="Only list CONFIRMED findings that do not yet have an accepted remediation plan.",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    rows = load_findings(args.status)

    if args.eligible_for_plan:
        rows = filter_eligible_for_plan(rows)

    if args.format == "markdown":
        print_markdown(rows)
    elif args.format == "ids":
        print_ids(rows)
    else:
        print_plain(rows)

    return 0
