"""Hugging Face Space & local Gradio UI for OOXML PowerPoint (.pptx) editability checks & PEI-100 benchmark."""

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
    compute_pei,
    format_markdown_report,
    report_to_dict,
)

DATA_DIR = ROOT / "dataset" / "data"
FIXTURES_DIR = ROOT / "dataset" / "fixtures"

SAMPLE_OPTIONS: dict[str, Path] = {
    "Slaide (PEI 90/100 · Mobility 2035 · 13 slides)": FIXTURES_DIR / "slaide-mobility-2035.pptx",
    "ChatGPT (PEI 67/100 · Mobility 2035 · 12 slides)": FIXTURES_DIR / "chatgpt-mobility-2035.pptx",
    "Manus (PEI 67/100 · Mobility 2035 · 10 slides)": FIXTURES_DIR / "manus-ai-mobility-2035.pptx",
    "Claude (PEI 62/100 · Mobility 2035 · 11 slides)": FIXTURES_DIR / "claude-mobility-2035.pptx",
    "Canva (PEI 60/100 · Mobility 2035 · 7 slides)": FIXTURES_DIR / "canva-mobility-2035.pptx",
    "Microsoft 365 Copilot (PEI 43/100 · Mobility 2035 · 8 slides)": FIXTURES_DIR / "microsoft-365-copilot-mobility-2035.pptx",
    "Control Baseline Template (PEI 52/100 · 5 slides)": FIXTURES_DIR / "corporate-baseline-template.pptx",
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


def load_benchmark_tables() -> tuple[list[list[Any]], list[str]]:
    csv_path = DATA_DIR / "mobility_2035.csv"
    scored_rows: list[list[Any]] = []
    headers = [
        "Tool",
        "PEI-100 Score",
        "Base Score",
        "Slides",
        "Words (/slide)",
        "Text Boxes (/slide)",
        "Vector Shapes (/slide)",
        "Tables",
        "Charts (Workbook)",
        "Packaging & Fonts",
        "Wrap None %",
        "Median Font (pt)",
        "Embedded Fonts",
        "Generator",
        "Notes",
    ]
    with csv_path.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            slides = max(1, int(row["slides"]))
            words = int(row["words"])
            boxes = int(row["text_boxes"])
            shapes = int(row["non_text_shapes"])
            scored_rows.append(
                [
                    row["tool"],
                    int(row["pei_score"]),
                    int(row["editability_score"]),
                    slides,
                    f"{words} ({words / slides:.1f})",
                    f"{boxes} ({boxes / slides:.1f})",
                    f"{shapes} ({shapes / slides:.1f})",
                    int(row["native_tables"]),
                    f"{row['native_charts']} ({row['charts_with_workbook']})",
                    f"{row['pei_packaging_fonts']}/15",
                    row["wrap_none_pct"] or "—",
                    row["median_font_pt_13in"] or "—",
                    row["embedded_fonts"] or "—",
                    row["generator_application"] or "—",
                    row["notes"],
                ]
            )
    return scored_rows, headers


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
        msg = "Upload a `.pptx` file or pick one of the evaluated benchmark exports above."
        return msg, [], msg, "{}"

    try:
        report, extras, sha256 = analyze_pptx(target_path, locale=loc)  # type: ignore[arg-type]
    except PptxEditabilityError as exc:
        err = f"**Error (`{exc.code}`):** {exc}"
        return err, [], err, json.dumps({"error": exc.code, "detail": str(exc)}, indent=2)
    except Exception as exc:  # pragma: no cover - defensive UI boundary
        err = f"**Error:** {exc}"
        return err, [], err, json.dumps({"error": str(exc)}, indent=2)

    pei = compute_pei(report, extras)
    check_lines = "\n".join(
        f"- {'PASS' if c.passed else 'WARN'} — **{c.label}:** {c.detail}" for c in report.checks
    )
    summary_md = (
        f"### {display_name} — PEI-100 Score: **{pei.total}/100** (Base Anti-Flattening: **{report.score}/100**)\n\n"
        f"| Dimension | Measured |\n|---|---|\n"
        f"| 1. Non-Flattening Integrity (`max 30`) | **{pei.non_flattening}/30** ({report.slide_count} slides, {report.likely_flattened_slides} flattened) |\n"
        f"| 2. Editable Containers & Words (`max 25`) | **{pei.containers}/25** ({report.total_text_boxes} boxes = {report.total_text_boxes / max(1, report.slide_count):.1f}/slide, {report.total_words} words) |\n"
        f"| 3. Vector Geometry & Tables (`max 20`) | **{pei.geometry_tables}/20** ({report.non_text_shapes} vector shapes, {report.total_native_tables} native table) |\n"
        f"| 4. Masters, Coverage & Font Embedding (`max 15`) | **{pei.packaging_fonts}/15** ({report.unique_masters}M/{report.unique_layouts}L, {len(extras.embedded_fonts)} embedded fonts) |\n"
        f"| 5. Native Charts & `.xlsx` Workbooks (`max 10`) | **{pei.chart_workbooks}/10** ({report.total_native_charts} chart parts, {extras.charts_with_workbook} `.xlsx` workbooks) |\n"
        f"| Reflow (`wrap=\"none\"`) / Median Font (`13.333\"`) | {extras.wrap_none_pct if extras.wrap_none_pct is not None else '—'}% / {extras.median_font_pt_13in or '—'} pt |\n\n"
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
    scored_rows, scored_headers = load_benchmark_tables()
    sample_choices = list(SAMPLE_OPTIONS.keys())
    initial_summary, initial_slides, initial_md, initial_json = inspect_deck(
        None, sample_choices[0], "en"
    )

    with gr.Blocks(title="Best AI Presentation Makers (2026) — Empirical OOXML PEI-100 Benchmark & Checker") as demo:
        gr.Markdown(
            """
# Best AI Presentation Makers (2026): Empirical OOXML `.pptx` Editability Audit (`PEI-100`)

Verify whether an AI presentation maker exports production-ready editable PowerPoint objects (`<p:sp>` containers, vector shapes, masters, native tables, embedded fonts, and `.xlsx` charts) using the open **Production Editability Index (`PEI-100`)**.

- **Research Portal:** [best-ai-presentation-maker.com](https://best-ai-presentation-maker.com/)
- **Open Benchmark Dataset:** [best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
- **CLI & MIT Source Code:** [github.com/Lugier/pptx-editability-benchmark](https://github.com/Lugier/pptx-editability-benchmark)
            """
        )

        with gr.Tabs():
            with gr.Tab("1. Free .pptx Editability Checker"):
                with gr.Row():
                    file_input = gr.File(
                        label="Upload your .pptx / .potx / .ppsx file (optional — leave empty to inspect an evaluated sample)",
                        file_types=[".pptx", ".potx", ".ppsx"],
                        type="filepath",
                    )
                    with gr.Column():
                        sample_dropdown = gr.Dropdown(
                            choices=sample_choices,
                            value=sample_choices[0],
                            label="Or inspect a verified Mobility 2035 vendor export",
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

            with gr.Tab("2. PEI-100 Empirical Ranking (Mobility 2035)"):
                gr.Markdown(
                    """
### Cohort Eligibility & Quantitative Ranking (`n = 6` Native Vendor `.pptx` Exports + Baseline)

Only genuine, native OOXML `.pptx` vendor exports passing package validation (`<p:sld>` editable structures) were admitted to this cohort. Each deck is scored deterministically out of `100`:
- **Slaide (`#1`, `90/100`)** maximizes editable container density (`25/25`), vector geometry & native tables (`20/20`), and master/font packaging (`15/15`), while scoring `0/10` on native Excel-backed charts (charts export as editable shapes/images).
- **ChatGPT (`67/100`)** and **Manus (`67/100`)** tie for `#2`, followed by **Claude (`62/100`)**, **Canva (`60/100`)**, and **Microsoft 365 Copilot (`43/100`)**.
                    """
                )
                gr.Dataframe(
                    headers=scored_headers,
                    value=scored_rows,
                    label="Evaluated Native OOXML Exports (Sorted by PEI-100)",
                    interactive=False,
                )

    return demo


app = create_app()

if __name__ == "__main__":
    app.launch(theme=gr.themes.Soft())
