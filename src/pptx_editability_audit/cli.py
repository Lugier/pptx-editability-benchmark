"""CLI entrypoint for inspecting .pptx editability and OOXML structure."""

from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path
import sys

from .analyzer import (
    PptxEditabilityError,
    analyze_pptx,
    format_markdown_report,
    report_to_dict,
)

SUPPORTED_EXTS = {".pptx", ".potx", ".ppsx"}


def _collect_targets(paths: list[str]) -> list[Path]:
    targets: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.suffix.lower() in SUPPORTED_EXTS:
                    targets.append(child)
        else:
            targets.append(p)
    return targets


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pptx-editability-audit",
        description="Inspect PowerPoint (.pptx) files for real editable objects vs flattened images.",
    )
    parser.add_argument("paths", nargs="+", help="One or more .pptx files or directories.")
    parser.add_argument(
        "--format",
        choices=("markdown", "json", "csv"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    parser.add_argument(
        "--locale",
        choices=("en", "de"),
        default="en",
        help="Report language for markdown output (default: en).",
    )
    parser.add_argument(
        "--fail-below",
        type=int,
        default=None,
        help="Exit with code 2 if any inspected deck scores below this threshold (0-100).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    targets = _collect_targets(args.paths)
    if not targets:
        print("No .pptx/.potx/.ppsx files found.", file=sys.stderr)
        return 1

    records: list[dict[str, object]] = []
    markdown_chunks: list[str] = []
    min_score = 100

    for target in targets:
        try:
            report, extras, sha256 = analyze_pptx(target, locale=args.locale)
        except (PptxEditabilityError, FileNotFoundError, OSError) as exc:
            print(f"ERROR [{target}]: {exc}", file=sys.stderr)
            return 1

        min_score = min(min_score, report.score)
        size_bytes = target.stat().st_size
        records.append(report_to_dict(report, extras, target.name, sha256, size_bytes))
        markdown_chunks.append(format_markdown_report(report, extras, target.name, locale=args.locale))

    if args.format == "json":
        payload: object = records[0] if len(records) == 1 else records
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif args.format == "csv":
        buf = io.StringIO()
        fieldnames = [
            "file",
            "pei_score",
            "pei_chart_priority",
            "pei_minimalist_semantic",
            "editability_score",
            "slides",
            "flattened_slides",
            "title_placeholder_slides",
            "words",
            "text_boxes",
            "non_text_shapes",
            "native_tables",
            "native_charts",
            "charts_with_workbook",
            "images",
            "masters",
            "layouts",
            "wrap_none_pct",
            "median_font_pt_13in",
            "embedded_fonts",
            "generator_application",
            "file_size_bytes",
            "sha256",
        ]
        writer = csv.DictWriter(buf, fieldnames=fieldnames)
        writer.writeheader()
        for rec in records:
            r = rec["report"]
            x = rec["extras"]
            p = rec["pei"]
            s = rec["sensitivity"]
            assert isinstance(r, dict) and isinstance(x, dict) and isinstance(p, dict) and isinstance(s, dict)
            writer.writerow(
                {
                    "file": rec["file"],
                    "pei_score": p["total"],
                    "pei_chart_priority": s["chart_priority"],
                    "pei_minimalist_semantic": s["minimalist_semantic"],
                    "editability_score": r["score"],
                    "slides": r["slide_count"],
                    "flattened_slides": r["likely_flattened_slides"],
                    "title_placeholder_slides": x["title_placeholder_slides"],
                    "words": r["total_words"],
                    "text_boxes": r["total_text_boxes"],
                    "non_text_shapes": r["non_text_shapes"],
                    "native_tables": r["total_native_tables"],
                    "native_charts": r["total_native_charts"],
                    "charts_with_workbook": x["charts_with_workbook"],
                    "images": r["total_images"],
                    "masters": r["unique_masters"],
                    "layouts": r["unique_layouts"],
                    "wrap_none_pct": x["wrap_none_pct"],
                    "median_font_pt_13in": x["median_font_pt_13in"],
                    "embedded_fonts": "; ".join(x["embedded_fonts"]),
                    "generator_application": x["generator_application"],
                    "file_size_bytes": rec["file_size_bytes"],
                    "sha256": rec["sha256"],
                }
            )
        print(buf.getvalue(), end="")
    else:
        print("\n---\n\n".join(markdown_chunks))

    if args.fail_below is not None and min_score < args.fail_below:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
