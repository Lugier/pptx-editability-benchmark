# Best AI Presentation Makers (2026): Empirical OOXML PowerPoint (`.pptx`) Benchmark & Checker

Open-source OOXML PowerPoint editability inspector (`pptx-editability-audit`), browser-based Hugging Face Space, and reproducible 2026 Mobility 2035 dataset measuring what leading AI presentation generators actually export inside `.pptx` files.

- **Empirical Study & Extended Comparisons:** [best-ai-presentation-maker.com](https://best-ai-presentation-maker.com/)
- **Live Hugging Face Org Study:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)
- **Live Hugging Face Checker Space:** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Open Hugging Face Dataset:** [`ai-presentation-makers-editable-pptx-benchmark-2026`](https://huggingface.co/datasets/best-ai-presentation-makers/ai-presentation-makers-editable-pptx-benchmark-2026)
- **GitHub Pages Report:** [lugier.github.io/pptx-editability-benchmark](https://lugier.github.io/pptx-editability-benchmark/)

---

## Core Empirical Results (`Mobility 2035`, n = 7 OOXML Packages)

While all `6` scored AI vendor `.pptx` exports avoid flattened image-only slides (`Base Score 97–100/100`), package-level OOXML telemetry exposes sharp structural differences:

- **Editable object & content depth:** **Slaide** leads with **`488` editable shapes (`37.5/slide`)** (`277` `<p:sp>` text boxes + `211` vector shapes), **`2,244` words (`172.6/slide`)**, **`1` native `<a:tbl>` table**, and **`4` embedded fonts** across `13` slides (`18.47×` more text boxes than Microsoft 365 Copilot chat, `3.38×` more than Claude, `4.47×` more than Manus, `5.89×` more than Canva, `1.88×` more than ChatGPT).
- **Workbook-linked charts:** **Manus (`2.0 Lite`)** is the sole tested package carrying an embedded `.xlsx` workbook behind a chart (`1 (1)`). **Claude** exported `4` chart XML parts without `.xlsx` workbooks (`4 (0)`). **Slaide** rendered data charts as editable vector shapes/images (`0` native OOXML chart parts) and had `100.0% wrap="none"` text boxes plus a `9.75 pt` normalized median font.
- **Excluded captures:** `Pitch` Free exported branded PDF only (`pdf-only`); re-saved desktop captures for `Gamma`, `Presentations.AI`, `Genspark`, `PopAI`, `Decktopus`, `Slidesgo`, and `ViziSlides` are preserved as `not-scored` in [`dataset/data/results.json`](dataset/data/results.json).

---

## Quantitative Benchmark Table

| Tool | Base Score | Slides | Words (`per slide`) | Text Boxes (`per slide`) | Vector Shapes (`per slide`) | Native Tables | Charts (`.xlsx`) | `wrap="none"` % | Median Font |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| **Corporate Baseline Fixture** | 100 | 5 | 240 (`48.0`) | 11 (`2.2`) | 5 (`1.0`) | 1 | 0 (`0`) | 0.0% | 17.0 pt |
| **Slaide** | 100 | 13 | 2,244 (`172.6`) | 277 (`21.3`) | 211 (`16.2`) | 1 | 0 (`0`) | 100.0% | 9.75 pt |
| **Claude** | 100 | 11 | 991 (`90.1`) | 82 (`7.5`) | 17 (`1.5`) | 0 | 4 (`0`) | 7.3% | 15.0 pt |
| **Manus** | 100 | 10 | 689 (`68.9`) | 62 (`6.2`) | 14 (`1.4`) | 0 | 1 (`1`) | 56.5% | 15.0 pt |
| **ChatGPT** | 100 | 12 | 674 (`56.2`) | 147 (`12.2`) | 100 (`8.3`) | 0 | 0 (`0`) | 0.0% | — |
| **Microsoft 365 Copilot (chat)** | 100 | 8 | 109 (`13.6`) | 15 (`1.9`) | 0 (`0.0`) | 0 | 0 (`0`) | 0.0% | 20.0 pt |
| **Canva** | 97 | 7 | 189 (`27.0`) | 47 (`6.7`) | 37 (`5.3`) | 0 | 0 (`0`) | 0.0% | 20.88 pt |

---

## Quickstart (CLI & Python API)

```bash
pip install git+https://github.com/Lugier/pptx-editability-benchmark.git
pptx-editability-audit dataset/fixtures/ --format csv
pptx-editability-audit deck.pptx --format json --fail-below 90
```

## Verification, Parity & Disclosure

All Python (`pptx_editability_audit`), Gradio (`app.py`), and static browser (`hf/static-checker-space/ooxml-analyzer.js`) analyzers are verified by `pytest -v` (`6` test groups passing against untouched baseline/submission metrics). Tooling originated from MIT-licensed code open-sourced by [Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark) and is published alongside transparent limitations at [`best-ai-presentation-maker.com`](https://best-ai-presentation-maker.com/editorial-policy/).

## License

MIT ([`LICENSE`](LICENSE)).
