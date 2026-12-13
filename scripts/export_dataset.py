"""Export sanitized public .pptx fixtures and PEI-100 benchmark dataset files."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FOLIO_ROOT = ROOT.parents[1]
BENCHMARK_KIT = FOLIO_ROOT / "benchmark-kit"
sys.path.insert(0, str(ROOT / "src"))

from pptx_editability_audit import analyze_pptx, compute_pei, report_to_dict  # noqa: E402

FIXTURES_DIR = ROOT / "dataset" / "fixtures"
DATA_DIR = ROOT / "dataset" / "data"

SOURCES = [
    {
        "slug": "slaide",
        "tool": "Slaide",
        "surface": "Slaide Web App (Standard)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "slaide" / "mobility-2035.pptx",
        "dst": "slaide-mobility-2035.pptx",
        "notes": "Highest editable container density (21.3 text boxes/slide), vector geometry (16.2 shapes/slide), 1 native table, and 4 embedded font families; charts export as editable shapes/images rather than .xlsx chart parts.",
    },
    {
        "slug": "chatgpt",
        "tool": "ChatGPT",
        "surface": "chatgpt.com Web/Mobile (Instant)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "chatgpt" / "mobility-2035.pptx",
        "dst": "chatgpt-mobility-2035.pptx",
        "notes": "Pure vector shape & text scaffolding without images, tables, charts, or embedded fonts (0.05 MB).",
    },
    {
        "slug": "manus-ai",
        "tool": "Manus",
        "surface": "Manus Web App (Manus 2.0 Lite)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "manus-ai" / "mobility-2035.pptx",
        "dst": "manus-ai-mobility-2035.pptx",
        "notes": "Includes 1 native OOXML chart backed by an embedded .xlsx workbook and 2 embedded fonts (23.03 MB package).",
    },
    {
        "slug": "claude",
        "tool": "Claude",
        "surface": "Claude Presentation Export",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "claude" / "mobility-2035.pptx",
        "dst": "claude-mobility-2035.pptx",
        "notes": "Emits 4 OOXML chart XML parts without embedded .xlsx workbooks and low wrap='none' lock (7.3%); 0 embedded fonts.",
    },
    {
        "slug": "canva",
        "tool": "Canva",
        "surface": "Canva AI",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "canva" / "mobility-2035.pptx",
        "dst": "canva-mobility-2035.pptx",
        "notes": "5 embedded font entries and clean typography (20.88 pt median), though Slide 1 contained no editable text boxes or shapes.",
    },
    {
        "slug": "microsoft-365-copilot",
        "tool": "Microsoft 365 Copilot",
        "surface": "Microsoft 365 Copilot Chat (OneDrive)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "microsoft-365-copilot" / "mobility-2035.pptx",
        "dst": "microsoft-365-copilot-mobility-2035.pptx",
        "notes": "Minimal structure (1.9 text boxes/slide, 109 words total, 0 vector shapes, 0 embedded fonts) over 15.34 MB image payload.",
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


def main() -> int:
    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, object]] = []
    full_records: list[dict[str, object]] = []

    for entry in SOURCES:
        src = Path(entry["src"])
        dst = FIXTURES_DIR / str(entry["dst"])
        orig_report, orig_extras, orig_sha = analyze_pptx(src)
        pub_sha = sanitize_pptx(src, dst)
        pub_report, pub_extras, verified_sha = analyze_pptx(dst)
        assert verified_sha == pub_sha
        assert orig_report == pub_report, f"Report mismatch after sanitizing {src}"
        assert orig_extras == pub_extras, f"Extras mismatch after sanitizing {src}"

        pei = compute_pei(pub_report, pub_extras)
        row = {
            "tool": entry["tool"],
            "slug": entry["slug"],
            "task": entry["task"],
            "surface": entry["surface"],
            "tested_on": entry["tested_on"],
            "fixture_file": f"fixtures/{entry['dst']}",
            "pei_score": pei.total,
            "pei_non_flattening": pei.non_flattening,
            "pei_containers": pei.containers,
            "pei_geometry_tables": pei.geometry_tables,
            "pei_packaging_fonts": pei.packaging_fonts,
            "pei_chart_workbooks": pei.chart_workbooks,
            "editability_score": pub_report.score,
            "slides": pub_report.slide_count,
            "flattened_slides": pub_report.likely_flattened_slides,
            "words": pub_report.total_words,
            "text_boxes": pub_report.total_text_boxes,
            "non_text_shapes": pub_report.non_text_shapes,
            "native_tables": pub_report.total_native_tables,
            "native_charts": pub_report.total_native_charts,
            "charts_with_workbook": pub_extras.charts_with_workbook,
            "images": pub_report.total_images,
            "masters": pub_report.unique_masters,
            "layouts": pub_report.unique_layouts,
            "wrap_none_pct": pub_extras.wrap_none_pct if pub_extras.wrap_none_pct is not None else "",
            "median_font_pt_13in": pub_extras.median_font_pt_13in if pub_extras.median_font_pt_13in is not None else "",
            "pct_words_below_12pt_13in": pub_extras.pct_words_below_12pt_13in if pub_extras.pct_words_below_12pt_13in is not None else "",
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

    # Sort evaluable AI exports descending by PEI-100 score, keeping baseline at end for clarity.
    ai_rows = sorted(
        [r for r in rows if r["slug"] != "corporate-baseline"],
        key=lambda r: (-int(r["pei_score"]), -int(r["text_boxes"])),
    )
    baseline_rows = [r for r in rows if r["slug"] == "corporate-baseline"]
    ordered_rows = ai_rows + baseline_rows

    csv_path = DATA_DIR / "mobility_2035.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(ordered_rows[0].keys()))
        writer.writeheader()
        writer.writerows(ordered_rows)

    json_path = DATA_DIR / "results.json"
    json_path.write_text(
        json.dumps(
            {
                "benchmark_version": "2026.12",
                "eligibility_protocol": (
                    "Only native vendor OOXML .pptx packages that export editable slide elements rather than "
                    "non-.pptx documents or flat image-only re-saves were admitted to the evaluated cohort "
                    "(n = 6 AI presentation exports plus 1 calibration baseline)."
                ),
                "pei_methodology": {
                    "non_flattening_max": 30,
                    "containers_max": 25,
                    "geometry_tables_max": 20,
                    "packaging_fonts_max": 15,
                    "chart_workbooks_max": 10,
                    "total_max": 100,
                },
                "prompt_de": "Erstelle eine Präsentation zum Thema „Stadt der Zukunft: Mobilität in 2035“ für ein allgemeines, interessiertes Publikum auf englisch",
                "prompt_en": "Create a presentation on 'City of the Future: Mobility in 2035' for a general, interested audience, in English.",
                "scored_runs": ordered_rows,
                "detailed_reports": full_records,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    for r in ordered_rows:
        print(
            f"  {r['tool']:26s} | PEI={r['pei_score']:3d}/100 "
            f"(NF={r['pei_non_flattening']} C={r['pei_containers']} G={r['pei_geometry_tables']} P={r['pei_packaging_fonts']} X={r['pei_chart_workbooks']}) "
            f"| Base={r['editability_score']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
