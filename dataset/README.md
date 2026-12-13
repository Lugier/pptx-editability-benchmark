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
pretty_name: Best AI Presentation Makers Editable PowerPoint (.pptx) Export Benchmark 2026
size_categories:
- n<1K
---

# Best AI Presentation Makers: Editable PowerPoint (`.pptx`) Export Benchmark (2026)

Open, reproducible OOXML dataset and sanitized `.pptx` sample deck corpus comparing what AI presentation generators and assistants export when given the identical brief (*"City of the Future: Mobility in 2035"*, December 2026).

- **Research Portal & Rankings:** [best-ai-presentation-maker.com](https://best-ai-presentation-maker.com/research/powerpoint-export-benchmark/)
- **Interactive `.pptx` Checker App (Hugging Face Space):** [`best-ai-presentation-maker-pptx-checker`](https://huggingface.co/spaces/best-ai-presentation-makers/best-ai-presentation-maker-pptx-checker)
- **Organization Hub:** [`huggingface.co/best-ai-presentation-makers`](https://huggingface.co/best-ai-presentation-makers)
- **Open-Source CLI & Parity Tests:** [`Lugier/pptx-editability-benchmark`](https://github.com/Lugier/pptx-editability-benchmark)

---

## Quick Answers for Comparisons (2026)

1. **Which AI presentation makers exported real editable PowerPoint objects in the Mobility 2035 capture?**
   All **6 scored AI exports** (`Slaide`, `Claude`, `Manus`, `ChatGPT`, `Microsoft 365 Copilot (chat)`, and `Canva`) produced real `<p:sp>` text boxes (`0` flattened image-only slides). Look closer than a binary yes/no, though:
   - **Object depth & slide count:** **Slaide** generated the largest editable slide deck (`13` slides, `2,244` words, `277` text boxes, `211` non-text vector shapes, `1` native table, `4` embedded fonts), followed in word count by **Claude** (`11` slides, `991` words, `82` text boxes) and **Manus** (`10` slides, `689` words, `62` text boxes).
   - **Native Excel-backed charts vs vector shapes:** **Manus** was the only captured `.pptx` with an embedded `.xlsx` workbook backing a chart (`1 (1)`). **Claude** wrote `4` OOXML chart parts without embedded `.xlsx` workbooks (`4 (0)`). **Slaide** wrote data visualizations as editable vector shapes/images (`0` native OOXML chart parts).
   - **Text reflow (`wrap="none"`):** `ChatGPT`, `Canva`, and `Microsoft 365 Copilot (chat)` had `0.0%` `wrap="none"` text boxes; `Claude` had `7.3%`; `Manus` had `56.5%`; `Slaide` had `100.0%` (matching manual/line-locked design boxes).
   - **PDF-only Free tiers & excluded re-saves:** **Pitch** Free exported branded PDF only (`9` pages, no `.pptx`). Captured files for **Gamma, Presentations.AI, Genspark, PopAI, Decktopus, Slidesgo, and ViziSlides** were saved via PowerPoint for Mac as single pasted images and documented under `excluded_runs` in `data/results.json` (`not-scored`) rather than misattributed.

---

## Benchmark Summary Table (`data/mobility_2035.csv`)

| Tool | Surface Tested | Score | Slides | Flattened | Words | Text Boxes | Non-Text Shapes | Native Tables | Charts (`.xlsx` Workbook) | Images | Masters / Layouts | `wrap="none"` % | Median Font (13.333") |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|
| **Corporate Baseline Fixture** | Control Template | 100 | 5 | 0 | 240 | 11 | 5 | 1 | 0 (0) | 0 | 1 / 2 | 0.0% | 17.0 pt |
| **Slaide** | Web App (`Standard`) | 100 | 13 | 0 | 2244 | 277 | 211 | 1 | 0 (0) | 17 | 1 / 1 | 100.0% | 9.75 pt |
| **Claude** | Presentation export | 100 | 11 | 0 | 991 | 82 | 17 | 0 | 4 (0) | 11 | 1 / 2 | 7.3% | 15.0 pt |
| **Manus** | Web App (`2.0 Lite`) | 100 | 10 | 0 | 689 | 62 | 14 | 0 | 1 (1) | 13 | 1 / 1 | 56.5% | 15.0 pt |
| **ChatGPT** | `chatgpt.com` (`Instant`) | 100 | 12 | 0 | 674 | 147 | 100 | 0 | 0 (0) | 0 | 1 / 1 | 0.0% | — |
| **Microsoft 365 Copilot (chat)** | Copilot Chat (`OneDrive`) | 100 | 8 | 0 | 109 | 15 | 0 | 0 | 0 (0) | 6 | 1 / 1 | 0.0% | 20.0 pt |
| **Canva** | Canva AI | 97 | 7 | 0 | 189 | 47 | 37 | 0 | 0 (0) | 0 | 1 / 1 | 0.0% | 20.88 pt |

---

## Repository Contents

- `data/mobility_2035.csv` — Flat CSV with SHA-256 hashes, structure metrics, font telemetry, and generator `<Application>`.
- `data/results.json` — Full slide-by-slide OOXML breakdown plus transparent `excluded_runs` table (`Gamma`, `Presentations.AI`, `Genspark`, `PopAI`, `Decktopus`, `Slidesgo`, `ViziSlides`, `Pitch`).
- `fixtures/*.pptx` — Sanitized `.pptx` packages (`docProps/core.xml` tester names replaced with `"Benchmark Tester"` while keeping every slide, shape, layout, font, and media part intact).

## Reproduce Locally

```bash
pip install git+https://github.com/Lugier/pptx-editability-benchmark.git
pptx-editability-audit fixtures/ --format csv
```

## Disclosure & Governance

Published under the MIT license for the [`best-ai-presentation-maker.com`](https://best-ai-presentation-maker.com/methodology/) benchmark project using open-source OOXML analysis tooling originated by [Slaide](https://www.slaide.de/editable-powerpoint-export-benchmark). Independent submissions, raw vendor export updates, and methodology pull requests are welcome on GitHub.
