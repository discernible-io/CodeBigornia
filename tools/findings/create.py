# Copyright (C) 2025-2026 Pablo Ruiz García <pablo.ruiz@gmail.com>
# Copyright (C) 2026 Discernible IO
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
from typing import Optional

import _colors as C

from findings.constants import (
    DEFAULT_STATUS,
    FINDING_ID_FORMAT_RE,
    ROOT,
    VALID_CONFIDENCES,
    FindingsContext,
)
from findings.frontmatter import replace_nested_value, replace_scalar_frontmatter
from findings.ids import next_finding_id, slugify
from findings.scheme import load_id_scheme


def create_finding(
    args: argparse.Namespace,
    *,
    ctx: Optional[FindingsContext] = None,
) -> Path:
    ctx = ctx if ctx is not None else FindingsContext.default()

    if args.confidence not in VALID_CONFIDENCES:
        raise ValueError(f"Invalid confidence: {args.confidence}")

    if not ctx.template_path.exists():
        raise FileNotFoundError(f"Template not found: {ctx.template_path}")

    scheme = load_id_scheme(ctx.notes_root)
    if args.id:
        if scheme is not None and not scheme.matches(args.id):
            raise ValueError(
                f"Invalid finding id format: {args.id!r} "
                f"(expected {scheme.prefix}- and {scheme.width} digits)"
            )
        if scheme is None and not FINDING_ID_FORMAT_RE.fullmatch(args.id):
            raise ValueError(f"Invalid finding id format: {args.id!r} (expected CB-NNNN)")

    finding_id = args.id or next_finding_id(
        findings_root=ctx.findings_root,
        notes_root=ctx.notes_root,
    )
    slug = args.slug or slugify(args.title)
    today = date.today().isoformat()

    output_dir = ctx.findings_root / DEFAULT_STATUS
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / f"{finding_id}-{slug}.md"

    if output_path.exists() and not args.force:
        raise FileExistsError(f"Finding already exists: {output_path}")

    content = ctx.template_path.read_text(encoding="utf-8")

    content = replace_scalar_frontmatter(content, "id", finding_id)
    content = replace_scalar_frontmatter(content, "title", args.title)
    content = replace_scalar_frontmatter(content, "status", DEFAULT_STATUS)
    content = replace_scalar_frontmatter(content, "confidence", args.confidence)
    content = replace_scalar_frontmatter(content, "created_at", today)
    content = replace_scalar_frontmatter(content, "updated_at", today)
    content = replace_nested_value(
        content,
        "evidence_dir",
        f"itemdb/evidence/{finding_id}",
    )
    content = replace_nested_value(
        content,
        "plan_dir",
        f"itemdb/evidence/{finding_id}/plan",
    )

    content = content.replace(
        "State the gap in one or two sentences: the location, what the code does, and the section it breaks.",
        "Pending.",
        1,
    )

    output_path.write_text(content, encoding="utf-8")

    evidence_dir = ctx.evidence_root / finding_id
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (evidence_dir / "plan").mkdir(parents=True, exist_ok=True)

    return output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Create a new CodeBigornia finding from the finding template.",
    )

    parser.add_argument("title", help="Finding title.")
    parser.add_argument("--id", help="Explicit finding id, for example CB-0007.")
    parser.add_argument("--slug", help="Explicit filename slug.")
    parser.add_argument("--confidence", default="LOW", choices=sorted(VALID_CONFIDENCES))
    parser.add_argument("--force", action="store_true", help="Overwrite existing finding file.")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        output_path = create_finding(args)
        print(C.ok(str(output_path.relative_to(ROOT))))
        return 0
    except ValueError as exc:
        print(C.fail(str(exc)))
        return 1
    except FileNotFoundError as exc:
        print(C.fail(str(exc)))
        return 1
    except FileExistsError as exc:
        print(C.fail(str(exc)))
        return 1
