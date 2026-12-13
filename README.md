# Best AI Presentation Makers (2026): Open PowerPoint (`.pptx`) Editability Checker & Benchmark

Open-source OOXML PowerPoint editability inspector (`pptx-editability-audit`), interactive Gradio web app on Hugging Face, and reproducible 2026 benchmark dataset measuring how AI presentation makers handle editable `.pptx` exports.

- **Research Portal & Comparisons:** [best-ai-presentation-maker.com](https://best-ai-presentation-maker.com/)
- **Live Hugging Face Org:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)
- **Live Hugging Face Space (Free `.pptx` Checker):** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Open Hugging Face Dataset:** [`ai-presentation-makers-editable-pptx-benchmark-2026`](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
- **GitHub Pages Mirror:** [lugier.github.io/pptx-editability-benchmark](https://lugier.github.io/pptx-editability-benchmark/)

---

## Why This Benchmark Exists

Most AI presentation reviews judge slides from browser screenshots. For consultants, finance teams, and operators handing decks over in PowerPoint, OOXML export fidelity decides whether a file saves time or triggers a full rebuild:

- Are slides built with **editable `<p:sp>` text boxes and non-text vector shapes**, or pasted screenshots?
- Are **layouts and slide masters** connected cleanly?
- Do charts ship as **embedded `.xlsx`-backed native `<c:chart>` objects**, chart XML without workbooks, or vector shapes?
- What is the real **`wrap="none"` overflow risk**, median font size, and font embedding footprint?

---

## Quickstart (CLI & Python API)

```bash
pip install .
# Or install directly from GitHub:
pip install git+https://github.com/Lugier/pptx-editability-benchmark.git
```

Audit any deck or benchmark folder:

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

Untouched vendor exports inspected with `pptx-editability-audit` (full metadata and raw SHA-256 values in [`dataset/README.md`](dataset/README.md)):

| Tool | Score | Slides | Flattened | Words | Text Boxes | Non-Text Shapes | Tables | Charts (Workbook) | Images | Wrap None % | Median Font (pt) |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|
| **Corporate Baseline Fixture** | 100 | 5 | 0 | 240 | 11 | 5 | 1 | 0 (0) | 0 | 0.0% | 17.0 |
| **Slaide** | 100 | 13 | 0 | 2244 | 277 | 211 | 1 | 0 (0) | 17 | 100.0% | 9.75 |
| **Claude** | 100 | 11 | 0 | 991 | 82 | 17 | 0 | 4 (0) | 11 | 7.3% | 15.0 |
| **Manus** | 100 | 10 | 0 | 689 | 62 | 14 | 0 | 1 (1) | 13 | 56.5% | 15.0 |
| **ChatGPT** | 100 | 12 | 0 | 674 | 147 | 100 | 0 | 0 (0) | 0 | 0.0% | — |
| **Microsoft 365 Copilot (chat)** | 100 | 8 | 0 | 109 | 15 | 0 | 0 | 0 (0) | 6 | 0.0% | 20.0 |
| **Canva** | 97 | 7 | 0 | 189 | 47 | 37 | 0 | 0 (0) | 0 | 0.0% | 20.88 |

> **Limitations & Disclosure:** Slaide exports data charts as editable vector shapes/images rather than embedded `.xlsx`-backed chart objects (`0` native charts in the test run). Captured files for Gamma, Presentations.AI, Genspark, PopAI, Decktopus, Slidesgo, and ViziSlides had been re-saved via PowerPoint for Mac as flattened pasted pictures and were marked `not-scored` pending clean raw vendor exports; Pitch Free exported PDF only. This benchmark suite reuses OOXML inspection tooling open-sourced by [Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark) and is published openly for independent reproduction on [`best-ai-presentation-maker.com`](https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/).

---

## Run Locally & Deploy to Hugging Face

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[app,dev]"
pytest -v
python app.py
```

Deploy Organization Card, Dataset, Gradio Space, and Collection to Hugging Face:

```bash
export HF_TOKEN=hf_...
python scripts/publish_hf.py --owner best-ai-presentation-makers
```

## License

MIT ([`LICENSE`](LICENSE)).
