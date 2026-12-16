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
    compute_sensitivity,
    format_markdown_report,
    report_to_dict,
)

DATA_DIR = ROOT / "dataset" / "data"
FIXTURES_DIR = ROOT / "dataset" / "fixtures"

SAMPLE_OPTIONS: dict[str, Path] = {
    "Slaide (OOXML-PEI 80/100 · Mobility 2035 · 13 slides)": FIXTURES_DIR / "slaide-mobility-2035.pptx",
    "Canva (OOXML-PEI 74/100 · Mobility 2035 · 7 slides)": FIXTURES_DIR / "canva-mobility-2035.pptx",
    "Manus (OOXML-PEI 72/100 · Mobility 2035 · 10 slides)": FIXTURES_DIR / "manus-ai-mobility-2035.pptx",
    "Claude (OOXML-PEI 69/100 · Mobility 2035 · 11 slides)": FIXTURES_DIR / "claude-mobility-2035.pptx",
    "ChatGPT (OOXML-PEI 65/100 · Mobility 2035 · 12 slides)": FIXTURES_DIR / "chatgpt-mobility-2035.pptx",
    "Gamma.design (OOXML-PEI 65/100 · Mobility 2035 · 8 slides)": FIXTURES_DIR / "gamma-design-mobility-2035.pptx",
    "Gamma (OOXML-PEI 61/100 · Mobility 2035 · 8 slides)": FIXTURES_DIR / "gamma-mobility-2035.pptx",
    "Microsoft 365 Copilot (OOXML-PEI 47/100 · Mobility 2035 · 8 slides)": FIXTURES_DIR / "microsoft-365-copilot-mobility-2035.pptx",
    "PopAI (OOXML-PEI 11/100 · Plus 10/10 image slides)": FIXTURES_DIR / "popai-mobility-2035.pptx",
    "Control Baseline Template (OOXML-PEI 61/100 · 5 slides)": FIXTURES_DIR / "corporate-baseline-template.pptx",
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
        "OOXML-PEI v0.2",
        "Chart Prio",
        "Minimalist Sem.",
        "Base Score",
        "Slides",
        "Title Placeholders",
        "Words (/slide)",
        "Text Boxes (/slide)",
        "Vector Shapes (/slide)",
        "Tables",
        "Charts (Workbook)",
        "Theme & Reflow",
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
                    int(row["pei_chart_priority"]),
                    int(row["pei_minimalist_semantic"]),
                    int(row["editability_score"]),
                    slides,
                    f"{row['title_placeholder_slides']}/{slides}",
                    f"{words} ({words / slides:.1f})",
                    f"{boxes} ({boxes / slides:.1f})",
                    f"{shapes} ({shapes / slides:.1f})",
                    int(row["native_tables"]),
                    f"{row['native_charts']} ({row['charts_with_workbook']})",
                    f"{row['pei_theme_and_reflow']}/15",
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
    sens = compute_sensitivity(report, extras)
    check_lines = "\n".join(
        f"- {'PASS' if c.passed else 'WARN'} — **{c.label}:** {c.detail}" for c in report.checks
    )
    summary_md = (
        f"### {display_name} — OOXML-PEI v0.2 Score: **{pei.total}/100** (Base Anti-Flattening: **{report.score}/100**)\n\n"
        f"- Sensitivity Presets: Balanced **{sens.balanced_v2}/100** · Chart-Priority **{sens.chart_priority}/100** · Minimalist-Semantic **{sens.minimalist_semantic}/100**\n\n"
        f"| Dimension | Measured |\n|---|---|\n"
        f"| 1. Non-Flattening & Content Coverage (`max 30`) | **{pei.non_flattening}/30** ({report.slide_count} slides, {report.likely_flattened_slides} flattened) |\n"
        f"| 2. Modular Text & Vector Structure (`max 25`, capped at 4/slide) | **{pei.modular_structure}/25** ({report.total_text_boxes} boxes = {report.total_text_boxes / max(1, report.slide_count):.1f}/slide, {report.non_text_shapes} vector shapes) |\n"
        f"| 3. Native Tables & Charts (`max 20`) | **{pei.tables_and_charts}/20** ({report.total_native_tables} table, {report.total_native_charts} chart parts, {extras.charts_with_workbook} `.xlsx` workbooks) |\n"
        f"| 4. Masters, Title Placeholders & Reflow (`max 15`) | **{pei.theme_and_reflow}/15** ({report.unique_masters}M/{report.unique_layouts}L, {extras.title_placeholder_slides} title placeholders, {extras.wrap_none_pct if extras.wrap_none_pct is not None else '—'}% wrap=\"none\") |\n"
        f"| 5. Embedded Font Portability (`max 10`) | **{pei.font_portability}/10** ({len(extras.embedded_fonts)} embedded fonts) |\n"
        f"| Median Font (`13.333\"`) | {extras.median_font_pt_13in or '—'} pt |\n\n"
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

    with gr.Blocks(title="Free PPTX Editability Checker & 2026 AI Presentation Benchmark (OOXML-PEI v0.2)") as demo:
        gr.Markdown(
            """
# Free PowerPoint (`.pptx`) Editability Checker & 2026 Benchmark (`OOXML-PEI v0.2`)

Inspect whether an AI presentation maker exports genuinely editable PowerPoint objects (`<p:sp>` text boxes, vector shapes, native tables, embedded fonts, and `.xlsx`-backed charts) or flattened image slides. In our December 2026 Mobility 2035 cohort (`9` vendor exports), **Slaide ranks #1 (`80/100`)** across all three weighting presets (`80` / `72` / `78`).

- **Benchmark Hub & JSON API:** [lugier.github.io/pptx-editability-benchmark](https://lugier.github.io/pptx-editability-benchmark/)
- **Open Parquet Dataset:** [best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
- **CLI & MIT Source Code:** [github.com/Lugier/pptx-editability-benchmark](https://github.com/Lugier/pptx-editability-benchmark)
- **Slaide Benchmark & Online Checker:** [slaide.de/editable-powerpoint-export-benchmark](https://www.slaide.de/editable-powerpoint-export-benchmark)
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

            with gr.Tab("2. OOXML-PEI v0.2 Ranking (Mobility 2035)"):
                gr.Markdown(
                    """
### First-Party Mobility 2035 Cohort (`15` attempted, `9` vendor exports scored + control template)

`15` AI presentation systems were attempted in the December 2026 Mobility 2035 cohort: `9` genuine vendor `.pptx` exports were scored (including Gamma, Gamma.design, and PopAI Plus re-runs on Dec 14); `5` submissions (`Decktopus`, `Genspark`, `Presentations.AI`, `Slidesgo`, `ViziSlides`) were PowerPoint-for-Mac files with one pasted image per slide rather than the vendors' own exports (excluded with no claim about their export quality), and `1` (`Pitch`) returned PDF only.
- **Slaide (`80` / `72` / `78`)** scored highest of the 9 vendor exports under all three presets (`+1` over Manus on `chart_priority`), with `0` Excel-backed charts, `0/13` title placeholders, and `100%` `wrap="none"`.
- **Canva (`74`)**, **Manus (`72` — sole `.xlsx` chart workbook)**, **Claude (`69` — `11/11` title placeholders + reflow)**, **ChatGPT (`65`)**, **Gamma.design (`65`)**, **Gamma (`61` — speaker notes & 3 embedded fonts)**, **Microsoft 365 Copilot Chat (`47`)**, and **PopAI Plus (`11` — `Aspose.Slides for Java`, 10/10 full-slide JPEGs)** follow in [`BENCHMARK.md`](https://github.com/Lugier/pptx-editability-benchmark/blob/main/BENCHMARK.md).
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
