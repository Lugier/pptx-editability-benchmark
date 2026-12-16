"""Export sanitized .pptx fixtures, CSV/Parquet dataset splits, static REST API v1 endpoints, and snapshots."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
FOLIO_ROOT = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pptx_editability_audit import (  # noqa: E402
    OOXML_PEI_RUBRIC_VERSION,
    SENSITIVITY_PRESETS,
    analyze_pptx,
    compute_pei,
    compute_pei_legacy_v1,
    compute_sensitivity,
    report_to_dict,
)
from pptx_editability_audit.research_data import (  # noqa: E402
    ACADEMIC_REFERENCES,
    COHORT_CAPTURE_SUMMARY,
    TOOL_CATALOG,
)

BENCHMARK_KIT = FOLIO_ROOT / "benchmark-kit"
FIXTURES_DIR = ROOT / "dataset" / "fixtures"
DATA_DIR = ROOT / "dataset" / "data"
RAW_DIR = ROOT / "dataset" / "raw"
API_V1_DIR = ROOT / "docs" / "api" / "v1"
PKG_SNAPSHOT_PATH = ROOT / "src" / "pptx_editability_audit" / "data" / "benchmark_snapshot.json"
NPM_ANALYZER_COPY = ROOT / "packages" / "npm-pptx-editability-audit" / "lib" / "ooxml-analyzer.js"
JS_ANALYZER_SRC = ROOT / "hf" / "static-checker-space" / "ooxml-analyzer.js"

SOURCES = [
    {
        "slug": "slaide",
        "tool": "Slaide",
        "surface": "Slaide Web App (Standard)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "slaide" / "mobility-2035.pptx",
        "dst": "slaide-mobility-2035.pptx",
        "notes": "277 modular text boxes (21.3/sl), 211 vector shapes (16.2/sl), 1 native table, 4 embedded fonts; charts exported as shapes/images (0 .xlsx chart workbooks), 0 title placeholders, 100.0% wrap=none.",
    },
    {
        "slug": "canva",
        "tool": "Canva",
        "surface": "Canva AI",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "canva" / "mobility-2035.pptx",
        "dst": "canva-mobility-2035.pptx",
        "notes": "5 embedded font entries, modular shapes (6.7 boxes/sl, 5.3 vector shapes/sl), 0% wrap=none lock; Slide 1 empty in capture and 0 native tables/charts.",
    },
    {
        "slug": "manus-ai",
        "tool": "Manus",
        "surface": "Manus Web App (Manus 2.0 Lite)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "manus-ai" / "mobility-2035.pptx",
        "dst": "manus-ai-mobility-2035.pptx",
        "notes": "Sole tested deck with an embedded .xlsx chart workbook (1/1) plus 2 embedded fonts; 1.4 vector shapes/slide and 23.03 MB package size.",
    },
    {
        "slug": "claude",
        "tool": "Claude",
        "surface": "Claude Presentation Export",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "claude" / "mobility-2035.pptx",
        "dst": "claude-mobility-2035.pptx",
        "notes": "Highest semantic structure (11/11 title placeholders, 7.3% wrap=none) and 4 chart XML parts without .xlsx workbooks; 0 embedded fonts.",
    },
    {
        "slug": "chatgpt",
        "tool": "ChatGPT",
        "surface": "chatgpt.com Web/Mobile (Instant)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "chatgpt" / "mobility-2035.pptx",
        "dst": "chatgpt-mobility-2035.pptx",
        "notes": "Compact pure-vector deck (12.2 boxes/sl, 8.3 vector shapes/sl, 0% wrap=none, 0.05 MB) without images, tables, charts, or embedded fonts.",
    },
    {
        "slug": "microsoft-365-copilot",
        "tool": "Microsoft 365 Copilot",
        "surface": "Microsoft 365 Copilot Chat (OneDrive)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "microsoft-365-copilot" / "mobility-2035.pptx",
        "dst": "microsoft-365-copilot-mobility-2035.pptx",
        "notes": "Minimal structure in chat capture (1.9 text boxes/sl, 0 vector shapes, 0 tables, 0 charts, 0 embedded fonts) over 15.34 MB image payload.",
    },
    {
        "slug": "gamma",
        "tool": "Gamma",
        "surface": "Gamma web app (gamma.app, AI Agent mode)",
        "tested_on": "2026-12-14",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "gamma" / "mobility-2035.pptx",
        "dst": "gamma-mobility-2035.pptx",
        "notes": "Dec 14 native re-run (8 slides, 231 words, 30 text boxes, 3 non-text shapes, 0 tables/charts, 3 speaker-note slides, 3 embedded fonts, 76.7% wrap=none).",
    },
    {
        "slug": "gamma-design",
        "tool": "Gamma.design",
        "surface": "Gamma.design web app (gamma.design)",
        "tested_on": "2026-12-14",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "gamma-design" / "mobility-2035.pptx",
        "dst": "gamma-design-mobility-2035.pptx",
        "notes": "PptxGenJS export on 10x5.625 in canvas (8 slides, 495 words, 86 text boxes, 40 vector shapes, 0% wrap=none, 9.0 pt normalized median font, 0 tables/charts/embedded fonts).",
    },
    {
        "slug": "popai-pro",
        "tool": "PopAI",
        "surface": "PopAI web app (Plus plan, 250 credits)",
        "tested_on": "2026-12-14",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "popai-pro" / "mobility-2035.pptx",
        "dst": "popai-mobility-2035.pptx",
        "notes": "Plus-plan server-side export via Aspose.Slides for Java: all 10 slides are full-slide JPEG images with 0 editable text boxes, 0 vector shapes, 0 tables/charts (100% flattened).",
    },
    {
        "slug": "corporate-baseline",
        "tool": "Control Baseline Fixture",
        "surface": "Hand-Built Reference Template",
        "tested_on": "2026-12-07",
        "task": "baseline",
        "src": BENCHMARK_KIT / "fixtures" / "corporate-baseline-template.pptx",
        "dst": "corporate-baseline-template.pptx",
        "notes": "5-slide OOXML calibration baseline with 1 native table and 2 layouts.",
    },
]


def sanitize_pptx(src: Path, dst: Path) -> str:
    """Copy a .pptx package while anonymizing personal creator fields in docProps/core.xml."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            raw = zin.read(info.filename)
            if info.filename == "docProps/core.xml":
                xml = raw.decode("utf-8", errors="replace")
                for tag in ("dc:creator", "cp:lastModifiedBy"):
                    xml = re.sub(
                        rf"(<{tag}[^>]*>)(.*?)(</{tag}>)",
                        lambda m: f"{m.group(1)}{'Slaide' if m.group(2) == 'Slaide' else 'Benchmark Tester'}{m.group(3)}",
                        xml,
                        flags=re.DOTALL,
                    )
                raw = xml.encode("utf-8")
            zout.writestr(info, raw)
    return hashlib.sha256(dst.read_bytes()).hexdigest()


def _write_csv_and_parquet(rows: list[dict[str, object]], stem: str, out_dir: Path) -> None:
    csv_path = out_dir / f"{stem}.csv"
    pq_path = out_dir / f"{stem}.parquet"
    cols = list(rows[0].keys())
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)
    table = pa.Table.from_pylist([{k: (None if v == "" else v) for k, v in r.items()} for r in rows])
    pq.write_table(table, pq_path)


def main() -> int:
    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    API_V1_DIR.mkdir(parents=True, exist_ok=True)
    PKG_SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)
    NPM_ANALYZER_COPY.parent.mkdir(parents=True, exist_ok=True)

    # Remove legacy nested JSON from dataset/data/ so HF Dataset Viewer only scans typed CSV/Parquet files
    legacy_nested_json = DATA_DIR / "results.json"
    if legacy_nested_json.exists():
        legacy_nested_json.unlink()

    # Keep npm analyzer bit-identical with HF Static Space analyzer
    NPM_ANALYZER_COPY.write_bytes(JS_ANALYZER_SRC.read_bytes())

    rows: list[dict[str, object]] = []
    slide_rows: list[dict[str, object]] = []
    full_records: list[dict[str, object]] = []

    for entry in SOURCES:
        src = Path(entry["src"])
        dst = FIXTURES_DIR / str(entry["dst"])
        orig_report, orig_extras, orig_sha = analyze_pptx(src)
        pub_sha = sanitize_pptx(src, dst)
        pub_report, pub_extras, verified_sha = analyze_pptx(dst)
        assert verified_sha == pub_sha
        assert orig_report == pub_report
        assert orig_extras == pub_extras

        pei = compute_pei(pub_report, pub_extras)
        sens = compute_sensitivity(pub_report, pub_extras)
        legacy = compute_pei_legacy_v1(pub_report, pub_extras)

        row = {
            "tool": entry["tool"],
            "slug": entry["slug"],
            "task": entry["task"],
            "surface": entry["surface"],
            "tested_on": entry["tested_on"],
            "fixture_file": f"fixtures/{entry['dst']}",
            "pei_score": pei.total,
            "pei_chart_priority": sens.chart_priority,
            "pei_minimalist_semantic": sens.minimalist_semantic,
            "pei_legacy_v1": legacy["total"],
            "pei_non_flattening": pei.non_flattening,
            "pei_modular_structure": pei.modular_structure,
            "pei_tables_and_charts": pei.tables_and_charts,
            "pei_theme_and_reflow": pei.theme_and_reflow,
            "pei_font_portability": pei.font_portability,
            "editability_score": pub_report.score,
            "slides": pub_report.slide_count,
            "flattened_slides": pub_report.likely_flattened_slides,
            "title_placeholder_slides": pub_extras.title_placeholder_slides,
            "words": pub_report.total_words,
            "text_boxes": pub_report.total_text_boxes,
            "non_text_shapes": pub_report.non_text_shapes,
            "native_tables": pub_report.total_native_tables,
            "native_charts": pub_report.total_native_charts,
            "charts_with_workbook": pub_extras.charts_with_workbook,
            "images": pub_report.total_images,
            "masters": pub_report.unique_masters,
            "layouts": pub_report.unique_layouts,
            "wrap_none_pct": pub_extras.wrap_none_pct if pub_extras.wrap_none_pct is not None else None,
            "median_font_pt_13in": pub_extras.median_font_pt_13in,
            "pct_words_below_12pt_13in": pub_extras.pct_words_below_12pt_13in,
            "embedded_fonts": "; ".join(pub_extras.embedded_fonts),
            "generator_application": pub_extras.generator_application,
            "file_size_bytes": dst.stat().st_size,
            "original_file_sha256": orig_sha,
            "public_fixture_sha256": pub_sha,
            "notes": entry["notes"],
        }
        rows.append(row)
        full_records.append(
            {
                "metadata": {k: v for k, v in entry.items() if k not in ("src", "dst")},
                "original_file_sha256": orig_sha,
                **report_to_dict(pub_report, pub_extras, str(entry["dst"]), pub_sha, dst.stat().st_size),
            }
        )
        for sl in pub_report.slides:
            slide_rows.append(
                {
                    "tool": entry["tool"],
                    "slug": entry["slug"],
                    "slide_number": sl.number,
                    "slide_path": sl.path,
                    "words": sl.words,
                    "text_boxes": sl.text_boxes,
                    "shapes": sl.shapes,
                    "non_text_shapes": max(0, sl.shapes - sl.text_boxes),
                    "native_tables": sl.native_tables,
                    "native_charts": sl.native_charts,
                    "images": sl.images,
                    "has_animation": sl.has_animation,
                    "layout": sl.layout or "",
                    "master": sl.master or "",
                    "likely_flattened": sl.likely_flattened,
                }
            )

    ai_rows = sorted(
        [r for r in rows if r["slug"] != "corporate-baseline"],
        key=lambda r: (-int(r["pei_score"]), -int(r["pei_minimalist_semantic"])),
    )
    baseline_rows = [r for r in rows if r["slug"] == "corporate-baseline"]
    ordered_rows = ai_rows + baseline_rows

    _write_csv_and_parquet(ordered_rows, "mobility_2035", DATA_DIR)
    _write_csv_and_parquet(slide_rows, "slides", DATA_DIR)

    master_payload = {
        "benchmark_version": "2026.12-v0.2.1",
        "rubric_version": OOXML_PEI_RUBRIC_VERSION,
        "cohort_capture_summary": COHORT_CAPTURE_SUMMARY,
        "sensitivity_presets": SENSITIVITY_PRESETS,
        "academic_references": ACADEMIC_REFERENCES,
        "scored_runs": ordered_rows,
        "detailed_reports": full_records,
    }
    raw_json_str = json.dumps(master_payload, ensure_ascii=False, indent=2)
    (RAW_DIR / "results.json").write_text(raw_json_str, encoding="utf-8")
    PKG_SNAPSHOT_PATH.write_text(raw_json_str, encoding="utf-8")

    (API_V1_DIR / "results.json").write_text(
        json.dumps(
            {
                "version": "2026.12-v0.2.1",
                "rubric_version": OOXML_PEI_RUBRIC_VERSION,
                "cohort_capture_summary": COHORT_CAPTURE_SUMMARY,
                "scored_runs": ordered_rows,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (API_V1_DIR / "sensitivity.json").write_text(
        json.dumps(
            {
                "rubric_version": OOXML_PEI_RUBRIC_VERSION,
                "presets": SENSITIVITY_PRESETS,
                "ranking_stability": [
                    {
                        "tool": r["tool"],
                        "slug": r["slug"],
                        "balanced_v2": r["pei_score"],
                        "chart_priority": r["pei_chart_priority"],
                        "minimalist_semantic": r["pei_minimalist_semantic"],
                        "legacy_v0_1": r["pei_legacy_v1"],
                    }
                    for r in ordered_rows
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (API_V1_DIR / "tools.json").write_text(
        json.dumps({"rubric_version": OOXML_PEI_RUBRIC_VERSION, "tools": TOOL_CATALOG}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (API_V1_DIR / "methodology.json").write_text(
        json.dumps(
            {
                "rubric_version": OOXML_PEI_RUBRIC_VERSION,
                "sensitivity_presets": SENSITIVITY_PRESETS,
                "cohort_capture_summary": COHORT_CAPTURE_SUMMARY,
                "academic_references": ACADEMIC_REFERENCES,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    for r in ordered_rows:
        print(
            f"  {r['tool']:26s} | PEI-v0.2={r['pei_score']:3d} "
            f"(Chart={r['pei_chart_priority']:2d} Min={r['pei_minimalist_semantic']:2d} v1={r['pei_legacy_v1']:2d}) "
            f"| NF={r['pei_non_flattening']} MS={r['pei_modular_structure']} TC={r['pei_tables_and_charts']} TR={r['pei_theme_and_reflow']} FP={r['pei_font_portability']}"
        )
    print(f"Exported {len(ordered_rows)} summary rows + {len(slide_rows)} slide rows to CSV/Parquet & API v1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
