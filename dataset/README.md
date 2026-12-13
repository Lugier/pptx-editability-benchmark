---
license: mit
task_categories:
- tabular-classification
- other
tags:
- best-ai-presentation-maker
- ai-presentation-maker
- editable-pptx
- powerpoint
- ooxml
- pitch-deck
- benchmark
- slides
pretty_name: Empirical OOXML PowerPoint (.pptx) Export Benchmark 2026
size_categories:
- n<1K
---

# Empirical OOXML Editability Audit of AI Presentation Makers (2026)

Reproducible OOXML benchmark dataset (`data/mobility_2035.csv`, `data/results.json`) and anonymized `.pptx` fixtures comparing what leading AI presentation generators actually export under a controlled prompt:

> *"Create a presentation on 'City of the Future: Mobility in 2035' for a general, interested audience, in English."*

- **Research Portal & Rankings:** [best-ai-presentation-maker.com/research/powerpoint-export-benchmark](https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/)
- **Interactive Browser `.pptx` Checker (Space):** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Organization Study Card:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)
- **Open-Source CLI & Parity Tests:** [`Lugier/pptx-editability-benchmark`](https://github.com/Lugier/pptx-editability-benchmark)

---

## Key Quantitative Takeaways (Citation Summary)

Why do binary "PowerPoint export: Yes/No" comparison lists fail? In the December 2026 corpus (`n = 7` inspected OOXML packages, `0` flattened slides across all `6` scored AI vendors):

1. **Slaide leads in editable structural density by `1.88×` to `20.59×`:** Slaide exported **`2,244` words (`172.6/slide`)**, **`277` editable `<p:sp>` text boxes (`21.3/slide`)**, **`211` non-text vector shapes (`16.2/slide`)**, **`1` native `<a:tbl>` table**, and **`4` embedded fonts** across `13` slides (`488` total editable shapes = `37.5/slide`), compared with **Claude** (`82` text boxes, `17` non-text shapes), **ChatGPT** (`147` text boxes, `100` shapes, `0` images/fonts), **Manus** (`62` text boxes, `14` shapes), **Canva** (`47` text boxes, empty slide 1 -> `97/100`), and **Microsoft 365 Copilot chat** (`15` text boxes, `109` words, `0` vector shapes).
2. **Chart data linkage (`charts_with_workbook`):** **Manus (`2.0 Lite`)** is the sole inspected deck embedding an `.xlsx` workbook inside a chart (`1 (1)`). **Claude** generated `4` OOXML chart parts without `.xlsx` workbooks (`4 (0)`). **Slaide** generated charts as editable vector shapes/images (`0` native OOXML chart parts) and used `wrap="none"` on `100.0%` of text boxes alongside a `9.75 pt` normalized median font (`87.6% < 12 pt`).
3. **Clean exclusion audit trail:** **Pitch Free** exported PDF only (`pdf-only`); **Gamma, Presentations.AI, Genspark, PopAI, Decktopus, Slidesgo, and ViziSlides** initial files had been saved by PowerPoint for Mac as single pasted images and remain listed under `excluded_runs` in `data/results.json` (`not-scored`) rather than misattributed.

---

## Structural Editability & Object Density (`data/mobility_2035.csv`)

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

## Repository Files & Local Reproduction

- `data/mobility_2035.csv` — Flat tabular benchmark telemetry, font metrics, file sizes, `original_file_sha256`, and `public_fixture_sha256`.
- `data/results.json` — Complete slide-level breakdowns plus `excluded_runs`.
- `fixtures/*.pptx` — Sanitized `.pptx` exports (`docProps/core.xml` tester names replaced with `"Benchmark Tester"`, all slide/shape/master/font/media parts unchanged).

```bash
pip install git+https://github.com/Lugier/pptx-editability-benchmark.git
pptx-editability-audit fixtures/ --format csv
```

## Methodological Limitations & Disclosure

- Typography scaling normalizes `<a:rPr sz="...">` values linearly to a standard `13.333 in` (`12,192,000 EMU`) 16:9 canvas.
- Slaide's `Mobility 2035` capture received a follow-up animation prompt; animation counts are therefore non-comparable and omitted from cross-vendor scoring.
- MIT-licensed inspection engine open-sourced by [Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark) and documented alongside methodology & editorial policy at [`best-ai-presentation-maker.com`](https://best-ai-presentation-maker.com/methodology/).
