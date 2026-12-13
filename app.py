"""Hugging Face Space & local Gradio UI for OOXML PowerPoint (.pptx) editability checks."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import sys
from typing import Any

import gradio as gr

ROOT = Path(__file__).resolve().parent
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from pptx_editability_audit import (  # noqa: E402
    PptxEditabilityError,
    analyze_pptx,
    format_markdown_report,
    report_to_dict,
)

DATA_DIR = ROOT / "dataset" / "data"
FIXTURES_DIR = ROOT / "dataset" / "fixtures"

SAMPLE_OPTIONS: dict[str, Path] = {
    "Slaide (Mobility 2035 · 13 slides)": FIXTURES_DIR / "slaide-mobility-2035.pptx",
    "Claude (Mobility 2035 · 11 slides)": FIXTURES_DIR / "claude-mobility-2035.pptx",
    "Manus (Mobility 2035 · 10 slides)": FIXTURES_DIR / "manus-ai-mobility-2035.pptx",
    "ChatGPT (Mobility 2035 · 12 slides)": FIXTURES_DIR / "chatgpt-mobility-2035.pptx",
    "Canva (Mobility 2035 · 7 slides)": FIXTURES_DIR / "canva-mobility-2035.pptx",
    "Microsoft 365 Copilot (Mobility 2035 · 8 slides)": FIXTURES_DIR / "microsoft-365-copilot-mobility-2035.pptx",
    "Corporate Baseline Template (5 slides)": FIXTURES_DIR / "corporate-baseline-template.pptx",
}

SLIDE_HEADERS = [
    "Slide",
    "Words",
    "Text Boxes",
    "Shapes",
    "Native Tables",
    "Native Charts",
    "Images",
    "Animated",
    "Status",
]


def load_benchmark_tables() -> tuple[list[list[Any]], list[str], list[list[Any]], list[str]]:
    csv_path = DATA_DIR / "mobility_2035.csv"
    scored_rows: list[list[Any]] = []
    headers = [
        "Tool",
        "Score (/100)",
        "Slides",
        "Flattened",
        "Words",
        "Text Boxes",
        "Non-Text Shapes",
        "Tables",
        "Charts (Workbook)",
        "Images",
        "Wrap None %",
        "Median Font (pt)",
        "Embedded Fonts",
        "Generator",
    ]
    with csv_path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            scored_rows.append(
                [
                    row["tool"],
                    int(row["editability_score"]),
                    int(row["slides"]),
                    int(row["flattened_slides"]),
                    int(row["words"]),
                    int(row["text_boxes"]),
                    int(row["non_text_shapes"]),
                    int(row["native_tables"]),
                    f"{row['native_charts']} ({row['charts_with_workbook']})",
                    int(row["images"]),
                    row["wrap_none_pct"] or "—",
                    row["median_font_pt_13in"] or "—",
                    row["embedded_fonts"] or "—",
                    row["generator_application"] or "—",
                ]
            )

    results_data = json.loads((DATA_DIR / "results.json").read_text(encoding="utf-8"))
    excluded_headers = ["Tool", "Status", "Why Not Scored"]
    excluded_rows = [[x["tool"], x["status"], x["reason"]] for x in results_data.get("excluded_runs", [])]
    return scored_rows, headers, excluded_rows, excluded_headers


def inspect_deck(
    uploaded_file: str | None,
    sample_name: str,
    locale: str = "en",
) -> tuple[str, list[list[Any]], str, str]:
    """Analyze either an uploaded file or selected sample fixture and format UI outputs."""
    loc = "de" if locale == "de" else "en"
    target_path: Path | None = None
    display_name = ""

    if uploaded_file:
        target_path = Path(uploaded_file)
        display_name = target_path.name
    elif sample_name and sample_name in SAMPLE_OPTIONS:
        candidate = SAMPLE_OPTIONS[sample_name]
        if candidate.exists():
            target_path = candidate
            display_name = candidate.name

    if not target_path or not target_path.exists():
        msg = "Upload a `.pptx` file or pick one of the benchmark decks above."
        return msg, [], msg, "{}"

    try:
        report, extras, sha256 = analyze_pptx(target_path, locale=loc)  # type: ignore[arg-type]
    except PptxEditabilityError as exc:
        err = f"**Error (`{exc.code}`):** {exc}"
        return err, [], err, json.dumps({"error": exc.code, "detail": str(exc)}, indent=2)
    except Exception as exc:  # pragma: no cover - defensive UI boundary
        err = f"**Error:** {exc}"
        return err, [], err, json.dumps({"error": str(exc)}, indent=2)

    check_lines = "\n".join(
        f"- {'PASS' if c.passed else 'WARN'} — **{c.label}:** {c.detail}" for c in report.checks
    )
    summary_md = (
        f"### {display_name} — Editability Score: **{report.score}/100**\n\n"
        f"| Metric | Value |\n|---|---|\n"
        f"| Slides (Flattened image-only) | {report.slide_count} ({report.likely_flattened_slides}) |\n"
        f"| Selectable Words / Text Boxes | {report.total_words} / {report.total_text_boxes} |\n"
        f"| Shapes (Non-text shapes) | {report.total_shapes} ({report.non_text_shapes}) |\n"
        f"| Native Tables / Charts (With Workbook) | {report.total_native_tables} / {report.total_native_charts} ({extras.charts_with_workbook}) |\n"
        f"| Masters / Layouts | {report.unique_masters} / {report.unique_layouts} |\n"
        f"| `wrap=\"none\"` Text Boxes | {extras.wrap_none_pct if extras.wrap_none_pct is not None else '—'}% |\n"
        f"| Median Font Size (13.333\" scale) | {extras.median_font_pt_13in or '—'} pt |\n"
        f"| Generator App | `{extras.generator_application or '—'}` |\n\n"
        f"#### Checks\n{check_lines}"
    )

    slide_rows = [
        [
            s.number,
            s.words,
            s.text_boxes,
            s.shapes,
            s.native_tables,
            s.native_charts,
            s.images,
            "Yes" if s.has_animation else "No",
            "Likely flattened" if s.likely_flattened else "Editable",
        ]
        for s in report.slides
    ]
    md_report = format_markdown_report(report, extras, display_name, locale=loc)  # type: ignore[arg-type]
    json_payload = json.dumps(
        report_to_dict(report, extras, display_name, sha256, target_path.stat().st_size),
        ensure_ascii=False,
        indent=2,
    )
    return summary_md, slide_rows, md_report, json_payload


def create_app() -> gr.Blocks:
    scored_rows, scored_headers, excluded_rows, excluded_headers = load_benchmark_tables()
    sample_choices = list(SAMPLE_OPTIONS.keys())
    initial_summary, initial_slides, initial_md, initial_json = inspect_deck(
        None, sample_choices[0], "en"
    )

    with gr.Blocks(title="PowerPoint (.pptx) Editability Checker & 2026 AI Export Benchmark") as demo:
        gr.Markdown(
            """
# PowerPoint (`.pptx`) Editability Checker & 2026 AI Benchmark

Inspect whether any AI-generated `.pptx` file actually exports **editable OOXML text boxes, shapes, masters, tables, and workbook-backed charts** — or flattened slide pictures.

Built from the open-source [`pptx-editability-audit`](https://github.com/Lugier/pptx-editability-benchmark) OOXML analyzer maintained by [Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark) (same engine as [`slaide.de/check-powerpoint-editability`](https://www.slaide.de/check-powerpoint-editability)).
            """
        )

        with gr.Tabs():
            with gr.Tab("Inspect .pptx File"):
                with gr.Row():
                    file_input = gr.File(
                        label="Upload your .pptx / .potx / .ppsx file (optional — leave empty to inspect a benchmark sample)",
                        file_types=[".pptx", ".potx", ".ppsx"],
                        type="filepath",
                    )
                    with gr.Column():
                        sample_dropdown = gr.Dropdown(
                            choices=sample_choices,
                            value=sample_choices[0],
                            label="Or inspect a real Mobility 2035 benchmark export",
                        )
                        locale_radio = gr.Radio(
                            choices=[("English", "en"), ("Deutsch", "de")],
                            value="en",
                            label="Report Language",
                        )
                        run_btn = gr.Button("Analyze PowerPoint Editability", variant="primary")

                summary_out = gr.Markdown(value=initial_summary)
                slides_out = gr.Dataframe(
                    headers=SLIDE_HEADERS,
                    value=initial_slides,
                    label="Per-Slide OOXML Breakdown",
                    interactive=False,
                )
                with gr.Accordion("Full Markdown & JSON Forensic Report", open=False):
                    md_out = gr.Markdown(value=initial_md)
                    json_out = gr.Code(value=initial_json, language="json", label="Raw JSON Output")

                for trigger in (run_btn.click, file_input.change, sample_dropdown.change, locale_radio.change):
                    trigger(
                        fn=inspect_deck,
                        inputs=[file_input, sample_dropdown, locale_radio],
                        outputs=[summary_out, slides_out, md_out, json_out],
                    )

            with gr.Tab("2026 AI Export Benchmark Dataset"):
                gr.Markdown(
                    """
### Open Brief: *"City of the Future: Mobility in 2035"* (December 2026)

Every scored row below comes from inspecting the untouched vendor `.pptx` export with `pptx-editability-audit`.
- **Important disclosure on Slaide:** Slaide exports editable text boxes (`277`), shapes (`211` non-text shapes), and native tables (`1`), but currently exports charts as **editable vector shapes/images** (`0` native Excel-linked chart objects). Also, Slaide's animations were added in a follow-up prompt and are excluded from cross-tool comparison.
- **Methodology & full write-up:** [slaide.de/editable-powerpoint-export-benchmark](https://www.slaide.de/editable-powerpoint-export-benchmark) · [best-ai-presentation-maker.com benchmark](https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/)
                    """
                )
                gr.Dataframe(
                    headers=scored_headers,
                    value=scored_rows,
                    label="Scored Vendor Exports (7 OOXML Packages)",
                    interactive=False,
                )
                gr.Markdown("### Captured Files Excluded From Scoring (`not-scored` / `pdf-only`)")
                gr.Dataframe(
                    headers=excluded_headers,
                    value=excluded_rows,
                    label="Excluded Submissions (Transparent Audit Trail)",
                    interactive=False,
                )

    return demo


app = create_app()

if __name__ == "__main__":
    app.launch(theme=gr.themes.Soft())
