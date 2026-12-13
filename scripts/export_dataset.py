"""Export sanitized public .pptx fixtures and benchmark dataset files from benchmark-kit."""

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

from pptx_editability_audit import analyze_pptx, report_to_dict  # noqa: E402

FIXTURES_DIR = ROOT / "dataset" / "fixtures"
DATA_DIR = ROOT / "dataset" / "data"

SOURCES = [
    {
        "slug": "corporate-baseline",
        "tool": "Corporate Baseline Fixture",
        "surface": "Control template",
        "tested_on": "2026-12-07",
        "task": "baseline",
        "src": BENCHMARK_KIT / "fixtures" / "corporate-baseline-template.pptx",
        "dst": "corporate-baseline-template.pptx",
        "notes": "Hand-built 5-slide control deck to calibrate OOXML inspection.",
    },
    {
        "slug": "slaide",
        "tool": "Slaide",
        "surface": "Slaide web app (Standard)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "slaide" / "mobility-2035.pptx",
        "dst": "slaide-mobility-2035.pptx",
        "notes": "Charts export as editable vector shapes/images rather than Excel-linked chart objects; animation requested in a follow-up prompt so animation counts are not comparable.",
    },
    {
        "slug": "claude",
        "tool": "Claude",
        "surface": "Claude presentation export (re-saved via Microsoft PowerPoint)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "claude" / "mobility-2035.pptx",
        "dst": "claude-mobility-2035.pptx",
        "notes": "Built on PowerPoint's German default template; charts use OOXML chart parts without embedded Excel workbooks (4 charts, 0 workbooks).",
    },
    {
        "slug": "manus-ai",
        "tool": "Manus",
        "surface": "Manus web app (Manus 2.0 Lite)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "manus-ai" / "mobility-2035.pptx",
        "dst": "manus-ai-mobility-2035.pptx",
        "notes": "Includes 1 native chart backed by an embedded .xlsx workbook.",
    },
    {
        "slug": "chatgpt",
        "tool": "ChatGPT",
        "surface": "chatgpt.com mobile browser (Instant / Sofort)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "chatgpt" / "mobility-2035.pptx",
        "dst": "chatgpt-mobility-2035.pptx",
        "notes": "Pure text/shapes deck without embedded fonts or media files.",
    },
    {
        "slug": "canva",
        "tool": "Canva",
        "surface": "Canva AI",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "canva" / "mobility-2035.pptx",
        "dst": "canva-mobility-2035.pptx",
        "notes": "Slide 1 is blank (no text boxes/shapes/images), causing the 97/100 editability score.",
    },
    {
        "slug": "microsoft-365-copilot",
        "tool": "Microsoft 365 Copilot (chat)",
        "surface": "Microsoft 365 Copilot chat (OneDrive save)",
        "tested_on": "2026-12-07",
        "task": "mobility-2035",
        "src": BENCHMARK_KIT / "submissions" / "microsoft-365-copilot" / "mobility-2035.pptx",
        "dst": "microsoft-365-copilot-mobility-2035.pptx",
        "notes": "8 slides, German output because the 'auf englisch' clause was omitted on that prompt; 0 non-text shapes.",
    },
]

EXCLUDED_RUNS = [
    {"tool": "Gamma", "status": "not-scored", "reason": "Captured file was saved by PowerPoint for Mac with one pasted picture per slide (not Gamma's raw export button)."},
    {"tool": "Presentations.AI", "status": "not-scored", "reason": "Captured file held one pasted picture per slide from PowerPoint for Mac instead of raw export."},
    {"tool": "Genspark", "status": "not-scored", "reason": "Captured file held one pasted picture per slide instead of raw export."},
    {"tool": "PopAI", "status": "not-scored", "reason": "Captured file held one pasted picture per slide instead of raw export."},
    {"tool": "Decktopus", "status": "not-scored", "reason": "Captured file held one pasted picture per slide instead of raw export."},
    {"tool": "Slidesgo", "status": "not-scored", "reason": "Captured file held one pasted picture per slide instead of raw export."},
    {"tool": "ViziSlides", "status": "not-scored", "reason": "Captured file held one pasted picture per slide instead of raw export."},
    {"tool": "Pitch", "status": "pdf-only", "reason": "Pitch Free provides branded PDF export only (9 pages, no .pptx file on Free tier)."},
]


def sanitize_pptx(src: Path, dst: Path) -> str:
    """Copy a .pptx package while anonymizing personal creator fields in docProps/core.xml."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            raw = zin.read(info.filename)
            if info.filename == "docProps/core.xml":
                xml = raw.decode("utf-8", errors="replace")
                xml = re.sub(
                    r"(<dc:creator[^>]*>)(.*?)(</dc:creator>)",
                    lambda m: f"{m.group(1)}{'Slaide' if m.group(2) == 'Slaide' else 'Benchmark Tester'}{m.group(3)}",
                    xml,
                    flags=re.DOTALL,
                )
                xml = re.sub(
                    r"(<cp:lastModifiedBy[^>]*>)(.*?)(</cp:lastModifiedBy>)",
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

        row = {
            "tool": entry["tool"],
            "slug": entry["slug"],
            "task": entry["task"],
            "surface": entry["surface"],
            "tested_on": entry["tested_on"],
            "fixture_file": f"fixtures/{entry['dst']}",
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

    csv_path = DATA_DIR / "mobility_2035.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    json_path = DATA_DIR / "results.json"
    json_path.write_text(
        json.dumps(
            {
                "benchmark_version": "2026.12",
                "prompt_de": "Erstelle eine Präsentation zum Thema „Stadt der Zukunft: Mobilität in 2035“ für ein allgemeines, interessiertes Publikum auf englisch",
                "prompt_en": "Create a presentation on 'City of the Future: Mobility in 2035' for a general, interested audience, in English.",
                "scored_runs": rows,
                "excluded_runs": EXCLUDED_RUNS,
                "detailed_reports": full_records,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Exported {len(rows)} sanitized fixtures and benchmark data to {DATA_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
