# PowerPoint (`.pptx`) Editability Checker & 2026 AI Export Benchmark

Open-source OOXML editability inspector (`pptx-editability-audit`), interactive Gradio web app, and reproducible 2026 benchmark dataset measuring how well AI presentation generators preserve editable PowerPoint (`.pptx`) text boxes, shapes, slide masters, tables, and charts.

- **Web App / Online Checker:** [slaide.de/check-powerpoint-editability](https://www.slaide.de/check-powerpoint-editability)
- **Full Benchmark Report:** [slaide.de/editable-powerpoint-export-benchmark](https://www.slaide.de/editable-powerpoint-export-benchmark)
- **Independent Guide:** [best-ai-presentation-maker.com/research/powerpoint-export-benchmark](https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/)
- **MCP Server (PowerPoint, Word & Excel in Claude / Cursor):** [Lugier/slaide-mcp](https://github.com/Lugier/slaide-mcp)

---

## Why This Exists

Most AI presentation comparisons rate slides by screenshots in a web browser. In real business workflows, the export decides everything:

- Are slides made of **editable `<p:sp>` text boxes and shapes**, or rasterized screenshots pasted onto blank canvases?
- Are **layouts and slide masters** properly linked?
- Are **charts native `<c:chart>` objects with embedded `.xlsx` data workbooks**, or shapes/images?
- Does `wrap="none"` break text reflow, or do embedded fonts actually ship inside the package?

This repository releases the zero-dependency Python OOXML audit engine, public dataset (`dataset/data/mobility_2035.csv` + `dataset/fixtures/*.pptx`), and Hugging Face Space UI so anyone can reproduce and verify `.pptx` exports locally or in CI.

---

## Quickstart (CLI & Python API)

```bash
pip install .
# Or build/install via wheel: python -m build && pip install dist/*.whl
```

Analyze one file or an entire folder:

```bash
pptx-editability-audit dataset/fixtures/slaide-mobility-2035.pptx
pptx-editability-audit dataset/fixtures/ --format csv
pptx-editability-audit deck.pptx --format json --fail-below 90
```

Python API:

```python
from pptx_editability_audit import analyze_pptx, format_markdown_report

report, extras, sha256 = analyze_pptx("dataset/fixtures/slaide-mobility-2035.pptx", locale="en")
print(f"Score: {report.score}/100, slides={report.slide_count}, boxes={report.total_text_boxes}")
print(format_markdown_report(report, extras, "slaide-mobility-2035.pptx"))
```

---

## 2026 Open Brief Benchmark (*City of the Future: Mobility in 2035*)

Untouched vendor exports tested on **7 December 2026** (full methodology and raw SHA-256 checksums in [`dataset/README.md`](dataset/README.md)):

| Tool | Score | Slides | Flattened | Words | Text Boxes | Non-Text Shapes | Tables | Charts (Workbook) | Images | Wrap None % | Median Font (pt) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **Corporate Baseline Fixture** | 100 | 5 | 0 | 240 | 11 | 5 | 1 | 0 (0) | 0 | 0.0% | 17.0 |
| **Slaide** | 100 | 13 | 0 | 2244 | 277 | 211 | 1 | 0 (0) | 17 | 100.0% | 9.75 |
| **Claude** | 100 | 11 | 0 | 991 | 82 | 17 | 0 | 4 (0) | 11 | 7.3% | 15.0 |
| **Manus** | 100 | 10 | 0 | 689 | 62 | 14 | 0 | 1 (1) | 13 | 56.5% | 15.0 |
| **ChatGPT** | 100 | 12 | 0 | 674 | 147 | 100 | 0 | 0 (0) | 0 | 0.0% | — |
| **Microsoft 365 Copilot (chat)** | 100 | 8 | 0 | 109 | 15 | 0 | 0 | 0 (0) | 6 | 0.0% | 20.0 |
| **Canva** | 97 | 7 | 0 | 189 | 47 | 37 | 0 | 0 (0) | 0 | 0.0% | 20.88 |

> **Honest Limitations:** Slaide currently exports data charts as editable vector shapes/images rather than embedded Excel-linked PowerPoint chart objects (`0` native charts in the test run). Gamma, Presentations.AI, Genspark, PopAI, Decktopus, Slidesgo, and ViziSlides files in the initial batch were re-saved via PowerPoint for Mac as flattened pasted images and were excluded from scoring rather than misattributed; Pitch Free exported PDF only.

---

## Run the Hugging Face Space Locally & Tests

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[app,dev]"
pytest -v
python app.py
```

Publish directly to Hugging Face (`dataset` + `Space`) once `HF_TOKEN` is set:

```bash
export HF_TOKEN=hf_...
python scripts/publish_hf.py --owner slaide
```

## License

MIT ([`LICENSE`](LICENSE)). Maintained by [Slaide](https://www.slaide.de).
